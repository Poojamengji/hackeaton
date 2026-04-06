from fastapi import FastAPI, HTTPException
from .models import Action, Observation, State, Reward
from .tasks import TASKS
from typing import Dict

app = FastAPI(title="SpaceDebrisEnv API")

# Global environment instance
current_env = None
current_task_id = None

@app.post("/reset", response_model=Observation)
async def reset(task_id: str = "task_1"):
    global current_env, current_task_id
    if task_id not in TASKS:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    current_task_id = task_id
    env_fn, _ = TASKS[task_id]()
    current_env = env_fn
    return current_env._get_observation()

@app.post("/step")
async def step(action: Action):
    global current_env
    if current_env is None:
        raise HTTPException(status_code=400, detail="Environment not initialized. Call /reset first.")
    
    obs, reward, terminated, truncated, info = current_env.step(action)
    
    # Get grade if done
    score = 0.0
    if terminated or truncated:
        _, grader = TASKS[current_task_id]()
        score = grader.grade(info, current_env.state())
        
    return {
        "observation": obs,
        "reward": reward,
        "terminated": terminated,
        "truncated": truncated,
        "info": info,
        "score": score
    }

@app.get("/state", response_model=State)
async def get_state():
    global current_env
    if current_env is None:
        raise HTTPException(status_code=400, detail="Environment not initialized. Call /reset first.")
    return current_env.state()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3000)
