"""Ищет записи трансляций на Rutube и пишет data/tmp/rutube_raw.json вместе с описаниями роликов.

Перезаливы лежат на десятках чужих каналов, поэтому каждый номер ищется отдельным запросом.
Запуск: python tools/fetch_sources.py
"""
import json, re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

from paths import RAW

sys.stdout.reconfigure(encoding="utf-8")
API = "https://rutube.ru/api"
ARCHIVE_CHANNEL = 48375845
EXTRA = ["Новогодний стрим", "Тренировочный Стрим", "Трансляция Часть 1", "Трансляция Часть 2", "Прямая Трансляция",
         "Ловец Мыслей", "Душевный Разговорный Стрим", "стрим 2023"]


def get(url):
    for _ in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return json.load(urllib.request.urlopen(req, timeout=15))
        except Exception:
            pass
    return None


def main():
    queries = [f"Идущий к Реке Серж Дур-Дачник Трансляция №{n}" for n in range(1, 216)] + [f"Серж Дур-Дачник {e}" for e in EXTRA]
    urls = [f"{API}/search/video/?format=json&query={urllib.parse.quote(q)}" for q in queries]
    urls += [f"{API}/video/person/{ARCHIVE_CHANNEL}/?format=json&page={p}" for p in range(1, 6)]
    found, failed = {}, 0
    with ThreadPoolExecutor(8) as pool:
        for r in pool.map(get, urls):
            failed += r is None
            for v in (r or {}).get("results", []):
                if re.search(r"дур[- ]?дачник|идущий к реке", v["title"], re.I) and re.search(r"трансл|стрим", v["title"], re.I):
                    found[v["id"]] = v
        details = list(pool.map(lambda i: get(f"{API}/video/{i}/?format=json"), found))
    rows = [{"id": i, "title": v["title"], "duration": int(v.get("duration") or 0), "channel": (v.get("author") or {}).get("name"),
             "description": (d or {}).get("description") or ""} for (i, v), d in zip(found.items(), details)]
    rows.sort(key=lambda r: r["id"])
    (RAW / "rutube_raw.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"запросов {len(urls)}, без ответа {failed}, роликов {len(rows)}, без описания {sum(not r['description'] for r in rows)}")


if __name__ == "__main__":
    main()
