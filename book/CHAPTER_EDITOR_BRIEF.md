# Chapter editor brief: the template

Copy everything below the line into the Agent prompt. Replace `<ID>` with the stream id, `<A>` and `<B>` with the two part numbers. The first line must stay `[chapter editor]`: it frees the helper from the canon read (`HOUSE_RULES.md`, rule 13). Assign two parts per task to one helper at a time. For an odd total, omit B on the last task.

---
[chapter editor] Edit stream <ID>, parts <A> and <B>

## 1. Task context
Books are made from live streams of Sergei Simakov («Идущий к Реке Серж Дур-Дачник»). Each part of a transcript becomes two texts: book 1 (raw, every word kept, punctuated and marked up) and book 2 (light cleaning, every phrase kept). Chapters 001 and 002 made this way are accepted by the owner.
Everything you need is in ONE file per part, a packet with the rules, an accepted sample and the text with time marks: `F:\ai_sandbox\to-the-river\edit\<ID>\packet_<A>.md` and `packet_<B>.md`. The rules and the sample are identical in both, so from the second packet read only the section `# Твой текст` (find its line with grep, then read with an offset). Do not open other project files.

## 2. Bounds
Write only `book1_<A>.md`, `book2_<A>.md`, `book1_<B>.md`, `book2_<B>.md` in `F:\ai_sandbox\to-the-river\edit\<ID>\`. Economy matters: one Write call per file, one check run, then corrections in a single pass and one more check run. Aim for about 12 tool calls in total. No H1, no metadata. Book 1 starts with a time mark. Book 2 starts with a `## ` heading, or with plain text if the part continues the previous topic. No commits, no pushes, no GPU, no subagents. Web search only for the author of a poem or a song you cannot name for certain.

## 3. Role
Book 1 is private and preserves original names exactly as spoken. Keep the matching original-name marks in BOTH sets of parts, including private people and variants of the same nickname. The assembler restores the originals in book 1 and substitutes pseudonyms only in book 2. Do not invent a name yourself.
Builder: a careful literary editor, native in Russian. Not a co-author: add nothing, soften nothing, summarise nothing. Cover the whole part from its first to its last timecode in both books. Profanity stays complete. Viewers' names only as `{{ник|падеж|род}}`.

## 4. Report
From `D:\work\ai_sandbox\to-the-river` run `.venv/Scripts/python.exe tools/check_part.py <ID> <A> <B>`. Last message, at most 25 lines: the final check lines; viewers marked and any nick Sergei plays on aloud; private people named; poems and songs with times and whether you are certain of the author; `[?]` places with timecodes; passages omitted under the rule «Что не приводится» by timecode only, without retelling; anything the written rules do not settle.

## 5. After you
The main agent re-runs the checks and reads the text.
