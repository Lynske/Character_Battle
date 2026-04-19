from buffs.base_buff import BaseBuff


class VitalityBuff(BaseBuff):
    """
    生机状态
    
    效果：增加最大生命值x%
    
    参数：
    - increase_percent: 最大生命值增加百分比（0.0-1.0）
    """
    
    def __init__(self, increase_percent: float, duration: float = float('inf')):
        super().__init__(
            name="生机",
            duration=duration,
            buff_type="vitality",
            category="buff",
            can_stack=False
        )
        self.increase_percent = increase_percent
        self._original_max_hp = None
        self._hp_increase = 0
    
    def on_apply(self, owner):
        from components import HealthComponent
        health = owner.get_component(HealthComponent)
        if health:
            self._original_max_hp = health.max_hp
            self._hp_increase = int(health.max_hp * self.increase_percent)
            health.max_hp += self._hp_increase
            health.current_hp += self._hp_increase
    
    def on_remove(self, owner):
        from components import HealthComponent
        health = owner.get_component(HealthComponent)
        if health and self._original_max_hp is not None:
            health.max_hp = self._original_max_hp
            if health.current_hp > health.max_hp:
                health.current_hp = health.max_hp
    
    def to_dict(self) -> dict:
        data = super().to_dict()
        data['increase_percent'] = self.increase_percent
        return data
