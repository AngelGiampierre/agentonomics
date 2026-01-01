"""
REST endpoints to control the simulation.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.services import simulation

router = APIRouter(prefix="/api/simulation", tags=["simulation"])


class InitRequest(BaseModel):
    num_agents: int = 200


class SpeedRequest(BaseModel):
    ticks_per_second: float = 10


class AddAgentRequest(BaseModel):
    x: Optional[float] = None
    y: Optional[float] = None


class AddAgentsRequest(BaseModel):
    count: int = 10


class AddFoodRequest(BaseModel):
    x: float = 0.5
    y: float = 0.5
    amount: int = 10


class TaxRateRequest(BaseModel):
    rate: float = 0.10  # 0.0 to 1.0


@router.post("/init")
async def init_simulation(request: InitRequest):
    """Initialize simulation with N agents."""
    simulation.initialize(request.num_agents)
    return {"status": "initialized", "num_agents": request.num_agents}


@router.post("/start")
async def start_simulation():
    """Start or resume simulation."""
    success = simulation.start()
    if success:
        return {"status": "running"}
    return {"status": "already_running"}


@router.post("/pause")
async def pause_simulation():
    """Pause simulation."""
    simulation.pause()
    return {"status": "paused"}


@router.post("/stop")
async def stop_simulation():
    """Stop simulation completely."""
    simulation.stop()
    return {"status": "stopped"}


@router.post("/speed")
async def set_speed(request: SpeedRequest):
    """Set simulation speed."""
    if request.ticks_per_second <= 0 or request.ticks_per_second > 60:
        raise HTTPException(status_code=400, detail="Speed must be between 0 and 60")
    simulation.set_speed(request.ticks_per_second)
    return {"status": "speed_set", "ticks_per_second": request.ticks_per_second}


@router.get("/state")
async def get_state():
    """Get current simulation state."""
    return simulation.get_state()


@router.get("/metrics")
async def get_metrics():
    """Get aggregated metrics only."""
    return simulation.world.get_metrics().model_dump()


@router.post("/agent")
async def add_agent(request: AddAgentRequest):
    """Add a single agent."""
    agent = simulation.add_agent(request.x, request.y)
    return {"status": "agent_added", "agent": agent}


@router.post("/agents")
async def add_agents(request: AddAgentsRequest):
    """Add multiple agents at once."""
    if request.count <= 0 or request.count > 100:
        raise HTTPException(status_code=400, detail="Count must be between 1 and 100")
    count = simulation.add_agents(request.count)
    return {"status": "agents_added", "count": count}


@router.post("/food")
async def add_food(request: AddFoodRequest):
    """Add food to market."""
    simulation.add_food(request.x, request.y, request.amount)
    return {"status": "food_added", "amount": request.amount}


@router.post("/tax-rate")
async def set_tax_rate(request: TaxRateRequest):
    """Set transaction tax rate (0.0 to 1.0)."""
    if request.rate < 0 or request.rate > 1:
        raise HTTPException(status_code=400, detail="Rate must be between 0 and 1")
    simulation.set_tax_rate(request.rate)
    return {"status": "tax_rate_set", "rate": request.rate}


@router.get("/government")
async def get_government():
    """Get government stats."""
    return simulation.world.government.to_dict()
