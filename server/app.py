import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI
from server.environment import ClinicalTriageEnvironment
from models import TriageAction

app = FastAPI(title="ClinicalTriageEnv")
env = ClinicalTriageEnvironment()

@app.post("/reset")
def reset():
    obs = env.reset()
    return obs.__dict__

@app.post("/step")
def step(action: TriageAction):
    obs = env.step(action)
    return obs.__dict__

@app.get("/state")
def state():
    return env.state().__dict__

@app.get("/")
def health():
    return {"status": "ok", "env": "ClinicalTriageEnv"}
