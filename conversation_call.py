"""Outbound call that uses PUBLIC_WEBHOOK_URL + conversation_server (Say + Gather loop)."""

from __future__ import annotations

import json
import os
import random
import uuid
from pathlib import Path

from dotenv import load_dotenv

from call import RECORDINGS_DIR, _client, _wait_for_call_done, _wait_for_recording, download_recording_mp3

SESSION_DIR = Path(__file__).resolve().parent / "sessions"
FIRST_NAMES = [
    "Alex",
    "Jordan",
    "Taylor",
    "Casey",
    "Morgan",
    "Riley",
    "Sam",
    "Avery",
]
LAST_NAMES = [
    "Johnson",
    "Patel",
    "Nguyen",
    "Garcia",
    "Kim",
    "Brown",
    "Davis",
    "Wilson",
]
DOBS = [
    "March 15, 1990",
    "July 2, 1987",
    "November 23, 1994",
    "January 9, 1982",
    "May 30, 1996",
    "September 14, 1989",
]
PERSONALITIES = [
    "calm and concise",
    "slightly anxious but polite",
    "friendly and chatty",
    "direct and time-conscious",
]
PREFERENCES = [
    "prefers afternoon appointments",
    "prefers earliest available morning slot",
    "prefers weekdays only",
    "needs a location with easy parking",
]
CONSTRAINTS = [
    "has work meetings on Fridays",
    "cannot attend on Tuesdays",
    "needs virtual option if available",
    "wants confirmation by SMS",
]


def _build_patient_profile() -> dict[str, str]:
    rng = random.SystemRandom()
    first = rng.choice(FIRST_NAMES)
    last = rng.choice(LAST_NAMES)
    return {
        "name": f"{first} {last}",
        "dob": rng.choice(DOBS),
        "personality": rng.choice(PERSONALITIES),
        "preference": rng.choice(PREFERENCES),
        "constraint": rng.choice(CONSTRAINTS),
    }


def dial_conversation_play_and_record(
    *,
    load_env: bool = True,
    opening_override: str | None = None,
    max_turns: int | None = None,
) -> dict[str, str]:
    """
    Call ``CALL_TO_NUMBER`` with TwiML served from ``PUBLIC_WEBHOOK_URL`` so the bot can
    speak, listen to the agent (Gather), and reply in a loop. Requires ``conversation_server``
    running and reachable (e.g. ngrok). Full call is recorded like ``dial_play_and_record``.
    """
    if load_env:
        load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env", override=True)

    to = os.environ.get("CALL_TO_NUMBER", "").strip()
    from_ = os.environ.get("TWILIO_FROM_NUMBER", "").strip()
    public = os.environ.get("PUBLIC_WEBHOOK_URL", "").strip().rstrip("/")
    if not to or not from_:
        raise SystemExit("Set CALL_TO_NUMBER and TWILIO_FROM_NUMBER in .env")
    if not public:
        raise SystemExit(
            "Set PUBLIC_WEBHOOK_URL to your public HTTPS base URL (e.g. https://abc.ngrok-free.app). "
            "Run: uvicorn conversation_server:app --host 0.0.0.0 --port 8000"
        )

    opening = (opening_override or os.environ.get("TTS_MESSAGE", "")).strip()
    if not opening:
        raise SystemExit("Set TTS_MESSAGE in .env (opening line) or use opening_override")

    mt = max_turns if max_turns is not None else int(os.environ.get("CONVERSATION_MAX_TURNS", str(5)))
    try:
        call_time_limit = int(os.environ.get("CONVERSATION_CALL_TIME_LIMIT", "120"))
    except ValueError:
        call_time_limit = 120
    call_time_limit = min(max(call_time_limit, 30), 14400)
    session_id = str(uuid.uuid4())
    profile = _build_patient_profile()
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    (SESSION_DIR / f"{session_id}.json").write_text(
        json.dumps({"opening": opening, "turns": [], "max_turns": mt, "profile": profile}),
        encoding="utf-8",
    )

    client = _client()
    url = f"{public}/voice/start?session={session_id}"
    call = client.calls.create(
        to=to,
        from_=from_,
        url=url,
        method="POST",
        record=True,
        recording_channels="dual",
        time_limit=call_time_limit,
    )
    call_sid = str(call.sid)

    _wait_for_call_done(client, call_sid)
    rec = _wait_for_recording(client, call_sid)
    rec_sid = str(rec.sid)
    RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
    audio_path = RECORDINGS_DIR / f"{call_sid}_{rec_sid}.mp3"
    media_url = download_recording_mp3(client, rec, audio_path)

    meta_path = RECORDINGS_DIR / f"{call_sid}_{rec_sid}.txt"
    meta_path.write_text(
        f"call_sid={call_sid}\nrecording_sid={rec_sid}\nrecording_url={media_url}\naudio_path={audio_path}\n"
        f"session_id={session_id}\npatient_name={profile['name']}\npatient_dob={profile['dob']}\n",
        encoding="utf-8",
    )

    return {
        "call_sid": call_sid,
        "recording_sid": rec_sid,
        "recording_url": media_url,
        "audio_path": str(audio_path),
        "meta_path": str(meta_path),
        "session_id": session_id,
    }
