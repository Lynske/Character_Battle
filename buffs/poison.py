# buffs/poison.py
"""
中毒状态 - 每秒扣血

效果：
- 每秒造成固定伤害
- 显示绿色特效
"""

from .base_buff import BaseBuff


class PoisonBuff(BaseBuff):
    """
    中毒状态
    
    属性：
    - dps: 每秒伤害
    - tick_interval: 伤害触发间隔（秒）
    """
    
    def __init__(self, dps: float, duration: float):
        """
        初始化中毒状态
        
        参数：
        - dps: 每秒伤害
        - duration: 持续时间（秒）
        """
        super().__init__(
            name="中毒",
            duration=duration,
            buff_type="poison",
            category="debuff",
            can_stack=True,
            max_stacks=5
        )
        self.dps = dps
        self.tick_interval = 1.0
        self._accumulated_time = 0.0
    
    def update(self, dt: float):
        """
        每帧更新
        
        参数：
        - dt: 帧时间（秒）
        """
        super().update(dt)
        
        self._accumulated_time += dt
        
        # 每秒触发伤害
        while self._accumulated_time >= self.tick_interval:
            self._accumulated_time -= self.tick_interval
            self._apply_damage()
    
    def _apply_damage(self):
        """
        应用伤害
        """
        if not self.owner:
            return
        
        from components import HealthComponent
        health = self.owner.get_component(HealthComponent)
        if health:
            # 伤害随层数增加
            damage = self.dps * self.current_stacks
            health.take_damage(damage)
    
    def on_remove(self, owner):
        """
        移除时调用
        """
        self._accumulated_time = 0.0
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        data = super().to_dict()
        data['dps'] = self.dps
        return data
