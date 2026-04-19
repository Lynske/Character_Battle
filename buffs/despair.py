# buffs/despair.py
"""
绝望状态 - 持续扣除生命值（百分比）

效果：
- 每隔一定时间扣除最大生命值的百分比
- 显示伤害数字
- 当理智值恢复时可以移除绝望状态
"""

from .base_buff import BaseBuff


class DespairBuff(BaseBuff):
    """
    绝望状态
    
    属性：
    - damage_percent: 每次扣除最大生命值的百分比（如0.1表示0.1%）
    - tick_interval: 扣除间隔（秒）
    """
    
    def __init__(self, damage_percent: float, tick_interval: float):
        """
        初始化绝望状态
        
        参数：
        - damage_percent: 每次扣除最大生命值的百分比（如0.1表示0.1%）
        - tick_interval: 扣除间隔（秒）
        """
        super().__init__(
            name="绝望",
            duration=999999,
            buff_type="despair",
            category="debuff",
            can_stack=True,
            max_stacks=10
        )
        self.damage_percent = damage_percent
        self.tick_interval = tick_interval
        self._accumulated_time = 0.0
    
    def update(self, dt: float, effect_manager=None, dmg_font=None):
        """
        每帧更新
        """
        super().update(dt)
        
        self._accumulated_time += dt
        
        while self._accumulated_time >= self.tick_interval:
            self._accumulated_time -= self.tick_interval
            self._apply_damage(effect_manager, dmg_font)
    
    def _apply_damage(self, effect_manager=None, dmg_font=None):
        """
        应用伤害（百分比伤害）
        """
        if not self.owner:
            return
        
        from components import HealthComponent, PhysicsComponent
        
        health = self.owner.get_component(HealthComponent)
        if not health:
            return
        
        max_hp = health.max_hp
        damage = max_hp * (self.damage_percent / 100.0) * self.current_stacks
        actual_damage = health.take_damage(int(damage))
        
        if effect_manager and dmg_font and actual_damage > 0:
            physics = self.owner.get_component(PhysicsComponent)
            if physics:
                pos = (physics.x, physics.y - 20)
                effect_manager.add_despair_damage_number(pos, actual_damage, dmg_font)
    
    def get_display_name(self) -> str:
        """
        获取显示名称
        
        返回：
        - 显示名称，如"绝望0.1/0.1"
        """
        return f"绝望{self.damage_percent}/{self.tick_interval}"
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        data = super().to_dict()
        data['damage_percent'] = self.damage_percent
        data['tick_interval'] = self.tick_interval
        return data
