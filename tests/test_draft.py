import tempfile
import unittest
from datetime import date
from pathlib import Path

from semanario.draft import (
    _rango, default_week, ensure_skeleton, next_numero,
)


class DraftTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.numeros = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_default_week_on_sunday_is_the_week_that_closes(self):
        self.assertEqual(default_week(date(2026, 11, 22)), date(2026, 11, 16))

    def test_default_week_during_the_week_is_the_previous_edition(self):
        self.assertEqual(default_week(date(2026, 11, 23)), date(2026, 11, 16))
        self.assertEqual(default_week(date(2026, 11, 28)), date(2026, 11, 16))

    def test_next_numero(self):
        (self.numeros / "2026-10-26").mkdir()
        (self.numeros / "2026-10-26" / "_index.md").write_text(
            '---\nnumero: 0\n---\n', encoding="utf-8",
        )
        (self.numeros / "2026-11-02").mkdir()
        (self.numeros / "2026-11-02" / "_index.md").write_text(
            '---\nnumero: 1\n---\n', encoding="utf-8",
        )
        self.assertEqual(next_numero(self.numeros), 2)

    def test_ensure_skeleton_creates_draft_indexes_once(self):
        created = ensure_skeleton(date(2026, 11, 16), self.numeros)
        self.assertEqual(len(created), 2)
        folder = self.numeros / "2026-11-16"
        es = (folder / "_index.md").read_text(encoding="utf-8")
        va = (folder / "_index.va.md").read_text(encoding="utf-8")
        self.assertIn("numero: 0", es)
        self.assertIn("draft: true", es)
        self.assertIn("desde: 2026-11-15", es)
        self.assertIn("hasta: 2026-11-21", es)
        self.assertIn("date: 2026-11-22", es)
        self.assertIn("Setmana", va)
        self.assertEqual(ensure_skeleton(date(2026, 11, 16), self.numeros), [])

    def test_rango_across_months(self):
        self.assertEqual(
            _rango(date(2026, 11, 29), date(2026, 12, 5), "es"),
            "del 29 de noviembre al 5 de diciembre de 2026",
        )


if __name__ == "__main__":
    unittest.main()
