import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from fastapi import FastAPI
from server.environment import ClinicalTriageEnvironment
from models import TriageAction

app = FastAPI(title="ClinicalTriageEnv")
env = ClinicalTriageEnvironment()

@app.post("/reset")
def reset():
    obs = env.reset()
    return obs.dict()

@app.post("/step")
def step(action: TriageAction):
    obs = env.step(action)
    return obs.dict()

@app.get("/state")
def state():
    return env.state().dict()

@app.get("/")
def health():
    return {"status": "ok", "env": "ClinicalTriageEnv"}

def main():
    import uvicorn
    uvicorn.run("server.app:app", host="0.0.0.0", port=7860)

if __name__ == "__main__":
    main()
