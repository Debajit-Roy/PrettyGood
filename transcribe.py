"""Transcribe audio files with OpenAI Whisper API and save .txt transcripts."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

TRANSCRIPTS_DIR = Path(__file__).resolve().parent / "transcripts"


def transcribe_to_text(audio_path: Path) -> str:
    """Return plain text from Whisper (``whisper-1``)."""
    if not os.environ.get("OPENAI_API_KEY", "").strip():
        raise SystemExit("Set OPENAI_API_KEY in .env or environment.")
    client = OpenAI()
    audio_path = Path(audio_path).expanduser().resolve()
    with audio_path.open("rb") as f:
        result = client.audio.transcriptions.create(model="whisper-1", file=f)
    return (result.text or "").strip()


def save_transcript(text: str, out_path: Path) -> Path:
    """Write UTF-8 ``text`` to ``out_path``; create parent dirs if needed."""
    out_path = Path(out_path).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text + "\n", encoding="utf-8")
    return out_path


def transcribe_file_to_txt(
    audio_path: Path,
    output_txt: Path | None = None,
    *,
    load_env: bool = True,
) -> Path:
    """
    Transcribe ``audio_path`` and save next to it as ``.txt`` unless ``output_txt`` is set.
    Default output: ``transcripts/<audio_stem>.txt`` if you prefer a folder.
    """
    if load_env:
        load_dotenv()

    audio_path = Path(audio_path).expanduser().resolve()
    if not audio_path.is_file():
        raise FileNotFoundError(audio_path)

    if output_txt is None:
        TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
        out = TRANSCRIPTS_DIR / f"{audio_path.stem}.txt"
    else:
        out = Path(output_txt).expanduser().resolve()

    text = transcribe_to_text(audio_path)
    save_transcript(text, out)
    return out
