# Research 01 — Where the streams are and which ASR models to use

> **Created:** 2026-12-24 · **Parent:** `GOAL.md` items 1–3 · **Status:** sources surveyed, models chosen; accuracy on Sergei's voice is being measured (section 5) · **Outbound:** the missing streams, rights → `interviews/interview_001_archive_and_rights.md`

## 1. Sources of the stream cycle

Observed 2026-12-24 with yt-dlp 2026.03.17, the Rutube public API and the public Telegram preview.

| Source | Owner | What is there | State |
|---|---|---|---|
| YouTube `UCe8q01Jza4ZFQFTaLyyN4wg` | Sergei, main channel | 519 videos, 146.7 h. Playlist "Прямые Трансляции. Архив Стримов." holds one stream, #207. Stream #105 part 1 (25 min) is a separate video. Playlist "Лучшие моменты со стрима": 100 clips, 20.1 h | public |
| YouTube `UCd4hGh5DAridP3bvhIVa3yg` | Sergei, old channel | 479 videos, 163.5 h: walks, training, monologues. No stream recordings found by title | public |
| YouTube `UC3tJSXKzLhKX_-EJOaTHxnQ` | "Фрагменты видео" | 126 clips, 8.7 h. Ownership not verified | public |
| Telegram `serzh_dur_dachnik` | Sergei | "Стрим начался" posts with dates and YouTube ids, 2021-02-06 … 2023-07-14 | posts public; of 55 ids checked 53 are private, 2 gave a bot check and were not resolved |
| VK `club243212096` | Sergei (linked from his Telegram) | Post 653, 2026-12-20: the whole stream archive will be gradually republished in VK and on YouTube. #207 is up | the community listing is not readable by yt-dlp; single videos are |
| Rutube `48375845` | not official (`is_official: false`; file names carry get-save.com) | 72 uploads, 60 numbers | public, 240p-480p |
| Rutube, dozens of unrelated channels ("Салаты с Ежевикой", "Мрачные горы") | re-uploaders | about 30 more numbers, many with the original YouTube descriptions | public; found only by searching each number separately |
| VK `club182789325` | a mirror of YouTube videos, uploader "Youtube" | #209 found, the listing is not readable | single videos public |

Catalog: `data/catalog/streams.md`, built by `tools/build_catalog.py` from `tools/fetch_sources.py`.
Available: 92 recordings, 90 distinct numbers, 246.9 h. The highest number seen is 211, so 121 numbers have no recording we can reach.
The numbering is taken from titles. Whether every number from 1 to 211 was really aired is not verified.
Not found: torrents (web search), archive.org (its search returned errors on 2026-12-24, so this is unknown, not absent). Wayback Machine copies of the closed YouTube videos are being checked slowly because of rate limits.

Dates: #1 is 2018-12-18 by its own description. Telegram has 52 "Стрим начался" posts from 2021-02-06 to 2022-02-22; counted in order from #160 they agree with every independent anchor (#166, #179, #189, #200 by YouTube id, #207 and #211 by date), so #160-#211 are dated. #80 carries its date in the title. The rest are dated by `tools/date_streams.py`: Sergei names the date at the start and at the end of every stream.

YouTube started answering "confirm you're not a bot" after about 60 metadata requests. Keep YouTube requests few and spaced. Browser cookies are not used without the owner's word.

## 2. ASR models

Requirement (`GOAL.md` item 3): several models listen independently, then the text is restored from their agreement.
Independence matters more than the count: models from one family repeat each other's errors.

Candidates run on Sergei's own voice, the choice is made by measurement (section 5): GigaAM-v4 (Sber), Whisper large-v3 (OpenAI), Vosk 0.54 (Alpha Cephei), T-one (T-Tech), Parakeet TDT v3 (NVIDIA). Rejected: Cohere Transcribe 2.0, Russian is not among its 14 languages. Reserve for songs: Qwen3-ASR 1.7B, its card has a singing benchmark.

Independent test by MWS AI (October 2026, 12 000 recordings, 38 h, reported by RIA Novosti and reprinted by finance.mail.ru): mean WER GigaAM 7.4 %, Parakeet 15.8 %, Nemotron 25.5 %; on noisy recordings GigaAM 18 %, Parakeet 33 %, Whisper 62 %; Vosk took second place. The model versions are not named in the reprint.

WER on Russian from the GigaAM-v4 card (Sber's own measurement):

| Set | GigaAM-v4 RNN-T | Whisper large-v3 | Parakeet Ultra | Qwen3-ASR 1.7B |
|---|---|---|---|---|
| Natural Speech | 8.32 | 16.22 | 13.99 | 17.53 |
| Disordered Speech | 12.88 | 33.69 | 32.13 | 44.29 |
| Average of 9 sets | 5.99 | 16.01 | 12.84 | 19.20 |

The card measures Parakeet Ultra; we run Parakeet TDT v3, for which this table has no number. In the table header the first two rows are in-house sets of Sber.

FORK: options <one best model | several independent models with voting | cloud API> · price of error <wrong words put into Sergei's mouth in all books> · consulted <GOAL.md item 3 asks for several models; GigaAM-v4 card; MWS AI test>. Taken: several local models.

## 3. Runtime

RTX 5070 Ti, 16 GB. `onnx-asr` 0.13 runs GigaAM-v4 and Parakeet with built-in VAD for long audio, so pyannote and its gated weights are not needed. `faster-whisper` runs Whisper. ONNX models run on CUDA in a separate environment on F, because `onnxruntime-gpu` and the plain `onnxruntime` pulled by `faster-whisper` cannot share one. TensorRT RTX was tried first: GigaAM failed in `setInputShape` for the input `length` and fell back to the CPU.

## 4. What is not known yet

- Real accuracy on Sergei's voice, wind, guitar and singing.
- Whether question reading can be told from his own speech by text alone. There is one speaker, so diarization does not help.
- Real dates of the streams.

## 5. Preprocessing and the model test on Sergei's voice

Question of the owner: does the raw audio need processing before recognition? Two 2025-2026 preprints (arXiv 2512.17562, 2603.04710) report that denoising raised WER for Whisper and Parakeet in every condition they tested; older work (arXiv 2410.16712) is mixed. So the default is raw audio, and processing is adopted only if our own test shows a gain.

First run, 10 minutes of #50, raw audio: GigaAM-v4 1288 words, Whisper 1282, 1199 words agree (93.1 %).

Agreement between models, words per 100, raw audio (`tools/compare.py`):

| Sample | GigaAM~Vosk | GigaAM~Whisper | GigaAM~T-one | Vosk~Whisper |
|---|---|---|---|---|
| #50, 10 min | 94.5 | 94.2 | 91.9 | 91.5 |
| #1, 3 min | 87.8 | 89.6 | 87.3 | 84.1 |
| #80, 3 min | 91.8 | 91.6 | 84.7 | 86.7 |

GigaAM agrees with each of the others more than they agree with one another, so it is the base. T-one agrees least and is dropped. Parakeet did not load (ONNX Runtime refused its external weights in the Hugging Face cache) and was not pursued. Chosen: GigaAM-v4, Vosk, Whisper large-v3.

Denoising (`afftdn`), agreement GigaAM~T-one, raw → denoised: #1 87.3 → 88.6, #80 84.7 → 87.4, #209 85.2 → 85.2, #50 91.9 → 91.1. Mixed and small on short samples, so recognition runs on raw audio; to be repeated on longer ones. Agreement is an indirect measure: there is no reference transcript yet.
