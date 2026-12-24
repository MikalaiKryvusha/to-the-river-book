"""Датирует трансляции по словам Сергея и пишет data/catalog/spoken_dates.json.

Каждый эфир он открывает фразой «Ну что, на дворе и на календаре 20 декабря 2018 год» и закрывает
«И да пребудет с вами благодать. 20 декабря 2018 год». Дата принимается, когда начало и конец совпали
или когда её одинаково услышали две модели. Остальное печатается для ручной проверки.
Запуск: python tools/date_streams.py
"""
import json, re, sys
from collections import Counter

from paths import ASR, CATALOG

sys.stdout.reconfigure(encoding="utf-8")
MONTHS = ["январ", "феврал", "март", "апрел", "ма[йя]", "июн", "июл", "август", "сентябр", "октябр", "ноябр", "декабр"]
OPEN_S, CLOSE_S = 600, 420
DATE = re.compile(r"\b(\d{1,2})(?:\s*-?\s*(?:го|е|ое))?\W+(" + "|".join(MONTHS) + r")\w*\W+(\d{4})", re.I)


def dates(text):
    out = []
    for m in DATE.finditer(text):
        month = next(i for i, rx in enumerate(MONTHS, 1) if re.match(rx, m.group(2), re.I))
        if 1 <= int(m.group(1)) <= 31 and 2018 <= int(m.group(3)) <= 2023:
            out.append(f"{m.group(3)}-{month:02d}-{int(m.group(1)):02d}")
    return out


def main():
    found, doubt = {}, []
    ids = sorted({p.stem for m in ASR.iterdir() for p in m.glob("*.json")})
    for sid in ids:
        first, last = Counter(), Counter()
        for m in ("whisper", "gigaam", "vosk"):
            p = ASR / m / f"{sid}.json"
            if not p.exists():
                continue
            d = json.loads(p.read_text(encoding="utf-8"))
            words = [w for s in d["segments"] for w in s["words"]]
            head = " ".join(w[0] for w in words if w[1] < OPEN_S)
            at = re.search(r"календар", head, re.I)
            first.update(dates(head[at.start():at.start() + 160])[:1] if at else [])
            last.update(dates(" ".join(w[0] for w in words if w[1] > d["duration"] - CLOSE_S))[-1:])
        both = first + last
        if not both:
            doubt.append(f"{sid}: дата не услышана")
            continue
        best, votes = max(both.items(), key=lambda kv: (first[kv[0]], kv[1]))
        if votes >= 2:
            found[sid] = best
        if votes < 2 or len(both) > 1:
            doubt.append(f"{sid}: в начале {dict(first)}, в конце {dict(last)}{', принято ' + best if votes >= 2 else ''}")
    out = CATALOG.parent / "spoken_dates.json"
    out.write_text(json.dumps(found, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"датировано {len(found)} из {len(ids)}:", ", ".join(f"{k} {v}" for k, v in found.items()))
    print("проверить глазами:", *(doubt or ["нет"]), sep="\n  ")


if __name__ == "__main__":
    main()
