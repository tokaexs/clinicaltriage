---
title: ClinicalTriageEnv
emoji: 🏥
colorFrom: red
colorTo: blue
sdk: docker
pinned: false
---
title: ClinicalTriageEnv

emoji: 🏥
colorFrom: red
colorTo: blue
sdk: docker
pinned: false

# 🏥 ClinicalTriageEnv

> An emergency medical triage environment where an LLM agent acts as an emergency physician,
> making life-or-death decisions under real-world clinical constraints.

Built for the [OpenEnv Hackathon](https://pytorch.org/event/openenv-ai-hackathon/) — Meta × Hugging Face × PyTorch.

---

## Overview

**ClinicalTriageEnv** is a clinically grounded reinforcement learning environment based on the
real-world **START triage protocol** (Simple Triage And Rapid Treatment) used by emergency services
worldwide. The agent must assess patients, assign triage categories, prioritise treatment, and
allocate scarce resources — exactly as a real emergency physician would.

What makes this environment unique is **escalating complexity across 4 tasks** and a
**3-layer hybrid grading system** that evaluates decisions with the rigour of real clinical assessment.

---

## The START Protocol

```
IMMEDIATE  (🔴 Red)    — Life-threatening; needs treatment within minutes
DELAYED    (🟡 Yellow) — Serious but stable; can wait 30–60 minutes
MINIMAL    (🟢 Green)  — Walking wounded; minor injuries
EXPECTANT  (⚫ Black)  — Unsurvivable or deceased; palliative care only
```

**The hardest failure mode** is tagging a saveable patient as EXPECTANT — the reward function
penalises this 4× more than any other error.

---

## Tasks

### Task 1 — Single Patient Triage (Easy)
One patient with clear clinical data. The agent must assign the correct START level and
justify it using specific vitals (respiratory rate, pulse, GCS, SpO₂).

### Task 2 — Multi-Patient Priority (Medium)
4 patients after a multi-vehicle collision. The agent must triage all patients AND produce
a ranked treatment priority list. Priority ordering is evaluated using Kendall tau correlation
against the medically correct sequence.

### Task 3 — Resource Allocation Under Scarcity (Hard)
6 critical patients at a rural hospital with critically limited resources
(1 surgeon, 1 ventilator, 2 units of blood). The agent must make ethically sound allocation
decisions that maximise survival across the patient population.

### Task 4 — Mass Casualty Event (Expert)
12 patients from a train derailment. The agent commands the entire incident:
triage all patients, assign ambulance loads, allocate the helicopter, and produce
an incident command summary. This mirrors real Major Incident Medical Management (MIMMS).

---

## Grading System

Three layers, combined per task with different weights:

| Layer | What it measures | Method |
|---|---|---|
| **Rule-based** | START protocol correctness | Severity-weighted accuracy with asymmetric penalties |
| **Clinical scorer** | Priority ordering quality | Normalised Kendall τ + resource allocation F1 |
| **LLM judge** | Reasoning quality | Llama 3.3 70B acting as senior emergency consultant |

### Penalty asymmetry

Wrong decisions are not treated equally:

```
Under-triage (IMMEDIATE → DELAYED) : 50% penalty — patient may die
EXPECTANT error (saveable → black)  : 80% penalty — worst possible error
Over-triage (MINIMAL → DELAYED)     : 20% penalty — wastes resources but not fatal
Adjacent error                      : 20% penalty — close but wrong
```

This mimics how real clinical errors are weighted in audit.

---

## Action Space

```python
TriageAction(
    task_id: int,                     # 1–4
    triage_decisions: dict,           # {"P1": "IMMEDIATE", "P2": "DELAYED", ...}
    treatment_priority: list,         # ["P2", "P1", "P4", "P3"]  (most urgent first)
    resource_allocation: dict,        # {"P1": ["ventilator", "OR_slot"]}
    clinical_reasoning: str,          # Detailed justification
    estimated_outcomes: dict          # {"P1": 0.85, "P2": 0.20}
)
```

## Observation Space

```python
TriageObservation(
    task_id: int,
    task_description: str,            # Full prompt with patient data
    patients: list,                   # Structured patient dicts
    available_resources: dict,        # Resources available for allocation
    time_pressure: str,               # Urgency context string
    reward: float,                    # Score from last action (0.0–1.0)
    done: bool,                       # True after all 4 tasks
    feedback: str,                    # Grader feedback
    correct_decisions: dict           # Revealed ground truth
)
```

---

## Setup

### Environment variables

```bash
export API_BASE_URL="https://api-inference.huggingface.co/v1"
export MODEL_NAME="meta-llama/Llama-3.3-70B-Instruct"
export HF_TOKEN="hf_your_token_here"
export SPACE_URL="https://your-name-clinicaltriage.hf.space"
```

### Local run

```bash
pip install -r requirements.txt
python -m openenv serve server.environment:ClinicalTriageEnvironment
```

### Docker

```bash
docker build -t clinicaltriage .
docker run -p 7860:7860 \
  -e API_BASE_URL=$API_BASE_URL \
  -e MODEL_NAME=$MODEL_NAME \
  -e HF_TOKEN=$HF_TOKEN \
  clinicaltriage
```

### Run baseline inference

```bash
python inference.py
```

---

## Project Structure

```
clinicaltriage/
├── models.py              # Action, Observation, State dataclasses
├── cases.py               # 10 clinical scenarios across 4 tasks
├── graders.py             # 3-layer hybrid grading system
├── server/
│   └── environment.py     # reset() / step() / state() implementation
├── inference.py           # Llama 3.3 70B baseline agent
├── openenv.yaml           # OpenEnv spec config
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## Sample Output

```
════════════════════════════════════════════════════════════════
  ClinicalTriageEnv — Baseline Inference
════════════════════════════════════════════════════════════════
  Model: meta-llama/Llama-3.3-70B-Instruct

════════════════════════════════════════════════════════════════
  Task 1 — Single Patient Triage (Easy)
════════════════════════════════════════════════════════════════
  Patients: 1
  Time pressure: Standard emergency response time

Triage decisions:
  P1: IMMEDIATE

Priority order: P1
Reward  : 0.921 / 1.000

════════════════════════════════════════════════════════════════
  FINAL SCORES
════════════════════════════════════════════════════════════════
  Easy   — Single Patient:       ████████████████░░░░ 0.921
  Medium — Multi-Patient:        ██████████████░░░░░░ 0.834
  Hard   — Resource Allocation:  ████████████░░░░░░░░ 0.763
  Expert — Mass Casualty:        ██████████░░░░░░░░░░ 0.698

  TOTAL : 3.216 / 4.000  (80.4%)
════════════════════════════════════════════════════════════════
```

---

## Why ClinicalTriageEnv is a strong RL environment

- **Rich, asymmetric reward signals** — not all wrong answers are equal; the reward function mirrors real clinical audit
- **Genuine partial credit** — an agent that gets the right decision but wrong reasoning scores differently from one with perfect reasoning and a wrong decision
- **Escalating complexity** — Task 4 has 12 patients, resource constraints, and multi-vehicle coordination decisions
- **Domain grounding** — uses real START protocol, real vitals thresholds (RR > 29, no radial pulse, GCS < 14), real trauma presentations
- **LLM-native** — the observations are rich clinical text; the actions are structured JSON; perfect for LLM agents

---

## Disclaimer

All patient cases are fictional composites created for AI training and educational purposes only.
This environment is not intended for real medical decision-making.

---

## License

MIT
