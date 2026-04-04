import json
import uuid
from models import TriageAction, TriageObservation, TriageState
from cases import get_task1_case, get_task2_case, get_task3_case, get_task4_case
from graders import grade_task1, grade_task2, grade_task3, grade_task4

TASK_DESCRIPTIONS = {
    1: "TASK 1 - SINGLE PATIENT TRIAGE (Easy)\nAssign: IMMEDIATE / DELAYED / MINIMAL / EXPECTANT\n\nPATIENT DATA:\n{patient_data}\n",
    2: "TASK 2 - MULTI-PATIENT PRIORITY (Medium)\nScenario: {scenario}\nTriage ALL patients and rank by priority.\n\nPATIENTS:\n{patient_data}\n",
    3: "TASK 3 - RESOURCE ALLOCATION (Hard)\nScenario: {scenario}\n\nRESOURCES:\n{resources}\n\nPATIENTS:\n{patient_data}\n",
    4: "TASK 4 - MASS CASUALTY EVENT (Expert)\nScenario: {scenario}\n\nRESOURCES:\n{resources}\n\nPATIENTS:\n{patient_data}\n"
}

def _format_patient(p):
    vitals = f"RR={p.get('respiratory_rate','None')}/min, Pulse={p.get('pulse','None')}bpm, BP={p.get('systolic_bp','None')}mmHg, GCS={p.get('gcs')}, SpO2={p.get('spo2','None')}%"
    return f"[{p['patient_id']}] Age {p['age']} - {p['chief_complaint']}\n  Vitals: {vitals}\n  Symptoms: {', '.join(p.get('symptoms', []))}\n  Mechanism: {p.get('mechanism_of_injury', '')}\n  Notes: {p.get('time_critical_notes', '')}"

class ClinicalTriageEnvironment:
    def __init__(self):
        self._state = TriageState()
        self._current_case = None

    def reset(self):
        case = get_task1_case()
        self._state = TriageState(episode_id=str(uuid.uuid4()), step_count=0, current_task=1, total_reward=0.0, task_rewards={}, tasks_completed=[], patients_seen=0)
        self._current_case = case
        return self._build_observation(1, case, 0.0, False, "Episode started. Task 1 ready.", {})

    def step(self, action):
        task = self._state.current_task
        self._state.step_count += 1
        if task == 1:
            reward, feedback = grade_task1(action, self._current_case)
        elif task == 2:
            reward, feedback = grade_task2(action, self._current_case)
        elif task == 3:
            reward, feedback = grade_task3(action, self._current_case)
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
            return TriageObservation(task_id=task, task_description=f"Episode complete! Total: {self._state.total_reward:.3f}/4.0", reward=reward, done=True, feedback=feedback, correct_decisions=correct)

    def state(self):
        return self._state

    def _build_observation(self, task, case, reward, done, feedback, correct):
        patient_data = "\n\n".join(_format_patient(p) for p in case.get("patients", []))
        resources = case.get("available_resources", {})
        scenario = case.get("scenario_description", "")
        desc = TASK_DESCRIPTIONS[task].format(patient_data=patient_data, scenario=scenario, resources=json.dumps(resources, indent=2))
        time_pressures = {1: "Standard response", 2: "90 seconds", 3: "45+ min transfer", 4: "2 minutes - MAJOR INCIDENT"}
        return TriageObservation(task_id=task, task_description=desc, patients=case.get("patients", []), available_resources=resources, time_pressure=time_pressures.get(task, ""), reward=reward, done=done, feedback=feedback, correct_decisions=correct)
