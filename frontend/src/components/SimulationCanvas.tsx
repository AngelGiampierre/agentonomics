/**
 * 2D Canvas rendering agents, companies, and the market.
 */

import { useRef, useEffect } from 'react';
import { useSimulationStore } from '../stores/simulation';
import type { Agent, Company, Market, AgentRole } from '../types/simulation';

interface Props {
  width: number;
  height: number;
  onCanvasClick?: (x: number, y: number) => void;
}

// Role colors
const ROLE_COLORS: Record<AgentRole, string> = {
  unemployed: '#e74c3c',    // Red
  worker: '#3498db',        // Blue
  entrepreneur: '#2ecc71',  // Green
};

// Production type colors (for companies)
const PRODUCTION_COLORS = {
  food: '#27ae60',
  tools: '#8e44ad',
  luxury: '#f39c12',
};

function getAgentSize(role: AgentRole, hunger: number): number {
  const baseSizes: Record<AgentRole, number> = {
    unemployed: 3,
    worker: 4,
    entrepreneur: 5,
  };
  const base = baseSizes[role];
  const hungerReduction = (hunger / 100) * 1.5;
  return Math.max(2, base - hungerReduction);
}

function drawAgent(
  ctx: CanvasRenderingContext2D,
  agent: Agent,
  width: number,
  height: number
) {
  const x = agent.x * width;
  const y = agent.y * height;
  const size = getAgentSize(agent.role, agent.hunger);
  const color = ROLE_COLORS[agent.role];

  ctx.fillStyle = color;

  if (agent.role === 'entrepreneur') {
    // Diamond shape for entrepreneurs
    ctx.beginPath();
    ctx.moveTo(x, y - size);
    ctx.lineTo(x + size, y);
    ctx.lineTo(x, y + size);
    ctx.lineTo(x - size, y);
    ctx.closePath();
    ctx.fill();

    // Golden border for wealthy entrepreneurs
    if (agent.money > 500) {
      ctx.strokeStyle = '#f1c40f';
      ctx.lineWidth = 2;
      ctx.stroke();
    }
  } else if (agent.role === 'worker') {
    // Circle for workers
    ctx.beginPath();
    ctx.arc(x, y, size, 0, Math.PI * 2);
    ctx.fill();

    // Skill indicator (small dot)
    if (agent.skill_level > 0.8) {
      ctx.fillStyle = '#f1c40f';
      ctx.beginPath();
      ctx.arc(x + size, y - size, 2, 0, Math.PI * 2);
      ctx.fill();
    }
  } else {
    // Triangle for unemployed
    ctx.beginPath();
    ctx.moveTo(x, y - size);
    ctx.lineTo(x + size, y + size);
    ctx.lineTo(x - size, y + size);
    ctx.closePath();
    ctx.fill();
  }

  // Hunger indicator (red ring when hungry)
  if (agent.hunger > 60) {
    ctx.strokeStyle = `rgba(231, 76, 60, ${agent.hunger / 100})`;
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.arc(x, y, size + 2, 0, Math.PI * 2);
    ctx.stroke();
  }
}

function drawCompany(
  ctx: CanvasRenderingContext2D,
  company: Company,
  width: number,
  height: number
) {
  const x = company.x * width;
  const y = company.y * height;
  const size = 8 + company.employee_count * 2;

  // Company building shape
  ctx.fillStyle = PRODUCTION_COLORS[company.produces];
  ctx.fillRect(x - size / 2, y - size / 2, size, size);

  // Border
  ctx.strokeStyle = '#333';
  ctx.lineWidth = 1;
  ctx.strokeRect(x - size / 2, y - size / 2, size, size);

  // Hiring indicator
  if (company.is_hiring) {
    ctx.fillStyle = '#2ecc71';
    ctx.beginPath();
    ctx.arc(x + size / 2, y - size / 2, 4, 0, Math.PI * 2);
    ctx.fill();
  }

  // Employee count
  ctx.fillStyle = '#fff';
  ctx.font = 'bold 10px sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(String(company.employee_count), x, y);
}

function drawMarket(
  ctx: CanvasRenderingContext2D,
  market: Market,
  width: number,
  height: number
) {
  const x = market.x * width;
  const y = market.y * height;
  const radius = market.radius * Math.min(width, height);

  // Interaction zone
  ctx.beginPath();
  ctx.arc(x, y, radius, 0, Math.PI * 2);
  ctx.fillStyle = 'rgba(100, 100, 255, 0.08)';
  ctx.fill();
  ctx.strokeStyle = 'rgba(100, 100, 255, 0.2)';
  ctx.lineWidth = 1;
  ctx.setLineDash([5, 5]);
  ctx.stroke();
  ctx.setLineDash([]);

  // Market center
  ctx.beginPath();
  ctx.arc(x, y, 12, 0, Math.PI * 2);
  ctx.fillStyle = '#3498db';
  ctx.fill();
  ctx.strokeStyle = '#2980b9';
  ctx.lineWidth = 2;
  ctx.stroke();

  // Market icon (simple building)
  ctx.fillStyle = '#fff';
  ctx.fillRect(x - 4, y - 4, 8, 6);
  ctx.beginPath();
  ctx.moveTo(x - 6, y - 4);
  ctx.lineTo(x, y - 8);
  ctx.lineTo(x + 6, y - 4);
  ctx.closePath();
  ctx.fill();

  // Label
  ctx.fillStyle = '#2c3e50';
  ctx.font = 'bold 11px sans-serif';
  ctx.textAlign = 'center';
  ctx.fillText('MARKET', x, y + 24);
}

function drawLegend(ctx: CanvasRenderingContext2D, x: number, y: number) {
  ctx.font = '11px sans-serif';
  ctx.textAlign = 'left';

  const items = [
    { color: ROLE_COLORS.unemployed, shape: 'triangle', label: 'Unemployed' },
    { color: ROLE_COLORS.worker, shape: 'circle', label: 'Worker' },
    { color: ROLE_COLORS.entrepreneur, shape: 'diamond', label: 'Entrepreneur' },
    { color: '#666', shape: 'square', label: 'Company' },
  ];

  ctx.fillStyle = 'rgba(255, 255, 255, 0.9)';
  ctx.fillRect(x - 5, y - 5, 110, items.length * 18 + 10);
  ctx.strokeStyle = '#ddd';
  ctx.strokeRect(x - 5, y - 5, 110, items.length * 18 + 10);

  items.forEach((item, i) => {
    const itemY = y + i * 18 + 6;

    ctx.fillStyle = item.color;

    if (item.shape === 'circle') {
      ctx.beginPath();
      ctx.arc(x + 6, itemY, 4, 0, Math.PI * 2);
      ctx.fill();
    } else if (item.shape === 'triangle') {
      ctx.beginPath();
      ctx.moveTo(x + 6, itemY - 4);
      ctx.lineTo(x + 10, itemY + 4);
      ctx.lineTo(x + 2, itemY + 4);
      ctx.closePath();
      ctx.fill();
    } else if (item.shape === 'diamond') {
      ctx.beginPath();
      ctx.moveTo(x + 6, itemY - 4);
      ctx.lineTo(x + 10, itemY);
      ctx.lineTo(x + 6, itemY + 4);
      ctx.lineTo(x + 2, itemY);
      ctx.closePath();
      ctx.fill();
    } else {
      ctx.fillRect(x + 2, itemY - 4, 8, 8);
    }

    ctx.fillStyle = '#333';
    ctx.fillText(item.label, x + 18, itemY + 4);
  });
}

function drawStats(
  ctx: CanvasRenderingContext2D,
  state: { tick: number; metrics: { alive_agents: number; unemployment_rate: number }; dead_agents: number },
  width: number
) {
  ctx.fillStyle = 'rgba(255, 255, 255, 0.9)';
  ctx.fillRect(width - 145, 5, 140, 65);
  ctx.strokeStyle = '#ddd';
  ctx.strokeRect(width - 145, 5, 140, 65);

  ctx.fillStyle = '#333';
  ctx.font = '12px monospace';
  ctx.textAlign = 'left';
  ctx.fillText(`Tick: ${state.tick}`, width - 138, 22);
  ctx.fillText(`Population: ${state.metrics.alive_agents}`, width - 138, 38);
  ctx.fillText(`Deaths: ${state.dead_agents}`, width - 138, 54);
  ctx.fillText(`Unemployed: ${state.metrics.unemployment_rate}%`, width - 138, 70);
}

export function SimulationCanvas({ width, height, onCanvasClick }: Props) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const state = useSimulationStore((s) => s.state);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || !state) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Clear with gradient background
    const gradient = ctx.createLinearGradient(0, 0, 0, height);
    gradient.addColorStop(0, '#f8f9fa');
    gradient.addColorStop(1, '#e9ecef');
    ctx.fillStyle = gradient;
    ctx.fillRect(0, 0, width, height);

    // Draw market first (background layer)
    drawMarket(ctx, state.market, width, height);

    // Draw companies
    if (state.companies) {
      for (const company of state.companies) {
        drawCompany(ctx, company, width, height);
      }
    }

    // Draw agents on top
    for (const agent of state.agents) {
      drawAgent(ctx, agent, width, height);
    }

    // Draw legend
    drawLegend(ctx, 10, 10);

    // Draw stats
    drawStats(ctx, state, width);
  }, [state, width, height]);

  const handleClick = (e: React.MouseEvent<HTMLCanvasElement>) => {
    if (!onCanvasClick) return;

    const canvas = canvasRef.current;
    if (!canvas) return;

    const rect = canvas.getBoundingClientRect();
    const x = (e.clientX - rect.left) / width;
    const y = (e.clientY - rect.top) / height;

    onCanvasClick(x, y);
  };

  return (
    <canvas
      ref={canvasRef}
      width={width}
      height={height}
      onClick={handleClick}
      style={{
        border: '1px solid #dee2e6',
        borderRadius: '8px',
        cursor: onCanvasClick ? 'crosshair' : 'default',
        boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
      }}
    />
  );
}
