"""
Company model.
Companies hire workers, produce goods, pay wages, and can go bankrupt.
"""

import random
from pydantic import BaseModel, Field
from typing import Optional
from uuid import uuid4

from .good import GoodType, GOOD_CONFIG


class Company(BaseModel):
    """A company in the simulation."""

    id: str = Field(default_factory=lambda: str(uuid4())[:8])

    # Ownership
    owner_id: str                      # Agent ID of the entrepreneur
    name: str = ""                     # Generated name

    # Location (companies have a physical presence)
    x: float = Field(default_factory=lambda: random.random())
    y: float = Field(default_factory=lambda: random.random())

    # Production
    produces: GoodType = GoodType.FOOD
    inventory: dict[GoodType, int] = Field(default_factory=dict)
    production_progress: float = 0.0

    # Workforce
    employee_ids: list[str] = Field(default_factory=list)
    max_employees: int = 5             # Max workers this company can hire
    base_salary: float = 8.0           # Salary per tick per worker

    # Finances
    capital: float = 0.0               # Company money (separate from owner)
    total_wages_paid: float = 0.0
    total_revenue: float = 0.0

    # State
    active: bool = True
    age: int = 0                       # Ticks since founded
    ticks_unprofitable: int = 0        # Consecutive ticks without profit

    def __init__(self, **data):
        super().__init__(**data)
        if not self.name:
            self.name = self._generate_name()

    def _generate_name(self) -> str:
        """Generate a company name based on what it produces."""
        prefixes = ["United", "Global", "Prime", "Elite", "Metro", "Nova", "Apex"]
        suffixes = {
            GoodType.FOOD: ["Foods", "Farms", "Harvest", "Provisions"],
            GoodType.TOOLS: ["Tools", "Industries", "Manufacturing", "Tech"],
            GoodType.LUXURY: ["Luxe", "Premium", "Prestige", "Elegance"],
        }
        prefix = random.choice(prefixes)
        suffix = random.choice(suffixes.get(self.produces, ["Corp"]))
        return f"{prefix} {suffix}"

    @property
    def employee_count(self) -> int:
        return len(self.employee_ids)

    @property
    def is_hiring(self) -> bool:
        """Check if company has open positions."""
        return self.active and self.employee_count < self.max_employees and self.capital >= self.base_salary

    def calculate_production(self, total_worker_skill: float) -> int:
        """
        Calculate production based on workforce.
        More workers with higher skills = more production.
        """
        if not self.active or self.employee_count == 0:
            return 0

        config = GOOD_CONFIG[self.produces]
        base_rate = 1 / config["production_time"]

        # Production scales with workforce and skill
        workforce_multiplier = self.employee_count * (total_worker_skill / self.employee_count if self.employee_count > 0 else 0)
        progress_rate = base_rate * workforce_multiplier * 1.5  # Companies are more efficient

        self.production_progress += progress_rate

        produced = 0
        while self.production_progress >= 1.0:
            self.production_progress -= 1.0
            current = self.inventory.get(self.produces, 0)
            self.inventory[self.produces] = current + 1
            produced += 1

        return produced

    def pay_wages(self) -> float:
        """
        Calculate total wages to pay.
        Returns total amount to be paid.
        """
        total = self.base_salary * self.employee_count
        self.total_wages_paid += total
        return total

    def can_pay_wages(self) -> bool:
        """Check if company can afford to pay all workers."""
        return self.capital >= self.base_salary * self.employee_count

    def hire(self, agent_id: str) -> bool:
        """Hire a new employee."""
        if not self.is_hiring:
            return False
        if agent_id in self.employee_ids:
            return False
        self.employee_ids.append(agent_id)
        return True

    def fire(self, agent_id: str) -> bool:
        """Fire an employee."""
        if agent_id in self.employee_ids:
            self.employee_ids.remove(agent_id)
            return True
        return False

    def add_revenue(self, amount: float) -> None:
        """Add revenue from sales."""
        self.capital += amount
        self.total_revenue += amount

    def deduct_expense(self, amount: float) -> bool:
        """Deduct expense if possible."""
        if self.capital >= amount:
            self.capital -= amount
            return True
        return False

    def check_bankruptcy(self) -> bool:
        """
        Check if company should go bankrupt.
        Bankrupt if: can't pay wages for too long or capital goes negative.
        """
        if self.capital < 0:
            return True

        if not self.can_pay_wages() and self.employee_count > 0:
            self.ticks_unprofitable += 1
            if self.ticks_unprofitable > 20:  # ~2 seconds at 10 ticks/s
                return True
        else:
            self.ticks_unprofitable = 0

        return False

    def shutdown(self) -> list[str]:
        """
        Shutdown company. Returns list of fired employee IDs.
        """
        self.active = False
        fired = self.employee_ids.copy()
        self.employee_ids = []
        return fired

    def to_dict(self) -> dict:
        """Serialize for frontend."""
        return {
            "id": self.id,
            "name": self.name,
            "owner_id": self.owner_id,
            "x": self.x,
            "y": self.y,
            "produces": self.produces.value,
            "inventory": {k.value: v for k, v in self.inventory.items()},
            "employee_count": self.employee_count,
            "max_employees": self.max_employees,
            "base_salary": self.base_salary,
            "capital": round(self.capital, 2),
            "is_hiring": self.is_hiring,
            "active": self.active,
            "age": self.age,
        }
