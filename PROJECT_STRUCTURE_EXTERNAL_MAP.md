# to-the-river-book — External structure map

> Where things live. The logic is in `PROJECT_ARCHITECTURE_INTERNAL_MAP.md`. Living reference, never DONE-tagged.

| Path | What it is | Comes from |
|---|---|---|
| `GOAL.md` | the owner's vision | the owner |
| `README.md` | the public page | written in the owner's voice |
| `HOUSE_RULES.md` | standing rules, systems, machine facts, commands | |
| `plans/01_EPIC_book.md` | the epic: layers, phases, acceptance criteria | `GOAL.md` |
| `researches/01_sources_and_asr_recon.md` | where the streams are, which ASR models | |
| `data/catalog/` | `streams.json` for scripts, `streams.md` for people | `tools/build_catalog.py` |
| `F:/ai_sandbox/to-the-river/` | the private repository `to-the-river-archive`: audio (Releases), raw ASR output, benchmarks, CUDA environment; paths in `tools/paths.py` | `tools/download_audio.py`, `tools/transcribe.py` |
| `data/tmp/` | scratch and raw source listings; local only | `tools/fetch_sources.py` |
| `tools/` | project scripts | |
| `book/EDITING_GUIDE.md` | how an editor turns a checked transcript into books 1 and 2 | owner's rules in `HOUSE_RULES.md` |
| `F:/ai_sandbox/to-the-river/consensus`, `edit`, `book`, `names.json` | checked transcripts, parts in work, assembled chapters, viewers' names; private | `tools/consensus.py`, `split_for_edit.py`, `assemble.py` |
| `ideas-map/`, `voice/` | created by phases 5-7, absent until then | previous layer |
| `.kaif/`, `.claude/`, `.agents/`, `.grok/`, `.cline/`, `.roo/` | KAIF and its mirrors; edit only `.kaif/skills-canonical/` | KAIF 2.11 |

Entry points: `STATUS.md`, then `plans/01_EPIC_book.md`, then `HOUSE_RULES.md`.
`data/catalog/*` is generated: change the script, not the files.
