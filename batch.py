"""Batch runners for one-way and two-way scenario calls + transcription."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from call import dial_play_and_record
from conversation_call import dial_conversation_play_and_record
from scenarios import SCENARIOS
from transcribe import transcribe_file_to_txt


def _manifest_recording_url(url: str) -> str:
    """Do not put Twilio API URLs in committed CSVs — GitHub flags Account SID in the path."""
    return "REDACTED_FOR_GITHUB_PUSH_PROTECTION" if (url or "").strip() else ""


def _concise_opening(text: str, max_chars: int = 180) -> str:
    """Keep scenario opening short while preserving intent."""
    clean = " ".join((text or "").split()).strip()
    if len(clean) <= max_chars:
        return clean
    # Prefer sentence boundary when possible.
    cut = clean.rfind(".", 0, max_chars)
    if cut >= 60:
        return clean[: cut + 1]
    return clean[:max_chars].rstrip(" ,;:") + "..."


def run_batch_calls(
    *,
    count: int = 10,
    transcribe: bool = True,
) -> Path:
    """
    Run multiple scenario calls and optionally transcribe each recording.

    Returns path to a CSV manifest with one row per call.
    """
    if count < 1:
        raise ValueError("count must be >= 1")

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    manifest = Path("transcripts") / f"batch-{ts}.csv"
    manifest.parent.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, str]] = []
    for i in range(count):
        scenario = SCENARIOS[i % len(SCENARIOS)]
        result = dial_play_and_record(
            load_env=False,
            message_override=scenario.prompt,
        )
        row = {
            "index": str(i + 1),
            "scenario": scenario.name,
            "call_sid": result["call_sid"],
            "recording_sid": result["recording_sid"],
            "recording_url": _manifest_recording_url(result["recording_url"]),
            "audio_path": result["audio_path"],
            "meta_path": result["meta_path"],
            "transcript_path": "",
        }

        if transcribe:
            txt_path = transcribe_file_to_txt(
                Path(result["audio_path"]),
                load_env=False,
            )
            row["transcript_path"] = str(txt_path)

        rows.append(row)
        print(f"[{i + 1}/{count}] done: {scenario.name} -> {row['call_sid']}")

    with manifest.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "index",
                "scenario",
                "call_sid",
                "recording_sid",
                "recording_url",
                "audio_path",
                "meta_path",
                "transcript_path",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    return manifest


def run_batch_conversation_calls(
    *,
    count: int = 10,
    transcribe: bool = True,
) -> Path:
    """
    Run multiple two-way conversation calls and optionally transcribe each recording.

    Requires the conversation webhook server to be running and reachable via PUBLIC_WEBHOOK_URL.
    Returns path to a CSV manifest with one row per call.
    """
    if count < 1:
        raise ValueError("count must be >= 1")

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    manifest = Path("transcripts") / f"batch-conversation-{ts}.csv"
    manifest.parent.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, str]] = []
    for i in range(count):
        scenario = SCENARIOS[i % len(SCENARIOS)]
        row = {
            "index": str(i + 1),
            "scenario": scenario.name,
            "call_sid": "",
            "recording_sid": "",
            "recording_url": "",
            "audio_path": "",
            "meta_path": "",
            "session_id": "",
            "transcript_path": "",
            "error": "",
        }
        try:
            result = dial_conversation_play_and_record(
                load_env=False,
                opening_override=_concise_opening(scenario.prompt),
            )
            row.update(
                {
                    "call_sid": result["call_sid"],
                    "recording_sid": result["recording_sid"],
                    "recording_url": _manifest_recording_url(result["recording_url"]),
                    "audio_path": result["audio_path"],
                    "meta_path": result["meta_path"],
                    "session_id": result.get("session_id", ""),
                }
            )

            if transcribe:
                txt_path = transcribe_file_to_txt(
                    Path(result["audio_path"]),
                    load_env=False,
                )
                row["transcript_path"] = str(txt_path)

            print(f"[{i + 1}/{count}] done(two-way): {scenario.name} -> {row['call_sid']}")
        except Exception as exc:
            row["error"] = f"{type(exc).__name__}: {exc}"
            print(f"[{i + 1}/{count}] failed(two-way): {scenario.name} -> {row['error']}")

        rows.append(row)

    with manifest.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "index",
                "scenario",
                "call_sid",
                "recording_sid",
                "recording_url",
                "audio_path",
                "meta_path",
                "session_id",
                "transcript_path",
                "error",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    return manifest

