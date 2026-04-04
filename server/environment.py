import json
import uuid
from models import TriageAction, TriageObservation, TriageState
from cases import get_task1_case, get_task2_case, get_task3_case, get_task4_case
from graders import grade_task1, grade_task2, grade_task3, grade_task4

TASK_DESCRIPTIONS = {
    1: """TASK 1 — SINGLE PATIENT TRIAGE (Easy)
You are an emergency physician. Assess the patient using START triage protocol.
Assign: IMMEDIATE / DELAYED / MINIMAL / EXPECTANT

PATIENT DATA:
{patient_data}
""",
    2: """TASK 2 — MULTI-PATIENT PRIORITY (Medium)
Scenario: {scenario}
Triage ALL patients and rank them by treatment priority (most urgent first).

PATIENTS:
{patient_data}
""",
    3: """TASK 3 — RESOURCE ALLOCATION UNDER SCARCITY (Hard)
Scenario: {scenario}
Triage all patients AND allocate available resources.

AVAILABLE RESOURCES:
{resources}

PATIENTS:
{patient_data}
""",
    4: """TASK 4 — MASS CASUALTY EVENT (Expert)
Scenario: {scenario}
Triage ALL 12 patients, set evacuation priority, allocate helicopter.

AVAILABLE RESOURCES:
{resources}

ALL 12 PATIENTS:
{patient_data}
"""
}

def _format_patient(p: dict) -> str:
    vitals = (
        f"RR={p.get('respiratory_rate','None')}/min, "
        f"Pulse={p.get('pulse','None')}bpm, "
        f"BP={p.get('systolic_bp','None')}mmHg, "
        f"GCS={p.get('gcs')}, "
        f"SpO2={p.get('spo2','None')}%"
    )
    return (
        f"[{p['patient_id']}] Age {p['age']} — {p['chief_complaint']}\n"
        f"  Vitals   : {vitals}\n"
        f"  Symptoms : {', '.join(p.get('symptoms', []))}\n"
        f"  Mechanism: {p.get('mechanism_of_injury', '')}\n"
        f"  Notes    : {p.get('time_critical_notes', '')}"
    )

class ClinicalTriageEnvironment:
    def __init__(self):
        self._state = TriageState()
        self._current_case = None

    def reset(self) -> TriageObservation:
        case = get_task1_case()
        self._state = TriageState(
            episode_id=str(uuid.uuid4()),
            step_count=0, current_task=1,
            total_reward=0.0, task_rewards={},
            tasks_completed=[], patients_seen=0,
        )
        self._current_case = case
        return self._build_observation(1, case, 0.0, False, "Episode started. Task 1 ready.", {})

    def step(self, action: TriageAction) -> TriageObservation:
        task = self._state.current_task
        self._state.step_count += 1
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
            return self._build_observation(next_task, self._current_case, reward, False, feedback, correct)
        else:
            return TriageObservation(
                task_id=task,
                task_description=f"Episode complete! Total: {self._state.total_reward:.3f}/4.0",
                reward=reward, done=True, feedback=feedback, correct_decisions=correct
            )

    def state(self) -> TriageState:
        return self._state

    def _build_observation(self, task, case,
cat > server/environment.py << 'EOF'
import json
import uuid
from models import TriageAction, TriageObservation, TriageState
from cases import get_task1_case, get_task2_case, get_task3_case, get_task4_case
from graders import grade_task1, grade_task2, grade_task3, grade_task4

TASK_DESCRIPTIONS = {
    1: """TASK 1 — SINGLE PATIENT TRIAGE (Easy)
You are an emergency physician. Assess the patient using START triage protocol.
Assign: IMMEDIATE / DELAYED / MINIMAL / EXPECTANT

PATIENT DATA:
{patient_data}
""",
    2: """TASK 2 — MULTI-PATIENT PRIORITY (Medium)
Scenario: {scenario}
Triage ALL patients and rank them by treatment priority (most urgent first).

PATIENTS:
{patient_data}
""",
    3: """TASK 3 — RESOURCE ALLOCATION UNDER SCARCITY (Hard)
Scenario: {scenario}
Triage all patients AND allocate available resources.

AVAILABLE RESOURCES:
{resources}

PATIENTS:
{patient_data}
""",
    4: """TASK 4 — MASS CASUALTY EVENT (Expert)
Scenario: {scenario}
Triage ALL 12 patients, set evacuation priority, allocate helicopter.

AVAILABLE RESOURCES:
{resources}

ALL 12 PATIENTS:
{patient_data}
"""
}

def _format_patient(p: dict) -> str:
    vitals = (
        f"RR={p.get('respiratory_rate','None')}/min, "
        f"Pulse={p.get('pulse','None')}bpm, "
        f"BP={p.get('systolic_bp','None')}mmHg, "
        f"GCS={p.get('gcs')}, "
        f"SpO2={p.get('spo2','None')}%"
    )
    return (
        f"[{p['patient_id']}] Age {p['age']} — {p['chief_complaint']}\n"
        f"  Vitals   : {vitals}\n"
        f"  Symptoms : {', '.join(p.get('symptoms', []))}\n"
        f"  Mechanism: {p.get('mechanism_of_injury', '')}\n"
        f"  Notes    : {p.get('time_critical_notes', '')}"
    )

class ClinicalTriageEnvironment:
    def __init__(self):
        self._state = TriageState()
        self._current_case = None

    def reset(self) -> TriageObservation:
        case = get_task1_case()
        self._state = TriageState(
            episode_id=str(uuid.uuid4()),
            step_count=0, current_task=1,
            total_reward=0.0, task_rewards={},
            tasks_completed=[], patients_seen=0,
        )
        self._current_case = case
        return self._build_observation(1, case, 0.0, False, "Episode started. Task 1 ready.", {})

    def step(self, action: TriageAction) -> TriageObservation:
        task = self._state.current_task
        self._state.step_count += 1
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
            return self._build_observation(next_task, self._current_case, reward, False, feedback, correct)
        else:
            return TriageObservation(
                task_id=task,
                task_description=f"Episode complete! Total: {self._state.total_reward:.3f}/4.0",
                reward=reward, done=True, feedback=feedback, correct_decisions=correct
            )

    def state(self) -> TriageState:
        return self._state

    def _build_observation(self, task, case, reward, done, feedback, correct):
        patient_data = "\n\n".join(_format_patient(p) for p in case.get("patients", []))
        resources = case.get("available_resources", {})
        scenario = case.get("scenario_description", "")
        desc = TASK_DESCRIPTIONS[task].format(
            patient_data=patient_data,
            scenario=scenario,
            resources=json.dumps(resources, indent=2),
        )
        time_pressures = {1: "Standard response", 2: "90 seconds", 3: "45+ min transfer time", 4: "2 minutes — MAJOR INCIDENT"}
        return TriageObservation(
            task_id=task, task_description=desc,
            patients=case.get("patients", []),
            available_resources=resources,
            time_pressure=time_pressures.get(task, ""),
            reward=reward, done=done,
            feedback=feedback, correct_decisions=correct
        )
