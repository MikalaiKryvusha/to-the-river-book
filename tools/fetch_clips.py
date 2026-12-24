"""Качает звук роликов «Лучшие моменты со стрима» для портрета Сергея: F:/ai_sandbox/to-the-river/clips/<id YouTube>.m4a.

Список лежит в data/catalog/best_moments.json. Берутся только ролики с копией на Rutube: YouTube просит подтвердить,
что это не бот. Готовое пропускает. Запуск: python tools/fetch_clips.py
"""
import json, sys
from concurrent.futures import ThreadPoolExecutor, as_completed

from download_audio import fetch_one, seconds
from paths import CATALOG, DOWNLOAD, STORE

sys.stdout.reconfigure(encoding="utf-8")
CLIPS = STORE / "clips"


def fetch(c):
    if any(CLIPS.glob(f"{c['youtube']}.*")):
        return True, f"{c['youtube']} уже есть"
    work = DOWNLOAD / f"clip_{c['youtube']}"
    work.mkdir(parents=True, exist_ok=True)
    out, why = fetch_one(f"https://rutube.ru/video/{c['rutube']}/", {"duration": c["duration"]}, work)
    if out:
        dst, length = CLIPS / f"{c['youtube']}{out.suffix}", seconds(out)
        out.replace(dst)
    for p in work.iterdir():
        p.unlink()
    work.rmdir()
    return (True, f"{c['youtube']} {length / 60:.0f} мин: {c['title']}") if out else (False, f"{c['youtube']} ОШИБКА: {why}")


def main():
    CLIPS.mkdir(parents=True, exist_ok=True)
    # В плейлисте Сергея несколько роликов стоят дважды, поэтому берём каждый по одному разу.
    clips = list({c["youtube"]: c for c in json.loads((CATALOG.parent / "best_moments.json").read_text(encoding="utf-8")) if c["rutube"]}.values())
    failed = 0
    with ThreadPoolExecutor(3) as pool:
        for f in as_completed([pool.submit(fetch, c) for c in clips]):
            ok, line = f.result()
            failed += not ok
            print(line, flush=True)
    print(f"итого {len(clips)}, ошибок {failed}")


if __name__ == "__main__":
    main()
