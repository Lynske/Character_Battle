from buffs.base_buff import BaseBuff


class EmpowerBuff(BaseBuff):
    """
    强化状态
    
    效果：己方造成的伤害增加x%
    
    参数：
    - increase_percent: 伤害增加百分比（0.0-1.0）
    """
    
    def __init__(self, increase_percent: float, duration: float = float('inf')):
        super().__init__(
            name="强化",
            duration=duration,
            buff_type="empower",
            category="buff",
            can_stack=False
        )
        self.increase_percent = increase_percent
    
    def on_damage_dealt(self, damage: float) -> float:
        return damage * (1 + self.increase_percent)
    
    def to_dict(self) -> dict:
        data = super().to_dict()
        data['increase_percent'] = self.increase_percent
        return data
