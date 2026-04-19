from .base_prop import BaseProp
from .almond_water import AlmondWater
from .encore import CompetitorPistol

PROP_REGISTRY = {
    "almond_water": {
        "name": "杏仁水",
        "image": "Potion_AlmondWater",
        "prop_class": AlmondWater,
        "description": "饮用后恢复生命值",
        "rarity": "common"
    },
    "competitor_pistol": {
        "name": "竞争者手枪",
        "image": "Weapon_Encore",
        "prop_class": CompetitorPistol,
        "description": "拾取后自动射击",
        "rarity": "rare"
    }
}

__all__ = ["BaseProp", "AlmondWater", "CompetitorPistol", "PROP_REGISTRY"]
