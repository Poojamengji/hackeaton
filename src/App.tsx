import React, { useEffect, useRef, useState } from 'react';
import * as d3 from 'd3';
import { SpaceDebrisEnv, GameState, Action } from './lib/env';
import { Rocket, Shield, Zap, AlertTriangle, CheckCircle, RefreshCw, Play, Pause } from 'lucide-react';
import { motion, AnimatePresence } from 'motion/react';

const VIS_SIZE = 600;
const SCALE = 1.5;

export default function App() {
  const [difficulty, setDifficulty] = useState(1);
  const [env] = useState(() => new SpaceDebrisEnv(difficulty));
  const [state, setState] = useState<GameState>(env.state);
  const [isPlaying, setIsPlaying] = useState(false);
  const [totalReward, setTotalReward] = useState(0);
  const [history, setHistory] = useState<GameState[]>([]);
  
  const svgRef = useRef<SVGSVGElement>(null);

  useEffect(() => {
    env.difficulty = difficulty;
    handleReset();
  }, [difficulty]);

  useEffect(() => {
    if (!isPlaying || state.terminated || state.truncated) return;

    const interval = setInterval(() => {
      // Simple heuristic agent for demo
      const dist = Math.sqrt(state.satellite.x ** 2 + state.satellite.y ** 2);
      const action: Action = {
        thrust_x: state.satellite.x > 0 ? -0.1 : 0.1,
        thrust_y: state.satellite.y > 0 ? -0.1 : 0.1,
        deploy_parachute: dist < 120,
      };

      const [newState, reward] = env.step(action);
      setState({ ...newState });
      setTotalReward(prev => prev + reward);
      setHistory(prev => [...prev.slice(-50), newState]);
    }, 50);

    return () => clearInterval(interval);
  }, [isPlaying, state, env]);

  useEffect(() => {
    if (!svgRef.current) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();

    const g = svg.append("g")
      .attr("transform", `translate(${VIS_SIZE / 2}, ${VIS_SIZE / 2})`);

    // Earth
    g.append("circle")
      .attr("r", 100 * SCALE)
      .attr("fill", "#1e40af")
      .attr("stroke", "#3b82f6")
      .attr("stroke-width", 2);

    // De-orbit zone
    g.append("circle")
      .attr("r", 120 * SCALE)
      .attr("fill", "none")
      .attr("stroke", "#10b981")
      .attr("stroke-dasharray", "5,5")
      .attr("opacity", 0.5);

    // Debris
    g.selectAll(".debris")
      .data(state.debris)
      .enter()
      .append("circle")
      .attr("class", "debris")
      .attr("cx", d => d.x * SCALE)
      .attr("cy", d => d.y * SCALE)
      .attr("r", 3)
      .attr("fill", "#94a3b8");

    // Satellite trail
    const line = d3.line<GameState>()
      .x(d => d.satellite.x * SCALE)
      .y(d => d.satellite.y * SCALE);

    g.append("path")
      .datum(history)
      .attr("fill", "none")
      .attr("stroke", "#fbbf24")
      .attr("stroke-width", 1)
      .attr("opacity", 0.5)
      .attr("d", line);

    // Satellite
    g.append("circle")
      .attr("cx", state.satellite.x * SCALE)
      .attr("cy", state.satellite.y * SCALE)
      .attr("r", 6)
      .attr("fill", "#fbbf24")
      .attr("stroke", "#f59e0b")
      .attr("stroke-width", 2);

  }, [state, history]);

  const handleReset = () => {
    const newState = env.reset();
    setState({ ...newState });
    setTotalReward(0);
    setHistory([newState]);
    setIsPlaying(false);
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 p-8 font-sans">
      <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Left Panel: Controls & Stats */}
        <div className="space-y-6">
          <header>
            <h1 className="text-3xl font-bold tracking-tight text-white mb-2 flex items-center gap-2">
              <Rocket className="text-blue-400" /> SpaceDebrisEnv
            </h1>
            <p className="text-slate-400 text-sm">
              Autonomous Satellite De-orbiting Simulation
            </p>
          </header>

          <div className="bg-slate-900/50 border border-slate-800 rounded-2xl p-6 space-y-6 backdrop-blur-sm">
            <div className="grid grid-cols-2 gap-4">
              <StatCard label="Fuel" value={`${Math.round(state.satellite.fuel)}%`} icon={<Zap size={16} className="text-yellow-400" />} />
              <StatCard label="Reward" value={totalReward.toFixed(1)} icon={<Zap size={16} className="text-blue-400" />} />
              <StatCard label="Steps" value={`${state.step_count}/${state.max_steps}`} icon={<RefreshCw size={16} className="text-slate-400" />} />
              <StatCard label="Altitude" value={Math.round(Math.sqrt(state.satellite.x**2 + state.satellite.y**2) - 100).toString()} icon={<Shield size={16} className="text-green-400" />} />
            </div>

            <div className="space-y-3">
              <label className="text-xs font-medium text-slate-500 uppercase tracking-wider">Difficulty Level</label>
              <div className="flex gap-2">
                {[1, 2, 3].map(d => (
                  <button
                    key={d}
                    onClick={() => setDifficulty(d)}
                    className={`flex-1 py-2 rounded-lg text-sm font-medium transition-all ${
                      difficulty === d 
                        ? 'bg-blue-600 text-white shadow-lg shadow-blue-900/20' 
                        : 'bg-slate-800 text-slate-400 hover:bg-slate-700'
                    }`}
                  >
                    Task {d}
                  </button>
                ))}
              </div>
            </div>

            <div className="flex gap-3">
              <button
                onClick={() => setIsPlaying(!isPlaying)}
                disabled={state.terminated || state.truncated}
                className="flex-1 bg-white text-slate-950 py-3 rounded-xl font-bold flex items-center justify-center gap-2 hover:bg-slate-200 transition-colors disabled:opacity-50"
              >
                {isPlaying ? <Pause size={20} /> : <Play size={20} />}
                {isPlaying ? 'Pause' : 'Start Agent'}
              </button>
              <button
                onClick={handleReset}
                className="p-3 bg-slate-800 text-white rounded-xl hover:bg-slate-700 transition-colors"
              >
                <RefreshCw size={20} />
              </button>
            </div>
          </div>

          <div className="bg-blue-900/10 border border-blue-900/30 rounded-2xl p-6">
            <h3 className="text-sm font-bold text-blue-400 mb-2 flex items-center gap-2">
              <AlertTriangle size={16} /> Mission Objectives
            </h3>
            <ul className="text-xs text-slate-400 space-y-2 list-disc pl-4">
              <li>Navigate to the de-orbit zone (altitude &lt; 20)</li>
              <li>Avoid collisions with space debris</li>
              <li>Conserve fuel for precise maneuvers</li>
              <li>Deploy parachute at low altitude to safely de-orbit</li>
            </ul>
          </div>
        </div>

        {/* Center Panel: Visualization */}
        <div className="lg:col-span-2 relative flex items-center justify-center bg-slate-900 rounded-3xl border border-slate-800 overflow-hidden shadow-2xl">
          <svg
            ref={svgRef}
            width={VIS_SIZE}
            height={VIS_SIZE}
            className="max-w-full h-auto"
          />
          
          <AnimatePresence>
            {(state.terminated || state.truncated) && (
              <motion.div
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                className="absolute inset-0 bg-slate-950/80 backdrop-blur-md flex flex-col items-center justify-center p-8 text-center"
              >
                {state.success ? (
                  <>
                    <CheckCircle size={64} className="text-green-400 mb-4" />
                    <h2 className="text-3xl font-bold text-white mb-2">Mission Success!</h2>
                    <p className="text-slate-400 mb-6">The satellite has been safely de-orbited.</p>
                  </>
                ) : (
                  <>
                    <AlertTriangle size={64} className="text-red-400 mb-4" />
                    <h2 className="text-3xl font-bold text-white mb-2">Mission Failed</h2>
                    <p className="text-slate-400 mb-6">
                      {state.collision ? "Collision detected in orbit." : "Mission time limit exceeded."}
                    </p>
                  </>
                )}
                <button
                  onClick={handleReset}
                  className="bg-blue-600 text-white px-8 py-3 rounded-xl font-bold hover:bg-blue-500 transition-all"
                >
                  Try Again
                </button>
              </motion.div>
            )}
          </AnimatePresence>

          <div className="absolute top-4 left-4 flex gap-2">
            <div className="px-3 py-1 bg-slate-950/50 border border-slate-800 rounded-full text-[10px] font-mono text-slate-500">
              ORBITAL_SIM_V1.0
            </div>
            <div className="px-3 py-1 bg-slate-950/50 border border-slate-800 rounded-full text-[10px] font-mono text-blue-500">
              LIVE_TELEMETRY
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function StatCard({ label, value, icon }: { label: string; value: string; icon: React.ReactNode }) {
  return (
    <div className="bg-slate-950/50 border border-slate-800 p-3 rounded-xl">
      <div className="flex items-center gap-2 mb-1">
        {icon}
        <span className="text-[10px] font-medium text-slate-500 uppercase tracking-wider">{label}</span>
      </div>
      <div className="text-lg font-bold text-white font-mono">{value}</div>
    </div>
  );
}
