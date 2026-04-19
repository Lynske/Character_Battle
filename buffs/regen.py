# buffs/regen.py
"""
治愈状态 - 持续回复生命

效果：
- 每秒回复生命
- 显示回复数字（绿色）
"""

from .base_buff import BaseBuff


class RegenBuff(BaseBuff):
    """
    治愈状态
    
    属性：
    - hps: 每秒回复量（点）
    """
    
    def __init__(self, hps: float, duration: float):
        """
        初始化治愈状态
        
        参数：
        - hps: 每秒回复量（点）
        - duration: 持续时间（秒）
        """
        super().__init__(
            name="治愈",
            duration=duration,
            buff_type="regen",
            category="buff",
            can_stack=True,
            max_stacks=3
        )
        self.hps = hps
        self._accumulated_time = 0.0
    
    def update(self, dt: float, effect_manager=None, dmg_font=None):
        """
        每帧更新
        """
        super().update(dt)
        
        self._accumulated_time += dt
        
        while self._accumulated_time >= 1.0:
            self._accumulated_time -= 1.0
            self._apply_heal(effect_manager, dmg_font)
    
    def _apply_heal(self, effect_manager=None, dmg_font=None):
        """
        应用回复
        """
        if not self.owner:
            return
        
        from components import HealthComponent, PhysicsComponent
        health = self.owner.get_component(HealthComponent)
        if health:
            heal_amount = self.hps * self.current_stacks
            health.heal(heal_amount)
            
            if effect_manager and dmg_font:
                physics = self.owner.get_component(PhysicsComponent)
                if physics:
                    pos = (physics.x, physics.y - 20)
                    effect_manager.add_heal_number(pos, heal_amount, dmg_font)
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        data = super().to_dict()
        data['hps'] = self.hps
        return data
