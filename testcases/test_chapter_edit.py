"""Проверки на вымышленных примерах без слов из закрытого архива."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import assemble
import check_fidelity
import check_names
import check_part
import preview
import push_public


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

    def test_recorded_song_and_quoted_song(self):
        self.write("book1_1.md", "[00:00:00] Начало.\n[дальше звучит песня «Тест»]\n"
                   "Середина.\n[дальше цитирует песню «Тест»]\n[дальше говорит автор]\nКонец.")
        self.assertEqual(check_fidelity.chapter(self.parts / "book1_1.md"),
                         ["начало", check_fidelity.OMITTED, "середина", check_fidelity.OMITTED, "конец"])

    def test_private_words_stay_out_of_diagnostics(self):
        self.write("part_1.md", "[00:00:00] Начало. Секретный условный фрагмент текста. Конец.")
        for replacement, visible in [("[личные данные]", False), ("", True)]:
            self.write("book1_1.md", f"[00:00:00] Начало. {replacement} Конец.")
            result = subprocess.run([sys.executable, check_fidelity.__file__, self.parts / "part_1.md",
                                     self.parts / "book1_1.md"], capture_output=True, encoding="utf-8")
            with self.subTest(replacement=replacement):
                self.assertEqual(result.returncode, 1)
                self.assertIn("ПРЕВЫШЕНО", result.stdout)
                self.assertIn("потеряно:", result.stdout)
                self.assertEqual("секретный" in result.stdout, visible)

    def test_minutes_in_header(self):
        self.write("book2_1.md", "## Привет\nПривет, {{Тест|им|м}}!")
        data = json.loads(self.catalog.read_text(encoding="utf-8"))
        with (patch.object(assemble, "STORE", self.store), patch.object(assemble, "CATALOG", self.catalog),
              patch.object(sys, "argv", ["assemble.py", "999"])):
            for n, form in [(181, "минута"), (192, "минуты"), (194, "минуты"), (114, "минут"), (150, "минут")]:
                with self.subTest(minutes=n):
                    data["streams"][0]["duration"] = n * 60
                    self.catalog.write_text(json.dumps(data), encoding="utf-8")
                    assemble.main()
                    page = (self.store / "book/1-transcripts/999.md").read_text(encoding="utf-8")
                    self.assertIn(f", {n} {form}.", page)

    def test_exact_public_mention(self):
        table = {"test": {"name": "Alias", "forms": ["example"],
                          "public_mentions": {"example": ["Example Film", "Public Example"]}}}
        self.names.write_text(json.dumps(table), encoding="utf-8")
        page = self.store / "draft.md"
        with patch.object(check_names, "STORE", self.store):
            for line, code in [("Example Film", 0), ("Example Films", 1),
                               ("Example Film and Example", 1), ("Example", 1),
                               ("Public Example", 0), ("Public Example, Example", 1), ("NonPublic Example", 1)]:
                page.write_text(line, encoding="utf-8")
                with self.subTest(line=line), self.assertRaises(SystemExit) as exc:
                    check_names.main([page])
                self.assertEqual(exc.exception.code, code)

    def test_long_heading_in_preview(self):
        title = "Заголовок из нескольких слов " * 4
        for folder in ("1-transcripts", "2-konspekt"):
            part = self.store / "book" / folder / "999.md"
            part.parent.mkdir(parents=True)
            part.write_text(f"# Глава\n\n## {title}\n\nТекст.\n", encoding="utf-8")
        with patch.object(preview, "STORE", self.store), patch.object(sys, "argv", ["preview.py", "999", "--no-open"]):
            preview.main()
        page = (self.store / "preview/999.html").read_text(encoding="utf-8")
        self.assertEqual(page.count('<a href="#'), 1)

    def test_private_original_and_public_alias(self):
        table = {"Тест*": {"name": "Псевдоним", "seen": [], "forms": ["тест"],
                           "original_cases": {"дат": "Тесту"}, "cases": {"дат": "Псевдониму"}}}
        self.names.write_text(json.dumps(table), encoding="utf-8")
        for b in (1, 2):
            self.write(f"book{b}_1.md", "[00:00:00] Привет {{Тест*|дат|м}}!")
        with (patch.object(assemble, "STORE", self.store), patch.object(check_names, "STORE", self.store),
              patch.object(assemble, "CATALOG", self.catalog), patch.object(sys, "argv", ["assemble.py", "999"])):
            assemble.main()
            book = self.store / "book"
            first = book / "1-transcripts/999.md"
            second = book / "2-konspekt/999.md"
            original = first.read_text(encoding="utf-8")
            alias = second.read_text(encoding="utf-8")
            self.assertIn("Привет Тесту!", original)
            self.assertIn("Привет Псевдониму!", alias)
            for path, body, code in [(first, original, 0), (first, original.replace("Тесту", "Псевдониму"), 1),
                                     (first, original, 0), (second, alias.replace("Псевдониму", "Тесту"), 1)]:
                path.write_text(body, encoding="utf-8")
                with self.assertRaises(SystemExit) as exc:
                    check_names.main([book])
                self.assertEqual(exc.exception.code, code)

    def test_output_must_be_private(self):
        self.write("book2_1.md", "## Глава\nТекст.")
        with (tempfile.TemporaryDirectory() as other, patch.object(assemble, "STORE", self.store),
              patch.object(assemble, "CATALOG", self.catalog),
              patch.object(sys, "argv", ["assemble.py", "999", "--out", other])):
            with self.assertRaises(SystemExit):
                assemble.main()
            self.assertFalse(list(Path(other).iterdir()))

    def test_public_history(self):
        # Имитация публикации только в режиме --dry, без удалённого сервера.
        def git(*args):
            subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                            "-c", "commit.gpgsign=false", *args], cwd=self.store, check=True, capture_output=True)

        git("init", "-b", "main")
        git("commit", "--allow-empty", "-m", "baseline")
        git("update-ref", "refs/remotes/origin/main", "HEAD")
        with (patch.object(push_public, "ROOT", self.store), patch.object(push_public, "STORE", self.store),
              patch.object(sys, "argv", ["push_public.py", "--dry"])):
            push_public.main()
            for name in ("book/1-transcripts/999.md", "renamed.md", "preview/999.html", "archive/names.json"):
                with self.subTest(name=name):
                    git("update-ref", "refs/remotes/origin/main", "HEAD")
                    p = self.store / name
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_text("# Трансляция №999.\n" if name == "renamed.md" else "data", encoding="utf-8")
                    git("add", name)
                    git("commit", "-m", "add")
                    git("rm", name)
                    git("commit", "-m", "remove")
                    with self.assertRaises(SystemExit):
                        push_public.main()


if __name__ == "__main__":
    unittest.main()
