from .base_relic import BaseRelic

class SoulBigTruck(BaseRelic):
    """大运之魂 - 获得大运的力量"""
    
    def __init__(self):
        super().__init__(
            name="大运之魂",
            description="获得大运的力量，增加冲撞伤害",
            rarity="legendary"
        )
        self.damage_bonus = 200
    
    def on_equip(self):
        if self.owner:
            pass
    
    def on_unequip(self):
        if self.owner:
            pass
    
    def on_battle_start(self):
        pass
    
    def on_battle_end(self):
        pass
    
    def get_damage_bonus(self) -> int:
        return self.damage_bonus
    
    def get_description(self) -> str:
        return f"获得大运的力量，近战伤害+{self.damage_bonus}"
