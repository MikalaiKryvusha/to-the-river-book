"""Ищет слова в прослушанных трансляциях и печатает адрес и окружение каждого места.

Запуск: python tools/find_phrase.py "книг[ауеи]" "напиш|запиш" [--near 40] [--asr папка]
Несколько выражений: печатаются места, где все они встретились в пределах --near слов.
"""
import argparse, json, re, sys
from pathlib import Path

from paths import ASR

sys.stdout.reconfigure(encoding="utf-8")
CONTEXT = 25  # слов вокруг находки


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("patterns", nargs="+")
    ap.add_argument("--near", type=int, default=40)
    ap.add_argument("--asr", type=Path, default=ASR / "gigaam")
    a = ap.parse_args()
    rxs, total = [re.compile(p, re.I) for p in a.patterns], 0
    for f in sorted(a.asr.glob("*.json")):
        words = [w for s in json.loads(f.read_text(encoding="utf-8"))["segments"] for w in s["words"]]
        hits = [[i for i, w in enumerate(words) if rx.search(w[0])] for rx in rxs]
        last = -a.near
        for i in hits[0]:
            if i - last < a.near or not all(any(abs(i - j) <= a.near for j in h) for h in hits[1:]):
                continue
            last, total, t = i, total + 1, int(words[i][1])
            text = " ".join(w[0] for w in words[max(0, i - CONTEXT):i + CONTEXT])
            print(f"{f.stem}@{t // 3600:02d}:{t % 3600 // 60:02d}:{t % 60:02d}  …{text}…\n")
    print(f"найдено мест: {total}")


if __name__ == "__main__":
    main()
