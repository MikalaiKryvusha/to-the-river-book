# Sphere: literature (books made from a living person's speech)

> Authored for this project from `_template.md`. Read before gathering evidence; `/fable-judge` hunts by the fraud table below.

## Thesis intro

The material is recorded speech of a real person. The work moves through layers: audio → transcript → edited conspectus → book in the author's voice → short version. Each layer adds craft and must not add thoughts the person did not say. The owner decides on vision, title, rights and taste; the agent transcribes, edits, writes and checks.

## KAIF entity mapping

| KAIF base | In this sphere |
|---|---|
| `bugs/` | a misheard word, a lost passage, an invented thought, a wrong attribution, machine-sounding prose |
| release | a published edition of a book in all formats |
| build | assembling fb2, epub, pdf, md, txt from the markdown source |
| test / verify | listening to the audio at the cited timecode; reading the page as a reader; validating the file in a reader |
| `plans/` | phases by layer, batches by stream |
| interview | title, structure of the main book, tone samples, rights, what to leave out |

## Key terms

- **Stream** — one live broadcast, identified by its number (`080`, `026-1`).
- **Address** — stream id plus timecode, `080@01:12:40`. Every quote and every thought is traced by it.
- **Consensus** — the text restored from several ASR models.
- **Disputed place** — a word on which the models disagree and the context does not settle it.
- **Thought card** — one idea of Sergei with its addresses, the raw material of book 3.

## Minimum evidence set (binding)

1. The transcript passage at the address, read in full with its surroundings.
2. The audio at that address when the place is disputed or the thought is load-bearing.
3. For a rule of Russian: a reference source opened now (gramota.ru or an academic handbook), never recalled.

## Authority order

Sergei's own word > the owner's word > the audio > the consensus transcript > one model's transcript > the agent's guess. The classic conflict is a beautiful sentence against what was really said: what was said wins.

## Verification by observation

- A transcript is checked by listening to random places, with the error count written down.
- A page of book 3 is checked by opening its addresses: each thought is found in the transcript.
- Prose is checked by a clean reader who has not seen the draft's rationale.
- A book file is checked by opening it, not by the exit code of the converter.

## Outward write channels → retraction command

| Channel | Correction |
|---|---|
| GitHub repository | a fixing commit; the history keeps the old text |
| GitHub release | `gh release upload --clobber`, then a line in the notes |
| Files already downloaded by readers | not retractable; a new edition number |

## Fraud table

| Fraud | Symptom |
|---|---|
| Invented wisdom | a thought in books 2–4 with no address, or whose address says something else |
| Smoothed meaning | a sharp or awkward statement turned into a neutral one without a note |
| Fake quote | words in quotation marks that differ from the transcript |
| Silent gap | an unintelligible or missing passage not marked in book 1 |
| Machine prose | triads, "не просто X, а Y", empty summaries, even rhythm of short sentences |
| Diagnosis in the comments | an editor's comment that judges Sergei's state where it must describe the situation |
| Voice without a corpus | a "portrait of the owner's style" or a re-voiced text whose rules carry no verbatim owner quotes with addresses — style derived from memory of the owner instead of their texts (`/owner-voice`) |

## Done, by example

"Chapter 4 is done" means: every thought has an address that was opened, a clean reader found no machine prose, the owner has read it. Not: "the chapter is written".

## Owner's voice

Two voices live here. The repository pages are written in the owner's voice (`AUTHOR_STYLOMETRY.md`, local only). Books 3 and 4 are written in Sergei's voice; its portrait is built from the transcripts with addresses and lives in `voice/SERGEI_VOICE.md`.

## Adaptation notes

The harness is a set of scripts: error counts between models, address checks, linters for machine prose, book validators. Taste belongs to the owner: tone is chosen from samples on Sergei's real material.
