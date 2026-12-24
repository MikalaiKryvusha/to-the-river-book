# to-the-river-book: KAIF 2.11 install report

**Delivered upstream:** https://github.com/MikalaiKryvusha/KAIF/issues/245

## 1. Chronology with numbers

- 2026-12-24, Windows 11, Node v24.15.0, Claude Code. Empty folder with one file, `GOAL,md`; renamed to `GOAL.md` before the install.
- Loader from the v2.11 release: exit 0, sha256 verified, 40 skills, agents claude-code, codex, grok-build, cline, zoo-code, language ru.
- `wire-hooks`: 16 of 16 hooks added. `wire-hooks --codex`: 18 registrations written.
- Sphere: `literature`, authored from `_template.md`, because none of the four shipped spheres fits a book.

## 2. Friction and rakes

- The owner's goal file was named `GOAL,md`. The installer does not notice near-miss names; without the rename it would have seeded an empty `GOAL.md` beside the real one. Improvement: warn when a file named like `GOAL?md` exists.
- `kaif-voice-lint check --genre doc` is refused, the accepted value is `document`. The message lists the values, so the cost was one call.
- The nine re-read-core documents are about 160 KB. Reading them took a noticeable part of a session whose own task was large.

## 3. What confused a cold agent

1. Placeholders in angle brackets live in prose blocks as well as in the listed `<REPO_URL>` style; the task names only the second kind, the first kind was found by reading.
2. The install report asks for a `/fable-judge` pass before the project has any work to judge.
3. `AGENT_GUIDE.md` asks for the full prayer before every non-trivial task; whether that includes the installation itself is not said.

## 4. Final state and judge verdict

- Hooks are observed firing in the installing session: the refresh timer, the clock and the knowledge reminder spoke on the owner's next message. The Codex hooks were not observed.
- A `/fable-judge` pass over the install was not run. The state above rests on the commands' output.
