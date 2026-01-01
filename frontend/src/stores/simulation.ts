/**
 * Global store for simulation state.
 */

import { create } from 'zustand';
import type { SimulationState, Metrics } from '../types/simulation';

interface MetricsHistory {
  tick: number;
  gini: number;
  alive: number;
  avgMoney: number;
  avgHunger: number;
  unemploymentRate: number;
  workers: number;
  entrepreneurs: number;
}

interface SimulationStore {
  // Simulation state
  state: SimulationState | null;
  connected: boolean;
  speed: number;

  // History for charts
  metricsHistory: MetricsHistory[];

  // Actions
  setState: (state: SimulationState) => void;
  setConnected: (connected: boolean) => void;
  setSpeed: (speed: number) => void;
  addMetricsSnapshot: (metrics: Metrics) => void;
  reset: () => void;
}

const MAX_HISTORY = 200;

export const useSimulationStore = create<SimulationStore>((set) => ({
  state: null,
  connected: false,
  speed: 10,
  metricsHistory: [],

  setState: (state) =>
    set((store) => {
      // Add metrics snapshot every 5 ticks
      if (state.metrics && state.tick % 5 === 0) {
        const snapshot: MetricsHistory = {
          tick: state.tick,
          gini: state.metrics.gini_coefficient,
          alive: state.metrics.alive_agents,
          avgMoney: state.metrics.average_money,
          avgHunger: state.metrics.average_hunger,
          unemploymentRate: state.metrics.unemployment_rate,
          workers: state.metrics.worker_count,
          entrepreneurs: state.metrics.entrepreneur_count,
        };

        const newHistory = [...store.metricsHistory, snapshot].slice(-MAX_HISTORY);
        return { state, metricsHistory: newHistory };
      }
      return { state };
    }),

  setConnected: (connected) => set({ connected }),

  setSpeed: (speed) => set({ speed }),

  addMetricsSnapshot: (metrics) =>
    set((store) => {
      const snapshot: MetricsHistory = {
        tick: metrics.tick,
        gini: metrics.gini_coefficient,
        alive: metrics.alive_agents,
        avgMoney: metrics.average_money,
        avgHunger: metrics.average_hunger,
        unemploymentRate: metrics.unemployment_rate,
        workers: metrics.worker_count,
        entrepreneurs: metrics.entrepreneur_count,
      };
      const newHistory = [...store.metricsHistory, snapshot].slice(-MAX_HISTORY);
      return { metricsHistory: newHistory };
    }),

  reset: () => set({ state: null, metricsHistory: [] }),
}));
