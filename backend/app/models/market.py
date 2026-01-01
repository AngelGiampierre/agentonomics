"""
Mercado central.
Los agentes vienen acá a comprar y vender.
Los precios fluctúan según oferta y demanda.
"""

from pydantic import BaseModel, Field
from collections import deque

from .good import GoodType, GOOD_CONFIG


class PriceHistory(BaseModel):
    """Historial de precios para un bien."""
    prices: deque = Field(default_factory=lambda: deque(maxlen=100))

    class Config:
        arbitrary_types_allowed = True

    def add(self, price: float) -> None:
        self.prices.append(price)

    def average(self, window: int = 10) -> float:
        if not self.prices:
            return 0
        recent = list(self.prices)[-window:]
        return sum(recent) / len(recent)


class Market(BaseModel):
    """
    Mercado central de la simulación.
    Implementa un modelo simple de oferta/demanda.
    """

    # Posición del mercado en el mundo (centro por defecto)
    x: float = 0.5
    y: float = 0.5
    radius: float = 0.1  # Zona de interacción

    # Stock disponible en el mercado (vendido por agentes)
    stock: dict[GoodType, int] = Field(default_factory=dict)

    # Precios actuales (dinámicos)
    prices: dict[GoodType, float] = Field(default_factory=dict)

    # Historial para gráficos
    price_history: dict[GoodType, PriceHistory] = Field(default_factory=dict)

    # Métricas de actividad
    total_transactions: int = 0
    total_volume: float = 0.0

    class Config:
        arbitrary_types_allowed = True

    def __init__(self, **data):
        super().__init__(**data)
        # Inicializar precios base
        for good_type in GoodType:
            if good_type not in self.prices:
                self.prices[good_type] = GOOD_CONFIG[good_type]["base_price"]
            if good_type not in self.price_history:
                self.price_history[good_type] = PriceHistory()
            if good_type not in self.stock:
                self.stock[good_type] = 0

    def get_price(self, good_type: GoodType) -> float:
        """Obtiene el precio actual de un bien."""
        return self.prices.get(good_type, GOOD_CONFIG[good_type]["base_price"])

    def update_prices(self) -> None:
        """
        Ajusta precios según oferta (stock) y demanda implícita.
        Más stock = precio baja, menos stock = precio sube.
        """
        for good_type in GoodType:
            base = GOOD_CONFIG[good_type]["base_price"]
            stock = self.stock.get(good_type, 0)

            # Fórmula simple: precio = base * (1 / (1 + stock/50))
            # Con 0 stock: precio = base
            # Con 50 stock: precio = base * 0.5
            # Con 100 stock: precio = base * 0.33
            supply_factor = 1 / (1 + stock / 50)

            # Limitar fluctuación: entre 0.5x y 2x del precio base
            new_price = base * supply_factor
            new_price = max(base * 0.5, min(base * 2.0, new_price))

            self.prices[good_type] = round(new_price, 2)
            self.price_history[good_type].add(new_price)

    def sell_to_market(self, good_type: GoodType, quantity: int) -> float:
        """
        Un agente vende al mercado.
        Retorna el dinero ganado.
        """
        price = self.get_price(good_type) * 0.9  # El mercado compra a 90%
        total = price * quantity

        self.stock[good_type] = self.stock.get(good_type, 0) + quantity
        self.total_transactions += 1
        self.total_volume += total

        return total

    def buy_from_market(self, good_type: GoodType, quantity: int) -> tuple[int, float]:
        """
        Un agente compra del mercado.
        Retorna (cantidad realmente comprada, costo total).
        """
        available = self.stock.get(good_type, 0)
        actual_quantity = min(quantity, available)

        if actual_quantity == 0:
            return 0, 0.0

        price = self.get_price(good_type)
        total = price * actual_quantity

        self.stock[good_type] = available - actual_quantity
        self.total_transactions += 1
        self.total_volume += total

        return actual_quantity, total

    def is_agent_nearby(self, agent_x: float, agent_y: float) -> bool:
        """Verifica si un agente está en rango del mercado."""
        dx = agent_x - self.x
        dy = agent_y - self.y
        distance = (dx**2 + dy**2) ** 0.5
        return distance <= self.radius

    def to_dict(self) -> dict:
        """Serializa para el frontend."""
        return {
            "x": self.x,
            "y": self.y,
            "radius": self.radius,
            "stock": {k.value: v for k, v in self.stock.items()},
            "prices": {k.value: v for k, v in self.prices.items()},
            "total_transactions": self.total_transactions,
            "total_volume": round(self.total_volume, 2),
        }
