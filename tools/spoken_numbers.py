"""Ищет, как Сергей сам называет номер и дату трансляции, и сверяет их с каталогом.

Запуск: python tools/spoken_numbers.py [id ...]
По слову владельца Сергей называл номер на каждой трансляции. Смотрим начало и конец записи во всех трёх прослушиваниях.
"""
import json, re, sys

from paths import ASR, CATALOG

sys.stdout.reconfigure(encoding="utf-8")
HEAD_S, TAIL_S = 900, 600  # где искать: первые 15 и последние 10 минут
NUMBER = re.compile(r"\d+|перв|втор|трет|четв[её]рт|пят|шест|седьм|восьм|девят|десят|надцат|сорок|сот|юбилей", re.I)
TOPIC = re.compile(r"трансляц|стрим|эфир|выпуск", re.I)
MONTH = re.compile(r"^(январ|феврал|март|апрел|ма[яй]$|июн|июл|август|сентябр|октябр|ноябр|декабр)", re.I)


def main(ids):
    streams = {s["id"]: s for s in json.loads(CATALOG.read_text(encoding="utf-8"))["streams"]}
    for f in sorted((ASR / "gigaam").glob("*.json")):
        if ids and f.stem not in ids:
            continue
        s = streams.get(f.stem, {})
        print(f"## {f.stem}  каталог: №{s.get('number')}, дата {s.get('date') or 'неизвестна'}")
        for model in ("gigaam", "whisper"):
            p = ASR / model / f.name
            if not p.exists():
                continue
            d = json.loads(p.read_text(encoding="utf-8"))
            w = [x for seg in d["segments"] for x in seg["words"] if x[1] < HEAD_S or x[1] > d["duration"] - TAIL_S]
            last = -20
            for i, x in enumerate(w):
                near = w[max(0, i - 4):i + 5]
                hit = TOPIC.search(x[0]) and any(NUMBER.search(y[0]) for y in near) or MONTH.search(x[0]) and any(re.search(r"\d", y[0]) for y in near)
                if hit and i - last > 8:
                    last, t = i, int(x[1])
                    print(f"  {model[:4]} {t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}  {' '.join(y[0] for y in w[max(0, i - 7):i + 8])}")


if __name__ == "__main__":
    main(sys.argv[1:])
