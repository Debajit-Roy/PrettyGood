#!/usr/bin/env python3
"""CLI for one-way/two-way calls, transcription, batch runs, and bug analysis."""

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


def cmd_batch_conversation(count: int, no_transcribe: bool) -> None:
    from batch import run_batch_conversation_calls

    manifest = run_batch_conversation_calls(
        count=count,
        transcribe=not no_transcribe,
    )
    print(f"Two-way batch manifest: {manifest}")


def cmd_serve_conversation(host: str, port: int) -> None:
    import uvicorn

    uvicorn.run("conversation_server:app", host=host, port=port, reload=False)


def cmd_dial_conversation() -> None:
    from conversation_call import dial_conversation_play_and_record

    result = dial_conversation_play_and_record(load_env=False)
    print("Conversation call finished.")
    for k, v in result.items():
        print(f"  {k}: {v}")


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
    load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env", override=True)
    parser = argparse.ArgumentParser(description="Voice bot: Twilio dial + Whisper transcript")
    sub = parser.add_subparsers(dest="command", required=True)

    p_dial = sub.add_parser("dial", help="Outbound call, TTS, record, save MP3 + meta under recordings/")
    p_dial.set_defaults(func=lambda _: cmd_dial())

    p_serve = sub.add_parser(
        "serve-conversation",
        help="Run FastAPI webhooks for multi-turn Say+Gather (needs PUBLIC_WEBHOOK_URL + ngrok)",
    )
    p_serve.add_argument("--host", default="0.0.0.0", help="Bind address")
    p_serve.add_argument("--port", type=int, default=8000, help="Port")
    p_serve.set_defaults(func=lambda a: cmd_serve_conversation(a.host, a.port))

    p_dc = sub.add_parser(
        "dial-conversation",
        help="Outbound call using serve-conversation webhooks (bot talks with agent at CALL_TO_NUMBER)",
    )
    p_dc.set_defaults(func=lambda _: cmd_dial_conversation())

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

    p_batch_conv = sub.add_parser(
        "batch-conversation",
        help="Run multiple two-way conversation calls and transcribe (requires serve-conversation + ngrok)",
    )
    p_batch_conv.add_argument("--count", type=int, default=10, help="How many conversation calls to place")
    p_batch_conv.add_argument(
        "--no-transcribe",
        action="store_true",
        help="Skip Whisper transcription during two-way batch run",
    )
    p_batch_conv.set_defaults(func=lambda a: cmd_batch_conversation(a.count, a.no_transcribe))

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
