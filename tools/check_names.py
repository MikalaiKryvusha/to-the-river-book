"""Проверяет, что в книгах нет настоящих имён и ников зрителей.

Правило владельца от 2026-12-24: зритель называется «Зритель», а там, где Сергей к нему обращается, получает выдуманное имя.
Таблица соответствий лежит только в приватном архиве: <STORE>/names.json. Один зритель носит одно имя во всех трансляциях.
Запуск: python tools/check_names.py <файл или папка> [...]. Код 1, если найден настоящий ник или одно имя дано двум зрителям.
"""
import json, re, sys
from collections import Counter
from pathlib import Path

from paths import STORE

sys.stdout.reconfigure(encoding="utf-8")

# [TESTED: 2026-12-24 · обе ошибки пойманы в 002, testcases/reports/2026-12-24_marks.md]
# Общая разметка для редактора, проверки полноты и сборщика.
# Фигурные скобки в готовой части допустимы только в составе целой метки.
MARK = re.compile(r"\{\{([^{}|\r\n]+)\|(им|род|дат|вин|тв|пр)\|([мж])\}\}")


def bad_mark_line(text):
    """Вернуть номер первой строки с остатками разметки, не печатая личных данных."""
    for number, line in enumerate(text.splitlines(), 1):
        if "{" in line or "}" in line:
            if re.search(r"[{}]", MARK.sub("", line)) or any(not m[1].strip() for m in MARK.finditer(line)):
                return number


def main(targets):
    table = json.loads((STORE / "names.json").read_text(encoding="utf-8"))
    bad = 0
    for name, k in Counter(v["name"] for v in table.values() if not v.get("alias_of")).items():
        if k > 1:
            bad += 1
            print(f"имя «{name}» дано {k} зрителям")
    # Склонения ловим по основе: к форме ника может прирасти окончание до трёх букв; отчества («Иван Васильевич») не ник.
    forms = {f: re.compile(rf"(?<![а-яёa-z]){re.escape(f)}(?!ич)[а-яё]{{0,3}}(?![а-яёa-z])", re.I) for v in table.values() for f in v["forms"]}
    # [TESTED: 2026-12-24 · два совпадения в 003, testcases/reports/2026-12-24_003.md]
    # Устойчивое имя персонажа может начинаться со слова из ника.
    # Сверяем каждое совпадение отдельно. Другое упоминание в той же строке остаётся под проверкой.
    mentions = {f: [re.compile(re.escape(s) + r"(?!\w)") for s in phrases if " " in s]
                for v in table.values() for f, phrases in v.get("public_mentions", {}).items()}
    files = [p for t in targets for p in ([Path(t)] if Path(t).is_file() else sorted(Path(t).rglob("*.md")))]
    for p in files:
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for f, rx in forms.items():
                if any(not any(title.match(line, m.start()) for title in mentions.get(f, ()))
                       for m in rx.finditer(line)):
                    bad += 1
                    print(f"{p.name}:{n}: настоящий ник «{f}»")
    print(f"файлов {len(files)}, зрителей в таблице {len(table)}, нарушений {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
