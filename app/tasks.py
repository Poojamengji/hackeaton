from .env import SpaceDebrisEnv
from .grader import Grader

def get_task_1():
    """Easy: Low debris, focus on deorbiting."""
    env = SpaceDebrisEnv(difficulty=1)
    return env, Grader()

def get_task_2():
    """Medium: Moving debris present."""
    env = SpaceDebrisEnv(difficulty=2)
    return env, Grader()

def get_task_3():
    """Hard: Dense debris + limited fuel."""
    env = SpaceDebrisEnv(difficulty=3)
    # Manually reduce fuel for hard task
    env.satellite.fuel = 50.0
    return env, Grader()

TASKS = {
    "task_1": get_task_1,
    "task_2": get_task_2,
    "task_3": get_task_3
}
