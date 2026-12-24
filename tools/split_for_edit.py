"""Режет сверенную трансляцию на части для редактора: <STORE>/edit/<id>/part_N.md и packet_N.md.

packet_N.md — всё, что нужно редактору, в одном файле: правила, образец из принятой главы и текст с отметками времени.
part_N.md — тот же текст без отметок, с ним сравнивают проверки.

Разрез делается на самой длинной паузе рядом с нужным временем, чтобы не рвать мысль.
Запуск: python tools/split_for_edit.py 001 [--minutes 25]
"""
import argparse, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from consensus import render, stamp
from paths import ROOT, STORE

sys.stdout.reconfigure(encoding="utf-8")
SEARCH_S = 180  # где искать паузу вокруг намеченного места
CONTEXT_WORDS = 80
SAMPLE_LINES = 28
TICK_S = 20  # шаг отметок времени внутри текста


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("--minutes", type=float, default=25)
    a = ap.parse_args()
    doc = json.loads((STORE / "consensus" / f"{a.id}.json").read_text(encoding="utf-8"))
    words, step = doc["words"], a.minutes * 60
    count = max(1, round(words[-1]["e"] / step))
    cuts = [0]
    for k in range(1, count):
        goal = words[-1]["e"] * k / count
        near = [i for i in range(cuts[-1] + 1, len(words)) if abs(words[i]["t"] - goal) < SEARCH_S]
        cuts.append(max(near, key=lambda i: words[i]["t"] - words[i - 1]["e"]))
    cuts.append(len(words))
    guide = (ROOT / "book/EDITING_GUIDE.md").read_text(encoding="utf-8").strip()
    # Образец: конец чтения Блока, ответ на вопрос и личное, по 45 строк из каждой книги первой главы.
    sample = {}
    for book, mark in ((1, "[00:14:47]"), (2, "001@00:14:47")):
        lines = (STORE / f"edit/001/book{book}_1.md").read_text(encoding="utf-8").splitlines()
        at = next(k for k, l in enumerate(lines) if mark in l)
        sample[book] = "\n".join(lines[at:at + SAMPLE_LINES])
    out = STORE / "edit" / a.id
    out.mkdir(parents=True, exist_ok=True)
    for n, (i, j) in enumerate(zip(cuts, cuts[1:]), 1):
        before = " ".join(w["w"] for w in words[max(0, i - CONTEXT_WORDS):i] if not w.get("added"))
        head = f"<!-- Трансляция {a.id}, часть {n} из {len(cuts) - 1}, {stamp(words[i]['t'])}–{stamp(words[j - 1]['e'])} -->\n"
        if before:
            head += f"<!-- Конец предыдущей части, для понимания, в работу не входит: …{before} -->\n"
        (out / f"part_{n}.md").write_text(head + "\n" + render({"words": words[i:j]}), encoding="utf-8")
        packet = f"""{guide}

# Образец из принятой главы

## Как выглядит книга 1

{sample[1]}

## Как выглядит книга 2

{sample[2]}

# Твой текст

{head}
Отметки ⟨чч:мм:сс⟩ внутри абзацев показывают время, из них бери [чч:мм:сс] и адреса.

{render({"words": words[i:j]}, tick=TICK_S)}"""
        (out / f"packet_{n}.md").write_text(packet, encoding="utf-8")
        print(f"часть {n}: {stamp(words[i]['t'])}–{stamp(words[j - 1]['e'])}, слов {sum(not w.get('added') for w in words[i:j])}")


if __name__ == "__main__":
    main()
