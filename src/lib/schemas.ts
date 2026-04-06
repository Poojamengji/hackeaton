import { Type } from "@google/genai";

export const SpaceDebrisSchema = {
  type: Type.OBJECT,
  properties: {
    satellite: {
      type: Type.OBJECT,
      properties: {
        x: { type: Type.NUMBER },
        y: { type: Type.NUMBER },
        vx: { type: Type.NUMBER },
        vy: { type: Type.NUMBER },
        fuel: { type: Type.NUMBER },
      },
      required: ["x", "y", "vx", "vy", "fuel"],
    },
    debris: {
      type: Type.ARRAY,
      items: {
        type: Type.OBJECT,
        properties: {
          x: { type: Type.NUMBER },
          y: { type: Type.NUMBER },
          vx: { type: Type.NUMBER },
          vy: { type: Type.NUMBER },
        },
        required: ["x", "y", "vx", "vy"],
      },
    },
    target_altitude: { type: Type.NUMBER },
    step_count: { type: Type.INTEGER },
    max_steps: { type: Type.INTEGER },
    terminated: { type: Type.BOOLEAN },
    truncated: { type: Type.BOOLEAN },
  },
  required: ["satellite", "debris", "target_altitude", "step_count", "max_steps", "terminated", "truncated"],
};

export const ActionSchema = {
  type: Type.OBJECT,
  properties: {
    thrust_x: { type: Type.NUMBER, description: "Delta-V in X direction (-1.0 to 1.0)" },
    thrust_y: { type: Type.NUMBER, description: "Delta-V in Y direction (-1.0 to 1.0)" },
    deploy_parachute: { type: Type.BOOLEAN, description: "Initiate de-orbit sequence" },
  },
  required: ["thrust_x", "thrust_y", "deploy_parachute"],
};
