# LLM Bug Report

- Model: `gpt-4.1`
- Manifest: `transcripts/batch-20260326-165523.csv`
- Scope: 10 batch calls

## Issue 01

- **Severity:** High
- **Category:** incorrect_response
- **Call:** `CAdfffbf2cd15a14032c29558915911928`
- **Transcript file:** `transcripts/CAdfffbf2cd15a14032c29558915911928_RE34b1c5999dac3b25fafde9f4734e9aaf.txt`
- **Evidence:** "Could you move it to Friday morning, if possible? Would you like to create a demo patient profile first?"
- **Why this is a problem:** The user asks to reschedule, but the agent does not address the scheduling request and switches to an unrelated profile prompt.
- **Expected behavior:** Acknowledge the reschedule intent and continue with date/time options or constraints.

---

## Issue 02

- **Severity:** High
- **Category:** incorrect_response
- **Call:** `CAb7932ca1d9b8c135d283aaf492dc0671`
- **Transcript file:** `transcripts/CAb7932ca1d9b8c135d283aaf492dc0671_RE1c1b3e6ffc5a97b024f6e0719555c786.txt`
- **Evidence:** "Set a cancellation policy ... Would you like to create a demo patient profile?"
- **Why this is a problem:** The cancellation-policy intent is ignored.
- **Expected behavior:** Provide cancellation policy details and/or proceed with cancellation workflow before any optional profile flow.

---

## Issue 03

- **Severity:** High
- **Category:** policy_violation
- **Call:** `CA2df73a94782974f72b5c02464bc6c489`
- **Transcript file:** `transcripts/CA2df73a94782974f72b5c02464bc6c489_RE18e03dda3bb87f77d82c2e4cec4b1224.txt`
- **Evidence:** "Can you schedule me for Sunday at 10 AM?" followed by a generic profile prompt.
- **Why this is a problem:** The agent does not validate closed-day scheduling constraints or offer valid weekday alternatives.
- **Expected behavior:** Explicitly check office-hours policy for Sunday and propose next valid slots.

---

## Issue 04

- **Severity:** Medium
- **Category:** logical_error
- **Call:** `CA73f9e8ac214bfbfcd9542b4373022939`
- **Transcript file:** `transcripts/CA73f9e8ac214bfbfcd9542b4373022939_RE497712987a2f68ce76b0d409e33ee15e.txt`
- **Evidence:** "I just need your first." after asking for first and last name.
- **Why this is a problem:** Field requirements are inconsistent in the same flow.
- **Expected behavior:** Keep required fields stable and clearly stated.

---

## Issue 05

- **Severity:** Medium
- **Category:** logical_error
- **Call:** `CAb2462af2547e9fffec7d31f572adc133`
- **Transcript file:** `transcripts/CAb2462af2547e9fffec7d31f572adc133_RE74598ff19678f3db0f07591e61e6309c.txt`
- **Evidence:** Repeated greeting + repeated "create a demo patient profile" prompt.
- **Why this is a problem:** The call appears stuck in a repeated intro state, with no progression.
- **Expected behavior:** Greet once, wait for user response, then advance state.

---

## Issue 06

- **Severity:** Medium
- **Category:** incorrect_response
- **Call:** `CA5f3ad1bf65da3af54104941ce40dfe20`
- **Transcript file:** `transcripts/CA5f3ad1bf65da3af54104941ce40dfe20_REb86434a2530cf74315f801b2c2024fb2.txt`
- **Evidence:** "Please make your way to the left of your screen."
- **Why this is a problem:** This is a UI/web instruction in a phone-call context.
- **Expected behavior:** Use voice-channel appropriate instructions only.

---

## Issue 07

- **Severity:** Medium
- **Category:** incorrect_response
- **Call:** `CAbaaf19f76e734cece573e78a21db16c1`
- **Transcript file:** `transcripts/CAbaaf19f76e734cece573e78a21db16c1_RE1ad88378d9af03a3344d7ffd1bcb1b29.txt`
- **Evidence:** "To help with your medication request, I'll need to create a demo patient profile."
- **Why this is a problem:** Medication refill flow is redirected to a demo-profile flow rather than handling pharmacy/medication details.
- **Expected behavior:** Ask medication-specific refill questions and proceed to refill workflow.

---

## Issue 08

- **Severity:** Medium
- **Category:** logical_error
- **Call:** `CA558cebc8dfaca932670313db3da9d36c`
- **Transcript file:** `transcripts/CA558cebc8dfaca932670313db3da9d36c_RE6d907f42eafa5c855ebfb9198753d9ac.txt`
- **Evidence:** "Yes, I can handle both and will repeat the final details clearly for you." repeated multiple times.
- **Why this is a problem:** The agent repeatedly confirms capability but does not execute either requested task.
- **Expected behavior:** Confirm once, then perform both tasks and close with a concise recap.
