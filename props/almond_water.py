from .base_prop import BaseProp
import config

class AlmondWater(BaseProp):
    """杏仁水 - 恢复生命值的药水"""
    
    def __init__(self):
        super().__init__(
            name="杏仁水",
            description="饮用后恢复一定生命值",
            rarity="common"
        )
        self.heal_amount = 100
    
    def on_use(self, target=None):
        if target is None:
            target = self.owner
        if target is None:
            return False
        
        from components.health import HealthComponent
        health = target.get_component(HealthComponent)
        if health:
            health.heal(self.heal_amount)
            return True
        return False
    
    def on_pickup(self):
        pass
    
    def on_drop(self):
        pass
    
    def get_description(self) -> str:
        return f"饮用后恢复{self.heal_amount}点生命值"
