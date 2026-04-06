import numpy as np
from .models import State, Action, Observation, Reward, Vector3D, Satellite, Entity, ActionType
from typing import List, Tuple, Dict

class SpaceDebrisEnv:
    def __init__(self, difficulty: int = 1):
        self.G = 0.1
        self.EARTH_RADIUS = 100.0
        self.SAFE_DEORBIT_ALTITUDE = 20.0
        self.difficulty = difficulty
        self.reset()

    def reset(self, difficulty: int = None) -> Observation:
        if difficulty is not None:
            self.difficulty = difficulty
            
        # Initialize satellite in a stable orbit
        angle = np.random.uniform(0, 2 * np.pi)
        radius = 200.0 + np.random.uniform(0, 50.0)
        speed = np.sqrt(self.G * 1000 / radius)
        
        pos = np.array([np.cos(angle) * radius, np.sin(angle) * radius, np.random.uniform(-10, 10)])
        vel = np.array([-np.sin(angle) * speed, np.cos(angle) * speed, 0.0])
        
        self.satellite = Satellite(
            position=Vector3D(x=pos[0], y=pos[1], z=pos[2]),
            velocity=Vector3D(x=vel[0], y=vel[1], z=vel[2]),
            fuel=100.0
        )
        
        self.debris = self._generate_debris()
        self.step_count = 0
        self.max_steps = 500
        self.terminated = False
        self.truncated = False
        self.collision = False
        self.success = False
        
        return self._get_observation()

    def _generate_debris(self) -> List[Entity]:
        debris = []
        # Task 1: 0, Task 2: 10, Task 3: 30
        count = 0 if self.difficulty == 1 else (10 if self.difficulty == 2 else 30)
        for _ in range(count):
            angle = np.random.uniform(0, 2 * np.pi)
            radius = np.random.uniform(120, 300)
            speed = np.sqrt(self.G * 1000 / radius) * np.random.uniform(0.95, 1.05)
            
            pos = np.array([np.cos(angle) * radius, np.sin(angle) * radius, np.random.uniform(-50, 50)])
            vel = np.array([-np.sin(angle) * speed, np.cos(angle) * speed, np.random.uniform(-0.1, 0.1)])
            
            debris.append(Entity(
                position=Vector3D(x=pos[0], y=pos[1], z=pos[2]),
                velocity=Vector3D(x=vel[0], y=vel[1], z=vel[2])
            ))
        return debris

    def _get_observation(self) -> Observation:
        sat_pos = np.array([self.satellite.position.x, self.satellite.position.y, self.satellite.position.z])
        dist_to_earth = np.linalg.norm(sat_pos)
        altitude = dist_to_earth - self.EARTH_RADIUS
        
        nearest_dist = float('inf')
        for d in self.debris:
            d_pos = np.array([d.position.x, d.position.y, d.position.z])
            dist = np.linalg.norm(sat_pos - d_pos)
            if dist < nearest_dist:
                nearest_dist = dist
        
        if not self.debris:
            nearest_dist = 1000.0
            
        collision_risk = 1.0 / (nearest_dist + 1.0)
        
        return Observation(
            satellite_position=self.satellite.position,
            satellite_velocity=self.satellite.velocity,
            fuel_remaining=self.satellite.fuel,
            nearest_debris_distance=nearest_dist,
            altitude=altitude,
            collision_risk_score=collision_risk
        )

    def state(self) -> State:
        return State(
            satellite=self.satellite,
            debris=self.debris,
            target_altitude=self.SAFE_DEORBIT_ALTITUDE,
            step_count=self.step_count,
            max_steps=self.max_steps,
            terminated=self.terminated,
            truncated=self.truncated,
            collision=self.collision,
            success=self.success
        )

    def step(self, action: Action) -> Tuple[Observation, Reward, bool, bool, Dict]:
        if self.terminated or self.truncated:
            return self._get_observation(), Reward(value=0, components={}), self.terminated, self.truncated, {}

        self.step_count += 1
        
        # Apply thrust
        if action.action_type != ActionType.IDLE:
            thrust_dir = np.array([action.direction.x, action.direction.y, action.direction.z])
            norm = np.linalg.norm(thrust_dir)
            if norm > 0:
                thrust_dir = thrust_dir / norm
                
            # Fuel check
            fuel_cost = action.thrust * 2.0
            if self.satellite.fuel >= fuel_cost:
                dv = thrust_dir * action.thrust * 0.5
                self.satellite.velocity.x += dv[0]
                self.satellite.velocity.y += dv[1]
                self.satellite.velocity.z += dv[2]
                self.satellite.fuel -= fuel_cost
            else:
                # Partial thrust if low fuel
                dv = thrust_dir * (self.satellite.fuel / 2.0) * 0.5
                self.satellite.velocity.x += dv[0]
                self.satellite.velocity.y += dv[1]
                self.satellite.velocity.z += dv[2]
                self.satellite.fuel = 0.0

        # Physics update
        self._update_entity(self.satellite)
        for d in self.debris:
            self._update_entity(d)
            
        # Collision checks
        sat_pos = np.array([self.satellite.position.x, self.satellite.position.y, self.satellite.position.z])
        for d in self.debris:
            d_pos = np.array([d.position.x, d.position.y, d.position.z])
            if np.linalg.norm(sat_pos - d_pos) < 5.0:
                self.collision = True
                self.terminated = True
                
        dist_to_earth = np.linalg.norm(sat_pos)
        altitude = dist_to_earth - self.EARTH_RADIUS
        
        if altitude < 0:
            self.terminated = True
            # Check if it was a controlled deorbit
            if action.action_type == ActionType.DEORBIT and np.linalg.norm([self.satellite.velocity.x, self.satellite.velocity.y, self.satellite.velocity.z]) < 2.0:
                self.success = True
            else:
                self.collision = True # Crashed into Earth
                
        if action.action_type == ActionType.DEORBIT and altitude < self.SAFE_DEORBIT_ALTITUDE:
            self.success = True
            self.terminated = True
            
        if self.step_count >= self.max_steps:
            self.truncated = True
            
        obs = self._get_observation()
        reward = self._calculate_reward(action, obs)
        
        return obs, reward, self.terminated, self.truncated, {"success": self.success, "collision": self.collision}

    def _update_entity(self, e: Entity):
        pos = np.array([e.position.x, e.position.y, e.position.z])
        r2 = np.sum(pos**2)
        r = np.sqrt(r2)
        
        # Gravity
        force = (self.G * 1000) / r2
        acc = -force * (pos / r)
        
        e.velocity.x += acc[0]
        e.velocity.y += acc[1]
        e.velocity.z += acc[2]
        
        e.position.x += e.velocity.x
        e.position.y += e.velocity.y
        e.position.z += e.velocity.z

    def _calculate_reward(self, action: Action, obs: Observation) -> Reward:
        components = {}
        
        # 1. Reward for reducing altitude
        # Initial altitude is around 100-150. Target is < 20.
        components["altitude_reduction"] = (200.0 - obs.altitude) * 0.01
        
        # 2. Reward for avoiding debris
        if obs.nearest_debris_distance < 20:
            components["debris_proximity_penalty"] = -1.0 / (obs.nearest_debris_distance + 0.1)
        else:
            components["debris_avoidance_bonus"] = 0.1
            
        # 3. Fuel efficiency
        thrust_penalty = -action.thrust * 0.5
        components["fuel_usage_penalty"] = thrust_penalty
        
        # 4. Critical events
        if self.collision:
            components["collision_penalty"] = -500.0
        if self.success:
            components["success_bonus"] = 1000.0
            
        # 5. Unsafe trajectory (too fast near Earth)
        vel_mag = np.linalg.norm([self.satellite.velocity.x, self.satellite.velocity.y, self.satellite.velocity.z])
        if obs.altitude < 50 and vel_mag > 5.0:
            components["unsafe_speed_penalty"] = -vel_mag * 0.1
            
        return Reward(value=sum(components.values()), components=components)
