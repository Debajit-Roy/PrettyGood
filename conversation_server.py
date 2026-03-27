"""FastAPI webhook for multi-turn outbound voice: Say + Gather loop (patient ↔ agent)."""

from __future__ import annotations

import json
import os
from pathlib import Path
from urllib.parse import parse_qsl, urlencode

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response
from openai import OpenAI
from twilio.request_validator import RequestValidator
from twilio.twiml.voice_response import Gather, VoiceResponse

SESSION_DIR = Path(__file__).resolve().parent / "sessions"
DEFAULT_MAX_TURNS = 5
DEFAULT_GATHER_TIMEOUT = 12
DEFAULT_MAX_NO_INPUT_RETRIES = 2


def _realism_level() -> str:
    level = os.environ.get("CONVERSATION_REALISM_LEVEL", "medium").strip().lower()
    if level not in {"low", "medium", "high"}:
        return "medium"
    return level


def _public_base_url() -> str:
    base = os.environ.get("PUBLIC_WEBHOOK_URL", "").strip().rstrip("/")
    if not base:
        raise RuntimeError("Set PUBLIC_WEBHOOK_URL to your public HTTPS base (e.g. https://abc.ngrok.io)")
    return base


def _auth_token() -> str:
    return os.environ["TWILIO_AUTH_TOKEN"].strip()


def _twilio_signature_ok(request: Request, post_params: dict[str, str]) -> bool:
    """Validate Twilio signature. For POST, pass the form dict (do not read body twice)."""
    if os.environ.get("SKIP_TWILIO_SIGNATURE", "").lower() in ("1", "true", "yes"):
        return True
    validator = RequestValidator(_auth_token())
    signature = request.headers.get("X-Twilio-Signature") or ""
    url = str(request.url)
    params: dict[str, str] = {} if request.method in ("GET", "HEAD") else post_params
    return bool(signature) and validator.validate(url, params, signature)


def _session_path(session_id: str) -> Path:
    return SESSION_DIR / f"{session_id}.json"


def _load_session(session_id: str) -> dict:
    p = _session_path(session_id)
    if not p.is_file():
        raise HTTPException(status_code=404, detail="Unknown session")
    return json.loads(p.read_text(encoding="utf-8"))


def _save_session(session_id: str, data: dict) -> None:
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    _session_path(session_id).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _next_line_llm(session: dict, agent_speech: str) -> str:
    """Generate the patient's next short reply from conversation so far."""
    opening = session.get("opening", "")
    turns = session.get("turns", [])
    profile = session.get("profile") or {}
    profile_name = str(profile.get("name", "")).strip()
    profile_dob = str(profile.get("dob", "")).strip()
    profile_personality = str(profile.get("personality", "")).strip()
    profile_preference = str(profile.get("preference", "")).strip()
    profile_constraint = str(profile.get("constraint", "")).strip()
    realism = _realism_level()
    realism_rules = {
        "low": (
            "Keep responses simple and concise. Avoid unnecessary details. "
            "Do not add filler words unless the agent asks to repeat."
        ),
        "medium": (
            "Sound natural and human. Occasionally use brief conversational markers "
            "like 'sure' or 'okay', but keep it concise. "
            "If the agent asks for confirmation, confirm clearly in one sentence."
        ),
        "high": (
            "Sound highly realistic: vary sentence length, include mild hesitations rarely "
            "(e.g., 'uh', 'let me think') and occasional clarifying questions when details "
            "are ambiguous. Keep facts consistent and avoid over-talking."
        ),
    }[realism]
    model = os.environ.get("CONVERSATION_MODEL", "gpt-4o-mini").strip()
    client = OpenAI()
    parts: list[str] = [f"Patient: {opening}"]
    for t in turns:
        if t.get("agent"):
            parts.append(f"Agent: {t['agent']}")
        if t.get("patient"):
            parts.append(f"Patient: {t['patient']}")
    parts.append(f"Agent: {agent_speech}")
    transcript = "\n".join(parts)
    system = (
        "You are simulating a patient calling a medical office. "
        "Reply with ONE short utterance (1–3 sentences) as the patient. "
        "Stay in character, be natural, and move the conversation forward. "
        "Do not prefix with labels like 'Patient:' or 'Agent:'. "
        f"Patient profile: name={profile_name or 'unspecified'}, dob={profile_dob or 'unspecified'}, "
        f"tone={profile_personality or 'neutral'}, preference={profile_preference or 'none'}, "
        f"constraint={profile_constraint or 'none'}. "
        "If the agent asks for name or DOB, answer consistently with the profile. "
        f"Realism mode: {realism}. {realism_rules}"
    )
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": f"Conversation so far:\n{transcript}\n\nWrite only the patient's next reply."},
        ],
        max_tokens=200,
    )
    text = (resp.choices[0].message.content or "").strip()
    # Guardrail: remove accidental speaker labels from model output.
    for prefix in ("Patient:", "Agent:", "Caller:"):
        if text.lower().startswith(prefix.lower()):
            text = text[len(prefix):].strip()
    return text or "Okay, thank you."


def _twiml_gather_after_say(text: str, session_id: str, turn_index: int) -> str:
    base = _public_base_url()
    action = f"{base}/voice/turn?{urlencode({'session': session_id, 'turn': str(turn_index)})}"
    resp = VoiceResponse()
    resp.say(text, voice="Polly.Joanna")
    try:
        gather_timeout = int(os.environ.get("CONVERSATION_GATHER_TIMEOUT", str(DEFAULT_GATHER_TIMEOUT)))
    except ValueError:
        gather_timeout = DEFAULT_GATHER_TIMEOUT
    gather_timeout = min(max(gather_timeout, 5), 60)

    gather = Gather(
        input="speech",
        action=action,
        method="POST",
        speech_timeout="auto",
        timeout=gather_timeout,
        language="en-US",
    )
    resp.append(gather)
    resp.say("I did not hear anything. Goodbye.", voice="Polly.Joanna")
    resp.hangup()
    return str(resp)


def create_app() -> FastAPI:
    load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env", override=True)
    app = FastAPI(title="Voice conversation webhooks")

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.api_route("/voice/start", methods=["GET", "POST"])
    async def voice_start(request: Request, session: str) -> Response:
        if request.method == "POST":
            # Twilio sends urlencoded form data; parse raw body to avoid optional multipart dependency.
            body = await request.body()
            params = {str(k): str(v) for k, v in parse_qsl(body.decode("utf-8"))}
        else:
            params = {}
        if not _twilio_signature_ok(request, params):
            raise HTTPException(status_code=403, detail="Invalid Twilio signature")

        data = _load_session(session)
        opening = (data.get("opening") or "").strip()
        if not opening:
            raise HTTPException(status_code=400, detail="Empty opening")

        data.setdefault("turns", [])
        _save_session(session, data)

        twiml = _twiml_gather_after_say(opening, session, turn_index=0)
        return Response(content=twiml, media_type="application/xml")

    @app.post("/voice/turn")
    async def voice_turn(request: Request, session: str, turn: int) -> Response:
        form = await request.form()
        params = {str(k): str(v) for k, v in form.items()}
        if not _twilio_signature_ok(request, params):
            raise HTTPException(status_code=403, detail="Invalid Twilio signature")

        speech = (params.get("SpeechResult") or params.get("UnstableSpeechResult") or "").strip()
        data = _load_session(session)
        try:
            max_turns = int(data.get("max_turns", DEFAULT_MAX_TURNS))
        except (TypeError, ValueError):
            max_turns = DEFAULT_MAX_TURNS
        try:
            max_no_input = int(os.environ.get("CONVERSATION_MAX_NO_INPUT_RETRIES", str(DEFAULT_MAX_NO_INPUT_RETRIES)))
        except ValueError:
            max_no_input = DEFAULT_MAX_NO_INPUT_RETRIES
        max_no_input = min(max(max_no_input, 0), 5)

        # Explicitly disallow non-positive limits: end immediately with no exchange.
        if max_turns <= 0:
            resp = VoiceResponse()
            resp.say("Thanks, goodbye.", voice="Polly.Joanna")
            resp.hangup()
            return Response(content=str(resp), media_type="application/xml")

        if not speech:
            no_input_count = int(data.get("no_input_count", 0)) + 1
            data["no_input_count"] = no_input_count
            _save_session(session, data)
            if no_input_count > max_no_input:
                resp = VoiceResponse()
                resp.say("Thanks, goodbye.", voice="Polly.Joanna")
                resp.hangup()
                return Response(content=str(resp), media_type="application/xml")

            # Nudge and keep listening when brief silence occurs.
            twiml = _twiml_gather_after_say(
                "Sorry, I did not catch that. Could you please repeat?",
                session,
                turn_index=turn,
            )
            return Response(content=twiml, media_type="application/xml")

        data["no_input_count"] = 0
        patient_reply = _next_line_llm(data, speech)
        turns = data.setdefault("turns", [])
        turns.append({"agent": speech, "patient": patient_reply})
        data["turns"] = turns
        _save_session(session, data)

        if turn + 1 >= max_turns:
            resp = VoiceResponse()
            resp.say(patient_reply, voice="Polly.Joanna")
            resp.say("Thank you, goodbye.", voice="Polly.Joanna")
            resp.hangup()
            return Response(content=str(resp), media_type="application/xml")

        twiml = _twiml_gather_after_say(patient_reply, session, turn_index=turn + 1)
        return Response(content=twiml, media_type="application/xml")

    return app


app = create_app()
