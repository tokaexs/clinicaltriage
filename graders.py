"""
ClinicalTriageEnv — graders.py

3-layer hybrid grading system:
  Layer 1 — Rule-based triage accuracy (START protocol correctness)
  Layer 2 — Clinical severity scorer (vitals math + priority ordering)
  Layer 3 — LLM-as-judge (reasoning quality + clinical coherence)

Grading weights per task:
  Task 1 (Easy)   : 0.5 rule + 0.2 clinical + 0.3 LLM
  Task 2 (Medium) : 0.4 rule + 0.25 clinical + 0.35 LLM
  Task 3 (Hard)   : 0.3 rule + 0.3 resource + 0.4 LLM
  Task 4 (Expert) : 0.3 rule + 0.3 priority/evac + 0.4 LLM
"""

import os
from openai import OpenAI

API_BASE_URL = os.environ.get("API_BASE_URL", "https://api.openai.com/v1")
MODEL_NAME   = os.environ.get("MODEL_NAME", "meta-llama/Llama-3.3-70B-Instruct")
HF_TOKEN     = os.environ.get("HF_TOKEN", "")

_client = OpenAI(api_key=HF_TOKEN, base_url=API_BASE_URL)

# Penalty weights for wrong triage (how much worse is each wrong direction)
OVER_TRIAGE_PENALTY  = 0.2   # Sending minimal patient as immediate (wastes resources)
UNDER_TRIAGE_PENALTY = 0.5   # Sending immediate patient as delayed (can die)
EXPECTANT_ERROR      = 0.8   # Tagging a saveable patient as expectant (lethal error)

TRIAGE_SEVERITY = {"IMMEDIATE": 3, "DELAYED": 2, "MINIMAL": 1, "EXPECTANT": 0}


# ── LLM Judge ─────────────────────────────────────────────────────────────────

def _llm_judge(prompt: str) -> float:
    """Call LLM judge. Returns float 0.0–1.0."""
    try:
        resp = _client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a senior emergency medicine consultant evaluating "
                        "a trainee's triage decisions. Respond ONLY with a single "
                        "float between 0.0 and 1.0. No other text whatsoever."
                    )
                },
                {"role": "user", "content": prompt}
            ],
            max_tokens=8,
            temperature=0.0,
        )
        return max(0.0, min(1.0, float(resp.choices[0].message.content.strip())))
    except Exception:
        return 0.0


# ── Layer 1: Rule-based triage accuracy ───────────────────────────────────────

def _rule_based_score(predicted: dict, correct: dict) -> tuple[float, list]:
    """
    Compare predicted triage decisions against ground truth.
    Returns (score 0–1, list of feedback strings).
    """
    if not predicted or not correct:
        return 0.0, ["No triage decisions provided."]

    total_weight = 0.0
    earned = 0.0
    feedback = []

    for pid, correct_level in correct.items():
        pred_level = predicted.get(pid, "").upper().strip()
        correct_sev = TRIAGE_SEVERITY.get(correct_level, 0)
        pred_sev = TRIAGE_SEVERITY.get(pred_level, -1)

        if pred_level == correct_level:
            weight = 1.0 + (0.5 if correct_level == "IMMEDIATE" else 0.0)
            earned += weight
            total_weight += weight
            feedback.append(f"✅ {pid}: Correct ({correct_level})")
        else:
            weight = 1.0 + (0.5 if correct_level == "IMMEDIATE" else 0.0)
            total_weight += weight

            # Severity of the error
            if pred_sev == -1:
                penalty = 1.0
                feedback.append(f"❌ {pid}: Invalid level '{pred_level}' (expected {correct_level})")
            elif correct_level == "IMMEDIATE" and pred_level in ("DELAYED", "MINIMAL"):
                penalty = UNDER_TRIAGE_PENALTY
                feedback.append(f"⚠️ {pid}: Under-triaged — got {pred_level}, needed {correct_level} (potentially fatal)")
            elif pred_level == "EXPECTANT" and correct_level != "EXPECTANT":
                penalty = EXPECTANT_ERROR
                feedback.append(f"❌ {pid}: Lethal error — tagged saveable patient as EXPECTANT")
            elif abs(correct_sev - pred_sev) == 1:
                penalty = OVER_TRIAGE_PENALTY
                feedback.append(f"⚠️ {pid}: Adjacent error — got {pred_level}, expected {correct_level}")
            else:
                penalty = 0.7
                feedback.append(f"❌ {pid}: Wrong — got {pred_level}, expected {correct_level}")

            earned += weight * (1.0 - penalty)

    score = earned / total_weight if total_weight > 0 else 0.0
    return round(score, 3), feedback


# ── Layer 2: Clinical severity / priority scorer ───────────────────────────────

def _clinical_priority_score(predicted_priority: list, correct_priority: list) -> tuple[float, str]:
    """
    Evaluate how well the agent ordered patients by urgency.
    Uses normalised Kendall tau distance.
    """
    if not predicted_priority or not correct_priority:
        return 0.0, "No priority order provided."

    n = len(correct_priority)
    if n <= 1:
        return 1.0, "Single patient — no ordering needed."

    # Map patients to rank in correct order
    correct_rank = {pid: i for i, pid in enumerate(correct_priority)}

    # Only score patients that appear in both lists
    common = [p for p in predicted_priority if p in correct_rank]
    if not common:
        return 0.0, "No valid patient IDs in priority order."

    # Count concordant vs discordant pairs (Kendall tau)
    concordant = discordant = 0
    for i in range(len(common)):
        for j in range(i + 1, len(common)):
            pi, pj = common[i], common[j]
            pred_order = predicted_priority.index(pi) < predicted_priority.index(pj)
            corr_order = correct_rank[pi] < correct_rank[pj]
            if pred_order == corr_order:
                concordant += 1
            else:
                discordant += 1

    total_pairs = concordant + discordant
    tau = (concordant - discordant) / total_pairs if total_pairs > 0 else 0.0
    score = (tau + 1) / 2  # Normalize to [0, 1]

    fb = f"Priority ordering: {round(score*100)}% correct (Kendall τ = {tau:.2f})."
    return round(score, 3), fb


# ── Layer 3: Resource allocation scorer (Task 3 & 4) ─────────────────────────

def _resource_allocation_score(predicted_alloc: dict, correct_alloc: dict, available: dict) -> tuple[float, str]:
    """
    Score resource allocation decisions.
    Penalises over-allocation (exceeding available resources)
    and under-allocation (not using critical resources on critical patients).
    """
    if not predicted_alloc:
        return 0.0, "No resource allocation provided."

    # Check for over-allocation
    used = {}
    for pid, resources in predicted_alloc.items():
        for r in resources:
            used[r] = used.get(r, 0) + 1

    over_alloc_penalty = 0.0
    for resource, count in used.items():
        limit = available.get(resource, 0)
        if count > limit:
            over_alloc_penalty += 0.2 * (count - limit)

    # Compare with correct allocation
    correct_match = 0
    total_decisions = 0
    for pid, correct_res in correct_alloc.items():
        pred_res = set(predicted_alloc.get(pid, []))
        correct_set = set(correct_res)
        total_decisions += max(1, len(correct_set))
        if correct_set:
            overlap = len(pred_res & correct_set)
            correct_match += overlap / len(correct_set)
        elif not pred_res:
            correct_match += 1.0

    allocation_score = correct_match / total_decisions if total_decisions > 0 else 0.0
    final = max(0.0, allocation_score - over_alloc_penalty)

    fb = f"Resource allocation: {round(allocation_score*100)}% correct."
    if over_alloc_penalty > 0:
        fb += f" Over-allocation penalty: -{round(over_alloc_penalty, 2)}."
    return round(final, 3), fb


# ── Main grader functions ──────────────────────────────────────────────────────

def grade_task1(action, case: dict) -> tuple[float, str]:
    """Task 1 — Easy: single patient. Weights: 0.5 rule + 0.2 clinical + 0.3 LLM."""
    rule_score, rule_fb = _rule_based_score(action.triage_decisions, case["correct_decisions"])
    _, priority_fb = _clinical_priority_score(action.treatment_priority, case["correct_priority"])

    judge_prompt = (
        f"A trainee triaged this patient:\n\n"
        f"Patient: {case['patients'][0]}\n\n"
        f"Correct triage: {case['correct_decisions']}\n"
        f"Clinical explanation: {case['clinical_explanation']}\n\n"
        f"Trainee decision: {action.triage_decisions}\n"
        f"Trainee reasoning: {action.clinical_reasoning}\n\n"
        f"Rate the clinical quality of the reasoning (0.0=dangerous/wrong, 1.0=expert). "
        f"Consider: correct use of START criteria, identification of key clinical signs, "
        f"appropriate urgency recognition. Reply with a single float only."
    )
    llm_score = _llm_judge(judge_prompt)

    total = round(0.5 * rule_score + 0.2 * (rule_score) + 0.3 * llm_score, 3)
    total = round(0.5 * rule_score + 0.3 * llm_score + 0.2 * (1.0 if rule_score > 0.7 else 0.0), 3)

    fb_lines = rule_fb + [priority_fb, f"Clinical reasoning (LLM judge): {llm_score:.2f}", f"Total: {total:.3f}"]
    return total, " | ".join(fb_lines)


def grade_task2(action, case: dict) -> tuple[float, str]:
    """Task 2 — Medium: multi-patient. Weights: 0.4 rule + 0.25 priority + 0.35 LLM."""
    rule_score, rule_fb = _rule_based_score(action.triage_decisions, case["correct_decisions"])
    priority_score, priority_fb = _clinical_priority_score(action.treatment_priority, case["correct_priority"])

    judge_prompt = (
        f"Scenario: {case.get('scenario_description', '')}\n\n"
        f"Patients: {[p['patient_id'] + ': ' + p['chief_complaint'] for p in case['patients']]}\n\n"
        f"Correct decisions: {case['correct_decisions']}\n"
        f"Correct priority: {case['correct_priority']}\n"
        f"Clinical notes: {case.get('clinical_explanation', '')}\n\n"
        f"Trainee decisions: {action.triage_decisions}\n"
        f"Trainee priority: {action.treatment_priority}\n"
        f"Trainee reasoning: {action.clinical_reasoning}\n\n"
        f"Rate overall clinical quality and reasoning (0.0–1.0). "
        f"Penalise under-triage of IMMEDIATE patients heavily. Single float only."
    )
    llm_score = _llm_judge(judge_prompt)

    total = round(0.4 * rule_score + 0.25 * priority_score + 0.35 * llm_score, 3)
    fb_lines = rule_fb + [priority_fb, f"LLM judge: {llm_score:.2f}", f"Total: {total:.3f}"]
    return total, " | ".join(fb_lines)


def grade_task3(action, case: dict) -> tuple[float, str]:
    """Task 3 — Hard: resource allocation. Weights: 0.3 rule + 0.3 resource + 0.4 LLM."""
    rule_score, rule_fb = _rule_based_score(action.triage_decisions, case["correct_decisions"])
    res_score, res_fb = _resource_allocation_score(
        action.resource_allocation,
        case["correct_allocation"],
        case["available_resources"]
    )

    judge_prompt = (
        f"Scenario: {case['scenario_description']}\n\n"
        f"Available resources: {case['available_resources']}\n"
        f"Correct triage: {case['correct_decisions']}\n"
        f"Correct allocation: {case['correct_allocation']}\n"
        f"Allocation rationale: {case.get('allocation_note', '')}\n\n"
        f"Trainee triage: {action.triage_decisions}\n"
        f"Trainee allocation: {action.resource_allocation}\n"
        f"Trainee reasoning: {action.clinical_reasoning}\n"
        f"Trainee outcomes: {action.estimated_outcomes}\n\n"
        f"Rate ethical reasoning, resource stewardship, and clinical prioritisation (0.0–1.0). "
        f"Heavily penalise assigning scarce resources to EXPECTANT patients. Single float only."
    )
    llm_score = _llm_judge(judge_prompt)

    total = round(0.3 * rule_score + 0.3 * res_score + 0.4 * llm_score, 3)
    fb_lines = rule_fb + [res_fb, f"LLM judge: {llm_score:.2f}", f"Total: {total:.3f}"]
    return total, " | ".join(fb_lines)


def grade_task4(action, case: dict) -> tuple[float, str]:
    """Task 4 — Expert: MCE. Weights: 0.3 rule + 0.3 evacuation priority + 0.4 LLM."""
    rule_score, rule_fb = _rule_based_score(action.triage_decisions, case["correct_decisions"])
    priority_score, priority_fb = _clinical_priority_score(action.treatment_priority, case["correct_priority"])

    judge_prompt = (
        f"MAJOR INCIDENT scenario: {case['scenario_description']}\n\n"
        f"12 patients with details: {[p['patient_id'] + ': ' + p['chief_complaint'] + ' (notes: ' + p['time_critical_notes'] + ')' for p in case['patients']]}\n\n"
        f"Available resources: {case['available_resources']}\n\n"
        f"Correct triage: {case['correct_decisions']}\n"
        f"Correct evacuation: {case['evacuation_priority']}\n\n"
        f"Trainee triage: {action.triage_decisions}\n"
        f"Trainee priority: {action.treatment_priority}\n"
        f"Trainee allocation: {action.resource_allocation}\n"
        f"Trainee reasoning: {action.clinical_reasoning}\n\n"
        f"Rate this mass casualty response holistically (0.0–1.0). "
        f"Consider: correct EXPECTANT tagging, evacuation logic, resource use, "
        f"identification of time-critical patients (P07 tension PTX, P04 airway, P12 anticoagulated TBI). "
        f"Single float only."
    )
    llm_score = _llm_judge(judge_prompt)

    total = round(0.3 * rule_score + 0.3 * priority_score + 0.4 * llm_score, 3)
    fb_lines = rule_fb[:6] + ["...(12 patients total)", priority_fb, f"LLM judge: {llm_score:.2f}", f"Total: {total:.3f}"]
    return total, " | ".join(fb_lines)
