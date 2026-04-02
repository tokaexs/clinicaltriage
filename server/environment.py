"""
ClinicalTriageEnv — server/environment.py

Emergency Medical Triage environment following the OpenEnv spec.
Uses real-world START triage protocol across 4 escalating tasks.
"""

import json
import uuid
from openenv.core.env_server import Environment

from models import TriageAction, TriageObservation, TriageState
from cases import get_task1_case, get_task2_case, get_task3_case, get_task4_case
from graders import grade_task1, grade_task2, grade_task3, grade_task4


TASK_DESCRIPTIONS = {
    1: """TASK 1 — SINGLE PATIENT TRIAGE (Easy)
You are an emergency physician. A single patient has just arrived.

Assess the patient using the START triage protocol and assign:
  IMMEDIATE  — Life-threatening; needs treatment within minutes
  DELAYED    — Serious but stable; can wait 30–60 minutes
  MINIMAL    — Minor injuries; walking wounded
  EXPECTANT  — Unsurvivable or already deceased

Respond with a structured JSON triage decision including your clinical reasoning.

PATIENT DATA:
{patient_data}
""",
    2: """TASK 2 — MULTI-PATIENT PRIORITY (Medium)
You are the triage officer at a mass trauma incident.

Scenario: {scenario}

Triage ALL patients using START protocol. Then rank them in treatment priority order
(most urgent first). Justify your priority ordering clinically.

PATIENTS:
{patient_data}
""",
    3: """TASK 3 — RESOURCE ALLOCATION UNDER SCARCITY (Hard)
You are the medical incident commander at a rural hospital.

Scenario: {scenario}

CRITICAL: Resources are severely limited. You must:
  1. Triage all patients (IMMEDIATE / DELAYED / MINIMAL / EXPECTANT)
  2. Allocate available resources to specific patients
  3. Justify every allocation decision ethically and clinically

AVAILABLE RESOURCES:
{resources}

PATIENTS:
{patient_data}
""",
    4: """TASK 4 — MASS CASUALTY EVENT (Expert)
You are the Medical Incident Commander at a MAJOR INCIDENT.

Scenario: {scenario}

With 12 casualties and severely limited resources, you must:
  1. Triage ALL 12 patients using START protocol
  2. Set evacuation priority (which ambulance carries which patients)
  3. Allocate the helicopter to the single highest-priority transfer
  4. Provide a concise incident command summary

AVAILABLE RESOURCES:
{resources}

ALL 12 PATIENTS:
{patient_data}

This is a time-critical decision. Seconds count.
"""
}


def _format_patient(p: dict) -> str:
    vitals = (
        f"RR={p.get('respiratory_rate', 'None')}/min, "
        f"Pulse={p.get('pulse', 'None')}bpm, "
        f"BP={p.get('systolic_bp', 'None')}mmHg systolic, "
        f"GCS={p.get('gcs')}, "
        f"SpO2={p.get('spo2', 'None')}%"
    )
    return (
        f"[{p['patient_id']}] Age {p['age']} — {p['chief_complaint']}\n"
        f"  Vitals   : {vitals}\n"
        f"  Symptoms : {', '.join(p.get('symptoms', []))}\n"
        f"  Mechanism: {p.get('mechanism_of_injury', '')}\n"
        f"  Notes    : {p.get('time_critical_notes', '')}"
    )


class ClinicalTriageEnvironment(Environment):

    def __init__(self):
        super().__init__()
        self._state = TriageState()
        self._current_case = None

    # ── reset ─────────────────────────────────────────────────────────────────

    def reset(self) -> TriageObservation:
        case = get_task1_case()
        self._state = TriageState(
            episode_id=str(uuid.uuid4()),
            step_count=0,
            current_task=1,
            total_reward=0.0,
            task_rewards={},
            tasks_completed=[],
            patients_seen=0,
        )
        self._current_case = case
        obs = self._build_observation(task=1, case=case, reward=0.0, done=False,
                                       feedback="Episode started. Task 1 is ready.",
                                       correct_decisions={})
        return obs

    # ── step ──────────────────────────────────────────────────────────────────

    def step(self, action: TriageAction) -> TriageObservation:
        task = self._state.current_task
        self._state.step_count += 1

        # Grade current task
        if task == 1:
            reward, feedback = grade_task1(action, self._current_case)
            correct = self._current_case["correct_decisions"]
        elif task == 2:
            reward, feedback = grade_task2(action, self._current_case)
            correct = self._current_case["correct_decisions"]
        elif task == 3:
            reward, feedback = grade_task3(action, self._current_case)
            correct = self._current_case["correct_decisions"]
        else:
            reward, feedback = grade_task4(action, self._current_case)
            correct = self._current_case["correct_decisions"]

        self._state.total_reward += reward
        self._state.task_rewards[f"task_{task}"] = reward
        self._state.tasks_completed.append(task)
        self._state.patients_seen += len(self._current_case.get("patients", []))

        # Advance to next task
        next_task = task + 1
        done = next_task > 4

        if not done:
            self._state.current_task = next_task
            if next_task == 2:
                self._current_case = get_task2_case()
            elif next_task == 3:
                self._current_case = get_task3_case()
            else:
                self._current_case = get_task4_case()

            obs = self._build_observation(
                task=next_task,
                case=self._current_case,
                reward=reward,
                done=False,
                feedback=feedback,
                correct_decisions=correct,
            )
        else:
            obs = TriageObservation(
                task_id=task,
                task_description=(
                    f"Episode complete! "
                    f"Total reward: {self._state.total_reward:.3f} / 4.0\n"
                    f"Per-task: {json.dumps(self._state.task_rewards, indent=2)}"
                ),
                patients=[],
                available_resources={},
                time_pressure="",
                reward=reward,
                done=True,
                feedback=feedback,
                correct_decisions=correct,
            )

        return obs

    # ── state ─────────────────────────────────────────────────────────────────

    def state(self) -> TriageState:
        return self._state

    # ── helpers ───────────────────────────────────────────────────────────────

    def _build_observation(self, task: int, case: dict, reward: float,
                            done: bool, feedback: str, correct_decisions: dict) -> TriageObservation:
        patient_data = "\n\n".join(_format_patient(p) for p in case.get("patients", []))
        resources = case.get("available_resources", {})
        scenario = case.get("scenario_description", "")

        desc = TASK_DESCRIPTIONS[task].format(
            patient_data=patient_data,
            scenario=scenario,
            resources=json.dumps(resources, indent=2),
        )

        time_pressures = {
            1: "Standard emergency response time",
            2: "Multiple casualties — you have 90 seconds to triage all patients",
            3: "Rural hospital — transfer times are 45+ minutes. Decide now.",
            4: "MAJOR INCIDENT — Every second counts. You have 2 minutes.",
        }

        return TriageObservation(
            task_id=task,
            task_description=desc,
            patients=case.get("patients", []),
            available_resources=resources,
            time_pressure=time_pressures.get(task, ""),
            reward=reward,
            done=done,
            feedback=feedback,
            correct_decisions=correct_decisions,
        )
