"""Сравнивает прослушивания разных моделей и видов обработки по согласию между ними.

Запуск: python tools/compare.py <папка с вариантами>   (например F:/ai_sandbox/to-the-river/bench)
Эталона нет, поэтому мера косвенная: сколько слов на 100 совпало у двух независимых моделей.
"""
import json, re, sys
from itertools import combinations
from pathlib import Path

from rapidfuzz.distance import Levenshtein

sys.stdout.reconfigure(encoding="utf-8")


def words(path):
    """Слова без знаков препинания и регистра, «ё» как «е», дефис разделяет слова."""
    d = json.loads(path.read_text(encoding="utf-8"))
    text = " ".join(w[0] for s in d["segments"] for w in s["words"])
    conf = [w[3] for s in d["segments"] for w in s["words"]]
    return re.findall(r"\w+", text.lower().replace("ё", "е")), (sum(conf) / len(conf) if conf else 0)


def agreement(a, b):
    return 100 * (1 - Levenshtein.distance(a, b) / max(len(a), len(b), 1))


def main(root):
    for variant in sorted(p for p in root.iterdir() if p.is_dir()):
        models = {m.name: {f.stem: words(f) for f in m.glob("*.json")} for m in sorted(variant.iterdir()) if m.is_dir()}
        for sample in sorted({s for m in models.values() for s in m}):
            got = {m: v[sample] for m, v in models.items() if sample in v}
            pairs = "  ".join(f"{a}~{b} {agreement(got[a][0], got[b][0]):.1f}" for a, b in combinations(got, 2))
            print(f"{variant.name:8} {sample:9} слов: " + ", ".join(f"{m} {len(w)}" for m, (w, _) in got.items()) + f" | {pairs}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
