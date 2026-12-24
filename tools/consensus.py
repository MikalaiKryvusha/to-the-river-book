"""Сверяет прослушивания нескольких моделей и пишет <STORE>/consensus/<id>.json и <id>.md.

За основу берётся GigaAM: в замерах она точнее остальных. Другие модели проверяют каждое слово.
Место, где основу не поддержало большинство, помечается спорным, его разбирает редактор по смыслу и на слух.
Место, где не согласна хотя бы одна модель, помечается слабее, если речь о значимом слове или об отрицании.
Автоматической замены нет: на пробе три модели хором услышали «удачный домик», а Сергей говорил про дачный.
Одиночное несогласие тоже важно: двое услышали «они пулемёты подтаскивают», и только Whisper верно «а не пулемёты».
Запуск: .venv/Scripts/python.exe tools/consensus.py [id ...] [--asr папка] [--out папка]
"""
import argparse, json, re, sys
from collections import Counter
from pathlib import Path

from rapidfuzz.distance import Levenshtein

from paths import ASR, STORE

sys.stdout.reconfigure(encoding="utf-8")
BASE = "gigaam"
PARAGRAPH_GAP_S = 1.6  # пауза, с которой начинается новый абзац
SILENCE_S = 5          # молчание, которое отмечаем в тексте
WORD_S = (0.35, 0.09)  # предел длины слова: основа и добавка на букву, секунды
NEGATION = {"не", "ни", "нет", "без", "нельзя"}  # потеря такого слова переворачивает смысл
FILLERS = {"ну", "вот", "там", "а", "и", "да", "э", "ээ", "м", "то", "есть", "это", "так", "как", "бы", "же", "уж", "о", "ой", "ай", "у", "в", "с", "что", "вообще"}
NUMERAL = re.compile(r"^(\d+|нол|од[ин]|дв[аеу]|тр[иё]|три|четыр|пят|шест|сем|восем|восьм|девя|десят|сорок|сот|сто|тысяч|рубл|перв|втор|трет)")
SAME_STEM = 0.72       # похожее на письме слово считаем той же основой: спорят только об окончании


def norm(w):
    return re.sub(r"[^\w]", "", w.lower().replace("ё", "е"))


def load(path):
    """Слова записи: [вид на письме, начало, конец, уверенность, нормальная форма]."""
    d = json.loads(path.read_text(encoding="utf-8"))
    out = []
    for s in d["segments"]:
        for w, a, b, c in s["words"]:
            # GigaAM даёт только начало слова, а концом считается начало следующего. Без предела паузы внутри отрезка исчезают.
            b = min(b, a + WORD_S[0] + WORD_S[1] * len(w))
            # Слова через дефис делим, чтобы «какой-то» совпало с «какой то».
            parts = [p for p in re.split(r"(?<=\w)-(?=\w)", w) if norm(p)]
            out += [[p, a, b, c, norm(p), i > 0] for i, p in enumerate(parts)]
    return out, d["duration"]


def votes(base, other):
    """Для каждого слова основы вариант другой модели, плюс вставки между словами."""
    said, extra = [()] * len(base), {}
    for op in Levenshtein.opcodes([w[4] for w in base], [w[4] for w in other]):
        a, b = range(op.src_start, op.src_end), [w[4] for w in other[op.dest_start:op.dest_end]]
        if op.tag == "equal":
            for k, i in enumerate(a):
                said[i] = (b[k],)
        elif op.tag == "replace":
            for k, i in enumerate(a):
                said[i] = (b[k],) if k < len(b) else ()
        elif op.tag == "insert":
            extra[op.src_start] = tuple(b)
    return said, extra


def matters(ours, theirs):
    """Важно ли редактору одиночное несогласие: отрицания важны всегда, слова-связки и окончания нет."""
    a, b = set(ours.split()), set(theirs.split())
    if (a ^ b) & NEGATION:
        return True
    if (a | b) <= FILLERS or all(NUMERAL.match(w) for w in a | b):  # «9» и «девятое» звучат одинаково
        return False
    return Levenshtein.normalized_similarity(ours.replace(" ", ""), theirs.replace(" ", "")) < SAME_STEM


def stamp(t):
    return f"{int(t) // 3600:02d}:{int(t) % 3600 // 60:02d}:{int(t) % 60:02d}"


def merge(sid, asr):
    base, duration = load(asr / BASE / f"{sid}.json")
    others = {m.name: load(m / f"{sid}.json")[0] for m in sorted(asr.iterdir()) if m.name != BASE and (m / f"{sid}.json").exists()}
    ballots = {m: votes(base, o) for m, o in others.items()}
    n, words, stats = len(others), [], Counter()
    for i in range(len(base) + 1):
        added = Counter(b[1][i] for b in ballots.values() if i in b[1])
        if added:
            text, k = added.most_common(1)[0]
            if n > 1 and k == n:  # все остальные слышали то, что основа пропустила
                t = base[i][1] if i < len(base) else base[-1][2]
                words.append({"w": " ".join(text), "t": t, "e": t, "added": True})
                stats["пропуски"] += 1
            else:
                lone = sorted({" ".join(x) for x in added if matters("", " ".join(x))})
                if lone:
                    t = base[i][1] if i < len(base) else base[-1][2]
                    words.append({"w": "|".join(lone), "t": t, "e": t, "added": True, "weak": True})
                    stats["слабых"] += 1
        if i == len(base):
            break
        w, a, b, conf, key, glued = base[i]
        said = {m: " ".join(v[0][i]) for m, v in ballots.items()}
        support = sum(v == key for v in said.values())
        row = {"w": w, "t": a, "e": b, "alt": {}, "disputed": False}
        if glued:
            row["glued"] = True
        if support * 2 < n:
            row.update(disputed=True, alt=said, conf=conf)
            stats["спорно"] += 1
        elif any(v != key and matters(key, v) for v in said.values()):
            row.update(weak=True, alt=said, conf=conf)
            stats["слабых"] += 1
        words.append(row)
        stats["слов"] += 1
    return {"id": sid, "duration": duration, "models": [BASE, *others], "stats": dict(stats), "words": words}


def render(doc, tick=0):
    """Черновик для редактора: абзацы с таймкодами, спорное слово{варианты других моделей}, {+пропущенное основой}, ∅ — модель не слышала слова.
    Знак ~ внутри скобок: так услышала только одна модель.
    tick > 0 ставит внутри абзацев отметки времени ⟨00:12:30⟩ не реже чем раз в tick секунд."""
    lines, cur, prev, marked = [], [], None, 0
    for w in doc["words"]:
        gap = w["t"] - prev if prev is not None else 0
        if prev is None or gap >= PARAGRAPH_GAP_S:
            if cur:
                lines.append("".join(cur))
            if gap >= SILENCE_S:
                lines.append(f"[молчание {gap:.0f} с]")
            cur, marked = [f"[{stamp(w['t'])}]"], w["t"]
        elif tick and w["t"] - marked >= tick:
            cur.append(f" ⟨{stamp(w['t'])}⟩")
            marked = w["t"]
        weak = "~" if w.get("weak") else ""
        text = f"{{{weak}+{w['w']}}}" if w.get("added") else w["w"]
        if w.get("alt"):
            text += "{" + weak + "|".join(sorted({v or "∅" for v in w["alt"].values() if v != norm(w["w"])})) + "}"
        cur.append(("-" if w.get("glued") else " ") + text)
        prev = w["e"]
    return "\n\n".join([*lines, "".join(cur)]) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--asr", type=Path, default=ASR)
    ap.add_argument("--out", type=Path, default=STORE / "consensus")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    for sid in a.ids or [p.stem for p in sorted((a.asr / BASE).glob("*.json"))]:
        doc = merge(sid, a.asr)
        (a.out / f"{sid}.json").write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        (a.out / f"{sid}.md").write_text(render(doc), encoding="utf-8")
        s = doc["stats"]
        print(f"{sid}: моделей {len(doc['models'])}, слов {s['слов']}, спорных {100 * s.get('спорно', 0) / s['слов']:.1f} %, возможных пропусков {s.get('пропуски', 0)}, слабых пометок {100 * s.get('слабых', 0) / s['слов']:.1f} %")


if __name__ == "__main__":
    main()
