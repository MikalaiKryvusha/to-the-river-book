"""Ищет записи трансляций и пишет data/tmp/rutube_raw.json (с описаниями роликов) и data/tmp/youtube_raw.json.

Сергей заново публикует архив в плейлисте своего канала, плейлист проверяется при каждом запуске.

Перезаливы лежат на десятках чужих каналов, поэтому каждый номер ищется отдельным запросом.
Запуск: python tools/fetch_sources.py
"""
import json, re, subprocess, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

from paths import RAW, ROOT

sys.stdout.reconfigure(encoding="utf-8")
API = "https://rutube.ru/api"
ARCHIVE_CHANNEL = 48375845
OFFICIAL_PLAYLIST = "https://www.youtube.com/playlist?list=PLfrNgAWRivO8"  # «Прямые Трансляции. Архив Стримов.»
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


def official():
    """Официальный плейлист Сергея. Если YouTube не ответил, прежний файл остаётся на месте."""
    r = subprocess.run([str(ROOT / ".venv/Scripts/yt-dlp.exe"), "--encoding", "utf-8", "--flat-playlist", "--socket-timeout", "20",
                        "--extractor-args", "youtube:lang=ru", "-J", OFFICIAL_PLAYLIST], capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        rows = [{"id": e["id"], "title": e["title"], "duration": int(e.get("duration") or 0)} for e in json.loads(r.stdout)["entries"] if e]
    except (ValueError, KeyError, TypeError):
        print("YouTube не ответил:", r.stderr.strip()[-150:])
        return
    (RAW / "youtube_raw.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"в официальном плейлисте {len(rows)}")


def main():
    official()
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
