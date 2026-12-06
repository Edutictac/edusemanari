import tempfile
import unittest
from datetime import date
from pathlib import Path

from semanario.blog import (
    add_blog_breves, parse_feed, posts_in_week, strip_html,
)
from semanario.draft import compose_draft_message
from semanario.storage import connect

TZ = "Europe/Madrid"


def feed(*items):
    body = "".join(
        f"<item><title>{t}</title><link>{u}</link><pubDate>{d}</pubDate>"
        f"<dc:creator>{a}</dc:creator><description>{x}</description></item>"
        for t, u, d, a, x in items
    )
    return (
        '<?xml version="1.0"?><rss version="2.0" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/"><channel><title>B</title>'
        f"{body}</channel></rss>"
    ).encode()


class FakeResponse:
    def __init__(self, data):
        self.data = data

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.data


def opener_for(data):
    return lambda request, timeout=None: FakeResponse(data)


def opener_by_url(mapping):
    def opener(request, timeout=None):
        url = request.full_url
        if url not in mapping:
            raise OSError("404 " + url)
        return FakeResponse(mapping[url])
    return opener


def broken_opener(request, timeout=None):
    raise OSError("sin red")


ITEMS = feed(
    ("Dentro (lunes)", "https://x.es/blog/a/dentro/", "Tue, 01 Dec 2026 08:18:33 +0000",
     "Ana Docent", "<p>Un resum &amp; més…</p><p>La entrada Dentro apareció primero en Blog.</p>"),
    ("Sábado tarde", "https://x.es/blog/b/sabado/", "Sat, 05 Dec 2026 22:30:00 +0000", "Berta", "x"),
    ("Domingo madrugada", "https://x.es/blog/b/domingo/", "Sat, 28 Nov 2026 23:30:00 +0000", "Berta", "x"),
    ("Antes", "https://x.es/blog/b/antes/", "Sat, 28 Nov 2026 22:30:00 +0000", "Berta", "x"),
    ("Después", "https://x.es/blog/b/despues/", "Sun, 06 Dec 2026 09:00:00 +0000", "Berta", "x"),
)
WEEK = date(2026, 11, 30)


class BlogTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.numeros = Path(self.temp.name) / "numeros"
        (self.numeros / WEEK.isoformat()).mkdir(parents=True)
        self.db = connect(str(Path(self.temp.name) / "t.sqlite3"))

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def test_strip_html_limpia_etiquetas_y_cola_de_wordpress(self):
        text = strip_html("<p>Un resum &amp; més…</p><p>La entrada Dentro apareció primero en Blog.</p>")
        self.assertEqual(text, "Un resum & més")

    def test_strip_html_recorta_en_palabra_entera(self):
        text = strip_html("palabra " * 100, limit=30)
        self.assertTrue(text.endswith("…"))
        self.assertLessEqual(len(text), 31)

    def test_ventana_de_la_edicion_en_hora_de_madrid(self):
        posts, errors = posts_in_week(["https://f.test/feed"], WEEK, TZ, opener=opener_for(ITEMS))
        self.assertEqual(errors, {})
        self.assertEqual([p["title"] for p in posts],
                         ["Domingo madrugada", "Dentro (lunes)", "Sábado tarde"])

    def test_canal_propio_del_blog_corrige_autoria_y_trae_lo_mas_reciente(self):
        main = feed(("Vieja", "https://x.es/blog/ana/vieja/", "Tue, 01 Dec 2026 08:00:00 +0000",
                     "samgua", "copia agregada"))
        propio = feed(
            ("Vieja", "https://x.es/blog/ana/vieja/", "Tue, 01 Dec 2026 08:00:00 +0000",
             "Ana Docent", "texto propio"),
            ("Nueva aún no agregada", "https://x.es/blog/ana/nueva/",
             "Fri, 04 Dec 2026 08:00:00 +0000", "Ana Docent", "recién publicada"))
        opener = opener_by_url({"https://x.es/blog/?feed=rss2": main,
                                "https://x.es/blog/ana/?feed=rss2": propio})
        posts, errors = posts_in_week(["https://x.es/blog/?feed=rss2"], WEEK, TZ, opener=opener)
        self.assertEqual(errors, {})
        self.assertEqual({p["title"]: p["author"] for p in posts},
                         {"Vieja": "Ana Docent", "Nueva aún no agregada": "Ana Docent"})

    def test_si_falla_el_canal_propio_se_conserva_la_copia_y_se_avisa(self):
        main = feed(("Vieja", "https://x.es/blog/ana/vieja/", "Tue, 01 Dec 2026 08:00:00 +0000",
                     "samgua", "copia"))
        opener = opener_by_url({"https://x.es/blog/?feed=rss2": main})
        posts, errors = posts_in_week(["https://x.es/blog/?feed=rss2"], WEEK, TZ, opener=opener)
        self.assertEqual([p["author"] for p in posts], ["samgua"])
        self.assertIn("https://x.es/blog/ana/?feed=rss2", errors)

    def test_canal_caido_no_rompe_y_se_informa(self):
        posts, errors = posts_in_week(["https://x/feed"], WEEK, TZ, opener=broken_opener)
        self.assertEqual(posts, [])
        self.assertIn("https://x/feed", errors)

    def test_añade_breves_es_va_en_borrador_con_autoria(self):
        posts, _ = posts_in_week(["https://f.test/feed"], WEEK, TZ, opener=opener_for(ITEMS))
        created = add_blog_breves(self.db, self.numeros, WEEK, posts, TZ)
        self.assertEqual(len(created), 6)  # 3 entradas x (ES + VA)
        es = next(p for p in created if "dentro" in p.name and p.suffix == ".md" and ".va" not in p.name)
        va = Path(str(es).replace(".md", ".va.md"))
        texto = es.read_text(encoding="utf-8")
        self.assertIn("draft: true", texto)
        self.assertIn("breve: true", texto)
        self.assertIn("Ana Docent", texto)
        self.assertIn("https://x.es/blog/a/dentro/", texto)
        self.assertIn("Blog de EduTicTac · 1 de diciembre de 2026", texto)
        self.assertIn("1 de desembre de 2026", va.read_text(encoding="utf-8"))

    def test_es_idempotente_y_respeta_lo_borrado(self):
        posts, _ = posts_in_week(["https://f.test/feed"], WEEK, TZ, opener=opener_for(ITEMS))
        created = add_blog_breves(self.db, self.numeros, WEEK, posts, TZ)
        self.assertEqual(add_blog_breves(self.db, self.numeros, WEEK, posts, TZ), [])
        for path in created:
            path.unlink()  # la persona editora descarta los breves
        self.assertEqual(add_blog_breves(self.db, self.numeros, WEEK, posts, TZ), [])

    def test_no_duplica_una_entrada_ya_redactada_a_mano(self):
        manual = self.numeros / WEEK.isoformat() / "pieza.md"
        manual.write_text("---\ntitle: x\n---\n[A](https://x.es/blog/a/dentro/)\n", encoding="utf-8")
        posts, _ = posts_in_week(["https://f.test/feed"], WEEK, TZ, opener=opener_for(ITEMS))
        created = add_blog_breves(self.db, self.numeros, WEEK, posts, TZ)
        self.assertEqual(len(created), 4)
        self.assertFalse(any("dentro" in p.name for p in created))

    def test_titulo_con_comillas_y_dos_puntos_no_rompe_el_yaml(self):
        data = feed(('Mesurar: «no» estimar "ja"', "https://x.es/blog/a/t/",
                     "Tue, 01 Dec 2026 08:00:00 +0000", "A", "e"))
        posts, _ = posts_in_week(["https://f.test/feed"], WEEK, TZ, opener=opener_for(data))
        path = add_blog_breves(self.db, self.numeros, WEEK, posts, TZ)[0]
        import json
        self.assertIn(json.dumps('Mesurar: «no» estimar "ja"', ensure_ascii=False),
                      path.read_text(encoding="utf-8"))

    def test_mensaje_del_borrador_resume_el_blog_y_los_fallos(self):
        blog = {"posts": [1, 2], "created": [Path("a"), Path("b")],
                "errors": {"https://x/feed": "OSError: sin red"}}
        text = compose_draft_message(1, WEEK, [], "h", 1, Path("e.json"), [], blog=blog)
        self.assertIn("2 entradas esta semana (1 añadidas como breves en borrador)", text)
        self.assertIn("No he podido leer el blog", text)


if __name__ == "__main__":
    unittest.main()
