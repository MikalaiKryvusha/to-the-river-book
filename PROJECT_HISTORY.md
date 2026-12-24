# to-the-river-book — Project History (the chronicle)

> The APPEND-ONLY chronicle of how this project lived and grew: closed sessions, shipped phases,
> releases, big decisions in the order they happened. This is where `STATUS.md` sheds its past —
> STATUS stays a short live summary of NOW; everything finished moves HERE (the "bonsai trim" step
> of `/end-chat-soft`).
>
> **Not required reading.** This file is NOT part of `/resume`'s canon set and not in the
> before-every-task minimum — open it only when you actually need the archaeology: how a decision
> came to be, what an old phase contained, when something shipped.
>
> **Chronicle rules (ADR discipline):**
> - **Append-only, newest on top.** A recorded entry is never edited to say something else —
>   history that can be rewritten is not history. Corrections come as NEW entries that reference
>   and supersede the old one.
> - An entry moves here VERBATIM from `STATUS.md` when its work closes — move, don't rewrite;
>   the entry already carries its dates, counters and file pointers.
> - Entries mention versions and dates freely — a chronicle legitimately speaks of old versions,
>   and the update machinery's stale-claims scan knows to leave this file alone.
> - When the file grows unwieldy, split by era: keep the newest era here, move older ones to
>   `PROJECT_HISTORY_<era>.md` files, and leave a one-line index at the top of this file
>   (the pattern large changelogs use).
>
> Living document — never DONE-tagged.

---

## Entries (newest first)

### 2026-12-24 — Главы 003–007 и приватный оригинал

В приватный архив отправлены обе версии глав 003–007. В книге 1 восстановлены исходные имена и ники, включая главы 001–003. В книге 2 сохранены псевдонимы. В начале 007 звучит «30 декабря 2018», в конце «30 декабря 2019». Обе даты проверены по звуку на 00:01:22 и 02:52:07. В каталоге верна первая. Оговорка сохранена в обеих книгах, в первой добавлено пояснение.

Расход помощников 002 и 003 сопоставлен по журналам. Сумма максимальных размеров контекста снизилась с 866 818 до 278 270 токенов (−68 %). По всем запросам с повторными чтениями из кэша снижение составило 33 %. Модели разные, отдельно оценить эффект правила 13 нельзя. Подробности в `testcases/reports/2026-12-24_003.md`.

### 2026-12-24 — Старт проекта и первая глава
- Развёрнут KAIF 2.11, созданы публичный репозиторий `to-the-river-book` и приватный `to-the-river-archive`.
- Найдены записи 90 трансляций из 211: официальных две, остальные на десятках чужих каналов Rutube и в зеркале VK. Скачана 91 запись, 246 часов.
- Выбраны слушатели: GigaAM-v4, Vosk, Whisper large-v3. T-one сходился с остальными хуже всех, Parakeet не загрузился. Шумоподавление на коротких отрывках пользы не показало.
- Построен путь от звука до главы: сверка, пакеты редактора, проверки полноты, мата и имён, сборка, страница для чтения.
- Глава трансляции 001 собрана в обеих книгах и принята Николаем.
- Запись «Ключ от всех дверей» опознана как трансляция 108 от 26 ноября 2019 года: номер и дату Сергей называет сам.
