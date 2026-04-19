from buffs.base_buff import BaseBuff


class DamageReductionBuff(BaseBuff):
    """
    减伤状态
    
    效果：己方受到的伤害减少x%
    
    参数：
    - reduction_percent: 减伤百分比（0.0-1.0）
    """
    
    def __init__(self, reduction_percent: float, duration: float = float('inf')):
        super().__init__(
            name="减伤",
            duration=duration,
            buff_type="damage_reduction",
            category="buff",
            can_stack=False
        )
        self.reduction_percent = reduction_percent
    
    def on_damage_taken(self, damage: float, damage_type: str = "physical") -> float:
        return damage * (1 - self.reduction_percent)
    
    def to_dict(self) -> dict:
        data = super().to_dict()
        data['reduction_percent'] = self.reduction_percent
        return data
