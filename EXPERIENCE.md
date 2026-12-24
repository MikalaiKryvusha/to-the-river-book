# EXPERIENCE — the agent's accumulated experience

> The agent's growing log of lessons. **Externalized memory of *what works and what doesn't*** — so a
> fresh, context-less session (or an autonomous loop) never repeats a dead end. Consult it BEFORE a task;
> append to it AFTER a meaningful attempt (success **or** failure). Grep, don't scroll.
>
> **Tags live inline on every entry** (not in a central list) — so one grep finds the experiences directly:
> `grep '#loop' EXPERIENCE.md` · `grep -i '#context\|#build' EXPERIENCE.md` · `grep '❌' -A4 EXPERIENCE.md`
> · `grep 'EXP-0007' EXPERIENCE.md`. Reuse an existing tag where one fits (grep to see what's in use).
>
> **Entry format (keep it short and grep-friendly).** Newest on top. Every entry starts with a stable id,
> an ISO date, an outcome marker (`✅` / `❌` / `❌→✅`), and inline `#tags`:
>
> ```
> ### EXP-0001 · 2026-01-01 · ✅ · #tag #area
> class: <slug from the class list below — the UNIT OF RECURRENCE>
> **Context:** one line — what was being done.
> **Tried / did:** the approach, briefly.
> **Result:** ✅/❌ — what happened.
> **Lesson:** the reusable takeaway (the reason this entry exists).   → link: bugs/NN · ideas/NN · plans/NN
> **Repro:** the ready-to-run command/check that verifies or applies the lesson — a weak session
>   executes a pasted command reliably, an essay it won't act on. REQUIRED since 2.1: a lesson
>   with no Repro line is not accepted (field-proven: lessons with a Repro command get executed,
>   essay-lessons get read and ignored). If the lesson genuinely has no command, say what to
>   OBSERVE instead — but say it as an action.
> **Trigger:** for class-level lessons — the decision point that must invoke this lesson, as
>   "writing X → run Y" (the lesson names WHERE it applies, instead of hoping to be remembered).
> **Not for:** the lesson's validity range — where it does NOT apply. A documented lesson is still a
>   hypothesis; applied outside its range it kills good ideas.
> ```
>
> **A lesson that repeats is a lesson that failed as text.** When the same class recurs in NEW code
> after its entry was recorded, the journal has proven insufficient — the lesson MUST become
> executable (a linter rule, a guard, a gate), and the entry gains the line
> `mechanized: <the tool>`. Two strikes → a mechanism, never a third reminder.
>
> **The deadline is RUN, not remembered** (2.7, epic EL; origin issue #69 — a field audit of one
> project's journal: 14 of 15 failure classes recurred AFTER their lesson was written, five lessons
> written 6–17 times in different words, 5.8 % mechanized): `node .kaif/tools/kaif-experience-lint.mjs
> check` reads the `class:` field as the UNIT of recurrence and reddens on the SECOND failure entry of
> one class with no `mechanized:`, naming the class and both entries by id. Two fates clear it, both
> WRITTEN: name the guard in the entry (`mechanized: <the tool>`), or re-check the price once for the
> WHOLE class and declare it — `<!-- class-ok: <slug> — <why it is not cheaply possible> -->` (an empty
> declaration is itself a finding; the declared classes are printed on the summary line and that list
> only shrinks). A third record is never a fate. It also warns when
> `mechanized:` names a command this project does not contain, and when a slug is outside the list
> below; `--shrink EXP-NNNN` collapses a MECHANIZED entry to one line pointing at its guard (shows by
> default, `--yes` writes — the text itself stays in the git history). The command belongs in the
> closing ritual (`/end-chat-soft`).
>
> **The class list of this journal** — a CONTROLLED list, not a closed one: pick a slug from it, and
> when a lesson genuinely brings a new class, add the slug here in the same write (the linter warns
> about an unlisted slug, it never refuses). The starter list below is what a field audit had already
> measured (origin issue #69) — replace and grow it with your project's own classes.
>
> <!-- classes: question-already-answered, guard-not-proven-against-threat, shown-as-link,
>      claim-before-evidence, owner-decision-not-applied, text-in-agents-world,
>      etalon-from-dirty-tree, shell-lied, escaping-layer, twins-missed,
>      field-dropped-in-rebuild -->
>
> | Class slug | The failure it names |
> |---|---|
> | `question-already-answered` | the owner is asked what his own past word, the goal doc or a run already decided |
> | `guard-not-proven-against-threat` | a guard shipped without being seen red on the threat it claims to stop |
> | `shown-as-link` | showing replaced by a link or a path instead of the thing itself |
> | `claim-before-evidence` | a claim written wider than the observation behind it |
> | `owner-decision-not-applied` | a decision the owner gave is recorded and not carried into the artifact |
> | `text-in-agents-world` | text written for the agent's own world instead of the owner's |
> | `etalon-from-dirty-tree` | a reference/etalon captured from a tree that was not clean |
> | `shell-lied` | the shell or the tool swallowed/rewrote what was passed to it |
> | `escaping-layer` | one escaping level lost between the tool and the file |
> | `twins-missed` | one of two layers/copies moved and the twin stayed behind |
> | `field-dropped-in-rebuild` | a field or section silently lost when an artifact was regenerated |
>
> The `#tags` are **trigger-tags**: before a task, grep by the task's tags and QUOTE the relevant
> lessons in your report (id + one line) — or state "no relevant lessons". An unquoted recall is
> unverifiable; `/fable-judge` checks for this line.
>
> Skill: `/experience` (capture a lesson · recall relevant lessons).

## Entries

- 2026-12-24 · #privacy · A fidelity diagnostic can quote a private number from the source even after both editions mask it. Print word positions for the affected parts and keep the original thresholds. Mechanized in `testcases/test_chapter_edit.py`, `test_private_words_stay_out_of_diagnostics`.
- 2026-12-24 · #editing · Check namesakes by context. In 007 the same diminutive addressed three people. Preserve the spoken name in book 1 and use distinct private keys for the short forms in book 2. Verify against earlier full names in the assembled text.

- 2026-12-24 · #editing · An omitted song may be sung by the speaker, quoted or played from a recording. The same editorial rule applies in all three cases. Mechanized in `testcases/test_chapter_edit.py`, `test_recorded_song_and_quoted_song`.
- 2026-12-24 · #asr · Overlapping messages read by a synthesized voice are sometimes absent from all transcripts. Compare against the audio when the speaker repeats a question or stops to listen. Observed in 003 at 02:13:55 and 02:18:29.

- 2026-12-24 · #editing · Check the number of links against the headings. Pandoc wrapped a long opening tag in 003 and the contents list silently lost a chapter section. Mechanized in `testcases/test_chapter_edit.py`, `test_long_heading_in_preview`.
- 2026-12-24 · #privacy · A word from a username can also be the title in a fictional character's name. Verify the transcript. Only the exact public phrase belongs in that form's private `public_mentions` list. Mechanized in `testcases/test_chapter_edit.py`, `test_exact_public_mention`. The public push checker has no exemptions.

- 2026-12-24 · #editing · Printed durations need case agreement too. The header of 002 used a plural after 194. Repro and mechanized check in `testcases/test_chapter_edit.py`, `test_minutes_in_header`.

### EXP-0002 · 2026-12-24 · ❌→✅ · #editing #privacy
class: guard-not-proven-against-threat
**Context:** Two extra opening braces became part of a name in both books. The same person got two pseudonyms.
**Tried / did:** Compared the private name index against the original parts and checked all parts for unmatched braces.
**Result:** The old checker missed both occurrences in 002 part 6. The new checker flagged both lines and assembly refused the malformed chapter.
**Lesson:** Validate the whole markup before assigning any names. A matching substring can conceal a malformed key.
**Repro:** `.venv/Scripts/python.exe testcases/test_chapter_edit.py`
**Trigger:** Checking or assembling edited parts.
**Not for:** Model output, where braces indicate disputed words.
mechanized: tools/check_names.py (shared by tools/check_part.py and tools/assemble.py)

### EXP-0001 · 2026-01-01 · ✅ · #example #meta
**Context:** first task after KAIF was deployed into this project (example entry — replace with real ones).
**Tried / did:** wrote the first real lesson here in the canonical format.
**Result:** ✅ — the experience log is live and greppable.
**Lesson:** capture lessons at the level of *approach* (what worked / what to avoid), not defect detail
(that lives in `bugs/`); one short entry beats a long story.   → link: (none)

### 2026-12-24 — first day of the project

- **[sources] Re-uploads hide on unrelated channels.** A general Rutube search showed 60 stream numbers, one query per number showed 88. Channels are named like "Салаты с Ежевикой", so searching by channel finds nothing. `tools/fetch_sources.py` does the per-number search.
- **[asr] A majority of models can be wrong together.** Three of four heard "удачный домик" for "дачный домик"; two of three heard "они пулемёты" for "а не пулемёты", which reverses the meaning. Never auto-replace by vote; mark every lone disagreement on a negation.
- **[gpu] Killing a uv environment's `python.exe` leaves its child alive.** `timeout` and `Popen.kill` stop the launcher, the real interpreter keeps the video memory. Use `taskkill /F /T`.
- **[gpu] Take the machine lock before the first GPU command, benchmarks included.** Without it four of our runs dropped another project's game below one frame per second.
- **[vk] `yt-dlp -f worst` on VK picked a 1.5 GB file and then hung.** `hls-270` is small and has sound; `hls_fmp4-*` variants are video only.
- **[shell] A pipe through `grep` or `tail` shows nothing when `timeout` kills the job.** Run long jobs in the background with `python -u` and read the output file.
- **[asr] GigaAM through onnx-asr gives only word starts.** Taking the next start as the end erases every pause, and 150 minutes became ten paragraphs. `tools/consensus.py` caps the word length instead.
- **[agent] A background task dies at two hours.** The recognition queue stood idle from 06:27 to 10:04 because its end was not noticed. The queue now ends by itself and must be started again while anything is left.
- **[editing] The fidelity check pays for itself.** On the first part it caught «мне три года было» written for «меня в три года, правда, брали».
- **[sources] A YouTube playlist listing without a language gives 100 items and translated titles.** With `--extractor-args "youtube:lang=ru"` and a fresh yt-dlp the same playlist gave 165 items with the original titles.
- **[sources] Sergei dates every stream himself.** He opens with «на дворе и на календаре …» and closes with the date after «да пребудет с вами благодать»; later streams also name their number. Trust that over a re-uploader's title: «№10» was #108.
- **[agent] Helpers are cheap only with one prepared file and few steps.** Three helpers spent about 950 thousand tokens on one chapter: the KAIF entry read plus some sixty small calls each. `tools/split_for_edit.py` now writes a packet with the rules, a sample and the text.
- **[privacy] A check that prints lost text also prints what was left out on purpose.** `tools/check_fidelity.py` hides the text around the mark «не приводится».
- **[privacy] The public repository gets no example taken from a private passage.** A draft of the editing guide quoted a timecode and the subject of an omitted fragment; it was caught before the commit.
