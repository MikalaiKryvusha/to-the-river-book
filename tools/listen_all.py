"""Прослушивает всё скачанное выбранными моделями, по одной задаче на видеокарте.

Видеокарту делят несколько проектов, поэтому каждая порция берёт общий замок машины и отпускает его после работы.
Повторяет круг, пока появляются новые записи, и останавливается, когда каталог закончен или загрузка встала.
Запуск: python tools/listen_all.py
"""
import json, subprocess, sys, time

from paths import ASR, AUDIO, CATALOG, ROOT, STORE

sys.stdout.reconfigure(encoding="utf-8")
CUDA_PY = STORE / "venv-cuda/Scripts/python.exe"
MAIN_PY = ROOT / ".venv/Scripts/python.exe"
LOCK = ["node", "D:/work/ai_sandbox/_tools/machine-lock.mjs"]
WHO = "to-the-river"
# Модель, её Python и осторожная скорость (секунд звука за секунду работы) для расчёта времени под замком.
MODELS = [("gigaam", CUDA_PY, 25), ("vosk", CUDA_PY, 18), ("whisper", MAIN_PY, 14)]
PORTION_S = 6 * 3600   # звука в одной порции: примерно до получаса работы
SPARE_MIN = 5          # запас на загрузку модели
WAIT_S = 60            # как часто проверяем занятый замок и новые записи
GIVE_WAY_S = 20        # пауза между порциями, чтобы замок мог взять другой проект
IDLE_LIMIT_S = 3600    # столько ждём новых записей, прежде чем закончить
SESSION_MIN = 112      # фоновая задача агента живёт до двух часов: заканчиваем сами, чтобы порцию не оборвали на середине


def lock(action, *args):
    return subprocess.run([*LOCK, action, "--who", WHO, *args], capture_output=True).returncode == 0


def main():
    streams = {s["id"]: s["duration"] for s in json.loads(CATALOG.read_text(encoding="utf-8"))["streams"]}
    done = lambda m, i: (ASR / m / f"{i}.json").exists()
    idle, failed, started = 0, set(), time.time()
    while True:
        work = None
        ready = [p.stem for p in sorted(AUDIO.iterdir()) if p.is_file()]
        for model, py, speed in MODELS:
            todo, total = [], 0
            for i in ready:
                if done(model, i) or (model, i) in failed:
                    continue
                if todo and total + streams.get(i, 0) > PORTION_S:
                    break
                todo.append(i)
                total += streams.get(i, 0)
            # Вперёд идёт модель, которая отстала сильнее: так первые трансляции скорее пройдут всех слушателей.
            if todo and (work is None or todo[0] < work[1][0]):
                work = (model, todo, py, int(total / speed / 60) + SPARE_MIN)
        if work is None:
            if all(done(m, i) or (m, i) in failed for m, _, _ in MODELS for i in streams) or idle >= IDLE_LIMIT_S:
                break
            idle += WAIT_S
            time.sleep(WAIT_S)
            continue
        idle, (model, todo, py, minutes) = 0, work
        if (time.time() - started) / 60 + minutes > SESSION_MIN:
            print("время вышло, осталось прослушать:", {m: sum(not done(m, i) for i in ready) for m, _, _ in MODELS}, flush=True)
            return
        if not lock("take", "--what", f"speech recognition, {model}, {len(todo)} files", "--minutes", str(minutes)):
            time.sleep(WAIT_S)
            continue
        proc = subprocess.Popen([str(py), "-u", str(ROOT / "tools/transcribe.py"), "--model", model, *todo])
        try:
            proc.wait(timeout=minutes * 60)
        except subprocess.TimeoutExpired:
            # Python окружения запускает дочерний процесс, поэтому останавливаем всё дерево, иначе он займёт видеопамять.
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
            print(f"{model}: порция не уложилась в {minutes} мин, продолжу следующей", flush=True)
        finally:
            lock("release")
        if not any(done(model, i) for i in todo):
            failed |= {(model, i) for i in todo}
        time.sleep(GIVE_WAY_S)
    print("закончено; не удалось:", sorted(failed) or "нет", flush=True)


if __name__ == "__main__":
    main()
