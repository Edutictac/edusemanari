"""Entradas del blog de EduTicTac como fuente del borrador semanal.

El blog principal agrega las entradas de los blogs personales de la red
(FeedWordPress), así que su canal RSS recoge a cualquier persona que publique.
Cada entrada de la semana se añade al borrador como un breve con ``draft: true``;
la revisión humana sigue siendo obligatoria antes de publicar.
"""
import hashlib
import html
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, time, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

from .storage import get_state, set_state

DEFAULT_FEEDS = ["https://edutictac.es/blog/?feed=rss2"]
DEFAULT_SECTION = "herramientas"
DC = "{http://purl.org/dc/elements/1.1/}"
CONTENT = "{http://purl.org/rss/1.0/modules/content/}"
MESES = {
    "es": ("enero febrero marzo abril mayo junio julio agosto septiembre "
           "octubre noviembre diciembre").split(),
    "va": ("de gener|de febrer|de març|d’abril|de maig|de juny|de juliol|"
           "d’agost|de setembre|d’octubre|de novembre|de desembre").split("|"),
}


def strip_html(text, limit=320):
    """Texto plano del extracto, sin etiquetas, recortado en una palabra entera."""
    text = re.sub(r"<[^>]+>", " ", text or "")
    text = re.sub(r"\s+", " ", html.unescape(text)).strip()
    text = re.sub(r"\s*(?:La entrada|L’entrada|The post)\s.+?\s(?:apareció primero en|va aparéixer primer a|appeared first on)\s.+$", "", text)
    text = re.sub(r"\s*(?:\[…\]|\[&hellip;\]|…|\.\.\.)\s*$", "", text)
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(",;:.")
    return cut + "…"


def fetch_feed(url, opener=urllib.request.urlopen, timeout=20):
    request = urllib.request.Request(url, headers={"User-Agent": "EduSetmanari/1.0"})
    with opener(request, timeout=timeout) as response:
        return response.read()


def parse_feed(data):
    root = ET.fromstring(data)
    channel = root.find("channel")
    posts = []
    for item in channel.findall("item"):
        link = (item.findtext("link") or "").strip()
        raw_date = item.findtext("pubDate")
        if not link or not raw_date:
            continue
        posts.append({
            "title": html.unescape((item.findtext("title") or "").strip()),
            "url": link,
            "author": html.unescape((item.findtext(DC + "creator") or "").strip()),
            "published": parsedate_to_datetime(raw_date),
            "excerpt": strip_html(item.findtext("description")
                                  or item.findtext(CONTENT + "encoded")),
            "categories": [c.text for c in item.findall("category") if c.text],
        })
    return posts


def week_window(week, timezone):
    tz = ZoneInfo(timezone)
    start = datetime.combine(week - timedelta(days=1), time.min, tzinfo=tz)
    end = datetime.combine(week + timedelta(days=5), time.max, tzinfo=tz)
    return start, end


SITE_RE = re.compile(r"^(https?://[^/]+/blog/[^/]+)/")


def site_feeds(posts):
    """Canales propios de los blogs personales que aparecen en el canal agregado.

    El canal principal es una copia: puede ir con retraso y conservar nombres de
    autoría antiguos. El canal de cada blog personal tiene la autoría correcta.
    """
    feeds = []
    for post in posts:
        match = SITE_RE.match(post["url"])
        if match:
            feed = match.group(1) + "/?feed=rss2"
            if feed not in feeds:
                feeds.append(feed)
    return feeds


def posts_in_week(feeds, week, timezone, opener=urllib.request.urlopen):
    """Devuelve (entradas de la semana, errores por canal)."""
    start, end = week_window(week, timezone)
    found, errors = {}, {}

    def read(feed):
        try:
            return parse_feed(fetch_feed(feed, opener=opener))
        except Exception as exc:  # un canal caído no debe impedir el borrador
            errors[feed] = f"{type(exc).__name__}: {exc}"
            return []

    seen = []
    for feed in feeds:
        seen.extend(read(feed))
    for post in seen:
        if start <= post["published"] <= end:
            found.setdefault(post["url"], post)
    # Los canales propios de cada blog sustituyen a la copia agregada.
    for feed in site_feeds(seen):
        if feed in feeds:
            continue
        for post in read(feed):
            if start <= post["published"] <= end:
                found[post["url"]] = post
    return sorted(found.values(), key=lambda p: p["published"]), errors


def _fecha_larga(moment, language, timezone):
    local = moment.astimezone(ZoneInfo(timezone))
    mes = MESES[language][local.month - 1]
    if language == "es":
        return f"{local.day} de {mes} de {local.year}"
    return f"{local.day} {mes} de {local.year}"


def _slug(post):
    base = re.sub(r"[^a-z0-9]+", "-", urlparse(post["url"]).path.strip("/").split("/")[-1].lower())
    digest = hashlib.sha1(post["url"].encode()).hexdigest()[:6]
    return f"blog-{base.strip('-')[:50]}-{digest}"


def _already_in_issues(url, numeros_dir):
    for path in Path(numeros_dir).glob("*/*.md"):
        try:
            if url in path.read_text(encoding="utf-8"):
                return True
        except OSError:
            continue
    return False


def _render(post, language, publicacion, weight, section, timezone):
    es = language == "es"
    author = post["author"]
    fecha = _fecha_larga(post["published"], language, timezone)
    if es:
        entradilla = (f"Entrada de {author} en el blog de EduTicTac." if author
                      else "Nueva entrada en el blog de EduTicTac.")
        cuerpo = (f"Nueva entrada en el blog de EduTicTac"
                  f"{f', de {author}' if author else ''}: «{post['title']}». "
                  f"{post['excerpt']}\n\n[Leer la entrada completa]({post['url']}).\n\n"
                  "**Límites:** extracto automático de la propia entrada, en su idioma "
                  "original; no se ha revisado ni probado su contenido.")
    else:
        entradilla = (f"Entrada de {author} al blog d’EduTicTac." if author
                      else "Nova entrada al blog d’EduTicTac.")
        cuerpo = (f"Nova entrada al blog d’EduTicTac"
                  f"{f', de {author}' if author else ''}: «{post['title']}». "
                  f"{post['excerpt']}\n\n[Llig l’entrada completa]({post['url']}).\n\n"
                  "**Límits:** extracte automàtic de la mateixa entrada, en l’idioma "
                  "original; no s’ha revisat ni provat el contingut.")
    medio = f"Blog de EduTicTac · {fecha}"
    front = "\n".join([
        "---",
        f"title: {json.dumps(post['title'], ensure_ascii=False)}",
        f"date: '{publicacion.isoformat()}'",
        f"weight: {weight}",
        "breve: true",
        f'secciones: ["{section}"]',
        "oficial: false",
        'grupo_breve: "otros"',
        "draft: true",
        f"entradilla: {json.dumps(entradilla, ensure_ascii=False)}",
        "fuentes:",
        f"  - titulo: {json.dumps(post['title'], ensure_ascii=False)}",
        f"    url: {json.dumps(post['url'])}",
        f"    medio: {json.dumps(medio, ensure_ascii=False)}",
        "---",
    ])
    return f"{front}\n{cuerpo}\n"


def add_blog_breves(db, numeros_dir, week, posts, timezone,
                    section=DEFAULT_SECTION, first_weight=100):
    """Crea un breve borrador (ES y VA) por entrada nueva. Devuelve los ficheros creados.

    No toca nada que ya exista: ni un breve editado a mano, ni una entrada que ya
    aparezca en cualquier número, ni una que se añadió antes y se borró a propósito.
    """
    folder = Path(numeros_dir) / week.isoformat()
    publicacion = week + timedelta(days=6)
    created = []
    for index, post in enumerate(posts):
        key = f"blog_added:{post['url']}"
        if get_state(db, key) or _already_in_issues(post["url"], numeros_dir):
            continue
        slug = _slug(post)
        for suffix, language in (("", "es"), (".va", "va")):
            path = folder / f"{slug}{suffix}.md"
            if path.exists():
                continue
            path.write_text(
                _render(post, language, publicacion, first_weight + index, section, timezone),
                encoding="utf-8")
            created.append(path)
        set_state(db, key, week.isoformat())
    return created


def serializable(posts):
    return [{**p, "published": p["published"].isoformat()} for p in posts]
