"""
Tipos de bienes en la economía.
Por ahora simple: cada bien tiene un nombre y un precio base.
Los precios reales fluctúan según oferta/demanda en el mercado.
"""

from enum import Enum
from pydantic import BaseModel


class GoodType(str, Enum):
    """Tipos de bienes disponibles en la simulación."""
    FOOD = "food"           # Necesidad básica - todos lo consumen
    TOOLS = "tools"         # Aumenta eficiencia de producción
    LUXURY = "luxury"       # Opcional, da "felicidad"


# Configuración base de cada bien
GOOD_CONFIG = {
    GoodType.FOOD: {
        "base_price": 10,
        "production_time": 1,    # ticks para producir 1 unidad
        "satiation": 20,         # cuánto reduce el hambre
    },
    GoodType.TOOLS: {
        "base_price": 25,
        "production_time": 3,
        "efficiency_boost": 0.2,  # +20% velocidad de producción
    },
    GoodType.LUXURY: {
        "base_price": 50,
        "production_time": 5,
        "happiness_boost": 10,
    },
}


class Good(BaseModel):
    """Representa una unidad de un bien."""
    type: GoodType
    quantity: int = 1

    @property
    def base_price(self) -> int:
        return GOOD_CONFIG[self.type]["base_price"]
