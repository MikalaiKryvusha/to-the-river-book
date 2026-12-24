"""Проверяет, что в книге 2 мат сохранён полностью: сравнивает её с книгой 1 по каждому корню.

Правило владельца от 2026-12-24: в книгах 1 и 2 мат остаётся в исходном виде.
Запуск: python tools/check_swearing.py <файл книги 1> <файл книги 2>. Код 1, если что-то потеряно.
"""
import re, sys
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOTS = {
    "хуй": r"ху[йяеёюи]", "хер": r"хер(?!увим|сон)", "пизд": r"пизд", "еб": r"(?<![а-яё])(?:[а-яё]{0,4}[ъь])?[её]б(?!р|о[нл])|(?:на|за|до|от|вы|у|по|про|пере|при|долбо)[её]б(?!р)",
    "бля": r"бля(?!х|ш)", "муд": r"муд[аио](?!ри)", "говн": r"говн", "сра": r"(?<![а-яё])(?:на|за|обо|по|вы|про)?сра(?:[лт]|н[ьы])", "жоп": r"жоп", "сук": r"(?<![а-яё])сук[аиу](?![а-яё])",
}


def count(path):
    text = Path(path).read_text(encoding="utf-8").lower()
    return Counter({name: len(re.findall(rx, text)) for name, rx in ROOTS.items()})


def main(first, second):
    a, b = count(first), count(second)
    lost = {k: (a[k], b[k]) for k in ROOTS if b[k] < a[k]}
    print(f"книга 1: {sum(a.values())}, книга 2: {sum(b.values())}")
    for k, (x, y) in lost.items():
        print(f"потеряно «{k}»: было {x}, стало {y}")
    sys.exit(1 if lost else 0)


if __name__ == "__main__":
    main(*sys.argv[1:3])
