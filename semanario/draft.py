"""Prepara el borrador semanal y lo presenta en la tailnet."""

import argparse
import json
import os
import shutil
import subprocess
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from .announce import front_matter
from .blog import (
    DEFAULT_FEEDS, DEFAULT_SECTION, add_blog_breves, posts_in_week, serializable,
)
from .storage import connect, load_config, week_messages


BASE_DIR = Path(__file__).resolve().parent.parent
NUMEROS_DIR = BASE_DIR / "web" / "content" / "numeros"
EXPORTS_DIR = BASE_DIR / "exports"
PREVIEW_DIR = BASE_DIR / "web" / "preview-public"
NOTIFY = Path.home() / "bin" / "telegram-notify"

MESES = {
    "es": ("enero febrero marzo abril mayo junio julio agosto septiembre "
           "octubre noviembre diciembre").split(),
    "va": ("gener febrer març abril maig juny juliol agost setembre "
           "octubre novembre desembre").split(),
}


def default_week(today=None):
    """Lunes de la última edición cerrada: la de esta semana si es domingo."""
    today = today or date.today()
    monday = today - timedelta(days=today.weekday())
    if today.weekday() != 6:
        monday -= timedelta(days=7)
    return monday


def next_numero(numeros_dir=NUMEROS_DIR):
    values = []
    for index in Path(numeros_dir).glob("*/_index.md"):
        try:
            values.append(int(front_matter(index).get("numero", "0")))
        except (OSError, ValueError):
            continue
    return max(values, default=-1) + 1


def _rango(desde, hasta, language):
    meses = MESES[language]
    if desde.month == hasta.month:
        return (f"del {desde.day} al {hasta.day} de "
                f"{meses[desde.month - 1]} de {desde.year}")
    return (f"del {desde.day} de {meses[desde.month - 1]} "
            f"al {hasta.day} de {meses[hasta.month - 1]} de {hasta.year}")


def ensure_skeleton(week, numeros_dir=NUMEROS_DIR):
    """Crea el índice del número con draft: true si todavía no existe."""
    folder = Path(numeros_dir) / week.isoformat()
    if (folder / "_index.md").exists():
        return []
    folder.mkdir(parents=True, exist_ok=True)
    numero = next_numero(numeros_dir)
    desde = week - timedelta(days=1)
    hasta = week + timedelta(days=5)
    publicacion = week + timedelta(days=6)
    created = []
    for suffix, language, texto in (
        ("", "es", "Borrador"),
        (".va", "va", "Esborrany"),
    ):
        if language == "es":
            resumen = f"**{texto}.** Semana {_rango(desde, hasta, language)}."
        else:
            resumen = f"**{texto}.** Setmana {_rango(desde, hasta, language)}."
        content = (
            f'---\ntitle: "Número {numero}"\ndate: {publicacion.isoformat()}\n'
            f'desde: {desde.isoformat()}\nhasta: {hasta.isoformat()}\n'
            f'numero: {numero}\ndraft: true\n---\n{resumen}\n'
        )
        path = folder / f"_index{suffix}.md"
        path.write_text(content, encoding="utf-8")
        created.append(path)
    return created


def export_materials(config, week, blog_posts=None):
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    os.chmod(EXPORTS_DIR, 0o700)
    db = connect(config["database"])
    messages = week_messages(db, week, config["timezone"])
    data = {
        "week_start": (week - timedelta(days=1)).isoformat(),
        "week_end": (week + timedelta(days=5)).isoformat(),
        "messages": messages,
        "blog": serializable(blog_posts or []),
    }
    path = EXPORTS_DIR / f"{week.isoformat()}.json"
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
    return path, messages


def build_preview(host, port):
    hugo = shutil.which("hugo")
    if not hugo:
        raise RuntimeError("No encuentro el ejecutable de Hugo")
    if PREVIEW_DIR.exists():
        shutil.rmtree(PREVIEW_DIR)
    subprocess.run(
        [
            hugo,
            "--source", str(BASE_DIR / "web"),
            "--destination", str(PREVIEW_DIR),
            "--baseURL", f"http://{host}:{port}/",
            "-D", "--cleanDestinationDir", "--gc", "--minify",
        ],
        check=True,
    )
    npx = shutil.which("npx")
    if npx:
        result = subprocess.run(
            [npx, "--yes", "pagefind@1.6.0", "--site", str(PREVIEW_DIR)],
            capture_output=True, text=True,
        )
        if result.returncode != 0:
            print("Aviso: Pagefind no se pudo generar; el buscador no estará disponible.")


def restart_preview():
    result = subprocess.run(
        ["systemctl", "--user", "restart", "edusemanari-preview.service"],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        print("Aviso: no se pudo reiniciar edusemanari-preview.service; "
              "la vista previa puede estar desactualizada.")


def notify(text):
    if not NOTIFY.exists():
        raise RuntimeError(f"No encuentro {NOTIFY}")
    subprocess.run([str(NOTIFY), text], check=True, timeout=60)


def compose_draft_message(numero, week, messages, host, port, exported, created,
                          groups=None, blog=None):
    desde = week - timedelta(days=1)
    hasta = week + timedelta(days=5)
    counts = Counter(message["group"] for message in messages)
    if groups:
        detalle = ", ".join(f"{group} {counts.get(group, 0)}"
                            for group in sorted(groups))
    else:
        detalle = ", ".join(f"{group} {count}"
                            for group, count in sorted(counts.items()))
    url = f"http://{host}:{port}/numeros/{week.isoformat()}/"
    lines = [
        f"EduSetmanari · borrador del número {numero}",
        f"{_rango(desde, hasta, 'es').capitalize()}",
        f"Mensajes: {len(messages)}" + (f" ({detalle})" if detalle else ""),
        f"Vista previa: {url}",
        f"Materiales privados: {exported}",
    ]
    if blog is not None:
        añadidas = len(blog["created"]) // 2
        lines.append(
            f"Blog de EduTicTac: {len(blog['posts'])} entradas esta semana"
            + (f" ({añadidas} añadidas como breves en borrador)" if añadidas
               else " (ninguna nueva por añadir)")
        )
        for feed, error in blog["errors"].items():
            lines.append(f"⚠️ No he podido leer el blog ({feed}): {error}")
    if created:
        lines.append("He creado el índice del número con draft: true.")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=str(BASE_DIR / "config.json"))
    parser.add_argument("--week", help="Lunes de la edición: AAAA-MM-DD")
    parser.add_argument("--host", default="100.74.151.108")
    parser.add_argument("--port", type=int, default=8123)
    parser.add_argument("--no-build", action="store_true")
    parser.add_argument("--no-notify", action="store_true")
    args = parser.parse_args(argv)

    week = date.fromisoformat(args.week) if args.week else default_week()
    try:
        if week.weekday() != 0:
            raise ValueError("La semana debe empezar en lunes")
        config = load_config(args.config)
        created = ensure_skeleton(week)
        feeds = config.get("blog_feeds", DEFAULT_FEEDS)
        posts, blog_errors = posts_in_week(feeds, week, config["timezone"].key) if feeds else ([], {})
        exported, messages = export_materials(config, week, posts)
        blog_created = add_blog_breves(
            connect(config["database"]), NUMEROS_DIR, week, posts, config["timezone"].key,
            section=config.get("blog_seccion", DEFAULT_SECTION),
        )
        blog = {"posts": posts, "created": blog_created, "errors": blog_errors} if feeds else None
        if not args.no_build:
            build_preview(args.host, args.port)
            restart_preview()
        numero = front_matter(NUMEROS_DIR / week.isoformat() / "_index.md")["numero"]
        message = compose_draft_message(
            numero, week, messages, args.host, args.port, exported, created,
            groups=config.get("groups"), blog=blog,
        )
        if not args.no_notify:
            notify(message)
        print(message)
    except Exception as exc:
        try:
            notify(f"EduSetmanari: fallo al preparar el borrador de {week}: {exc}")
        except Exception:
            pass
        raise


if __name__ == "__main__":
    main()
