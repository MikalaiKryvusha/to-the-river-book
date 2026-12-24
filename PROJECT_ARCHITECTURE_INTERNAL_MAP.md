# to-the-river-book — Internal architecture map

> How the project thinks. File placement is in `PROJECT_STRUCTURE_EXTERNAL_MAP.md`. Living reference, never DONE-tagged.

```
audio -> three ASR transcripts -> consensus -> book 1 -> book 2
                                                 |-> thought cards + Sergei's voice portrait -> book 3 -> book 4
```

| Abstraction | Essence |
|---|---|
| Stream | one broadcast, id `080` or `026-1`; a recording may have duplicates on other sites |
| Transcript | words with timecodes from one model |
| Consensus | one text restored from three transcripts, disputed places marked |
| Address | `080@01:12:40`, the link from any thought to its recording |
| Thought card | one idea of Sergei with all its addresses |
| Voice portrait | the measured features of Sergei's speech with quotes and addresses |

## Invariants

1. A layer is made only from the previous one. An error is fixed in the lowest layer where it appears, then the layers above are updated.
2. Every thought in books 2-4 has an address. No address means the thought is removed or found.
3. The models listen independently: no model sees another model's text.
4. Viewers' words and Sergei's words are never mixed: a question read aloud is marked as a question.
5. Both sets of edited parts contain original-name marks. Book 1 resolves the original name and stays in the private archive. Book 2 resolves the pseudonym. The shared reading preview includes book 1 and stays private.
