import { Type } from "@google/genai";

export interface Vector2D {
  x: number;
  y: number;
}

export interface Entity extends Vector2D {
  vx: number;
  vy: number;
}

export interface Satellite extends Entity {
  fuel: number;
}

export interface GameState {
  satellite: Satellite;
  debris: Entity[];
  target_altitude: number;
  step_count: number;
  max_steps: number;
  terminated: boolean;
  truncated: boolean;
  collision: boolean;
  success: boolean;
}

export interface Action {
  thrust_x: number;
  thrust_y: number;
  deploy_parachute: boolean;
}

export const G = 0.1; // Gravitational constant for simulation
export const EARTH_RADIUS = 100;
export const DE_ORBIT_ALTITUDE = 120;

export class SpaceDebrisEnv {
  state: GameState;
  difficulty: number;

  constructor(difficulty: number = 1) {
    this.difficulty = difficulty;
    this.state = this.reset();
  }

  reset(): GameState {
    const angle = Math.random() * Math.PI * 2;
    const radius = 200 + Math.random() * 50;
    const speed = Math.sqrt(G * 1000 / radius);

    this.state = {
      satellite: {
        x: Math.cos(angle) * radius,
        y: Math.sin(angle) * radius,
        vx: -Math.sin(angle) * speed,
        vy: Math.cos(angle) * speed,
        fuel: 100,
      },
      debris: this.generateDebris(this.difficulty),
      target_altitude: DE_ORBIT_ALTITUDE,
      step_count: 0,
      max_steps: 500,
      terminated: false,
      truncated: false,
      collision: false,
      success: false,
    };
    return this.state;
  }

  generateDebris(difficulty: number): Entity[] {
    const debris: Entity[] = [];
    const count = difficulty === 1 ? 0 : difficulty === 2 ? 5 : 15;
    
    for (let i = 0; i < count; i++) {
      const angle = Math.random() * Math.PI * 2;
      const radius = 150 + Math.random() * 150;
      const speed = Math.sqrt(G * 1000 / radius) * (0.9 + Math.random() * 0.2);
      debris.push({
        x: Math.cos(angle) * radius,
        y: Math.sin(angle) * radius,
        vx: -Math.sin(angle) * speed,
        vy: Math.cos(angle) * speed,
      });
    }
    return debris;
  }

  step(action: Action): [GameState, number] {
    if (this.state.terminated || this.state.truncated) {
      return [this.state, 0];
    }

    this.state.step_count++;

    // Apply thrust
    const thrustMag = Math.sqrt(action.thrust_x ** 2 + action.thrust_y ** 2);
    const actualThrustX = action.thrust_x * Math.min(1, this.state.satellite.fuel / 10);
    const actualThrustY = action.thrust_y * Math.min(1, this.state.satellite.fuel / 10);
    
    this.state.satellite.vx += actualThrustX * 0.1;
    this.state.satellite.vy += actualThrustY * 0.1;
    this.state.satellite.fuel -= thrustMag * 0.5;
    this.state.satellite.fuel = Math.max(0, this.state.satellite.fuel);

    // Physics update
    this.updateEntity(this.state.satellite);
    this.state.debris.forEach(d => this.updateEntity(d));

    // Check collisions
    for (const d of this.state.debris) {
      const dist = Math.sqrt((this.state.satellite.x - d.x) ** 2 + (this.state.satellite.y - d.y) ** 2);
      if (dist < 5) {
        this.state.collision = true;
        this.state.terminated = true;
      }
    }

    // Check Earth collision
    const distToEarth = Math.sqrt(this.state.satellite.x ** 2 + this.state.satellite.y ** 2);
    if (distToEarth < EARTH_RADIUS) {
      this.state.terminated = true;
      if (this.state.satellite.vx ** 2 + this.state.satellite.vy ** 2 > 2) {
        // Too fast, crash
        this.state.collision = true;
      } else {
        this.state.success = true;
      }
    }

    // Check de-orbit success
    if (action.deploy_parachute && distToEarth < DE_ORBIT_ALTITUDE) {
      this.state.success = true;
      this.state.terminated = true;
    }

    if (this.state.step_count >= this.state.max_steps) {
      this.state.truncated = true;
    }

    const reward = this.calculateReward(action);
    return [this.state, reward];
  }

  updateEntity(e: Entity) {
    const r2 = e.x ** 2 + e.y ** 2;
    const r = Math.sqrt(r2);
    const force = (G * 1000) / r2;
    const ax = -force * (e.x / r);
    const ay = -force * (e.y / r);

    e.vx += ax;
    e.vy += ay;
    e.x += e.vx;
    e.y += e.vy;
  }

  calculateReward(action: Action): number {
    let reward = -0.1; // Step penalty

    const distToEarth = Math.sqrt(this.state.satellite.x ** 2 + this.state.satellite.y ** 2);
    const altitude = distToEarth - EARTH_RADIUS;

    // Reward for getting closer to de-orbit altitude
    reward += (200 - altitude) * 0.01;

    if (this.state.collision) reward -= 100;
    if (this.state.success) reward += 200;
    
    // Penalty for fuel usage
    const thrustMag = Math.sqrt(action.thrust_x ** 2 + action.thrust_y ** 2);
    reward -= thrustMag * 0.2;

    return reward;
  }
}
