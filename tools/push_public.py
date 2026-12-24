"""Отправляет публичный репозиторий, только если в неотправленной истории нет настоящих имён и ников.

Проверяются все строки, добавленные в коммитах после origin/main, и сообщения коммитов: удалённое позже имя тоже осталось бы в истории.
Запуск: .venv/Scripts/python.exe tools/push_public.py [--dry | --selftest]
"""
import json, re, subprocess, sys

from assemble import is_plain_name
from paths import ROOT, STORE

sys.stdout.reconfigure(encoding="utf-8")


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")


def secret_words():
    table = json.loads((STORE / "names.json").read_text(encoding="utf-8"))
    words = {f for v in table.values() for f in v["forms"]}
    # Обычные имена вроде «Сергей» сами по себе никого не выдают, а фамилии и ники выдают.
    return words | {w.lower() for k in table for w in re.findall(r"[А-Яа-яЁёA-Za-z]{4,}", k) if not is_plain_name(w)}


def scan(lines, words):
    return [(w, l[:160]) for w in sorted(words) for l in lines
            if re.search(rf"(?<![а-яёa-z]){re.escape(w)}(?!ич)[а-яё]{{0,3}}(?![а-яёa-z])", l, re.I)]


def main():
    words = secret_words()
    if "--selftest" in sys.argv:
        planted = max(words, key=len)
        ok = bool(scan([f"+зритель {planted}а пишет"], words)) and not scan(["+Сергей называет номер сам"], words)
        print("самопроверка:", "подставное имя поймано, чистая строка пропущена" if ok else "СЛОМАНА")
        sys.exit(not ok)
    lines = [l for l in git("log", "-p", "--no-color", "--format=+%B", "origin/main..HEAD").stdout.splitlines() if l.startswith("+")]
    found = scan(lines, words)
    for w, l in found:
        print(f"имя «{w}»: {l}")
    print(f"строк проверено {len(lines)}, имён и ников {len(words)}, найдено {len(found)}")
    if found:
        sys.exit("не отправлено: убери имя и перепиши неотправленные коммиты")
    if "--dry" not in sys.argv:
        r = git("push", "origin", "main")
        print("отправлено" if r.returncode == 0 else "ОШИБКА: " + r.stderr.strip()[-300:])
        sys.exit(r.returncode)


if __name__ == "__main__":
    main()
