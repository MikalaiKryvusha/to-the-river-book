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


def main(targets):
    table = json.loads((STORE / "names.json").read_text(encoding="utf-8"))
    bad = 0
    for name, k in Counter(v["name"] for v in table.values() if not v.get("alias_of")).items():
        if k > 1:
            bad += 1
            print(f"имя «{name}» дано {k} зрителям")
    # Склонения ловим по основе: к форме ника может прирасти окончание до трёх букв; отчества («Иван Васильевич») не ник.
    forms = {f: re.compile(rf"(?<![а-яёa-z]){re.escape(f)}(?!ич)[а-яё]{{0,3}}(?![а-яёa-z])", re.I) for v in table.values() for f in v["forms"]}
    files = [p for t in targets for p in ([Path(t)] if Path(t).is_file() else sorted(Path(t).rglob("*.md")))]
    for p in files:
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for f, rx in forms.items():
                if rx.search(line):
                    bad += 1
                    print(f"{p.name}:{n}: настоящий ник «{f}»")
    print(f"файлов {len(files)}, зрителей в таблице {len(table)}, нарушений {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
