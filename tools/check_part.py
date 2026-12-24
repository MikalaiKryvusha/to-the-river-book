"""Все проверки одной отредактированной части одной командой: полнота, чужие слова, мат, время, метки имён.

Запуск: .venv/Scripts/python.exe tools/check_part.py 002 3 [4 ...]
"""
import re, subprocess, sys
from pathlib import Path

from paths import STORE

sys.stdout.reconfigure(encoding="utf-8")
TOOLS = Path(__file__).resolve().parent
TIME = r"(\d\d):(\d\d):(\d\d)"
SLACK_S = 25    # отметка может отстоять от ближайшего слова на шаг шкалы
GAP_S = 150     # дольше без отметки времени нельзя


def sec(m):
    return int(m[0]) * 3600 + int(m[1]) * 60 + int(m[2])


def main(sid, parts):
    bad = 0
    for n in parts:
        d = STORE / "edit" / sid
        src = d / f"part_{n}.md"
        begin, end = (sec(m) for m in re.findall(TIME, src.read_text(encoding="utf-8").splitlines()[0])[:2])
        for book in (1, 2):
            f = d / f"book{book}_{n}.md"
            if not f.exists():
                print(f"нет файла {f.name}")
                bad += 1
                continue
            r = subprocess.run([sys.executable, str(TOOLS / "check_fidelity.py"), str(src), str(f), "--book", str(book)], capture_output=True, text=True, encoding="utf-8")
            print(r.stdout.strip() or r.stderr.strip()[-300:])
            bad += r.returncode
            text = f.read_text(encoding="utf-8")
            times = [sec(m) for m in re.findall(r"\[" + TIME + r"\]" if book == 1 else r"@" + TIME, text)]
            wrong = [t for t in times if not begin - SLACK_S <= t <= end + SLACK_S]
            back = [b for a, b in zip(times, times[1:]) if b < a]
            wide = [(a, b) for a, b in zip([begin, *times], [*times, end]) if b - a > GAP_S]
            for name, x in (("время вне части", wrong), ("время идёт назад", back), ("долго без отметки времени", wide)):
                if x:
                    bad += name != "долго без отметки времени"
                    print(f"  {f.name}: {name}: {x[:6]}")
            marks = re.findall(r"\{\{([^}]*)\}\}", text)
            broken = [m for m in marks if not re.fullmatch(r"[^|]+\|(им|род|дат|вин|тв|пр)\|[мж]", m)]
            left = re.findall(r"\{[~+][^}]*\}|⟨[^⟩]*⟩", text)
            if broken or left:
                bad += 1
                print(f"  {f.name}: битые метки имён {broken[:5]}, остатки входной разметки {left[:5]}")
        pair = [str(d / f"book{b}_{n}.md") for b in (1, 2)]
        if all(Path(p).exists() for p in pair):
            r = subprocess.run([sys.executable, str(TOOLS / "check_swearing.py"), *pair], capture_output=True, text=True, encoding="utf-8")
            print("  мат:", r.stdout.strip().replace("\n", "; "))
            bad += r.returncode
    print("ИТОГ:", "всё в порядке" if not bad else f"замечаний {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
