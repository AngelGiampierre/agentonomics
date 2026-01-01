# agentonomics

Exploring emergent behavior and unpredictability in agent-based economic systems.

## Features

- Multi-agent simulation with employment, companies, and markets
- Government with taxation and wealth redistribution
- Real-time 2D visualization
- Dynamic supply/demand pricing
- Gini coefficient tracking

## Quick Start

### Backend
```bash
cd backend
uv run uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Tech Stack

- **Backend:** Python, FastAPI, WebSocket
- **Frontend:** React, TypeScript, Canvas 2D, Recharts
