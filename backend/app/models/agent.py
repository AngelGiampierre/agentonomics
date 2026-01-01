"""
Economic agent model.
Each agent: moves, works/produces, trades, consumes, and can die.
"""

import random
from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional
from uuid import uuid4

from .good import GoodType, GOOD_CONFIG


class AgentRole(str, Enum):
    """Employment status of an agent."""
    UNEMPLOYED = "unemployed"      # Looking for work or considering entrepreneurship
    WORKER = "worker"              # Employed by a company, receives salary
    ENTREPRENEUR = "entrepreneur"  # Owns a company, takes risk for profit


class Agent(BaseModel):
    """An economic agent in the simulation."""

    id: str = Field(default_factory=lambda: str(uuid4())[:8])

    # Position in world (0-1 normalized, scaled when rendering)
    x: float = Field(default_factory=lambda: random.random())
    y: float = Field(default_factory=lambda: random.random())

    # Personal economy
    money: float = 100.0
    inventory: dict[GoodType, int] = Field(default_factory=dict)

    # Employment
    role: AgentRole = AgentRole.UNEMPLOYED
    employer_id: Optional[str] = None  # Company ID if worker
    company_id: Optional[str] = None   # Company ID if entrepreneur
    salary: float = 0.0                # Current salary if employed
    ticks_unemployed: int = 0          # How long without a job

    # Production (for entrepreneurs or self-employed)
    produces: GoodType = Field(default_factory=lambda: random.choice(list(GoodType)))
    production_progress: float = 0.0
    skill_level: float = Field(default_factory=lambda: 0.5 + random.random() * 0.5)  # 0.5-1.0

    # Needs
    hunger: float = 0.0           # 0 = satisfied, 100 = death
    happiness: float = 50.0       # Affected by employment, wealth

    # State
    alive: bool = True
    age: int = 0  # Ticks lived

    # Movement
    target_x: Optional[float] = None
    target_y: Optional[float] = None
    speed: float = Field(default_factory=lambda: 0.005 + random.random() * 0.01)

    def tick(self) -> None:
        """Update agent for 1 simulation tick."""
        if not self.alive:
            return

        self.age += 1
        self._update_hunger()
        self._update_happiness()
        self._update_unemployment_counter()
        self._move()
        self._check_death()

    def _update_hunger(self) -> None:
        """Hunger grows over time."""
        self.hunger = min(100, self.hunger + 0.5)

    def _update_happiness(self) -> None:
        """Happiness affected by employment and wealth."""
        base = 50.0

        # Employment bonus
        if self.role == AgentRole.WORKER:
            base += 10
        elif self.role == AgentRole.ENTREPRENEUR:
            base += 15
        else:
            base -= 20  # Unemployed penalty

        # Wealth bonus (logarithmic)
        if self.money > 0:
            import math
            base += min(20, math.log10(self.money + 1) * 5)

        # Hunger penalty
        base -= self.hunger * 0.3

        self.happiness = max(0, min(100, base))

    def _update_unemployment_counter(self) -> None:
        """Track how long agent has been unemployed."""
        if self.role == AgentRole.UNEMPLOYED:
            self.ticks_unemployed += 1
        else:
            self.ticks_unemployed = 0

    def produce(self) -> int:
        """
        Produce goods based on role and skill.
        Returns quantity produced.
        Only entrepreneurs produce directly.
        """
        if self.role != AgentRole.ENTREPRENEUR:
            return 0

        config = GOOD_CONFIG[self.produces]
        # Skill affects production speed
        progress_rate = (1 / config["production_time"]) * self.skill_level
        self.production_progress += progress_rate

        produced = 0
        while self.production_progress >= 1.0:
            self.production_progress -= 1.0
            current = self.inventory.get(self.produces, 0)
            self.inventory[self.produces] = current + 1
            produced += 1

        return produced

    def _move(self) -> None:
        """Move towards target or wander."""
        if self.target_x is None or self.target_y is None:
            self.target_x = random.random()
            self.target_y = random.random()

        dx = self.target_x - self.x
        dy = self.target_y - self.y
        distance = (dx**2 + dy**2) ** 0.5

        if distance < self.speed:
            self.x = self.target_x
            self.y = self.target_y
            self.target_x = None
            self.target_y = None
        else:
            self.x += (dx / distance) * self.speed
            self.y += (dy / distance) * self.speed

    def _check_death(self) -> None:
        """Die if hunger reaches 100."""
        if self.hunger >= 100:
            self.alive = False

    def eat(self) -> bool:
        """Try to eat from inventory. Returns True if ate."""
        food_count = self.inventory.get(GoodType.FOOD, 0)
        if food_count > 0:
            self.inventory[GoodType.FOOD] = food_count - 1
            satiation = GOOD_CONFIG[GoodType.FOOD]["satiation"]
            self.hunger = max(0, self.hunger - satiation)
            return True
        return False

    def can_afford(self, price: float) -> bool:
        """Check if agent has enough money."""
        return self.money >= price

    def receive_salary(self, amount: float) -> None:
        """Receive salary payment."""
        self.money += amount
        self.salary = amount

    def become_entrepreneur(self, company_id: str) -> None:
        """Transition to entrepreneur role."""
        self.role = AgentRole.ENTREPRENEUR
        self.company_id = company_id
        self.employer_id = None
        self.salary = 0

    def become_worker(self, employer_id: str, salary: float) -> None:
        """Transition to worker role."""
        self.role = AgentRole.WORKER
        self.employer_id = employer_id
        self.salary = salary
        self.company_id = None

    def become_unemployed(self) -> None:
        """Transition to unemployed role."""
        self.role = AgentRole.UNEMPLOYED
        self.employer_id = None
        self.salary = 0
        # Keep company_id if was entrepreneur (company might still exist)

    def wants_to_start_company(self) -> bool:
        """
        Decide if agent wants to become entrepreneur.
        More likely if: has money, been unemployed long, high skill.
        """
        if self.role != AgentRole.UNEMPLOYED:
            return False

        # Need minimum capital
        min_capital = 150
        if self.money < min_capital:
            return False

        # Probability increases with unemployment duration and skill
        base_prob = 0.001
        unemployment_factor = min(self.ticks_unemployed / 100, 1.0) * 0.02
        skill_factor = self.skill_level * 0.01

        probability = base_prob + unemployment_factor + skill_factor
        return random.random() < probability

    def wants_job(self) -> bool:
        """Check if agent is looking for employment."""
        return self.role == AgentRole.UNEMPLOYED

    def needs_food(self) -> bool:
        """Returns True if should look for food."""
        food_in_inventory = self.inventory.get(GoodType.FOOD, 0)
        return self.hunger > 30 and food_in_inventory == 0

    def to_dict(self) -> dict:
        """Serialize for frontend."""
        return {
            "id": self.id,
            "x": self.x,
            "y": self.y,
            "money": round(self.money, 2),
            "hunger": round(self.hunger, 1),
            "happiness": round(self.happiness, 1),
            "role": self.role.value,
            "employer_id": self.employer_id,
            "company_id": self.company_id,
            "salary": round(self.salary, 2),
            "skill_level": round(self.skill_level, 2),
            "produces": self.produces.value,
            "inventory": {k.value: v for k, v in self.inventory.items()},
            "alive": self.alive,
            "age": self.age,
        }
