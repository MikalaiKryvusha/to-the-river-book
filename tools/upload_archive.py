"""Выгружает звук трансляций в Releases приватного репозитория to-the-river-archive.

Уже выгруженные файлы пропускает, сверяя имя и размер. Перед работой убеждается, что репозиторий приватный.
Запуск: python tools/upload_archive.py
"""
import json, subprocess, sys

from paths import AUDIO

sys.stdout.reconfigure(encoding="utf-8")
REPO, TAG = "MikalaiKryvusha/to-the-river-archive", "audio"


def gh(*args):
    return subprocess.run(["gh", *args, "-R", REPO] if args[0] == "release" else ["gh", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")


def main():
    visibility = json.loads(gh("repo", "view", REPO, "--json", "visibility").stdout)["visibility"]
    if visibility != "PRIVATE":
        sys.exit(f"репозиторий {visibility}, звук не выгружается")
    if gh("release", "view", TAG).returncode:
        gh("release", "create", TAG, "--title", "Звук трансляций", "--notes", "Исходные звуковые дорожки. Имя файла: номер трансляции.")
    assets = {a["name"]: a["size"] for a in json.loads(gh("release", "view", TAG, "--json", "assets").stdout)["assets"]}
    sent = failed = 0
    for p in sorted(AUDIO.iterdir()):
        if not p.is_file() or assets.get(p.name) == p.stat().st_size:
            continue
        r = gh("release", "upload", TAG, str(p), "--clobber")
        failed += r.returncode != 0
        sent += r.returncode == 0
        print(p.name, "выгружен" if r.returncode == 0 else f"ОШИБКА {r.stderr.strip()[-150:]}", flush=True)
    print(f"выгружено {sent}, ошибок {failed}, уже было {len(assets)}", flush=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
