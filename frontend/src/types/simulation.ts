/**
 * Types matching backend models.
 */

export type GoodType = 'food' | 'tools' | 'luxury';
export type AgentRole = 'unemployed' | 'worker' | 'entrepreneur';

export interface Agent {
  id: string;
  x: number;
  y: number;
  money: number;
  hunger: number;
  happiness: number;
  role: AgentRole;
  employer_id: string | null;
  company_id: string | null;
  salary: number;
  skill_level: number;
  produces: GoodType;
  inventory: Record<GoodType, number>;
  alive: boolean;
  age: number;
}

export interface Company {
  id: string;
  name: string;
  owner_id: string;
  x: number;
  y: number;
  produces: GoodType;
  inventory: Record<GoodType, number>;
  employee_count: number;
  max_employees: number;
  base_salary: number;
  capital: number;
  is_hiring: boolean;
  active: boolean;
  age: number;
}

export interface Market {
  x: number;
  y: number;
  radius: number;
  stock: Record<GoodType, number>;
  prices: Record<GoodType, number>;
  total_transactions: number;
  total_volume: number;
}

export interface Government {
  treasury: number;
  total_tax_collected: number;
  total_redistributed: number;
  transaction_tax_rate: number;
  income_tax_rate: number;
  redistribution_policy: string;
  poverty_threshold: number;
  tick_tax_collected: number;
  tick_redistributed: number;
  tick_subsidies_paid: number;
}

export interface Metrics {
  tick: number;
  total_agents: number;
  alive_agents: number;
  dead_agents: number;
  total_money: number;
  average_money: number;
  gini_coefficient: number;
  average_hunger: number;
  average_happiness: number;

  // Employment metrics
  unemployed_count: number;
  worker_count: number;
  entrepreneur_count: number;
  unemployment_rate: number;

  // Company metrics
  total_companies: number;
  active_companies: number;
  total_jobs: number;
  average_salary: number;

  // Government metrics
  treasury: number;
  tax_rate: number;
  tick_tax_collected: number;
  tick_subsidies_paid: number;
}

export interface SimulationState {
  tick: number;
  running: boolean;
  agents: Agent[];
  dead_agents: number;
  companies: Company[];
  market: Market;
  government: Government;
  metrics: Metrics;
  events: string[];
}

export interface WebSocketCommand {
  action: 'start' | 'pause' | 'speed' | 'add_agent' | 'add_agents' | 'add_food' | 'set_tax_rate' | 'get_state';
  value?: number;
  x?: number;
  y?: number;
  amount?: number;
  count?: number;
  rate?: number;
}
