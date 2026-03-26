"""LLM-based transcript bug analysis (default model: gpt-4.1)."""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path

from openai import OpenAI


def _default_model() -> str:
    return os.environ.get("BUG_ANALYSIS_MODEL", "gpt-4.1").strip() or "gpt-4.1"


def _analyze_text(transcript_text: str, *, model: str) -> list[dict]:
    client = OpenAI()
    system = (
        "You are a QA analyst for healthcare voice-agent calls. "
        "Find high-value issues in three categories only: "
        "incorrect_response, logical_error, policy_violation. "
        "Return strict JSON object with shape: "
        '{"bugs":[{"severity":"high|medium|low","category":"incorrect_response|logical_error|policy_violation",'
        '"title":"...","evidence":"...","why_problem":"...","expected_behavior":"..."}]}. '
        "If no clear issues exist, return {'bugs':[]}. "
        "Use short evidence quotes copied from transcript."
    )
    user = f"Transcript:\n\n{transcript_text}"
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        response_format={"type": "json_object"},
    )
    raw = resp.choices[0].message.content or '{"bugs":[]}'
    parsed = json.loads(raw)
    bugs = parsed.get("bugs", [])
    if isinstance(bugs, list):
        return [b for b in bugs if isinstance(b, dict)]
    return []


def analyze_manifest_to_markdown(
    manifest_csv: Path,
    *,
    output_md: Path = Path("BUG_REPORT_LLM.md"),
    model: str | None = None,
    max_calls: int | None = None,
) -> Path:
    """
    Analyze transcript paths from a batch manifest and write markdown bug report.
    """
    model_name = model or _default_model()
    rows = list(csv.DictReader(Path(manifest_csv).read_text(encoding="utf-8").splitlines()))
    if max_calls is not None:
        rows = rows[: max(0, max_calls)]

    lines: list[str] = [
        "# LLM Bug Report",
        "",
        f"- Model: `{model_name}`",
        f"- Manifest: `{manifest_csv}`",
        "",
    ]

    issue_num = 1
    for row in rows:
        transcript_path = Path(row.get("transcript_path", "")).expanduser()
        if not transcript_path.is_file():
            continue
        text = transcript_path.read_text(encoding="utf-8").strip()
        if not text:
            continue

        bugs = _analyze_text(text, model=model_name)
        if not bugs:
            continue

        for bug in bugs:
            lines.extend(
                [
                    f"## Issue {issue_num:02d}",
                    "",
                    f"- **Severity:** {bug.get('severity', 'medium')}",
                    f"- **Category:** {bug.get('category', 'incorrect_response')}",
                    f"- **Call:** `{row.get('call_sid', '')}`",
                    f"- **Transcript file:** `{row.get('transcript_path', '')}`",
                    f"- **Evidence:** \"{bug.get('evidence', '').strip()}\"",
                    f"- **Why this is a problem:** {bug.get('why_problem', '').strip()}",
                    f"- **Expected behavior:** {bug.get('expected_behavior', '').strip()}",
                    "",
                    "---",
                    "",
                ]
            )
            issue_num += 1

    if issue_num == 1:
        lines.extend(
            [
                "No bugs were produced by the model for the analyzed transcripts.",
                "",
            ]
        )

    output_md = Path(output_md)
    output_md.write_text("\n".join(lines), encoding="utf-8")
    return output_md

