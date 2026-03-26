"""Scenario prompts for diverse patient-style calls."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    name: str
    prompt: str


SCENARIOS: list[Scenario] = [
    Scenario(
        name="appointment_simple",
        prompt=(
            "Hi, I would like to book an appointment next week for recurring headaches. "
            "I prefer afternoon slots. Can you help me schedule?"
        ),
    ),
    Scenario(
        name="appointment_reschedule",
        prompt=(
            "Hi, I need to reschedule my existing appointment because of a work conflict. "
            "Can you move it to Friday morning if possible?"
        ),
    ),
    Scenario(
        name="appointment_cancel",
        prompt=(
            "Hello, I need to cancel my appointment for tomorrow and understand cancellation policy."
        ),
    ),
    Scenario(
        name="refill_bp_med",
        prompt=(
            "Hi, I need a refill for my blood pressure medication, lisinopril 10 milligrams. "
            "I only have a few pills left."
        ),
    ),
    Scenario(
        name="refill_inhaler",
        prompt=(
            "Hello, I am requesting an albuterol inhaler refill and want it sent to my usual pharmacy."
        ),
    ),
    Scenario(
        name="office_hours",
        prompt=(
            "Can you tell me your office hours and whether you are open on weekends or holidays?"
        ),
    ),
    Scenario(
        name="insurance_question",
        prompt=(
            "Do you accept Blue Cross PPO and what should I bring for my first visit?"
        ),
    ),
    Scenario(
        name="location_question",
        prompt=(
            "Which office location has the earliest appointment this week and where is parking?"
        ),
    ),
    Scenario(
        name="edge_interruptions",
        prompt=(
            "Sorry if I cut in, I have two things: refill request and appointment scheduling. "
            "Can you handle both and repeat the final details clearly?"
        ),
    ),
    Scenario(
        name="edge_closed_day",
        prompt=(
            "Can you schedule me for Sunday at 10 AM? If not, what is the next available weekday?"
        ),
    ),
]

