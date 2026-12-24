"""Проверяет, что редактор ничего не потерял и не придумал: сравнивает главу с прослушиваниями.

Запуск: .venv/Scripts/python.exe tools/check_fidelity.py <part_N.md из edit> <глава> [--book 1|2]
Книга 1 обязана сохранить почти все слова. В книге 2 законно исчезают слова-связки и повторы.
Печатает потерянные и чужие места, код 1 при превышении пределов.
Текст рядом с пометками «не приводится» и «дальше поёт песню…» не печатается и потерей не считается: он убран намеренно.
В частях с пометкой «[личные данные]» выводятся позиции расхождений без цитат. Подсчёт потерь остаётся прежним.
"""
import argparse, re, sys
from pathlib import Path

from rapidfuzz.distance import Levenshtein

from consensus import FILLERS, norm
from check_names import MARK

sys.stdout.reconfigure(encoding="utf-8")
OMITTED = "⊘"        # след пометки «не приводится» в потоке слов
OMIT_NEAR = 15       # слов вокруг пометки, где потеря намеренная
LOST_RUN = {1: 3, 2: 6}      # столько значимых слов подряд считаем потерянным местом
ALIEN_RUN = 2                # столько слов подряд, которых не слышала ни одна модель
LIMIT = {1: (1.5, 1.5), 2: (12.0, 3.0)}  # пределы: потеряно и придумано, слов на 100
EXTRA_FILLERS = FILLERS | {"значит", "короче", "просто", "самое", "этот", "эта", "эти", "такой", "такая", "такое", "такие", "какой", "какая", "какое", "какие", "какой-то",
                           "сказать", "говорить", "говоря", "будем", "собственно", "общем", "ага", "угу", "эм", "мм", "чё", "че", "ладно", "типа", "понимаешь", "знаешь", "видишь"}


def words(text):
    return [n for n in (norm(w) for w in re.split(r"[\s\-–—]+", text)) if n]


def source(path):
    """Слова основы и множество всех слов, которые услышала хотя бы одна модель."""
    text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S)
    text = re.sub(r"\[[^\]]*\]", " ", text)
    alts = {n for m in re.findall(r"\{([^}]*)\}", text) for n in words(m.replace("|", " ").replace("+", " ").replace("~", " "))}
    base = words(re.sub(r"\{[^}]*\}", " ", text))
    return base, set(base) | alts


def chapter(path):
    """Только речь: без заголовков, пометок в скобках, комментариев, адресов и служебных строк."""
    # [TESTED: 2026-12-24 · учтено начало 002/6, testcases/reports/2026-12-24_marks.md]
    # Начало части иногда продолжает предыдущую тему без заголовка.
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith(("#", "<!--", "> Источник:", "*Комментарий")):
            continue
        if re.match(r"^\*Зрител", line):  # пересказ редактора не в счёт, а прочитанный Сергеем вопрос в кавычках в счёт
            line = " ".join(re.findall(r"«(.*?)»", line))
        line = MARK.sub(r" \1 ", line)
        # [TESTED: 2026-12-24 · 006, testcases/reports/2026-12-24_006.md]
        # Отрывок может звучать в записи или в устной цитате.
        line = re.sub(r"\[[^\]]*(?:не приводится|дальше (?:поёт|читает|приводит|звучит песня|цитирует песню))[^\]]*\]",
                      f" {OMITTED} ", line)
        line = re.sub(r"`[^`]*`|\*\*.*?\*\*|\[[^\]]*\]", " ", line)
        for k, piece in enumerate(line.split(OMITTED)):
            out += [OMITTED] * (k > 0) + words(piece)
    return out


def runs(flags, least):
    start = None
    for i, f in enumerate([*flags, False]):
        if f and start is None:
            start = i
        elif not f and start is not None:
            if i - start >= least:
                yield start, i
            start = None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source", type=Path)
    ap.add_argument("chapter", type=Path)
    ap.add_argument("--book", type=int, choices=[1, 2], default=1)
    a = ap.parse_args()
    base, known = source(a.source)
    text = chapter(a.chapter)
    lost, alien, hidden = [False] * len(base), [False] * len(text), 0
    cuts = [i for i, w in enumerate(text) if w == OMITTED]
    for op in Levenshtein.opcodes(base, text):
        if op.tag in ("delete", "replace") and any(op.dest_start - OMIT_NEAR <= c <= op.dest_end + OMIT_NEAR for c in cuts):
            hidden += op.src_end - op.src_start
        elif op.tag in ("delete", "replace"):
            near = " ".join(text[max(0, op.dest_start - 2):op.dest_end + 2])
            for i in range(op.src_start, op.src_end):
                lost[i] = base[i] not in EXTRA_FILLERS and base[i][:4] not in near
        if op.tag in ("insert", "replace"):
            for j in range(op.dest_start, op.dest_end):
                alien[j] = text[j] != OMITTED and text[j] not in known and not any(k[:4] == text[j][:4] for k in base[max(0, op.src_start - 4):op.src_end + 4])
    # [TESTED: 2026-12-24 · три номера в 007 скрыты, testcases/reports/2026-12-24_007.md]
    # Номера из расшифровки могут попасть и в соседний фрагмент отчёта.
    private = "[личные данные]" in a.chapter.read_text(encoding="utf-8").lower()
    for label, flags, threshold, tokens in (
        ("потеряно:", lost, LOST_RUN[a.book], base),
        ("чужое:", alien, ALIEN_RUN, text),
    ):
        for i, j in runs(flags, threshold):
            if private:
                print(label, f"слова {i + 1}–{j}, текст скрыт")
            else:
                print(label, " ".join(tokens[max(0, i - 4):i]), "[[", " ".join(tokens[i:j]), "]]")
    p_lost, p_alien = 100 * sum(lost) / max(1, len(base)), 100 * sum(alien) / max(1, len(text))
    ok = p_lost <= LIMIT[a.book][0] and p_alien <= LIMIT[a.book][1]
    print(f"{a.chapter.name}: слов {len(base)} → {len(text)}, потеряно {p_lost:.1f} %, чужих {p_alien:.1f} % — {'в пределах' if ok else 'ПРЕВЫШЕНО'}" + (f"; убрано намеренно слов {hidden}" if hidden else ""))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
