"""Собирает каталог прямых трансляций Сергея: data/catalog/streams.json и streams.md.

Вход: data/tmp/rutube_raw.json и youtube_raw.json (tools/fetch_sources.py), telegram_raw.json и ручные записи MANUAL.
Для каждого номера выбирается одна запись, остальные идут в duplicates и служат запасными.
Запуск: python tools/build_catalog.py
"""
import json, re, sys

from paths import CATALOG, RAW, STORE

sys.stdout.reconfigure(encoding="utf-8")
LAST_KNOWN = 211     # самый большой номер, встреченный в названиях
MIN_STREAM_S = 900   # короче 15 минут — это нарезка
SAME_S = 60          # записи с такой разницей длительности считаем одной и той же
ORDINALS = {"перв": 1, "втор": 2, "трет": 3, "четверт": 4, "четвёрт": 4, "пят": 5, "шест": 6,
            "седьм": 7, "восьм": 8, "девят": 9, "десят": 10}
# Rutube обрезает названия на 100 знаках, и у трёх роликов номер потерял хвост.
# Номер «Ключа от всех дверей» Сергей называет сам: 108@00:06:52.
CUT_TITLES = {"Благословение на труд": 48, "О пожаре в соборе": 44, "КЛЮЧ ОТ ВСЕХ ДВЕРЕЙ": 108}
SKIP = ["Душевный Разговорный Стрим 1"]  # авторский монтаж зрителя, не запись эфира
# Даты из описаний самих записей.
DATES = {1: "2018-12-18", 80: "2019-08-19", 108: "2019-11-26", 207: "2021-12-30", 211: "2022-02-22"}
# Посты «Стрим начался» идут подряд, первый из них — трансляция 160. Опорные номера проверяются ниже.
TELEGRAM_FIRST = 160
TELEGRAM_ANCHORS = {166: "A92yv23z57I", 179: "R-JDfPfaHFI", 189: "XRR_SEX2Fqg", 200: "SseI8RYm24g"}
MANUAL = [
    (207, None, "vk", True, 4679, "https://vkvideo.ru/video-243212096_456239036", "Новогодний Стрим. Как пережить расставание с девушкой. Стрим №207."),
    (105, 1, "youtube", True, 1500, "https://www.youtube.com/watch?v=xIjKLlOVHQI", "Ловец Мыслей. Разговорный Стрим. Трансляция №105 (Часть 1)."),
    (209, None, "vk", False, 7744, "https://vk.com/video-182789325_456262267", "Ловец Мыслей. Разговорный Стрим. Прямая Трансляция №209"),
]


def parse_number(title):
    """Номер трансляции из названия: «№23», «Трансляция 39», «200я», «Пятая Прямая трансляция»."""
    for key, n in CUT_TITLES.items():
        if key in title:
            return n
    for rx in (r"[№#]\s*(\d+)", r"\b(\d+)\s*я\s+трансляц", r"трансляция\s*(\d+)"):
        m = re.search(rx, title, re.I)
        if m:
            return int(m.group(1))
    m = re.search(r"(\w+)\s+прямая\s+трансляц", title, re.I)
    if m:
        return next((n for stem, n in ORDINALS.items() if m.group(1).lower().startswith(stem)), None)
    return None


def clean(title):
    for key, n in CUT_TITLES.items():  # возвращаем номеру потерянный хвост
        if key in title:
            title = re.sub(r"№\d+$", f"№{n}", title)
    title = re.sub(r"\[[^\]]*\]?|\(\d\)\s*$|\.\d$", "", title)
    title = re.sub(r"^Идущий к Реке\.?\s*(Серж Дур[- ]Дачник)?\.?\s*", "", title.strip())
    return re.sub(r"\s+", " ", title).strip()


def telegram_dates():
    """Даты трансляций 160–211 по анонсам. Если счёт разошёлся с опорными номерами, работа останавливается."""
    posts = json.loads((RAW / "telegram_raw.json").read_text(encoding="utf-8"))
    ann = [p for p in posts if re.search(r"стрим начал", p["text"], re.I) and p["yt"]]
    ann = [p for p in ann if p["date"] < "2022-03"]
    dates = {TELEGRAM_FIRST + i: (p["date"][:10], p["yt"]) for i, p in enumerate(ann)}
    for n, yt in TELEGRAM_ANCHORS.items():
        assert yt in dates[n][1], f"анонсы сбились на номере {n}"
    for n in (207, 211):
        assert dates[n][0] == DATES[n], f"дата анонса {n} не совпала: {dates[n][0]}"
    assert max(dates) == LAST_KNOWN, f"последний анонс получил номер {max(dates)}"
    return {n: d for n, (d, _) in dates.items()}


def main():
    rows = [dict(zip(("number", "part", "source", "official", "duration", "url", "title"), m), id=None, note="") for m in MANUAL]
    for v in json.loads((RAW / "youtube_raw.json").read_text(encoding="utf-8")):
        part = re.search(r"\(?Часть\s*(\d)", v["title"])
        rows.append({"number": parse_number(v["title"]), "part": int(part.group(1)) if part else None, "source": "youtube", "official": True, "id": None,
                     "duration": v["duration"], "url": f"https://www.youtube.com/watch?v={v['id']}", "title": clean(v["title"]), "note": ""})
    clips = 0
    for v in json.loads((RAW / "rutube_raw.json").read_text(encoding="utf-8")):
        if v["duration"] < MIN_STREAM_S or any(v["title"].endswith(s) for s in SKIP):
            clips += 1
            continue
        part = re.search(r"\(?Часть\s*(\d)", v["title"])
        rows.append({"number": parse_number(v["title"]), "part": int(part.group(1)) if part else None, "source": "rutube", "official": False,
                     "duration": v["duration"], "url": f"https://rutube.ru/video/{v['id']}/", "title": clean(v["title"]),
                     "id": None, "note": v["description"]})
    groups, unknown = {}, []
    for r in rows:
        sid = r["id"] or (f"{r['number']:03d}" + (f"-{r['part']}" if r["part"] else "") if r["number"] else None)
        if sid:
            groups.setdefault(sid, []).append(r)
        else:
            unknown.append(r["title"])
    dates = {**telegram_dates(), **DATES}
    spoken_path = CATALOG.parent / "spoken_dates.json"  # даты со слов Сергея, tools/date_streams.py
    spoken = json.loads(spoken_path.read_text(encoding="utf-8")) if spoken_path.exists() else {}
    for sid, d in spoken.items():
        n = groups[sid][0]["number"] if sid in groups else None
        if n in dates and dates[n] != d:
            print(f"дата {sid} расходится: Сергей назвал {d}, раньше считали {dates[n]}")
    streams, odd, notes = [], [], {}
    for sid in sorted(groups):
        # Официальный источник важнее; потом самая полная запись; URL держит порядок постоянным.
        g = sorted(groups[sid], key=lambda r: (not r["official"], -r["duration"], r["url"]))
        best = g[0]
        odd += [(sid, best["duration"], x["duration"]) for x in g[1:] if abs(x["duration"] - best["duration"]) > SAME_S]
        streams.append({"id": sid, "number": best["number"], "part": best["part"], "date": spoken.get(sid) or dates.get(best["number"]), "duration": best["duration"],
                        "official": best["official"], "source": best["source"], "url": best["url"],
                        "title": max((x["title"] for x in g), key=len), "duplicates": [x["url"] for x in g[1:]]})
        notes[sid] = max((x["note"] for x in g), key=len)
    have = {s["number"] for s in streams if s["number"]}
    missing = [n for n in range(1, LAST_KNOWN + 1) if n not in have]
    before = {s["id"]: s["official"] for s in json.loads(CATALOG.read_text(encoding="utf-8"))["streams"]} if CATALOG.exists() else {}
    CATALOG.parent.mkdir(parents=True, exist_ok=True)
    CATALOG.write_text(json.dumps({"streams": streams, "missing": missing, "dates": {str(k): v for k, v in sorted(dates.items())}},
                                  ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    # Описания роликов держим локально: в них встречаются имена и ссылки посторонних людей.
    (STORE / "descriptions.json").write_text(json.dumps(notes, ensure_ascii=False, indent=1), encoding="utf-8")
    hours = sum(s["duration"] for s in streams) / 3600
    md = ["# Каталог прямых трансляций", "", f"Записей: {len(streams)}, разных номеров: {len(have)} из {LAST_KNOWN}, всего {hours:.0f} ч.", "",
          "| № | Дата | Мин | Источник | Название |", "|---|---|---|---|---|"]
    md += [f"| {s['id']} | {s['date'] or ''} | {round(s['duration'] / 60)} | [{s['source']}]({s['url']}) | {s['title'].replace('|', '/')} |" for s in streams]
    md += ["", f"## Каких номеров не хватает: {len(missing)}", "", ", ".join(f"{n} ({dates[n]})" if n in dates else str(n) for n in missing)]
    CATALOG.with_suffix(".md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"записей {len(streams)}, номеров {len(have)}, часов {hours:.1f}, не хватает {len(missing)}, нарезок пропущено {clips}")
    # Сергей перезаливает архив: сразу видно, что появилось и что теперь можно взять из официального источника.
    print("новые записи:", [s["id"] for s in streams if s["id"] not in before] or "нет")
    print("появились официально:", [s["id"] for s in streams if s["official"] and not before.get(s["id"], False)] or "нет")
    print("не разобрано:", unknown)
    print("одинаковый номер, разная длина:", odd)


if __name__ == "__main__":
    main()
