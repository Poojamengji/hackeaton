# tasks.py
from space_debris_env import SpaceDebrisEnv, Action
import numpy as np

class Grader:
    @staticmethod
    def grade(info: dict, reward_sum: float, steps: int) -> float:
        if info.get("collision"): return 0.0
        if not info.get("success"): return 0.1 * (1.0 - steps/500)
        
        # Success score based on efficiency
        score = 0.5 + 0.5 * (1.0 - steps/500)
        return min(1.0, score)

def task_1():
    """Basic de-orbiting in low-risk environment."""
    env = SpaceDebrisEnv(difficulty=1)
    return env, Grader()

def task_2():
    """Collision-aware de-orbiting with moving debris."""
    env = SpaceDebrisEnv(difficulty=2)
    return env, Grader()

def task_3():
    """Complex multi-object coordination in dense debris fields."""
    env = SpaceDebrisEnv(difficulty=3)
    return env, Grader()
