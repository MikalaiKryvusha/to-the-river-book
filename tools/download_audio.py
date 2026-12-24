"""Скачивает звук трансляций из каталога на диск F исходной дорожкой, без пережатия.

Запуск: python tools/download_audio.py [id ...] [--jobs 3]
Без id берёт весь каталог. Готовые файлы пропускает, прерванную загрузку можно повторить.
Если основная ссылка не отвечает, пробует запасные из каталога.
"""
import argparse, json, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed

from paths import AUDIO, CATALOG, DOWNLOAD, ROOT

sys.stdout.reconfigure(encoding="utf-8")
YTDLP = ROOT / ".venv/Scripts/yt-dlp.exe"
TOLERANCE = 0.02  # допустимая нехватка длительности относительно каталога
MAX_WAIT_S = 2400  # дольше одна загрузка идти не должна: площадка зависла


def run(cmd):
    try:
        return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=MAX_WAIT_S)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(cmd, 1, "", f"превышено ожидание {MAX_WAIT_S} с")


def seconds(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).stdout.strip()
    return float(out) if out else 0.0


def fetch_one(url, s, work):
    """Качает одну ссылку. Возвращает (файл, None) или (None, причина)."""
    for p in work.iterdir():
        p.unlink()
    # Видео нужно только как контейнер звука: сортировка выбирает самый маленький вариант.
    r = run([YTDLP, "--encoding", "utf-8", "--no-progress", "-N", "8", "--retries", "10", "--fragment-retries", "20", "--socket-timeout", "20",
             "-f", "ba[protocol!*=dash]/b[acodec!=none]/b", "-S", "+res,+br", "-o", work / "src.%(ext)s", url])
    src = [p for p in work.glob("src.*") if p.suffix not in (".part", ".ytdl")]
    if r.returncode or not src:
        return None, (r.stderr or "").strip()[-200:]
    codec = run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=codec_name", "-of", "csv=p=0", src[0]]).stdout.split()
    out = work / ("out.m4a" if codec and codec[0].strip(",") == "aac" else "out.mka")
    r = run(["ffmpeg", "-v", "error", "-y", "-i", src[0], "-map", "0:a:0", "-c:a", "copy", out])
    got = seconds(out) if out.exists() else 0
    if r.returncode or got < s["duration"] * (1 - TOLERANCE):
        return None, f"длительность {got:.0f} из {s['duration']} с {r.stderr.strip()[-150:]}"
    return out, None


def fetch(s):
    if any(AUDIO.glob(f"{s['id']}.*")):
        return f"{s['id']} уже есть"
    t0, work, why = time.time(), DOWNLOAD / s["id"], ""
    work.mkdir(parents=True, exist_ok=True)
    for url in [s["url"], *s["duplicates"]]:
        out, why = fetch_one(url, s, work)
        if out:
            dst, length = AUDIO / f"{s['id']}{out.suffix}", seconds(out)
            out.replace(dst)
            for p in work.iterdir():
                p.unlink()
            work.rmdir()
            return f"{s['id']} готово: {length / 60:.0f} мин, {dst.stat().st_size / 1e6:.0f} МБ за {time.time() - t0:.0f} с"
    return f"{s['id']} ОШИБКА: {why}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()
    AUDIO.mkdir(parents=True, exist_ok=True)
    streams = json.loads(CATALOG.read_text(encoding="utf-8"))["streams"]
    todo = [s for s in streams if not a.ids or s["id"] in a.ids]
    if a.ids:
        todo.sort(key=lambda s: a.ids.index(s["id"]))
    failed = 0
    with ThreadPoolExecutor(a.jobs) as pool:
        for done in as_completed([pool.submit(fetch, s) for s in todo]):
            line = done.result()
            failed += "ОШИБКА" in line
            print(line, flush=True)
    print(f"итого {len(todo)}, ошибок {failed}", flush=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
