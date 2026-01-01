"""
Government model.
Collects taxes, redistributes wealth, and can implement economic policies.
"""

from pydantic import BaseModel, Field
from enum import Enum


class RedistributionPolicy(str, Enum):
    """How the government redistributes collected taxes."""
    NONE = "none"                    # No redistribution (taxes just accumulate)
    SUBSIDY_POOR = "subsidy_poor"    # Give money to poorest agents
    UNIVERSAL_BASIC = "universal_basic"  # Equal amount to everyone
    INFRASTRUCTURE = "infrastructure"    # Boost all production (not implemented yet)


class Government(BaseModel):
    """
    The government entity that collects taxes and redistributes wealth.
    """

    # Treasury
    treasury: float = 0.0              # Accumulated tax money
    total_tax_collected: float = 0.0   # Historical total
    total_redistributed: float = 0.0   # Historical total

    # Tax rates (0.0 to 1.0)
    transaction_tax_rate: float = 0.10  # Tax on market transactions (10%)
    income_tax_rate: float = 0.05       # Tax on salary income (5%)
    wealth_tax_rate: float = 0.0        # Tax on wealth per tick (0% default)

    # Redistribution settings
    redistribution_policy: RedistributionPolicy = RedistributionPolicy.SUBSIDY_POOR
    redistribution_rate: float = 0.5    # % of treasury to redistribute per tick
    poverty_threshold: float = 50.0     # Agents below this get subsidies
    subsidy_amount: float = 5.0         # Amount per subsidy payment

    # Stats for current tick
    tick_tax_collected: float = 0.0
    tick_redistributed: float = 0.0
    tick_subsidies_paid: int = 0

    def collect_transaction_tax(self, transaction_amount: float) -> float:
        """
        Collect tax on a market transaction.
        Returns the tax amount collected.
        """
        tax = transaction_amount * self.transaction_tax_rate
        self.treasury += tax
        self.total_tax_collected += tax
        self.tick_tax_collected += tax
        return tax

    def collect_income_tax(self, income_amount: float) -> float:
        """
        Collect tax on income (salary).
        Returns the tax amount collected.
        """
        tax = income_amount * self.income_tax_rate
        self.treasury += tax
        self.total_tax_collected += tax
        self.tick_tax_collected += tax
        return tax

    def calculate_subsidies(self, poor_agents_count: int) -> list[float]:
        """
        Calculate subsidies to distribute based on policy.
        Returns list of subsidy amounts for each eligible agent.
        """
        if self.redistribution_policy == RedistributionPolicy.NONE:
            return []

        if poor_agents_count == 0:
            return []

        # Calculate how much we can redistribute this tick
        available = self.treasury * self.redistribution_rate

        if self.redistribution_policy == RedistributionPolicy.SUBSIDY_POOR:
            # Give fixed amount to each poor agent, up to available funds
            max_subsidies = int(available / self.subsidy_amount) if self.subsidy_amount > 0 else 0
            actual_subsidies = min(max_subsidies, poor_agents_count)
            return [self.subsidy_amount] * actual_subsidies

        elif self.redistribution_policy == RedistributionPolicy.UNIVERSAL_BASIC:
            # Split equally among all poor agents
            if available > 0:
                per_agent = available / poor_agents_count
                return [per_agent] * poor_agents_count
            return []

        return []

    def pay_subsidy(self, amount: float) -> bool:
        """
        Pay a subsidy from treasury.
        Returns True if payment was made.
        """
        if self.treasury >= amount:
            self.treasury -= amount
            self.total_redistributed += amount
            self.tick_redistributed += amount
            self.tick_subsidies_paid += 1
            return True
        return False

    def reset_tick_stats(self) -> None:
        """Reset per-tick statistics."""
        self.tick_tax_collected = 0.0
        self.tick_redistributed = 0.0
        self.tick_subsidies_paid = 0

    def set_tax_rate(self, rate_type: str, rate: float) -> None:
        """Set a tax rate (clamped to 0-1)."""
        rate = max(0.0, min(1.0, rate))
        if rate_type == "transaction":
            self.transaction_tax_rate = rate
        elif rate_type == "income":
            self.income_tax_rate = rate
        elif rate_type == "wealth":
            self.wealth_tax_rate = rate

    def set_redistribution_policy(self, policy: RedistributionPolicy) -> None:
        """Change redistribution policy."""
        self.redistribution_policy = policy

    def to_dict(self) -> dict:
        """Serialize for frontend."""
        return {
            "treasury": round(self.treasury, 2),
            "total_tax_collected": round(self.total_tax_collected, 2),
            "total_redistributed": round(self.total_redistributed, 2),
            "transaction_tax_rate": self.transaction_tax_rate,
            "income_tax_rate": self.income_tax_rate,
            "redistribution_policy": self.redistribution_policy.value,
            "poverty_threshold": self.poverty_threshold,
            "tick_tax_collected": round(self.tick_tax_collected, 2),
            "tick_redistributed": round(self.tick_redistributed, 2),
            "tick_subsidies_paid": self.tick_subsidies_paid,
        }
