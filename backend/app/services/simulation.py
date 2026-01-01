"""
Simulation service.
Manages the main loop and global world state.
"""

import asyncio
from typing import Callable, Optional

from app.models import World, GoodType


class SimulationService:
    """
    Singleton service that manages the simulation.
    The loop runs in background and notifies listeners on each tick.
    """

    def __init__(self):
        self.world: World = World()
        self._task: Optional[asyncio.Task] = None
        self._listeners: list[Callable] = []
        self._tick_interval: float = 0.1  # 100ms = 10 ticks/second

    def initialize(self, num_agents: int = 200) -> None:
        """Initialize the world with N agents."""
        self.world = World()
        self.world.initialize(num_agents)

    def start(self) -> bool:
        """Start the simulation."""
        if self._task is not None and not self._task.done():
            return False

        self.world.start()
        self._task = asyncio.create_task(self._run_loop())
        return True

    def pause(self) -> bool:
        """Pause the simulation."""
        self.world.pause()
        return True

    def stop(self) -> bool:
        """Stop the simulation completely."""
        self.world.pause()
        if self._task:
            self._task.cancel()
            self._task = None
        return True

    def set_speed(self, ticks_per_second: float) -> None:
        """Set simulation speed."""
        if ticks_per_second > 0:
            self._tick_interval = 1.0 / ticks_per_second

    def get_state(self) -> dict:
        """Get current world state."""
        return self.world.to_dict()

    def add_listener(self, callback: Callable) -> None:
        """Add a listener to be called on each tick."""
        self._listeners.append(callback)

    def remove_listener(self, callback: Callable) -> None:
        """Remove a listener."""
        if callback in self._listeners:
            self._listeners.remove(callback)

    async def _run_loop(self) -> None:
        """Main simulation loop."""
        while True:
            if self.world.running:
                self.world.step()
                await self._notify_listeners()

            await asyncio.sleep(self._tick_interval)

    async def _notify_listeners(self) -> None:
        """Notify all listeners of new state."""
        state = self.get_state()
        for listener in self._listeners:
            try:
                if asyncio.iscoroutinefunction(listener):
                    await listener(state)
                else:
                    listener(state)
            except Exception as e:
                print(f"Error notifying listener: {e}")

    def add_agent(self, x: Optional[float] = None, y: Optional[float] = None) -> dict:
        """Add a new agent."""
        agent = self.world.add_agent(x, y)
        return agent.to_dict()

    def add_agents(self, count: int) -> int:
        """Add multiple agents at random positions."""
        agents = self.world.add_agents(count)
        return len(agents)

    def add_food(self, x: float, y: float, amount: int = 10) -> None:
        """Add food to the market."""
        self.world.market.stock[GoodType.FOOD] += amount

    def set_tax_rate(self, rate: float) -> None:
        """Set the transaction tax rate."""
        self.world.set_tax_rate(rate)


# Global singleton
simulation = SimulationService()
