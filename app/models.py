from pydantic import BaseModel, Field
from typing import List, Optional, Tuple, Dict, Any
from enum import Enum

class ActionType(str, Enum):
    ADJUST_ORBIT = "adjust_orbit"
    DEORBIT = "deorbit"
    IDLE = "idle"

class Vector3D(BaseModel):
    x: float
    y: float
    z: float

class Action(BaseModel):
    thrust: float = Field(..., ge=0.0, le=1.0)
    direction: Vector3D
    action_type: ActionType

class Entity(BaseModel):
    position: Vector3D
    velocity: Vector3D

class Satellite(Entity):
    fuel: float

class Observation(BaseModel):
    satellite_position: Vector3D
    satellite_velocity: Vector3D
    fuel_remaining: float
    nearest_debris_distance: float
    altitude: float
    collision_risk_score: float

class Reward(BaseModel):
    value: float
    components: Dict[str, float]

class State(BaseModel):
    satellite: Satellite
    debris: List[Entity]
    target_altitude: float
    step_count: int
    max_steps: int
    terminated: bool
    truncated: bool
    collision: bool
    success: bool
