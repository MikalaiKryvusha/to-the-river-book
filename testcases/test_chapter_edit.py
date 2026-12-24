"""Проверки на вымышленных примерах без слов из закрытого архива."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import assemble
import check_fidelity
import check_part


class Editing(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store = Path(tmp.name)
        self.parts = self.store / "edit/999"
        self.parts.mkdir(parents=True)
        self.names = self.store / "names.json"
        self.names.write_text("{}", encoding="utf-8")
        self.catalog = self.store / "catalog.json"
        self.catalog.write_text(json.dumps({"streams": [
            dict(id="999", number=999, duration=60, date=None, url="test")
        ]}), encoding="utf-8")
        self.write("part_1.md", "<!-- 00:00:00–00:01:00 -->\n[00:00:00] Привет Тест")
        self.write("book1_1.md", "[00:00:00] Привет, {{Тест|им|м}}!")
        self.write("book2_1.md", "## Привет\nПривет, {{{{Тест|им|м}}! `999@00:00:00`")

    def write(self, name, text):
        (self.parts / name).write_text(text, encoding="utf-8")

    def test_bad_mark_stops_part_check(self):
        with patch.object(check_part, "STORE", self.store), self.assertRaises(SystemExit) as exc:
            check_part.main("999", ["1"])
        self.assertEqual(exc.exception.code, 1)

    def test_bad_mark_cannot_create_alias(self):
        with (patch.object(assemble, "STORE", self.store), patch.object(assemble, "CATALOG", self.catalog),
              patch.object(sys, "argv", ["assemble.py", "999"]), self.assertRaises(SystemExit)):
            assemble.main()
        self.assertEqual(self.names.read_text(encoding="utf-8"), "{}")
        self.assertFalse((self.store / "book").exists())

    def test_continuation(self):
        self.write("book2_1.md", "Я видел реку.\n\n## Вечер\n\nА потом стемнело.")
        self.assertEqual(check_fidelity.chapter(self.parts / "book2_1.md"),
                         "я видел реку а потом стемнело".split())


if __name__ == "__main__":
    unittest.main()
