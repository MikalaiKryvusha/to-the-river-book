"""Где лежат тяжёлые данные. Диск F выбран владельцем 2026-12-24; в git эти папки не попадают."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STORE = Path("F:/ai_sandbox/to-the-river")
AUDIO, ASR, DOWNLOAD = STORE / "audio", STORE / "asr", STORE / "download"
CATALOG = ROOT / "data/catalog/streams.json"
RAW = ROOT / "data/tmp"
