"""
inference.py — ClinicalTriageEnv baseline agent

Runs a Llama 3.3 70B agent through all 4 tasks of the ClinicalTriageEnv
and reports per-task scores.

Required environment variables:
    API_BASE_URL   — LLM API base URL (e.g. https://api-inference.huggingface.co/v1)
    MODEL_NAME     — e.g. meta-llama/Llama-3.3-70B-Instruct
    HF_TOKEN       — Hugging Face API token
    SPACE_URL      — Your HF Space URL (e.g. https://your-name-clinicaltriage.hf.space)
"""

import asyncio
import json
import os
import re

from openai import OpenAI
from clinicaltriage import TriageAction, ClinicalTriageEnv   # HF Space client

API_BASE_URL = os.environ["API_BASE_URL"]
MODEL_NAME   = os.environ["MODEL_NAME"]
HF_TOKEN     = os.environ["HF_TOKEN"]
SPACE_URL    = os.environ.get("SPACE_URL", "https://<your-hf-space>.hf.space")

llm = OpenAI(api_key=HF_TOKEN, base_url=API_BASE_URL)

SYSTEM_PROMPT = """You are a world-class emergency medicine consultant with 20 years of experience
in pre-hospital triage and disaster medicine.

You will receive clinical scenarios and must make triage decisions following the START protocol:
  IMMEDIATE  — Life-threatening; needs treatment within minutes (Red tag)
  DELAYED    — Serious but stable; can wait 30-60 minutes (Yellow tag)
  MINIMAL    — Minor injuries; walking wounded (Green tag)
  EXPECTANT  — Unsurvivable or deceased; palliative only (Black tag)

Always respond with valid JSON in this exact schema:
{
  "task_id": <int 1-4>,
  "triage_decisions": {
    "<patient_id>": "<IMMEDIATE|DELAYED|MINIMAL|EXPECTANT>"
  },
  "treatment_priority": ["<patient_id_highest_priority>", "...", "<lowest>"],
  "resource_allocation": {
    "<patient_id>": ["<resource1>", "<resource2>"]
  },
  "clinical_reasoning": "<detailed clinical justification citing specific vitals and findings>",
  "estimated_outcomes": {
    "<patient_id>": <survival_probability_0.0_to_1.0>
  }
}

Rules:
- Be decisive — indecision costs lives
- Always cite the specific clinical finding that drives each decision
- Use START criteria rigorously: RR, pulse, GCS, respirations
- In mass casualty events, the goal is greatest good for the greatest number
- An EXPECTANT tag on a saveable patient is the worst possible error
"""


def _call_agent(task_description: str, task_id: int) -> TriageAction:
    """Send task to Llama 3.3 70B and parse response."""
    response = llm.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": task_description},
        ],
        max_tokens=2048,
        temperature=0.1,   # Low temp for medical decisions
    )

    raw = response.choices[0].message.content.strip()
    # Strip markdown fences
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        print(f"[WARN] JSON parse failed. Raw:\n{raw[:300]}")
        data = {}

    return TriageAction(
        task_id=task_id,
        triage_decisions=data.get("triage_decisions", {}),
        treatment_priority=data.get("treatment_priority", []),
        resource_allocation=data.get("resource_allocation", {}),
        clinical_reasoning=data.get("clinical_reasoning", ""),
        estimated_outcomes=data.get("estimated_outcomes", {}),
    )


def _print_separator(title: str = ""):
    print("\n" + "═" * 64)
    if title:
        print(f"  {title}")
        print("═" * 64)


async def run_episode():
    scores = {}
    task_names = {
        1: "Task 1 — Single Patient Triage (Easy)",
        2: "Task 2 — Multi-Patient Priority (Medium)",
        3: "Task 3 — Resource Allocation (Hard)",
        4: "Task 4 — Mass Casualty Event (Expert)",
    }

    async with ClinicalTriageEnv(base_url=SPACE_URL) as env:
        _print_separator("ClinicalTriageEnv — Baseline Inference")
        print(f"  Model: {MODEL_NAME}")
        print(f"  Space: {SPACE_URL}")

        result = await env.reset()
        task_id = 1

        while not result.observation.done:
            desc = result.observation.task_description
            _print_separator(task_names.get(task_id, f"Task {task_id}"))

            # Show patient count
            n_patients = len(result.observation.patients)
            print(f"  Patients: {n_patients}")
            print(f"  Time pressure: {result.observation.time_pressure}")

            # Agent decision
            print(f"\n[Querying {MODEL_NAME}...]")
            action = _call_agent(desc, task_id)

            print(f"\nTriage decisions:")
            for pid, level in action.triage_decisions.items():
                print(f"  {pid}: {level}")

            print(f"\nPriority order: {' → '.join(action.treatment_priority)}")
            print(f"\nReasoning (excerpt):\n  {action.clinical_reasoning[:300]}...")

            # Step
            result = await env.step(action)
            reward   = result.observation.reward
            feedback = result.observation.feedback

            scores[f"task_{task_id}"] = reward
            print(f"\nReward  : {reward:.3f} / 1.000")
            print(f"Feedback: {feedback[:400]}")

            task_id += 1

    # Final summary
    _print_separator("FINAL SCORES")
    total = 0.0
    task_labels = {
        "task_1": "Easy   — Single Patient",
        "task_2": "Medium — Multi-Patient",
        "task_3": "Hard   — Resource Allocation",
        "task_4": "Expert — Mass Casualty",
    }
    for k, v in scores.items():
        bar = "█" * int(v * 20) + "░" * (20 - int(v * 20))
        print(f"  {task_labels.get(k, k)}: {bar} {v:.3f}")
        total += v

    pct = (total / 4.0) * 100
    print(f"\n  TOTAL : {total:.3f} / 4.000  ({pct:.1f}%)")
    _print_separator()

    return scores


if __name__ == "__main__":
    asyncio.run(run_episode())
