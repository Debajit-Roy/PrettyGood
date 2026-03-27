"""Twilio outbound call: play a spoken message and record the call; download MP3 locally."""

from __future__ import annotations

import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv
from requests import RequestException
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse

RECORDINGS_DIR = Path(__file__).resolve().parent / "recordings"


def _client() -> Client:
    sid = os.environ["TWILIO_ACCOUNT_SID"].strip()
    token = os.environ["TWILIO_AUTH_TOKEN"].strip()
    return Client(sid, token)


def _wait_for_call_done(client: Client, call_sid: str, timeout: float = 600) -> str:
    """Poll until call finishes; return final status."""
    t0 = time.time()
    consecutive_errors = 0
    while time.time() - t0 < timeout:
        try:
            c = client.calls(call_sid).fetch()
            consecutive_errors = 0
        except Exception:
            consecutive_errors += 1
            # Twilio API/network hiccups happen during long runs; retry instead of aborting.
            if consecutive_errors >= 8:
                raise
            time.sleep(min(2 + consecutive_errors, 10))
            continue
        if c.status in ("completed", "busy", "failed", "no-answer", "canceled"):
            return str(c.status)
        time.sleep(2)
    raise TimeoutError(f"Call {call_sid} did not end within {timeout}s")


def _wait_for_recording(client: Client, call_sid: str, timeout: float = 120):
    """Poll until at least one completed recording exists for this call."""
    t0 = time.time()
    consecutive_errors = 0
    while time.time() - t0 < timeout:
        try:
            recs = list(client.recordings.list(call_sid=call_sid, limit=10))
            consecutive_errors = 0
        except Exception:
            consecutive_errors += 1
            if consecutive_errors >= 8:
                raise
            time.sleep(min(2 + consecutive_errors, 10))
            continue
        for rec in recs:
            if str(getattr(rec, "status", "")).lower() == "completed":
                return rec
        time.sleep(3)
    raise TimeoutError(f"No completed recording appeared for call {call_sid} within {timeout}s")


def download_recording_mp3(client: Client, rec, dest: Path) -> str:
    """Download recording media to ``dest``; return the final URL used."""
    sid = os.environ["TWILIO_ACCOUNT_SID"].strip()
    token = os.environ["TWILIO_AUTH_TOKEN"].strip()
    base = str(rec.uri).replace(".json", "")
    if not base.startswith("/"):
        base = "/" + base
    candidates = [
        f"https://api.twilio.com{base}.mp3",
        f"https://api.twilio.com{base}.wav",
    ]

    last_error = None
    for _ in range(10):
        for url in candidates:
            try:
                r = requests.get(url, auth=(sid, token), timeout=120)
                if r.status_code == 404:
                    last_error = requests.HTTPError(f"404 for {url}")
                    continue
                r.raise_for_status()
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(r.content)
                return url
            except RequestException as exc:
                last_error = exc
        time.sleep(2)

    if last_error is not None:
        raise last_error
    raise RuntimeError("Failed to download recording media")


def dial_play_and_record(
    *,
    load_env: bool = True,
    message_override: str | None = None,
    call_to_override: str | None = None,
    pause_seconds_override: int | None = None,
) -> dict[str, str]:
    """
    Place outbound call (from env), play ``TTS_MESSAGE``, record full call,
    wait for hangup, fetch recording, save MP3 under ``recordings/``.

    Required env: ``TWILIO_ACCOUNT_SID``, ``TWILIO_AUTH_TOKEN``, ``TWILIO_FROM_NUMBER``,
    ``CALL_TO_NUMBER``, ``TTS_MESSAGE``. Optional: ``CALL_PAUSE_SECONDS`` (default 60).

    Returns dict with call_sid, recording_sid, recording_url, audio_path, meta_path.
    """
    if load_env:
        load_dotenv()

    to = (call_to_override or os.environ.get("CALL_TO_NUMBER", "")).strip()
    from_ = os.environ.get("TWILIO_FROM_NUMBER", "").strip()
    msg = (message_override or os.environ.get(
        "TTS_MESSAGE",
        "Hello. This is an automated test call. Please speak after the tone.",
    )).strip()
    if not to or not from_:
        raise SystemExit("Set CALL_TO_NUMBER and TWILIO_FROM_NUMBER in .env")

    try:
        pause = pause_seconds_override if pause_seconds_override is not None else int(
            os.environ.get("CALL_PAUSE_SECONDS", "60")
        )
    except ValueError:
        pause = 60
    pause = min(max(pause, 5), 600)

    twiml = VoiceResponse()
    twiml.say(msg, voice="Polly.Joanna")
    twiml.pause(length=pause)

    client = _client()
    call = client.calls.create(
        to=to,
        from_=from_,
        twiml=str(twiml),
        record=True,
        recording_channels="dual",
    )
    call_sid = str(call.sid)

    _wait_for_call_done(client, call_sid)
    rec = _wait_for_recording(client, call_sid)
    rec_sid = str(rec.sid)
    RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
    audio_path = RECORDINGS_DIR / f"{call_sid}_{rec_sid}.mp3"
    url = download_recording_mp3(client, rec, audio_path)

    meta_path = RECORDINGS_DIR / f"{call_sid}_{rec_sid}.txt"
    meta_path.write_text(
        f"call_sid={call_sid}\nrecording_sid={rec_sid}\nrecording_url={url}\naudio_path={audio_path}\n",
        encoding="utf-8",
    )

    return {
        "call_sid": call_sid,
        "recording_sid": rec_sid,
        "recording_url": url,
        "audio_path": str(audio_path),
        "meta_path": str(meta_path),
    }
