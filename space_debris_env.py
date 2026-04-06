import { pydantic_model_creator } from "pydantic"; // This is a placeholder for the concept
# In Python, we would use:
# from pydantic import BaseModel
# class Observation(BaseModel): ...

# space_debris_env.py
import numpy as np
from typing import List, Tuple, Dict, Any
from pydantic import BaseModel

class Vector2D(BaseModel):
    x: float
    y: float

class Entity(BaseModel):
    pos: Vector2D
    vel: Vector2D

class Satellite(Entity):
    fuel: float

class Observation(BaseModel):
    satellite: Satellite
    debris: List[Entity]
    target_altitude: float
    step_count: int
    max_steps: int

class Action(BaseModel):
    thrust_x: float  # -1.0 to 1.0
    thrust_y: float  # -1.0 to 1.0
    deploy_parachute: bool

class Reward(BaseModel):
    value: float
    components: Dict[str, float]

class SpaceDebrisEnv:
    def __init__(self, difficulty: int = 1):
        self.G = 0.1
        self.EARTH_RADIUS = 100.0
        self.DE_ORBIT_ALTITUDE = 120.0
        self.difficulty = difficulty
        self.reset()

    def reset(self) -> Observation:
        angle = np.random.uniform(0, 2 * np.pi)
        radius = np.random.uniform(200, 250)
        speed = np.sqrt(self.G * 1000 / radius)
        
        self.satellite = Satellite(
            pos=Vector2D(x=np.cos(angle) * radius, y=np.sin(angle) * radius),
            vel=Vector2D(x=-np.sin(angle) * speed, y=np.cos(angle) * speed),
            fuel=100.0
        )
        
        self.debris = self._generate_debris()
        self.step_count = 0
        self.max_steps = 500
        self.terminated = False
        self.truncated = False
        
        return self.state()

    def _generate_debris(self) -> List[Entity]:
        debris = []
        count = 0 if self.difficulty == 1 else (5 if self.difficulty == 2 else 15)
        for _ in range(count):
            angle = np.random.uniform(0, 2 * np.pi)
            radius = np.random.uniform(150, 300)
            speed = np.sqrt(self.G * 1000 / radius) * np.random.uniform(0.9, 1.1)
            debris.append(Entity(
                pos=Vector2D(x=np.cos(angle) * radius, y=np.sin(angle) * radius),
                vel=Vector2D(x=-np.sin(angle) * speed, y=np.cos(angle) * speed)
            ))
        return debris

    def state(self) -> Observation:
        return Observation(
            satellite=self.satellite,
            debris=self.debris,
            target_altitude=self.DE_ORBIT_ALTITUDE,
            step_count=self.step_count,
            max_steps=self.max_steps
        )

    def step(self, action: Action) -> Tuple[Observation, Reward, bool, bool, Dict]:
        self.step_count += 1
        
        # Apply thrust
        thrust_mag = np.sqrt(action.thrust_x**2 + action.thrust_y**2)
        actual_thrust_x = action.thrust_x * min(1.0, self.satellite.fuel / 10.0)
        actual_thrust_y = action.thrust_y * min(1.0, self.satellite.fuel / 10.0)
        
        self.satellite.vel.x += actual_thrust_x * 0.1
        self.satellite.vel.y += actual_thrust_y * 0.1
        self.satellite.fuel = max(0.0, self.satellite.fuel - thrust_mag * 0.5)
        
        # Physics update
        self._update_entity(self.satellite)
        for d in self.debris:
            self._update_entity(d)
            
        # Collision checks
        collision = False
        for d in self.debris:
            dist = np.sqrt((self.satellite.pos.x - d.pos.x)**2 + (self.satellite.pos.y - d.pos.y)**2)
            if dist < 5.0:
                collision = True
                self.terminated = True
                
        dist_to_earth = np.sqrt(self.satellite.pos.x**2 + self.satellite.pos.y**2)
        if dist_to_earth < self.EARTH_RADIUS:
            self.terminated = True
            
        success = False
        if action.deploy_parachute and dist_to_earth < self.DE_ORBIT_ALTITUDE:
            success = True
            self.terminated = True
            
        if self.step_count >= self.max_steps:
            self.truncated = True
            
        reward = self._calculate_reward(action, collision, success)
        
        return self.state(), reward, self.terminated, self.truncated, {"success": success, "collision": collision}

    def _update_entity(self, e: Entity):
        r2 = e.pos.x**2 + e.pos.y**2
        r = np.sqrt(r2)
        force = (self.G * 1000) / r2
        ax = -force * (e.pos.x / r)
        ay = -force * (e.pos.y / r)
        
        e.vel.x += ax
        e.vel.y += ay
        e.pos.x += e.vel.x
        e.pos.y += e.vel.y

    def _calculate_reward(self, action: Action, collision: bool, success: bool) -> Reward:
        components = {"step": -0.1}
        dist_to_earth = np.sqrt(self.satellite.pos.x**2 + self.satellite.pos.y**2)
        altitude = dist_to_earth - self.EARTH_RADIUS
        
        components["proximity"] = (200 - altitude) * 0.01
        if collision: components["collision"] = -100.0
        if success: components["success"] = 200.0
        
        thrust_mag = np.sqrt(action.thrust_x**2 + action.thrust_y**2)
        components["fuel"] = -thrust_mag * 0.2
        
        return Reward(value=sum(components.values()), components=components)
