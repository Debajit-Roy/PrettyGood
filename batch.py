"""Batch runner for multiple scenario calls + auto-transcription."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from call import dial_play_and_record
from scenarios import SCENARIOS
from transcribe import transcribe_file_to_txt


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
            "recording_url": result["recording_url"],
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

