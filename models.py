"""
ClinicalTriageEnv — models.py

Typed Action / Observation / State dataclasses following the OpenEnv spec.
Triage levels follow the real-world START (Simple Triage And Rapid Treatment)
protocol used by emergency services worldwide.

Triage levels
-------------
IMMEDIATE  (Red)    — Life-threatening; needs treatment within minutes
DELAYED    (Yellow) — Serious but stable; can wait 30–60 min
MINIMAL    (Green)  — Minor injuries; self-care or minimal treatment
EXPECTANT  (Black)  — Unsurvivable injuries or already deceased; palliative only
"""

from dataclasses import dataclass, field
from typing import Optional
from openenv.core.env_server import Action, Observation, State


# ── Triage levels (START protocol) ───────────────────────────────────────────

TRIAGE_LEVELS = ["IMMEDIATE", "DELAYED", "MINIMAL", "EXPECTANT"]

TRIAGE_SEVERITY = {
    "IMMEDIATE": 3,
    "DELAYED":   2,
    "MINIMAL":   1,
    "EXPECTANT": 0,
}


# ── Patient dataclass (used inside observations) ───────────────────────────────

@dataclass
class Patient:
    """
    A single patient case presented to the agent.

    Fields
    ------
    patient_id          : unique identifier e.g. "P1", "P2"
    age                 : patient age in years
    chief_complaint     : primary presenting problem
    respiratory_rate    : breaths per minute (None = not breathing)
    pulse               : beats per minute (None = no pulse)
    systolic_bp         : mmHg (None = undetectable)
    gcs                 : Glasgow Coma Scale 3–15
    spo2                : blood oxygen saturation % (None = unmeasured)
    symptoms            : list of clinical findings
    mechanism_of_injury : how the injury occurred
    time_critical_notes : extra clinical context
    """
    patient_id: str
    age: int
    chief_complaint: str
    respiratory_rate: Optional[int]
    pulse: Optional[int]
    systolic_bp: Optional[int]
    gcs: int
    spo2: Optional[int]
    symptoms: list
    mechanism_of_injury: str
    time_critical_notes: str = ""


# ── Actions ───────────────────────────────────────────────────────────────────

@dataclass
class TriageAction(Action):
    """
    The agent's triage decision(s).

    For Tasks 1 & 2: one entry per patient.
    For Tasks 3 & 4: includes resource allocation decisions.

    Fields
    ------
    task_id             : which task is being answered (1–4)
    triage_decisions    : dict mapping patient_id → triage level string
                          e.g. {"P1": "IMMEDIATE", "P2": "DELAYED"}
    treatment_priority  : ordered list of patient_ids (highest priority first)
    resource_allocation : dict mapping patient_id → resource list
                          e.g. {"P1": ["ventilator", "blood_transfusion"]}
    clinical_reasoning  : free-text explanation of decisions
    estimated_outcomes  : dict mapping patient_id → survival probability 0.0–1.0
    """
    task_id: int = 1
    triage_decisions: dict    = field(default_factory=dict)
    treatment_priority: list  = field(default_factory=list)
    resource_allocation: dict = field(default_factory=dict)
    clinical_reasoning: str   = ""
    estimated_outcomes: dict  = field(default_factory=dict)


# ── Observations ──────────────────────────────────────────────────────────────

@dataclass
class TriageObservation(Observation):
    """
    What the agent receives.

    Fields
    ------
    task_id             : current task number (1–4)
    task_description    : full prompt shown to the agent
    patients            : list of Patient dicts for this scenario
    available_resources : resources the agent can allocate (Tasks 3 & 4)
    time_pressure       : simulated time constraint description
    reward              : score for the last action (0.0–1.0); 0.0 on reset
    done                : True when all 4 tasks are complete
    feedback            : grader feedback on the last action
    correct_decisions   : revealed ground truth after grading
    """
    task_id: int                 = 1
    task_description: str        = ""
    patients: list               = field(default_factory=list)
    available_resources: dict    = field(default_factory=dict)
    time_pressure: str           = ""
    reward: float                = 0.0
    done: bool                   = False
    feedback: str                = ""
    correct_decisions: dict      = field(default_factory=dict)


# ── State ─────────────────────────────────────────────────────────────────────

@dataclass
class TriageState(State):
    """
    Internal episode bookkeeping.
    """
    episode_id: str        = ""
    step_count: int        = 0
    current_task: int      = 1
    total_reward: float    = 0.0
    task_rewards: dict     = field(default_factory=dict)
    tasks_completed: list  = field(default_factory=list)
    patients_seen: int     = 0
