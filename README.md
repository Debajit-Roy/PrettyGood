# Pretty Good AI Voice Bot (Assessment)

This is a minimal Python voice bot that calls the PGA assessment number, plays patient-style prompts, records calls with Twilio, downloads recordings locally, and transcribes audio with OpenAI Whisper.

## Features

- Outbound call using Twilio
- TTS message playback using TwiML `Say`
- Full-call recording and local MP3 download
- Whisper transcription to text files
- Batch mode for multiple scenario calls (default 10)

## Requirements

- Python 3.11+
- Twilio account with voice-capable number
- OpenAI API key

Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment

Copy and fill env vars:

```bash
cp .env.example .env
```

Required keys:

- `TWILIO_ACCOUNT_SID`
- `TWILIO_AUTH_TOKEN`
- `TWILIO_FROM_NUMBER`
- `CALL_TO_NUMBER` (for assessment: `+18054398008`)
- `OPENAI_API_KEY`

## Usage

### 1) Single call

```bash
python main.py dial
```

Outputs include `call_sid`, `recording_sid`, `recording_url`, and local paths.

### 2) Transcribe one file

```bash
python main.py transcribe recordings/<recording>.mp3
```

### 3) Batch run (recommended for submission)

```bash
python main.py batch --count 10
```

This will:

- place scenario-driven calls
- download MP3 recordings
- generate transcripts
- create a manifest CSV in `transcripts/`

### 4) LLM bug analysis with GPT-4.1

```bash
python main.py analyze --manifest transcripts/batch-<timestamp>.csv --model gpt-4.1
```

This creates `BUG_REPORT_LLM.md` from transcript files listed in the manifest.

Example with an existing manifest:

```bash
python main.py analyze --manifest transcripts/batch-20260326-165523.csv --model gpt-4.1 --output BUG_REPORT_LLM.md
```

## Project Layout

- `main.py` - CLI entry point
- `call.py` - Twilio call + recording download
- `transcribe.py` - Whisper transcription
- `scenarios.py` - patient scenario prompts
- `batch.py` - multi-call execution + manifest
- `bug_analysis.py` - GPT-4.1 bug extraction from transcripts
- `recordings/` - saved MP3 + metadata
- `transcripts/` - transcript text files + batch manifest

## Submission Artifacts

- `transcripts/*.txt` - call transcripts (10+ calls)
- `transcripts/batch-*.csv` - run manifest
- `BUG_REPORT_LLM.md` - LLM-generated bug findings
- `ARCHITECTURE.md` - architecture summary

This repo intentionally uses an LLM-only bug report file (`BUG_REPORT_LLM.md`) instead of a separate manual `BUG_REPORT.md`.

## Notes

- All assessment calls should go to `+18054398008`.
- Trial Twilio accounts cannot call unverified numbers (error 21219).
- Keep secrets in `.env` only; never commit credentials.
