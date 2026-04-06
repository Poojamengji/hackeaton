from .models import State

class Grader:
    @staticmethod
    def grade(info: dict, state: State) -> float:
        if info.get("collision"):
            return 0.0
        
        if info.get("success"):
            # Score based on fuel remaining and steps taken
            fuel_score = state.satellite.fuel / 100.0
            step_score = 1.0 - (state.step_count / state.max_steps)
            return 0.5 + 0.25 * fuel_score + 0.25 * step_score
        
        # Partial credit for reducing altitude
        sat_pos = [state.satellite.position.x, state.satellite.position.y, state.satellite.position.z]
        import math
        dist = math.sqrt(sum(x*x for x in sat_pos))
        altitude = dist - 100.0
        
        # If they didn't crash but didn't succeed, give credit for how close they got
        progress = max(0.0, 1.0 - (altitude / 150.0))
        return progress * 0.3
