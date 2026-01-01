"""
WebSocket for real-time simulation state streaming.
"""

import asyncio
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Set

from app.services import simulation

router = APIRouter()

# Active connections
active_connections: Set[WebSocket] = set()


async def broadcast_state(state: dict) -> None:
    """Send state to all active connections."""
    if not active_connections:
        return

    message = json.dumps(state)
    disconnected = set()

    for connection in active_connections:
        try:
            await connection.send_text(message)
        except Exception:
            disconnected.add(connection)

    # Clean up dead connections
    for conn in disconnected:
        active_connections.discard(conn)


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket that sends simulation state on each tick.
    """
    await websocket.accept()
    active_connections.add(websocket)

    # Register broadcast as listener
    simulation.add_listener(broadcast_state)

    try:
        # Send initial state
        await websocket.send_text(json.dumps(simulation.get_state()))

        # Keep connection open and listen for commands
        while True:
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                command = json.loads(data)
                await handle_command(command, websocket)
            except asyncio.TimeoutError:
                # Send ping to keep connection alive
                await websocket.send_text(json.dumps({"type": "ping"}))
            except json.JSONDecodeError:
                pass

    except WebSocketDisconnect:
        pass
    finally:
        active_connections.discard(websocket)
        if not active_connections:
            simulation.remove_listener(broadcast_state)


async def handle_command(command: dict, websocket: WebSocket) -> None:
    """Process commands received via WebSocket."""
    action = command.get("action")

    if action == "start":
        simulation.start()
        await websocket.send_text(json.dumps({"type": "ack", "action": "start"}))

    elif action == "pause":
        simulation.pause()
        await websocket.send_text(json.dumps({"type": "ack", "action": "pause"}))

    elif action == "speed":
        speed = command.get("value", 10)
        simulation.set_speed(speed)
        await websocket.send_text(json.dumps({"type": "ack", "action": "speed", "value": speed}))

    elif action == "add_agent":
        x = command.get("x")
        y = command.get("y")
        agent = simulation.add_agent(x, y)
        await websocket.send_text(json.dumps({"type": "agent_added", "agent": agent}))

    elif action == "add_agents":
        count = command.get("count", 10)
        count = max(1, min(100, count))
        added = simulation.add_agents(count)
        await websocket.send_text(json.dumps({"type": "agents_added", "count": added}))

    elif action == "add_food":
        amount = command.get("amount", 10)
        simulation.add_food(0.5, 0.5, amount)
        await websocket.send_text(json.dumps({"type": "food_added", "amount": amount}))

    elif action == "set_tax_rate":
        rate = command.get("rate", 0.1)
        rate = max(0.0, min(1.0, rate))
        simulation.set_tax_rate(rate)
        await websocket.send_text(json.dumps({"type": "tax_rate_set", "rate": rate}))

    elif action == "get_state":
        state = simulation.get_state()
        await websocket.send_text(json.dumps(state))
