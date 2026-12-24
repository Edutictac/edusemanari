import json
import os
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path
from unittest import mock
from zoneinfo import ZoneInfo

from semanario import redaccion as r

WEEK = date(2026, 12, 21)
TZ = ZoneInfo("Europe/Madrid")
PIECE = """---
title: 'Una pieza'
date: '2026-12-27'
weight: 10
secciones:
- aula
oficial: false
draft: true
entradilla: 'Resumen.'
conversacion:
- https://t.me/edutictac/1
---
Texto con [enlace](https://example.com/a).
"""
INDEX = "---\ntitle: \"Número 7\"\ndate: 2026-12-27\nnumero: 7\ndraft: true\n---\nBorrador.\n"


class RedaccionTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.numeros = self.root / "numeros"
        self.seed = self.numeros / WEEK.isoformat()
        self.out = self.root / "numero"
        for folder in (self.seed, self.out):
            folder.mkdir(parents=True)
            for name in ("_index.md", "_index.va.md"):
                (folder / name).write_text(INDEX, encoding="utf-8")
        for name in ("pieza.md", "pieza.va.md"):
            (self.out / name).write_text(PIECE, encoding="utf-8")
        content = {"intro": "Hola", "puntos": ["Uno"]}
        self.profile = {"es": content, "va": content}
        self.write_avisos({"general": self.profile, "grupos": {"edutictac": self.profile}})

    def write_avisos(self, data):
        (self.out / "avisos.json").write_text(json.dumps(data), encoding="utf-8")

    def check(self):
        return r.validate(self.out, WEEK, self.seed, ["edutictac"], numeros_dir=self.numeros,
                          static_dir=self.root, sections={"aula", "ia"})

    def assertRejects(self, old, new, fragment):
        (self.out / "pieza.md").write_text(PIECE.replace(old, new), encoding="utf-8")
        errors, _ = self.check()
        self.assertTrue(any(fragment in e for e in errors), errors)

    def test_valid_issue(self):
        self.assertEqual(self.check(), ([], []))

    def test_rejects_published_or_unsafe_pieces(self):
        self.assertRejects("draft: true", "draft: false", "draft: true")
        self.assertRejects("draft: true", "draft: true\ndraft: false", "repetidas")
        self.assertRejects("weight: 10", "url: /otra/", "no admitidas")
        self.assertRejects("- aula", "- inventada", "sección desconocida")
        self.assertRejects("Texto", "<script>x</script>", "HTML")
        self.assertRejects("Texto", '{{< readfile "x" >}}', "shortcode")
        self.assertRejects("Texto", '{{< relref "/numeros/2026-01-05/no.md" >}}', "relref")
        self.assertRejects("weight: 10", 'imagen:\n  src: "img/no.jpg"', "imagen")
        self.assertRejects("2026-12-27", "2026-12-20", "date")

    def test_rejects_missing_translation_index_change_and_odd_files(self):
        (self.out / "pieza.va.md").unlink()
        (self.out / "_index.md").write_text(INDEX.replace("numero: 7", "numero: 8"))
        (self.out / "x.sh").write_text("")
        os.symlink("/etc/passwd", self.out / "y.md")
        text = "\n".join(self.check()[0])
        for fragment in ("falta la versión", "índice", "x.sh", "simbólicos"):
            self.assertIn(fragment, text)

    def test_avisos_need_every_group_and_no_urls(self):
        self.write_avisos({"general": self.profile, "grupos": {}})
        self.assertIn("avisos.json: falta edutictac/es", self.check()[0])
        bad = {"es": {"intro": "x", "puntos": ["https://a.es"]}, "va": self.profile["va"]}
        self.write_avisos({"general": self.profile, "grupos": {"edutictac": bad}})
        self.assertIn("avisos.json: edutictac/es contiene una URL", self.check()[0])

    def test_check_ready(self):
        export = self.root / "e.json"
        export.write_text("{}")
        early = datetime(2026, 12, 26, 20, tzinfo=TZ)
        late = datetime(2026, 12, 27, 9, tzinfo=TZ)
        with self.assertRaisesRegex(r.RedaccionError, "no se cierra"):
            r.check_ready(WEEK, early, export, self.seed)
        r.check_ready(WEEK, early, export, self.seed, allow_partial=True)
        os.utime(export, (early.timestamp(),) * 2)
        with self.assertRaisesRegex(r.RedaccionError, "anterior al cierre"):
            r.check_ready(WEEK, late, export, self.seed)
        os.utime(export, (late.timestamp(),) * 2)
        r.check_ready(WEEK, late, export, self.seed)
        (self.seed / "_index.md").write_text(INDEX.replace("draft: true", "draft: false"))
        with self.assertRaisesRegex(r.RedaccionError, "ya no es borrador"):
            r.check_ready(WEEK, late, export, self.seed)

    def test_install_restores_previous_issue_if_build_fails(self):
        before = r.fingerprint(self.seed)
        build = mock.Mock(side_effect=[RuntimeError("hugo"), None])
        with self.assertRaisesRegex(r.RedaccionError, "restaurado"):
            r.install(self.out, self.seed, self.root / "copia", build)
        self.assertEqual(r.fingerprint(self.seed), before)

    def test_sessions_never_get_a_terminal(self):
        for tools in (r.READ_TOOLS + r.WRITE_TOOLS + r.WEB_TOOLS, r.READ_TOOLS + r.WEB_TOOLS):
            command = r.claude_command(tools, "opus")
            self.assertIn("--restricted", command)
            self.assertNotIn("Bash", " ".join(command))
        self.assertNotIn("Write", " ".join(command))


if __name__ == "__main__":
    unittest.main()
