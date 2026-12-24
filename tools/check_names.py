"""Сверяет оригиналы в приватной книге 1 и проверяет замену имён в остальных книгах.

В книге 1 остаются имена, которые произнёс Сергей. В конспекте каждому зрителю соответствует псевдоним.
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


# [TESTED: 2026-12-24 · главы 001–004, testcases/reports/2026-12-24_004.md]
def original_name(mark, row):
    """В именительном падеже берём саму метку. Остальные формы сверяет редактор по записи."""
    nick, case, _ = mark.groups()
    if case == "им":
        return nick.strip().removesuffix("*")
    form = row.get("original_cases", {}).get(case)
    if not form:
        raise ValueError(f"в names.json нужна исходная форма для «{nick}», падеж {case}")
    return form


def original_matches(path, table):
    """Проверяем все вхождения в порядке редакторских частей, в том числе повторы и оговорки."""
    parts = STORE / "edit" / path.stem
    sources = list(parts.glob("part_*.md"))
    if not sources:
        return False
    lookup = {k.lower().replace("ё", "е"): v for k, v in table.items()}
    blocks = []
    for i in range(1, len(sources) + 1):
        src = parts / f"book1_{i}.md"
        if not src.is_file():
            return False
        block = src.read_text(encoding="utf-8").strip()
        if bad_mark_line(block):
            return False
        try:
            blocks.append(MARK.sub(lambda m: original_name(m, lookup[m[1].strip().lower().replace("ё", "е")]), block))
        except (KeyError, ValueError):
            return False
    page = path.read_text(encoding="utf-8").split("\n\n", 2)
    return (len(page) == 3 and "Только для приватного архива." in page[1]
            and page[2].strip() == "\n\n".join(blocks))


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
    mentions = {f: [re.compile(r"(?<!\w)" + re.escape(s) + r"(?!\w)") for s in phrases if " " in s]
                for v in table.values() for f, phrases in v.get("public_mentions", {}).items()}
    files = [p for t in targets for p in ([Path(t)] if Path(t).is_file() else sorted(Path(t).rglob("*.md")))]
    if not files:
        sys.exit("нет файлов для проверки")
    raw_folder = (STORE / "book/1-transcripts").resolve()
    for p in files:
        if p.resolve().parent == raw_folder:
            if not original_matches(p, table):
                bad += 1
                print(f"{p.name}: книга 1 не совпадает с исходными частями и формами имён")
            continue
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for f, rx in forms.items():
                if not rx.search(line):
                    continue
                # [TESTED: 2026-12-24 · 005, testcases/reports/2026-12-24_005.md]
                # В полном имени совпасть может и фамилия. Скроем только проверенное сочетание.
                rest = line
                for title in mentions.get(f, ()):
                    rest = title.sub(" ", rest)
                if rx.search(rest):
                    bad += 1
                    print(f"{p.name}:{n}: настоящий ник «{f}»")
    print(f"файлов {len(files)}, зрителей в таблице {len(table)}, нарушений {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
