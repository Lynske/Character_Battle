from .base_relic import BaseRelic
from .soul_bigtruck import SoulBigTruck

RELIC_REGISTRY = {
    "soul_bigtruck": {
        "name": "大运之魂",
        "image": "Relic_Soul_BigTruck",
        "relic_class": SoulBigTruck,
        "description": "获得大运的力量",
        "rarity": "legendary"
    }
}

__all__ = ["BaseRelic", "SoulBigTruck", "RELIC_REGISTRY"]
