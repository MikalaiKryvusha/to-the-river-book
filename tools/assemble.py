"""Собирает две главы в приватном архиве. В книге 1 сохраняет оригинальные имена.

В книге 2 метка {{ник|падеж|род}} превращается в имя из таблицы <STORE>/names.json. Новому нику имя выдаётся само
и записывается в таблицу, поэтому один зритель носит одно имя во всех трансляциях.
Запуск: .venv/Scripts/python.exe tools/assemble.py 001 [--out папка]
Результат: <out>/1-transcripts/001.md и <out>/2-konspekt/001.md. По умолчанию out — приватный архив.
"""
import argparse, json, re, sys
from pathlib import Path

import pymorphy3

from paths import CATALOG, STORE
from check_names import MARK, bad_mark_line, original_name

sys.stdout.reconfigure(encoding="utf-8")
CASES = {"им": "nomn", "род": "gent", "дат": "datv", "вин": "accs", "тв": "ablt", "пр": "loct"}
MONTHS = "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split()
POOL = {"м": "Тимофей Захар Мирон Елисей Гордей Назар Лука Прохор Савелий Матвей Богдан Яков Лаврентий Платон Демьян Игнат Ефим Макар Арсений Родион Филипп Трофим "
             "Климент Остап Фёдор Семён Григорий Леонид Валентин Герман Эдуард Аркадий Юлиан Всеволод Святослав Мстислав Ярополк Добрыня Никифор Панкрат Кузьма Архип".split(),
        "ж": "Агата Варвара Глафира Ульяна Пелагея Серафима Злата Василиса Таисия Аглая Клавдия Зоя Нина Лидия Тамара Римма Инга Эльвира Регина Ярослава".split()}
morph = pymorphy3.MorphAnalyzer()


def is_plain_name(word):
    return any("Name" in p.tag and p.normal_form == word.lower().replace("ё", "е") or "Name" in p.tag and p.word == word.lower() for p in morph.parse(word))


def inflect(name, case, gender):
    want = {"masc"} if gender == "м" else {"femn"}
    for p in morph.parse(name):
        if "Name" in p.tag and want <= set(str(p.tag).replace(" ", ",").split(",")) and "nomn" in p.tag:
            form = p.inflect({CASES[case], "sing"})
            if form:
                return form.word.capitalize()
    raise ValueError(f"не склоняется имя {name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("--out", type=Path, default=STORE / "book")
    a = ap.parse_args()
    # [TESTED: 2026-12-24 · главы 001–004, testcases/reports/2026-12-24_004.md]
    # Ограничение касается и --out, и перенаправления папки через junction.
    for folder in ("1-transcripts", "2-konspekt"):
        if not (a.out / folder / f"{a.id}.md").resolve().is_relative_to(STORE.resolve()):
            sys.exit("обе книги можно собирать только в приватном архиве")
    names_path = STORE / "names.json"
    table = json.loads(names_path.read_text(encoding="utf-8"))
    by_nick = {k.lower().replace("ё", "е"): v for k, v in table.items()}
    stream = next(s for s in json.loads(CATALOG.read_text(encoding="utf-8"))["streams"] if s["id"] == a.id)
    new = []

    def name_for(m, book):
        nick, case, gender = (x.strip() for x in m.groups())
        key = nick.lower().replace("ё", "е")
        if key not in by_nick:
            used = {v["name"] for v in table.values()}
            # Настоящее имя зрителя из запаса исключаем, чтобы выдуманное случайно с ним не совпало.
            free = [n for n in POOL[gender] if n not in used and n.lower().replace("ё", "е") not in key]
            if not free:
                sys.exit(f"запас имён закончился на «{nick}»")
            forms = [w for w in re.findall(r"\w{4,}", key) if not is_plain_name(w)]
            table[nick] = by_nick[key] = {"name": free[0], "forms": forms, "seen": []}
            new.append(f"{nick} → {free[0]}")
        row = by_nick[key]
        if a.id not in row["seen"]:
            row["seen"].append(a.id)
        if book == 1:
            return original_name(m, row)
        if "cases" in row:  # имя с фамилией или ласковая форма: падежи записаны в таблице
            return row["cases"][case]
        if row.get("asis") and case == "им":
            return row["name"]
        if row.get("asis"):  # выдуманный ник, а не имя: Сергей обыгрывает настоящий вслух, и шутка должна сохраниться
            form = morph.parse(row["name"])[0].inflect({CASES[case], "sing"})
            return form.word.capitalize() if form else row["name"]
        return inflect(row["name"], case, gender)

    date = ""
    if stream["date"]:
        y, mo, d = stream["date"].split("-")
        date = f" {int(d)} {MONTHS[int(mo) - 1]} {y} года"
    # [TESTED: 2026-12-24 · остановка и сборка 002, testcases/reports/2026-12-24_marks.md]
    # Проверяем обе книги до назначения имён и записи первой главы.
    chapters = []
    for book, folder in ((1, "1-transcripts"), (2, "2-konspekt")):
        parts = sorted((STORE / "edit" / a.id).glob(f"book{book}_*.md"), key=lambda p: int(re.search(r"_(\d+)", p.stem).group(1)))
        total = len(list((STORE / "edit" / a.id).glob("part_*.md")))
        if len(parts) != total:
            sys.exit(f"книга {book}: готово частей {len(parts)} из {total}")
        blocks = []
        for part in parts:
            block = part.read_text(encoding="utf-8")
            if line := bad_mark_line(block):
                sys.exit(f"{part.name}:{line}: ошибка в метке имени или остатки входной разметки")
            blocks.append(block.strip())
        chapters.append((book, folder, "\n\n".join(blocks)))
    # До записи проверяем и падежи оригиналов, и все псевдонимы.
    try:
        ready = [(b, folder, MARK.sub(lambda m: name_for(m, b), chapter)) for b, folder, chapter in chapters]
    except ValueError as exc:
        sys.exit(str(exc))
    for book, folder, text in ready:
        head = f"# Трансляция №{stream['number']}.{date}\n\n"
        if book == 1:
            # [TESTED: 2026-12-24 · заголовок 002, testcases/reports/2026-12-24_marks.md]
            minutes = round(stream["duration"] / 60)
            unit = morph.parse("минута")[0].make_agree_with_number(minutes).word
            head += f"> Источник: [запись трансляции]({stream['url']}), {minutes} {unit}. Время в скобках отсчитывается от начала записи. Имена и ники сохранены по записи. Только для приватного архива.\n\n"
        dst = a.out / folder / f"{a.id}.md"
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(head + text + "\n", encoding="utf-8", newline="\n")
        print(f"книга {book}: {dst}, слов {len(text.split())}")
    names_path.write_text(json.dumps(table, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("новые имена:", "; ".join(new) or "нет")


if __name__ == "__main__":
    main()
