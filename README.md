# SpaceDebrisEnv

SpaceDebrisEnv is a production-ready OpenEnv environment for autonomous satellite de-orbiting and space debris mitigation. It simulates realistic 3D orbital mechanics and challenges agents to safely navigate satellites back to Earth's atmosphere while avoiding collisions with dynamic space debris.

## Problem Description
Space debris is a growing threat to orbital sustainability. Organizations like NASA and ESA are actively researching autonomous systems to mitigate this risk. This environment models the complexities of orbital maneuvering, fuel constraints, and collision avoidance in a high-stakes scenario.

## Action & Observation Space

### Action Space
- **thrust**: Float (0.0 to 1.0) representing engine power.
- **direction**: Vector3D {x, y, z} for thrust orientation.
- **action_type**: 
    - `adjust_orbit`: Maneuver to avoid debris.
    - `deorbit`: Initiate atmospheric re-entry.
    - `idle`: Conserve fuel.

### Observation Space
- **satellite_position**: Current 3D coordinates.
- **satellite_velocity**: Current 3D velocity vector.
- **fuel_remaining**: Percentage of fuel left.
- **nearest_debris_distance**: Distance to the closest threat.
- **altitude**: Height above Earth's surface.
- **collision_risk_score**: Inverse of distance to nearest debris.

## Reward Design
The reward system provides continuous feedback:
- **Altitude Reduction**: Positive reward for moving closer to the de-orbit zone.
- **Debris Avoidance**: Penalty for getting too close to debris; bonus for maintaining safe distance.
- **Fuel Efficiency**: Penalty proportional to thrust used.
- **Critical Events**: Large penalty for collisions; massive bonus for successful de-orbit.
- **Safety**: Penalty for excessive speeds at low altitudes.

## Tasks
1. **Task 1 (Easy)**: Low debris density. Focus on basic de-orbiting logic.
2. **Task 2 (Medium)**: Moving debris present. Requires active collision avoidance.
3. **Task 3 (Hard)**: Dense debris fields and limited fuel (50%). Requires optimal path planning.

## Setup Instructions

### Local Development
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the API server:
   ```bash
   python -m app.main
   ```
3. Run inference:
   ```bash
   export OPENAI_API_KEY="your_key"
   python inference.py
   ```

### Docker
1. Build the image:
   ```bash
   docker build -t space-env .
   ```
2. Run the container:
   ```bash
   docker run -p 3000:3000 space-env
   ```

## Constraints
- Runs on 2 vCPU, 8GB RAM.
- Inference completes in < 20 minutes.
