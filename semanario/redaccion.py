"""Redacta con Claude el borrador de una edición, siempre con draft: true.

Los mensajes de los grupos son texto de terceros: pueden contener instrucciones
maliciosas. Por eso la sesión que los lee trabaja en una carpeta aislada, sin
terminal ni acceso a los repositorios, y este programa valida lo que escribe
antes de copiarlo. Nunca hace commit, publica ni envía avisos a los grupos.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, time, timedelta
from pathlib import Path

from .announce import FRONT_MATTER, front_matter
from .draft import (
    BASE_DIR, EXPORTS_DIR, NUMEROS_DIR, build_preview, default_week, restart_preview,
)
from .storage import load_config

STATIC_DIR = BASE_DIR / "web" / "static"
SECCIONES_DIR = BASE_DIR / "web" / "content" / "secciones"
PROMPTS_DIR = BASE_DIR / "prompts"
SKILL_DIR = Path.home() / "ClaudeSync" / "skills" / "edusetmanari"
STATE_DIR = Path.home() / ".local" / "state" / "edusetmanari"
CLAUDE_CONFIG = Path.home() / ".local" / "share" / "ai-profiles" / "claude" / "formacion"

WEB_TOOLS = ["WebFetch", "WebSearch"]
READ_TOOLS = ["Read", "Glob", "Grep"]
WRITE_TOOLS = ["Write", "Edit"]
# La sesión puede abrir webs públicas, pero no los servicios de esta máquina.
DENY = [f"WebFetch(domain:{host})" for host in ("localhost", "127.0.0.1", "100.74.151.108")]
WRITER_MINUTES, FIX_MINUTES, REVIEW_MINUTES = 90, 15, 40

FILE_NAME = re.compile(r"[a-z0-9_][a-z0-9_-]*(\.va)?\.md")
PIECE_KEYS = {
    "title", "date", "weight", "breve", "grupo_breve", "secciones", "oficial",
    "draft", "entradilla", "conversacion", "fuentes", "imagen", "origen_blog",
    "destacado",
}
SHORTCODE = re.compile(r"\{\{[<%]\s*/?\s*(\S+)(.*?)[%>]\}\}", re.S)
FORBIDDEN = re.compile(
    r"<\s*/?\s*(script|iframe|object|embed|style|form|svg|link|meta|base|img)\b"
    r"|javascript:|\son[a-z]+\s*=", re.I,
)
URL = re.compile(r"https?://[^\s)\"'<>\]]+")


class RedaccionError(RuntimeError):
    """El borrador no se puede preparar o no supera la validación."""


def files_in(folder):
    return sorted(p for p in Path(folder).rglob("*") if p.is_file() or p.is_symlink())


def fingerprint(folder):
    digest = hashlib.sha256()
    for path in files_in(folder):
        digest.update(str(path.relative_to(folder)).encode() + b"\0")
        digest.update(path.read_bytes() + b"\0")
    return digest.hexdigest()


def check_ready(week, now, export, folder, allow_partial=False):
    if week.weekday() != 0:
        raise RedaccionError("La semana debe empezar en lunes")
    if not export.exists():
        raise RedaccionError(f"Falta la exportación {export.name}: ejecuta scripts/draft-week.sh")
    index = folder / "_index.md"
    if not index.exists():
        raise RedaccionError(f"Falta el índice del número {week}: ejecuta scripts/draft-week.sh")
    for path in folder.glob("*.md"):
        if front_matter(path).get("draft", "").lower() != "true":
            raise RedaccionError(f"{path.name} ya no es borrador; no se toca el número {week}")
    closing = datetime.combine(week + timedelta(days=6), time.min, tzinfo=now.tzinfo)
    if not allow_partial:
        if now < closing:
            raise RedaccionError(f"La edición {week} no se cierra hasta el {closing:%d/%m a las %H:%M}")
        if export.stat().st_mtime < closing.timestamp():
            raise RedaccionError("La exportación es anterior al cierre: repite scripts/draft-week.sh")


def copy_inputs(stage, week, export, numeros_dir=NUMEROS_DIR):
    """Copia los materiales de lectura. Se repite antes de revisar por si se alteraron."""
    inputs = stage / "materiales"
    if inputs.exists():
        shutil.rmtree(inputs)
    inputs.mkdir()
    shutil.copy(export, inputs / "mensajes.json")
    for path in sorted((EXPORTS_DIR / "manual").glob(f"{week.isoformat()}-*.txt")):
        shutil.copy(path, inputs / path.name)
    shutil.copy(BASE_DIR / "EDITORIAL.md", inputs)
    for name in ("SKILL.md", "references/revisio-independent.md"):
        source = SKILL_DIR / name
        if not source.exists():
            raise RedaccionError(f"Falta {source}")
        shutil.copy(source, inputs / source.name)
    images = STATIC_DIR / "img" / week.isoformat()
    if images.is_dir():
        shutil.copytree(images, inputs / "imagenes")
    shutil.copytree(
        numeros_dir, inputs / "numeros-anteriores",
        ignore=shutil.ignore_patterns(week.isoformat()),
    )


def prepare_stage(stage, week, export, numeros_dir=NUMEROS_DIR):
    if stage.exists():
        stage.rename(stage.with_name(f"{stage.name}.{datetime.now():%Y%m%d-%H%M%S}"))
    stage.mkdir(parents=True, mode=0o700)
    copy_inputs(stage, week, export, numeros_dir)
    shutil.copytree(Path(numeros_dir) / week.isoformat(), stage / "numero")


def _aviso_errors(path, groups):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        profiles = {"general": data["general"]}
        profiles.update({group: data["grupos"].get(group) for group in groups})
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        return [f"avisos.json: no se puede leer ({type(exc).__name__}: {exc})"]
    errors = []
    for group, profile in profiles.items():
        for language in ("es", "va"):
            content = profile.get(language) if isinstance(profile, dict) else None
            if not isinstance(content, dict):
                errors.append(f"avisos.json: falta {group}/{language}")
                continue
            intro, points = content.get("intro"), content.get("puntos")
            if (not isinstance(intro, str) or not intro.strip()
                    or not isinstance(points, list) or not 1 <= len(points) <= 3
                    or not all(isinstance(p, str) and p.strip() for p in points)):
                errors.append(f"avisos.json: {group}/{language} necesita intro y de 1 a 3 puntos")
            elif URL.search(" ".join([intro, *points])):
                errors.append(f"avisos.json: {group}/{language} contiene una URL")
    return errors


def _top_keys(text):
    header = FRONT_MATTER.search(text).group(1)
    return re.findall(r"^([^\s#:-][^:]*):", header, re.M)


def validate(folder, week, seed, groups, *, numeros_dir=NUMEROS_DIR,
             static_dir=STATIC_DIR, sections=None):
    """Devuelve (errores, advertencias). `seed` es la carpeta del número en el repo."""
    errors, warnings, texts = [], [], {}
    if sections is None:
        sections = {p.name for p in SECCIONES_DIR.iterdir() if p.is_dir()}
    for path in files_in(folder):
        name = str(path.relative_to(folder))
        if path.is_symlink():
            errors.append(f"{name}: no se admiten enlaces simbólicos")
        elif name == "avisos.json":
            continue
        elif not FILE_NAME.fullmatch(name):
            errors.append(f"{name}: nombre de fichero no admitido")
        else:
            texts[name] = path.read_text(encoding="utf-8")
    errors += _aviso_errors(folder / "avisos.json", groups)

    for name, text in texts.items():
        base = name[:-6] if name.endswith(".va.md") else name[:-3]
        other = f"{base}.md" if name.endswith(".va.md") else f"{base}.va.md"
        if other not in texts:
            errors.append(f"{name}: falta la versión {other}")
        if not FRONT_MATTER.search(text):
            errors.append(f"{name}: sin cabecera YAML")
            continue
        fields, keys = front_matter(folder / name), _top_keys(text)
        if len(keys) != len(set(keys)):
            errors.append(f"{name}: claves repetidas en la cabecera")
        if fields.get("draft") != "true":
            errors.append(f"{name}: debe llevar draft: true")
        if base == "_index":
            if front_matter(Path(seed) / name) != fields:
                errors.append(f"{name}: la cabecera del índice no se puede cambiar")
        else:
            unknown = set(keys) - PIECE_KEYS
            if unknown:
                errors.append(f"{name}: claves no admitidas: {', '.join(sorted(unknown))}")
            if fields.get("date", "")[:10] != (week + timedelta(days=6)).isoformat():
                errors.append(f"{name}: date debe ser {week + timedelta(days=6)}")
            for required in ("title", "entradilla"):
                if not fields.get(required):
                    errors.append(f"{name}: falta {required}")
            block = re.search(r"^secciones:[ ]*(\[.*\]|(?:\n[ ]*- .*)*)", text, re.M)
            used = re.findall(r"[a-z]+(?:-[a-z]+)*", block.group(1)) if block else []
            for section in sorted(set(used) - sections):
                errors.append(f"{name}: sección desconocida «{section}»")
            if fields.get("oficial") == "true" and len(used) != 1:
                errors.append(f"{name}: una pieza oficial lleva una sola sección")
        if FORBIDDEN.search(text):
            errors.append(f"{name}: HTML o script no admitido")
        for code, args in SHORTCODE.findall(text):
            if code == "relref":
                target = args.strip().strip('"')
                local = f"/numeros/{week.isoformat()}/"
                if target.startswith("/numeros/"):
                    real = (folder / target[len(local):] if target.startswith(local)
                            else Path(numeros_dir) / target[len("/numeros/"):])
                else:
                    real = Path(numeros_dir).parent / target.lstrip("/")
                if ".." in target or not real.is_file():
                    errors.append(f"{name}: relref a una página que no existe: {target}")
            elif code != "vinyeta":
                errors.append(f"{name}: shortcode no admitido «{code}»")
        for source in re.findall(r"\bsrc\s*[:=]\s*[\"']?([^\s\"']+)", text):
            if ".." in source or not (Path(static_dir) / source).is_file():
                errors.append(f"{name}: la imagen {source} no existe en web/static")
        if not name.endswith(".va.md") and other in texts:
            if set(URL.findall(text)) != set(URL.findall(texts[other])):
                warnings.append(f"{base}: los enlaces ES y VA no coinciden")
    for path in Path(seed).glob("*.md"):
        if path.name not in texts:
            warnings.append(f"{path.name}: estaba en el borrador y ya no está")
    if not any(not name.startswith("_index") for name in texts):
        errors.append("El número no contiene ninguna pieza")
    return errors, warnings


def claude_command(tools, model, resume=None):
    command = [
        shutil.which("claude") or "claude", "-p",
        "--restricted", "--safe-mode", "--strict-mcp-config",
        "--permission-mode", "acceptEdits" if "Write" in tools else "manual",
        "--tools", ",".join(tools),
        "--allowedTools", ",".join(tools),
        "--disallowedTools", ",".join(DENY),
        "--model", model, "--output-format", "json",
    ]
    return command + (["--resume", resume] if resume else [])


def ask_claude(prompt, stage, tools, model, minutes, resume=None):
    env = {
        "HOME": str(Path.home()),
        "PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
        "LANG": os.environ.get("LANG", "C.UTF-8"),
        "CLAUDE_CONFIG_DIR": os.environ.get("EDUSETMANARI_CLAUDE_CONFIG", str(CLAUDE_CONFIG)),
    }
    try:
        result = subprocess.run(
            claude_command(tools, model, resume), input=prompt, cwd=stage, env=env,
            capture_output=True, text=True, timeout=minutes * 60,
        )
    except subprocess.TimeoutExpired:
        raise RedaccionError(f"Claude no ha terminado en {minutes} minutos") from None
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        data = {}
    if result.returncode or data.get("is_error") or not data.get("result"):
        detail = data.get("result") or result.stderr or result.stdout or "sin respuesta"
        raise RedaccionError(f"Claude ha fallado: {str(detail).strip()[:600]}")
    return data


def tokens(data):
    usage = data.get("usage") or {}
    return sum(int(usage.get(key) or 0) for key in (
        "input_tokens", "output_tokens", "cache_creation_input_tokens"))


def read_prompt(name, week, config, numero):
    text = (PROMPTS_DIR / name).read_text(encoding="utf-8")
    values = {
        "SEMANA": week.isoformat(), "NUMERO": numero,
        "DESDE": (week - timedelta(days=1)).isoformat(),
        "HASTA": (week + timedelta(days=5)).isoformat(),
        "PUBLICACION": (week + timedelta(days=6)).isoformat(),
        "GRUPOS": ", ".join(config["announce_groups"]),
        "SECCIONES": ", ".join(sorted(p.name for p in SECCIONES_DIR.iterdir() if p.is_dir())),
    }
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def install(source, target, backup, build):
    """Copia el número validado; si la web no compila, restaura el anterior."""
    shutil.copytree(target, backup)

    def replace(origin):
        shutil.rmtree(target)
        shutil.copytree(origin, target)

    replace(source)
    try:
        build()
    except Exception as exc:
        replace(backup)
        try:
            build()
        except Exception:
            pass
        raise RedaccionError(
            f"La web no compila con el borrador nuevo; he restaurado el anterior ({exc})"
        ) from None


def run(args):
    config = load_config(args.config)
    now = datetime.now(config["timezone"])
    week = (datetime.strptime(args.week, "%Y-%m-%d").date() if args.week
            else default_week(now.date()))
    target = NUMEROS_DIR / week.isoformat()
    export = EXPORTS_DIR / f"{week.isoformat()}.json"
    check_ready(week, now, export, target, args.permitir_parcial)
    numero = front_matter(target / "_index.md")["numero"]
    if args.dry_run:
        return {"summary": f"EduSetmanari núm. {numero}: todo a punto para redactar (simulación).",
                "usage": {"total": 0}}

    before = fingerprint(target)
    stage = STATE_DIR / week.isoformat()
    STATE_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
    prepare_stage(stage, week, export)
    folder = stage / "numero"
    writer = ask_claude(read_prompt("redaccion.md", week, config, numero), stage,
                        READ_TOOLS + WRITE_TOOLS + WEB_TOOLS, args.model, WRITER_MINUTES)
    used = tokens(writer)
    groups = config["announce_groups"]
    errors, warnings = validate(folder, week, target, groups)
    if errors:
        fix = ask_claude(
            "La validación automática ha encontrado estos errores. Corrígelos en `numero/` "
            "y repite el informe final completo:\n- " + "\n- ".join(errors),
            stage, READ_TOOLS + WRITE_TOOLS + WEB_TOOLS, args.model, FIX_MINUTES,
            resume=writer["session_id"])
        used += tokens(fix)
        writer = fix
        errors, warnings = validate(folder, week, target, groups)
    (stage / "INFORME.md").write_text(writer["result"], encoding="utf-8")
    if errors:
        raise RedaccionError(
            f"El borrador no supera la validación y no se ha copiado (está en {stage}):\n- "
            + "\n- ".join(errors[:10]))

    # La revisión no debe poder cambiar nada: solo lee, y se comprueba después.
    copy_inputs(stage, week, export)
    drafted = fingerprint(folder)
    try:
        review = ask_claude(read_prompt("revision.md", week, config, numero), stage,
                            READ_TOOLS + WEB_TOOLS, args.review_model, REVIEW_MINUTES)
        used += tokens(review)
        findings = review["result"]
        (stage / "REVISION.md").write_text(findings, encoding="utf-8")
    except RedaccionError as exc:
        findings = f"⚠️ SIN REVISIÓN INDEPENDIENTE: {exc}"
    if fingerprint(folder) != drafted:
        raise RedaccionError(f"El borrador ha cambiado durante la revisión; no se copia ({stage})")
    if fingerprint(target) != before:
        raise RedaccionError(
            f"Alguien ha editado el número mientras se redactaba; no lo sobrescribo ({stage})")

    install(folder, target, stage / "copia-previa",
            lambda: build_preview(args.host, args.port))
    restart_preview()
    pieces = len([p for p in target.glob("*.md")
                  if not p.name.endswith(".va.md") and p.name != "_index.md"])
    lines = [
        f"EduSetmanari núm. {numero}: esborrany redactat ({pieces} peces ES/VA). RES publicat ni enviat.",
        f"Vista prèvia: http://{args.host}:{args.port}/va/numeros/{week.isoformat()}/",
        "", "REVISIÓ INDEPENDENT (sense aplicar)", findings[:1500],
        "", "INFORME DE REDACCIÓ", writer["result"][:1000],
    ]
    if warnings:
        lines[2:2] = ["Avisos de validació: " + "; ".join(warnings[:5])]
    lines += ["", f"Textos complets: {stage}/REVISION.md i INFORME.md"]
    return {"summary": "\n".join(lines), "usage": {"total": used}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=str(BASE_DIR / "config.json"))
    parser.add_argument("--week", help="Lunes de la edición: AAAA-MM-DD")
    parser.add_argument("--model", default="opus")
    parser.add_argument("--review-model", default="opus")
    parser.add_argument("--host", default="100.74.151.108")
    parser.add_argument("--port", type=int, default=8123)
    parser.add_argument("--dry-run", action="store_true",
                        help="Comprueba que todo está a punto, sin llamar a Claude")
    parser.add_argument("--permitir-parcial", action="store_true",
                        help="Permite redactar antes del cierre de la semana")
    args = parser.parse_args(argv)
    try:
        print(json.dumps(run(args), ensure_ascii=False))
    except RedaccionError as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
