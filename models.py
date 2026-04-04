from pydantic import BaseModel
from typing import Optional
from dataclasses import dataclass, field

class TriageAction(BaseModel):
    task_id: int = 1
    triage_decisions: dict = {}
    treatment_priority: list = []
    resource_allocation: dict = {}
    clinical_reasoning: str = ""
    estimated_outcomes: dict = {}

class TriageObservation(BaseModel):
    task_id: int = 1
    task_description: str = ""
    patients: list = []
    available_resources: dict = {}
    time_pressure: str = ""
    reward: float = 0.0
    done: bool = False
    feedback: str = ""
    correct_decisions: dict = {}

class TriageState(BaseModel):
    episode_id: str = ""
    step_count: int = 0
    current_task: int = 1
    total_reward: float = 0.0
    task_rewards: dict = {}
    tasks_completed: list = []
    patients_seen: int = 0
