#!/usr/bin/env python3
"""Minimal CLI: place a Twilio call + recording, or transcribe an audio file."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from dotenv import load_dotenv


def cmd_dial() -> None:
    from call import dial_play_and_record

    result = dial_play_and_record(load_env=False)
    print("Call finished.")
    for k, v in result.items():
        print(f"  {k}: {v}")


def cmd_transcribe(audio: Path, out: Path | None) -> None:
    from transcribe import transcribe_file_to_txt

    path = transcribe_file_to_txt(audio, output_txt=out, load_env=False)
    print(f"Transcript: {path}")


def cmd_batch(count: int, no_transcribe: bool) -> None:
    from batch import run_batch_calls

    manifest = run_batch_calls(
        count=count,
        transcribe=not no_transcribe,
    )
    print(f"Batch manifest: {manifest}")


def cmd_analyze(manifest: Path, output: Path, model: str, max_calls: int | None) -> None:
    from bug_analysis import analyze_manifest_to_markdown

    report = analyze_manifest_to_markdown(
        manifest,
        output_md=output,
        model=model,
        max_calls=max_calls,
    )
    print(f"LLM bug report: {report}")


def main() -> None:
    # Ensure .env values win over any stale exported shell variables.
    load_dotenv(override=True)
    parser = argparse.ArgumentParser(description="Voice bot: Twilio dial + Whisper transcript")
    sub = parser.add_subparsers(dest="command", required=True)

    p_dial = sub.add_parser("dial", help="Outbound call, TTS, record, save MP3 + meta under recordings/")
    p_dial.set_defaults(func=lambda _: cmd_dial())

    p_tr = sub.add_parser("transcribe", help="Whisper: audio file -> transcripts/*.txt")
    p_tr.add_argument("audio", type=Path, help="Path to mp3/wav/m4a")
    p_tr.add_argument("-o", "--output", type=Path, default=None, help="Output .txt path")
    p_tr.set_defaults(func=lambda a: cmd_transcribe(a.audio, a.output))

    p_batch = sub.add_parser("batch", help="Run multiple scenario calls (default 10) and transcribe")
    p_batch.add_argument("--count", type=int, default=10, help="How many calls to place")
    p_batch.add_argument(
        "--no-transcribe",
        action="store_true",
        help="Skip Whisper transcription during batch run",
    )
    p_batch.set_defaults(func=lambda a: cmd_batch(a.count, a.no_transcribe))

    p_an = sub.add_parser("analyze", help="Run GPT-4.1 bug analysis on transcript manifest")
    p_an.add_argument(
        "--manifest",
        type=Path,
        required=True,
        help="Path to batch manifest CSV in transcripts/",
    )
    p_an.add_argument(
        "--output",
        type=Path,
        default=Path("BUG_REPORT_LLM.md"),
        help="Output markdown bug report path",
    )
    p_an.add_argument(
        "--model",
        default="gpt-4.1",
        help="OpenAI model for analysis (default: gpt-4.1)",
    )
    p_an.add_argument(
        "--max-calls",
        type=int,
        default=None,
        help="Optional limit of calls to analyze from manifest",
    )
    p_an.set_defaults(func=lambda a: cmd_analyze(a.manifest, a.output, a.model, a.max_calls))

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
