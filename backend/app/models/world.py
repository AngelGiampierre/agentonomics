"""
The simulation world.
Contains all agents, companies, market, government, and runs the simulation loop.
"""

import random
from pydantic import BaseModel, Field
from typing import Optional

from .agent import Agent, AgentRole
from .company import Company
from .government import Government, RedistributionPolicy
from .market import Market
from .good import GoodType


class WorldConfig(BaseModel):
    """Initial world configuration."""
    num_agents: int = 200
    initial_entrepreneurs: int = 10
    world_seed: Optional[int] = None


class WorldMetrics(BaseModel):
    """Aggregated world metrics."""
    tick: int = 0
    total_agents: int = 0
    alive_agents: int = 0
    dead_agents: int = 0
    total_money: float = 0.0
    average_money: float = 0.0
    gini_coefficient: float = 0.0
    average_hunger: float = 0.0
    average_happiness: float = 0.0

    # Employment metrics
    unemployed_count: int = 0
    worker_count: int = 0
    entrepreneur_count: int = 0
    unemployment_rate: float = 0.0

    # Company metrics
    total_companies: int = 0
    active_companies: int = 0
    total_jobs: int = 0
    average_salary: float = 0.0

    # Government metrics
    treasury: float = 0.0
    tax_rate: float = 0.0
    tick_tax_collected: float = 0.0
    tick_subsidies_paid: int = 0


class World(BaseModel):
    """The simulation world."""

    config: WorldConfig = Field(default_factory=WorldConfig)
    agents: list[Agent] = Field(default_factory=list)
    companies: list[Company] = Field(default_factory=list)
    market: Market = Field(default_factory=Market)
    government: Government = Field(default_factory=Government)

    tick: int = 0
    running: bool = False

    # Track events for logging
    recent_events: list[str] = Field(default_factory=list)

    class Config:
        arbitrary_types_allowed = True

    def initialize(self, num_agents: int = 200) -> None:
        """Create initial world with N agents."""
        self.config.num_agents = num_agents
        self.agents = [Agent() for _ in range(num_agents)]
        self.companies = []
        self.market = Market()
        self.government = Government()
        self.tick = 0
        self.recent_events = []

        # Initialize market with some food
        self.market.stock[GoodType.FOOD] = num_agents // 2

        # Create initial entrepreneurs and their companies
        self._create_initial_entrepreneurs()

    def _create_initial_entrepreneurs(self) -> None:
        """Set up initial entrepreneurs with companies."""
        num_entrepreneurs = min(self.config.initial_entrepreneurs, len(self.agents) // 10)
        potential = [a for a in self.agents if a.money >= 100]

        if len(potential) < num_entrepreneurs:
            potential = self.agents[:num_entrepreneurs]

        for agent in random.sample(potential, min(num_entrepreneurs, len(potential))):
            self._create_company(agent)

    def _create_company(self, agent: Agent) -> Optional[Company]:
        """Create a new company owned by agent."""
        if agent.money < 100:
            return None

        initial_capital = min(agent.money * 0.5, 200)
        agent.money -= initial_capital

        company = Company(
            owner_id=agent.id,
            produces=agent.produces,
            capital=initial_capital,
            x=agent.x + random.uniform(-0.1, 0.1),
            y=agent.y + random.uniform(-0.1, 0.1),
        )

        company.x = max(0, min(1, company.x))
        company.y = max(0, min(1, company.y))

        self.companies.append(company)
        agent.become_entrepreneur(company.id)

        self._add_event(f"New company: {company.name}")
        return company

    def _add_event(self, event: str) -> None:
        """Add event to recent events log."""
        self.recent_events.append(event)
        if len(self.recent_events) > 20:
            self.recent_events.pop(0)

    def step(self) -> None:
        """Execute one simulation tick."""
        if not self.running:
            return

        self.tick += 1
        self.government.reset_tick_stats()

        # 1. Agent basic updates
        for agent in self.agents:
            if agent.alive:
                agent.tick()

        # 2. Employment processes
        self._process_entrepreneurship()
        self._process_hiring()
        self._process_company_production()
        self._process_wage_payments()

        # 3. Market interactions (with taxes)
        self._process_market_interactions()

        # 4. Government redistribution
        self._process_redistribution()

        # 5. Agents eat if hungry
        for agent in self.agents:
            if agent.alive and agent.hunger > 20:
                agent.eat()

        # 6. Check company bankruptcies
        self._process_bankruptcies()

        # 7. Update market prices
        self.market.update_prices()

    def _process_entrepreneurship(self) -> None:
        """Handle agents wanting to start companies."""
        for agent in self.agents:
            if not agent.alive:
                continue
            if agent.wants_to_start_company():
                self._create_company(agent)

    def _process_hiring(self) -> None:
        """Match unemployed agents with hiring companies."""
        hiring = [c for c in self.companies if c.is_hiring]
        if not hiring:
            return

        job_seekers = [a for a in self.agents if a.alive and a.wants_job()]
        random.shuffle(job_seekers)

        for agent in job_seekers:
            if not hiring:
                break

            nearest = min(hiring, key=lambda c: (c.x - agent.x)**2 + (c.y - agent.y)**2)

            if nearest.hire(agent.id):
                agent.become_worker(nearest.id, nearest.base_salary)
                if not nearest.is_hiring:
                    hiring.remove(nearest)

    def _process_company_production(self) -> None:
        """Companies produce goods using their workforce."""
        agent_map = {a.id: a for a in self.agents}

        for company in self.companies:
            if not company.active:
                continue

            company.age += 1

            total_skill = sum(
                agent_map[eid].skill_level
                for eid in company.employee_ids
                if eid in agent_map and agent_map[eid].alive
            )

            company.calculate_production(total_skill)

    def _process_wage_payments(self) -> None:
        """Companies pay wages to workers (with income tax)."""
        agent_map = {a.id: a for a in self.agents}

        for company in self.companies:
            if not company.active or company.employee_count == 0:
                continue

            total_wages = company.pay_wages()

            if company.capital >= total_wages:
                company.capital -= total_wages

                wage_per_worker = total_wages / company.employee_count
                for eid in company.employee_ids:
                    if eid in agent_map:
                        # Apply income tax
                        tax = self.government.collect_income_tax(wage_per_worker)
                        net_wage = wage_per_worker - tax
                        agent_map[eid].receive_salary(net_wage)

    def _process_market_interactions(self) -> None:
        """Process buying and selling at the market (with transaction tax)."""
        # Companies sell their inventory
        for company in self.companies:
            if not company.active:
                continue

            for good_type in list(company.inventory.keys()):
                quantity = company.inventory.get(good_type, 0)
                if quantity > 0:
                    gross_earned = self.market.sell_to_market(good_type, quantity)
                    tax = self.government.collect_transaction_tax(gross_earned)
                    net_earned = gross_earned - tax
                    company.add_revenue(net_earned)
                    company.inventory[good_type] = 0

        # Agents interact with market
        for agent in self.agents:
            if not agent.alive:
                continue

            if not self.market.is_agent_nearby(agent.x, agent.y):
                if agent.needs_food():
                    agent.target_x = self.market.x
                    agent.target_y = self.market.y
                continue

            # Entrepreneurs sell personal inventory
            if agent.role == AgentRole.ENTREPRENEUR:
                for good_type in list(agent.inventory.keys()):
                    quantity = agent.inventory.get(good_type, 0)
                    if good_type == GoodType.FOOD and agent.hunger > 30:
                        continue
                    if quantity > 0:
                        gross_earned = self.market.sell_to_market(good_type, quantity)
                        tax = self.government.collect_transaction_tax(gross_earned)
                        agent.money += gross_earned - tax
                        agent.inventory[good_type] = 0

            # Everyone buys food if needed
            if agent.needs_food():
                food_price = self.market.get_price(GoodType.FOOD)
                can_buy = int(agent.money // food_price)

                if can_buy > 0:
                    to_buy = min(can_buy, 3)
                    bought, cost = self.market.buy_from_market(GoodType.FOOD, to_buy)
                    if bought > 0:
                        agent.money -= cost
                        current = agent.inventory.get(GoodType.FOOD, 0)
                        agent.inventory[GoodType.FOOD] = current + bought

    def _process_redistribution(self) -> None:
        """Government redistributes wealth to poor agents."""
        alive = [a for a in self.agents if a.alive]
        poor_agents = [a for a in alive if a.money < self.government.poverty_threshold]

        if not poor_agents:
            return

        subsidies = self.government.calculate_subsidies(len(poor_agents))

        # Sort by wealth (poorest first)
        poor_agents.sort(key=lambda a: a.money)

        for i, subsidy_amount in enumerate(subsidies):
            if i >= len(poor_agents):
                break
            if self.government.pay_subsidy(subsidy_amount):
                poor_agents[i].money += subsidy_amount

    def _process_bankruptcies(self) -> None:
        """Handle company bankruptcies."""
        agent_map = {a.id: a for a in self.agents}

        for company in self.companies:
            if not company.active:
                continue

            if company.check_bankruptcy():
                for eid in company.shutdown():
                    if eid in agent_map:
                        agent_map[eid].become_unemployed()

                if company.owner_id in agent_map:
                    owner = agent_map[company.owner_id]
                    owner.become_unemployed()
                    owner.money += max(0, company.capital)

                self._add_event(f"Bankruptcy: {company.name}")

    def get_metrics(self) -> WorldMetrics:
        """Calculate aggregated world metrics."""
        alive = [a for a in self.agents if a.alive]
        dead = [a for a in self.agents if not a.alive]

        if not alive:
            return WorldMetrics(tick=self.tick)

        total_money = sum(a.money for a in alive)
        avg_money = total_money / len(alive)
        avg_hunger = sum(a.hunger for a in alive) / len(alive)
        avg_happiness = sum(a.happiness for a in alive) / len(alive)

        unemployed = [a for a in alive if a.role == AgentRole.UNEMPLOYED]
        workers = [a for a in alive if a.role == AgentRole.WORKER]
        entrepreneurs = [a for a in alive if a.role == AgentRole.ENTREPRENEUR]

        unemployment_rate = len(unemployed) / len(alive) if alive else 0

        active_companies = [c for c in self.companies if c.active]
        total_jobs = sum(c.employee_count for c in active_companies)

        salaries = [a.salary for a in workers if a.salary > 0]
        avg_salary = sum(salaries) / len(salaries) if salaries else 0

        return WorldMetrics(
            tick=self.tick,
            total_agents=len(self.agents),
            alive_agents=len(alive),
            dead_agents=len(dead),
            total_money=round(total_money, 2),
            average_money=round(avg_money, 2),
            gini_coefficient=round(self._calculate_gini(alive), 3),
            average_hunger=round(avg_hunger, 1),
            average_happiness=round(avg_happiness, 1),
            unemployed_count=len(unemployed),
            worker_count=len(workers),
            entrepreneur_count=len(entrepreneurs),
            unemployment_rate=round(unemployment_rate * 100, 1),
            total_companies=len(self.companies),
            active_companies=len(active_companies),
            total_jobs=total_jobs,
            average_salary=round(avg_salary, 2),
            treasury=round(self.government.treasury, 2),
            tax_rate=self.government.transaction_tax_rate,
            tick_tax_collected=round(self.government.tick_tax_collected, 2),
            tick_subsidies_paid=self.government.tick_subsidies_paid,
        )

    def _calculate_gini(self, agents: list[Agent]) -> float:
        """Calculate Gini coefficient for wealth inequality."""
        if len(agents) < 2:
            return 0.0

        wealths = sorted([a.money for a in agents])
        n = len(wealths)
        cumulative = sum((i + 1) * w for i, w in enumerate(wealths))

        total = sum(wealths)
        if total <= 0:
            return 0.0

        return (2 * cumulative) / (n * total) - (n + 1) / n

    def start(self) -> None:
        """Start the simulation."""
        self.running = True

    def pause(self) -> None:
        """Pause the simulation."""
        self.running = False

    def add_agent(self, x: Optional[float] = None, y: Optional[float] = None) -> Agent:
        """Add a new agent to the world."""
        agent = Agent()
        if x is not None:
            agent.x = x
        if y is not None:
            agent.y = y
        self.agents.append(agent)
        return agent

    def add_agents(self, count: int) -> list[Agent]:
        """Add multiple agents at random positions."""
        new_agents = []
        for _ in range(count):
            agent = Agent()
            self.agents.append(agent)
            new_agents.append(agent)
        return new_agents

    def set_tax_rate(self, rate: float) -> None:
        """Set the transaction tax rate."""
        self.government.set_tax_rate("transaction", rate)
        self._add_event(f"Tax rate changed to {rate*100:.0f}%")

    def get_agent(self, agent_id: str) -> Optional[Agent]:
        """Get agent by ID."""
        for agent in self.agents:
            if agent.id == agent_id:
                return agent
        return None

    def get_company(self, company_id: str) -> Optional[Company]:
        """Get company by ID."""
        for company in self.companies:
            if company.id == company_id:
                return company
        return None

    def to_dict(self) -> dict:
        """Serialize complete state for frontend."""
        metrics = self.get_metrics()
        return {
            "tick": self.tick,
            "running": self.running,
            "agents": [a.to_dict() for a in self.agents if a.alive],
            "dead_agents": len([a for a in self.agents if not a.alive]),
            "companies": [c.to_dict() for c in self.companies if c.active],
            "market": self.market.to_dict(),
            "government": self.government.to_dict(),
            "metrics": metrics.model_dump(),
            "events": self.recent_events[-5:],
        }
