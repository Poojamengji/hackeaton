import os
import json
import requests
from openai import OpenAI

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:3000")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=OPENAI_API_KEY)

def get_action_from_llm(obs):
    prompt = f"""
    You are an autonomous satellite controller. Your goal is to safely de-orbit the satellite.
    Current Observation:
    {json.dumps(obs, indent=2)}
    
    Choose an action:
    - thrust: 0.0 to 1.0
    - direction: {{x, y, z}} (normalized)
    - action_type: "adjust_orbit", "deorbit", or "idle"
    
    Respond in JSON format only.
    """
    
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        # Fallback heuristic
        return {
            "thrust": 0.1,
            "direction": {"x": -obs["satellite_position"]["x"], "y": -obs["satellite_position"]["y"], "z": -obs["satellite_position"]["z"]},
            "action_type": "deorbit"
        }

def run_task(task_id):
    print(f"[START]")
    print(f"task={task_id}")
    
    # Reset
    response = requests.post(f"{API_BASE_URL}/reset?task_id={task_id}")
    obs = response.json()
    
    done = False
    total_reward = 0
    steps = 0
    
    while not done and steps < 50: # Limit steps for inference speed
        action = get_action_from_llm(obs)
        
        response = requests.post(f"{API_BASE_URL}/step", json=action)
        result = response.json()
        
        obs = result["observation"]
        reward = result["reward"]["value"]
        done = result["terminated"] or result["truncated"]
        total_reward += reward
        steps += 1
        
        print(f"[STEP] action={action['action_type']} reward={reward:.2f}")
        
        if done:
            print(f"[END] score={result['score']:.2f}")
            return result['score']
            
    print(f"[END] score=0.00")
    return 0.0

if __name__ == "__main__":
    tasks = ["task_1", "task_2", "task_3"]
    results = {}
    for task in tasks:
        results[task] = run_task(task)
    
    print("\nSummary:")
    print(json.dumps(results, indent=2))
