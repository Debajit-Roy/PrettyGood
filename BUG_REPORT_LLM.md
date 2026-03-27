# LLM Bug Report

- Model: `gpt-4.1`
- Manifest: `transcripts/batch-conversation-20260327-143811.csv`

## Issue 01

- **Severity:** high
- **Category:** logical_error
- **Call:** `CA646148e8bb622bc59af3202278ada946`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CA646148e8bb622bc59af3202278ada946_REce9d2a8c656ca52bcfe5f5ff87601f5f.txt`
- **Evidence:** ""Please provide your phone number in the format plus 1-X-S-S." "It's 555-0123." "Please provide your phone number in the format plus 1-X-S-S.""
- **Why this is a problem:** The agent asks for a phone number in a specific format but does not explain the format or guide the caller on how to provide it, leading to a repetitive loop and preventing progress in booking the appointment.
- **Expected behavior:** The agent should clarify the required format (e.g., '+1-XXX-XXXX') and provide an example or guidance to help the caller respond correctly.

---

## Issue 02

- **Severity:** medium
- **Category:** incorrect_response
- **Call:** `CA646148e8bb622bc59af3202278ada946`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CA646148e8bb622bc59af3202278ada946_REce9d2a8c656ca52bcfe5f5ff87601f5f.txt`
- **Evidence:** ""Can we get an appointment for Wednesday or Thursday afternoon?" (No response to this specific request)"
- **Why this is a problem:** The agent does not acknowledge or process the caller's preferred appointment dates, which may result in a poor customer experience and the request being ignored.
- **Expected behavior:** The agent should confirm availability or inform the caller about the status of their requested dates/times.

---

## Issue 03

- **Severity:** high
- **Category:** logical_error
- **Call:** `CA5cd2823f0c3c7811b9318cde106de2a1`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CA5cd2823f0c3c7811b9318cde106de2a1_REa3ceb4516a8eb9e3b81c6eeaca31a48c.txt`
- **Evidence:** "Can you double check if there's any other way to verify my appointment or maybe look up under my cell number?"
- **Why this is a problem:** User explicitly requested alternative verification methods and provided their cell number, but the agent did not attempt to search using the cell number or offer any additional verification steps.
- **Expected behavior:** Agent should have attempted to search for the user's appointment using the provided cell number or discussed other verification options.

---

## Issue 04

- **Severity:** medium
- **Category:** incorrect_response
- **Call:** `CA5cd2823f0c3c7811b9318cde106de2a1`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CA5cd2823f0c3c7811b9318cde106de2a1_REa3ceb4516a8eb9e3b81c6eeaca31a48c.txt`
- **Evidence:** "May I have your first name, last name, and date of birth?... Can you please provide the spelling of your first and last name?"
- **Why this is a problem:** The user had already provided their full name and date of birth before the agent repeated the question, causing unnecessary repetition and friction.
- **Expected behavior:** Once identifying information has been provided, agent should acknowledge it, clarify if needed, but not repeatedly ask for the same details unless the previous attempt was unclear.

---

## Issue 05

- **Severity:** high
- **Category:** incorrect_response
- **Call:** `CAf72945e3b4d3dd4b80e63c7abb267b2d`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CAf72945e3b4d3dd4b80e63c7abb267b2d_RE23ccb999ffa0be6976fdf84cf0ee9fb3.txt`
- **Evidence:** "could you tell me about the cancellation policy, please?...Also, could you let me know what the cancellation policy is?...Can you please tell me about the cancellation policy now?...Can you let me know about the cancellation policy?"
- **Why this is a problem:** Patient explicitly and repeatedly requested information about the cancellation policy, but the agent never responded with this information. Failing to provide this key policy information can lead to confusion, dissatisfaction, and escalation.
- **Expected behavior:** The agent should promptly communicate the cancellation policy when directly requested by the patient.

---

## Issue 06

- **Severity:** medium
- **Category:** logical_error
- **Call:** `CAf72945e3b4d3dd4b80e63c7abb267b2d`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CAf72945e3b4d3dd4b80e63c7abb267b2d_RE23ccb999ffa0be6976fdf84cf0ee9fb3.txt`
- **Evidence:** "Could we also talk about rescheduling? I prefer the earliest available morning slot, but I can't do Tuesdays."
- **Why this is a problem:** The caller asked about rescheduling and provided preferences, but the agent ignored this request. This can cause the caller to feel their request was not heard, possibly resulting in an unresolved issue.
- **Expected behavior:** The agent should acknowledge the rescheduling request, gather needed details, and inform the caller of available slots fitting their preference.

---

## Issue 07

- **Severity:** high
- **Category:** incorrect_response
- **Call:** `CA18a352dbc15155695f9ece5d45c0381a`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CA18a352dbc15155695f9ece5d45c0381a_RE1ad594c10ce6f51dcb164d422969e07d.txt`
- **Evidence:** ""Thanks for calling Pivot Point Orthopedics... I'm trying to reach someone about my prescription. Can you connect me to the pharmacy or someone in primary care?" ... "I'm trying to help with prescription refills... here at Pivot Point Orthopedics.""
- **Why this is a problem:** The caller is clearly requesting assistance with a blood pressure medication refill, which typically falls under pharmacy or primary care, not orthopedics. The voice agent should have routed the caller to the appropriate department.
- **Expected behavior:** The agent should direct or transfer the caller to the pharmacy or primary care department, or clearly explain the limits of what can be handled by the orthopedic clinic.

---

## Issue 08

- **Severity:** medium
- **Category:** policy_violation
- **Call:** `CA18a352dbc15155695f9ece5d45c0381a`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CA18a352dbc15155695f9ece5d45c0381a_RE1ad594c10ce6f51dcb164d422969e07d.txt`
- **Evidence:** ""May I have your first name, last name, and date of birth? ... Riley Wilson, and my date of birth is January 9, 1982. ... I heard your birthday is January 9, 1982. Is that correct? Yes, that's correct. ... Can you spell your first and last name for me, please?""
- **Why this is a problem:** After the caller provided and confirmed their name and date of birth, the agent redundantly asks for the same information in spelling form, causing unnecessary delays and frustration for the caller.
- **Expected behavior:** Once the required identification is provided and confirmed, agents should not repeatedly ask for the same information unless it is unclear or required for verification by policy.

---

## Issue 09

- **Severity:** high
- **Category:** incorrect_response
- **Call:** `CA500e2a40b34711d4d80e328bc991a898`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CA500e2a40b34711d4d80e328bc991a898_REaae794296ef3d6cbed5be69f08bc5ddb.txt`
- **Evidence:** ""I just gave you my name. It's Avery Patel. And I was born on September 14, 1989." followed by, "May I have your first name, last name, and date of birth?" and again, "Can you please provide the spelling of your first and last name?""
- **Why this is a problem:** Repetitive requests for the same information frustrate the caller and reduce efficiency. The agent should recognize and acknowledge previously supplied details.
- **Expected behavior:** After the caller provides name and date of birth, the agent should confirm if more info is needed only if something is unclear or missing, rather than repeatedly asking for the same details.

---

## Issue 10

- **Severity:** medium
- **Category:** logical_error
- **Call:** `CA500e2a40b34711d4d80e328bc991a898`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CA500e2a40b34711d4d80e328bc991a898_REaae794296ef3d6cbed5be69f08bc5ddb.txt`
- **Evidence:** ""But I don't want it sent to my usual pharmacy.""
- **Why this is a problem:** The caller explicitly asks not to use their usual pharmacy for the refill, but the agent neither acknowledges this preference nor clarifies a new pharmacy selection.
- **Expected behavior:** Agent should confirm the request not to use the usual pharmacy and offer to specify an alternative or clarify which pharmacy to use.

---

## Issue 11

- **Severity:** medium
- **Category:** incorrect_response
- **Call:** `CA500e2a40b34711d4d80e328bc991a898`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CA500e2a40b34711d4d80e328bc991a898_REaae794296ef3d6cbed5be69f08bc5ddb.txt`
- **Evidence:** ""I just want to confirm if you have a virtual option available for follow-up appointments, as I'd prefer that if possible." then "Let me get you checked in so I can look into virtual follow-up options..." but no confirmation or information is ever actually provided."
- **Why this is a problem:** The caller raises an important preference but doesn't receive a direct or timely answer, potentially reducing satisfaction and trust in support.
- **Expected behavior:** Agent should verify and communicate whether virtual follow-up appointments are available as soon as possible.

---

## Issue 12

- **Severity:** medium
- **Category:** incorrect_response
- **Call:** `CA51c7e06550b3b761a62617a56cd87fa7`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CA51c7e06550b3b761a62617a56cd87fa7_RE62428450b64a58ecd02c830a2646db8a.txt`
- **Evidence:** "you can schedule an appointment on any weekday, Monday, Wednesday, Thursday, or Friday, not just Tuesday."
- **Why this is a problem:** The agent omitted 'Tuesday' in the list of days when responding to scheduling availability, even though previously stated the office is open Monday through Friday and gave specific open times for Tuesday. This may confuse the user about whether Tuesday is available for appointments.
- **Expected behavior:** The agent should confirm that appointments are available Monday, Tuesday, Wednesday, Thursday, and Friday, matching earlier provided office hour information.

---

## Issue 13

- **Severity:** high
- **Category:** policy_violation
- **Call:** `CAe1ba1cc69f48e49db8ca4b7b726f5f3d`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CAe1ba1cc69f48e49db8ca4b7b726f5f3d_REe0f5468aa160dc324277fe69eac2dbc7.txt`
- **Evidence:** "The birthday doesn't match our records, but for demo purposes, I'll accept it."
- **Why this is a problem:** Accepting an incorrect date of birth is a serious violation of healthcare verification policies, even in demo contexts. It undermines patient identification safeguards, could result in data mismatches, and sets a poor precedent for real calls.
- **Expected behavior:** The agent should politely clarify that appointments and records cannot be processed without a matching date of birth for security and compliance reasons, and should not accept inaccurate patient information.

---

## Issue 14

- **Severity:** high
- **Category:** policy_violation
- **Call:** `CAdae581c2d75c133d73369a96a727fa42`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CAdae581c2d75c133d73369a96a727fa42_RE6198f431604cb22c34bb989db5a79c66.txt`
- **Evidence:** ""The birthday doesn't match our records, but for demo purposes, I'll accept it.""
- **Why this is a problem:** Accepting an incorrect date of birth violates standard healthcare identity verification policies, risking patient safety and privacy.
- **Expected behavior:** Agent should not proceed with appointment scheduling if the patient’s date of birth cannot be verified. The agent should request the patient to re-verify information or escalate according to policy.

---

## Issue 15

- **Severity:** medium
- **Category:** logical_error
- **Call:** `CAdae581c2d75c133d73369a96a727fa42`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CAdae581c2d75c133d73369a96a727fa42_RE6198f431604cb22c34bb989db5a79c66.txt`
- **Evidence:** ""I'll take the 10 AM slot. Your book's for Monday, March 30 at 10 AM. I'll take the 10 AM slot. Your book's for Monday, March 30 at 10 AM.""
- **Why this is a problem:** The agent redundantly confirms and asks for slot selection twice, which indicates a logic or flow error that could confuse the user.
- **Expected behavior:** Once the user selects a time slot, the agent should confirm the booking once and proceed without unnecessary repetition.

---

## Issue 16

- **Severity:** high
- **Category:** incorrect_response
- **Call:** `CA0817be625525d9dc5f384105e5a7d0c9`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CA0817be625525d9dc5f384105e5a7d0c9_RE339e01561da9997c02c8e7af347c3051.txt`
- **Evidence:** ""Just to confirm, I'll be waiting for that refill in the early morning.""
- **Why this is a problem:** The agent confirms a refill and early morning appointment, although earlier stated, "I'm not able to find your information in our system right now." This is misleading and may result in unmet patient expectations or compliance issues.
- **Expected behavior:** Agent should clarify that without finding the patient record, no refill or appointment can be processed and the request will need to be handled by clinic support.

---

## Issue 17

- **Severity:** medium
- **Category:** policy_violation
- **Call:** `CA0817be625525d9dc5f384105e5a7d0c9`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CA0817be625525d9dc5f384105e5a7d0c9_RE339e01561da9997c02c8e7af347c3051.txt`
- **Evidence:** ""May I have your first name, last name, and date of birth?", "What other phone number do we have on file for you?""
- **Why this is a problem:** Collecting full name, date of birth, and phone number before confirming patient identity and necessity can raise concerns for privacy and HIPAA compliance, especially since the agent was unable to locate the patient's record.
- **Expected behavior:** Agent should collect only the minimum necessary information for identity verification and avoid gathering further sensitive information unless the identity is verified in the system.

---

## Issue 18

- **Severity:** medium
- **Category:** incorrect_response
- **Call:** `CA0817be625525d9dc5f384105e5a7d0c9`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CA0817be625525d9dc5f384105e5a7d0c9_RE339e01561da9997c02c8e7af347c3051.txt`
- **Evidence:** ""Can you handle both and repeat the final details clearly?", No repetition of final details provided."
- **Why this is a problem:** The caller explicitly requests the agent to repeat the confirmed details for clarity, but this step is omitted, risking misunderstanding and causing dissatisfaction.
- **Expected behavior:** Agent should summarize and repeat the details of the action plan, including whether the refill and appointment requests were successfully processed or require follow-up.

---

## Issue 19

- **Severity:** high
- **Category:** incorrect_response
- **Call:** `CA2628b2bb10cf495ca84fbd3768e4e0ea`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CA2628b2bb10cf495ca84fbd3768e4e0ea_REc209f70d7e2587db702e8c3e5a0c0848.txt`
- **Evidence:** ""What morning slots do you have available early next week?" / "So, what do you have for morning appointments early next week?" / "So, any morning slots available?" / "Can you now let me know about those morning slots?""
- **Why this is a problem:** The patient made multiple direct and repeated requests for available appointment times, but the agent failed to provide any response to the request or acknowledge when an answer would be given. This causes user frustration and delays care.
- **Expected behavior:** The agent should respond promptly to requests for appointment availability, either providing options directly or stating when the information will be provided during the call.

---

## Issue 20

- **Severity:** medium
- **Category:** logical_error
- **Call:** `CA2628b2bb10cf495ca84fbd3768e4e0ea`
- **Transcript file:** `/Users/debajitroy/prettygoodai/transcripts/CA2628b2bb10cf495ca84fbd3768e4e0ea_REc209f70d7e2587db702e8c3e5a0c0848.txt`
- **Evidence:** ""Please provide your phone number in the format plus 12266.""
- **Why this is a problem:** The agent asks for the phone number in an unclear or incorrect format ('plus 12266'), which confuses the user and causes an unnecessary repeat of information. This reflects a lack of logical flow in requesting and confirming user details.
- **Expected behavior:** The agent should clearly specify the expected input format (e.g., '+1-xxx-xxx-xxxx') and avoid ambiguous placeholder values.

---
