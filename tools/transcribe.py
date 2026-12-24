"""Прослушивает трансляции одной моделью и пишет <ASR>/<модель>/<id>.json.

Модели ONNX запускаются в окружении CUDA, Whisper в основном окружении:
  F:/ai_sandbox/to-the-river/venv-cuda/Scripts/python.exe tools/transcribe.py --model gigaam|vosk|tone|parakeet [id ...]
  .venv/Scripts/python.exe tools/transcribe.py --model whisper [id ...]
Без id берёт всё из папки со звуком. Готовые файлы пропускает.
Формат: {"id", "model", "duration", "segments": [{"start", "end", "text", "words": [[слово, начало, конец, уверенность]]}]}
"""
import argparse, json, math, os, subprocess, sys, time
from pathlib import Path

import numpy as np

from paths import ASR, AUDIO

sys.stdout.reconfigure(encoding="utf-8")
SR = 16000
MAX_SPEECH_S = 24      # GigaAM рассчитан на отрезки до 25 с
MIN_SILENCE_MS = 400   # короче — вдох внутри фразы, резать по нему нельзя
SPEECH_PAD_MS = 150    # запас, чтобы не срезать края слов
ONNX = {"gigaam": "gigaam-v4-e2e-rnnt", "vosk": "alphacep/vosk-model-ru", "tone": "t-tech/t-one", "parakeet": "nemo-parakeet-tdt-0.6b-v3"}
BELOW_NORMAL = 0x4000  # работаем с пониженным приоритетом, чтобы не мешать владельцу за компьютером


def load_audio(path, filters=None):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), *(["-af", filters] if filters else []), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).copy()


def words_from_tokens(tokens, times, ends, logprobs, offset, seg_end):
    """Собирает слова из подсловных токенов: новое слово начинается с пробела или знака «▁»."""
    words, fresh = [], True
    for i, tok in enumerate(tokens):
        t = tok.replace("▁", " ")
        start = offset + float(times[i])
        end = offset + float(ends[i]) if ends is not None else None
        lp = float(logprobs[i]) if logprobs is not None else 0.0
        if t.startswith(" ") or fresh:
            words.append([t.strip(), start, end, [lp]])
        else:
            words[-1][0] += t.rstrip()
            words[-1][2] = end
            words[-1][3].append(lp)
        fresh = not t.strip() and t != ""  # отдельный пробел: следующий токен открывает слово
    words = [w for w in words if w[0]]
    for i, w in enumerate(words):
        if w[2] is None:  # модель не дала конец слова: берём начало следующего
            w[2] = words[i + 1][1] if i + 1 < len(words) else seg_end
        w[3] = round(math.exp(sum(w[3]) / len(w[3])), 3)
        w[1], w[2] = round(w[1], 2), round(w[2], 2)
    return words


def onnx_runner(name):
    import onnx_asr, onnxruntime as ort
    ort.preload_dlls(directory="")
    ort.set_default_logger_severity(3)
    asr = onnx_asr.load_model(ONNX[name], providers=["CUDAExecutionProvider", "CPUExecutionProvider"])
    vad = onnx_asr.load_vad("silero-vad", providers=["CPUExecutionProvider"])
    model = asr.with_vad(vad, max_speech_duration_s=MAX_SPEECH_S, min_silence_duration_ms=MIN_SILENCE_MS, speech_pad_ms=SPEECH_PAD_MS).with_timestamps()

    def run(audio):
        out = []
        for s in model.recognize(audio, sample_rate=SR, batch_size=8):
            words = words_from_tokens(s.tokens or [], s.timestamps or [], s.end_timestamps, s.logprobs, s.start, s.end)
            out.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text, "words": words})
        return out
    return run


def whisper_runner(_):
    # Библиотеки CUDA 12 лежат внутри окружения, Windows о них не знает.
    for d in (Path(sys.prefix) / "Lib/site-packages/nvidia").glob("*/bin"):
        os.add_dll_directory(str(d))
        os.environ["PATH"] = str(d) + os.pathsep + os.environ["PATH"]
    from faster_whisper import BatchedInferencePipeline, WhisperModel
    model = BatchedInferencePipeline(WhisperModel("large-v3", device="cuda", compute_type="float16"))

    def run(audio):
        segs, _ = model.transcribe(audio, language="ru", batch_size=8, beam_size=5, word_timestamps=True, vad_filter=True)
        return [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
                 "words": [[w.word.strip(), round(w.start, 2), round(w.end, 2), round(w.probability, 3)] for w in s.words or []]}
                for s in segs]
    return run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--model", required=True, choices=[*ONNX, "whisper"])
    ap.add_argument("--audio", type=Path, default=AUDIO, help="папка со звуком")
    ap.add_argument("--out", type=Path, default=ASR, help="папка для результата")
    ap.add_argument("--filters", help="цепочка фильтров ffmpeg, только для опытов")
    a = ap.parse_args()
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), BELOW_NORMAL)
    out_dir = a.out / a.model
    out_dir.mkdir(parents=True, exist_ok=True)
    files = [p for p in sorted(a.audio.iterdir()) if p.is_file() and (not a.ids or p.stem in a.ids) and not (out_dir / f"{p.stem}.json").exists()]
    if not files:
        print("нечего слушать")
        return
    t0 = time.time()
    run = (whisper_runner if a.model == "whisper" else onnx_runner)(a.model)
    print(f"{a.model}: модель загружена за {time.time() - t0:.0f} с", flush=True)
    for p in files:
        t0, audio = time.time(), load_audio(p, a.filters)
        segs = run(audio)
        dur, took = len(audio) / SR, time.time() - t0
        tmp = out_dir / f"{p.stem}.tmp"
        tmp.write_text(json.dumps({"id": p.stem, "model": a.model, "duration": round(dur, 1), "segments": segs}, ensure_ascii=False), encoding="utf-8")
        tmp.replace(out_dir / f"{p.stem}.json")
        print(f"{p.stem}: {dur / 60:.0f} мин за {took:.0f} с (x{dur / took:.0f}), слов {sum(len(s['words']) for s in segs)}", flush=True)


if __name__ == "__main__":
    main()
