# components/shield.py
"""
护盾组件 - 管理实体的护盾值

包含：
- 当前护盾值
- 最大护盾值
- 伤害减免比例
- 护盾破碎回调
"""

from typing import Optional, Callable, Tuple

from core.component import Component


class ShieldComponent(Component):
    """
    护盾组件
    
    属性：
    - current_shield: 当前护盾值
    - max_shield: 最大护盾值
    - damage_reduction: 伤害减免比例 (0.0-1.0)
    - shield_break_callback: 护盾破碎回调
    """
    
    def __init__(self, max_shield: float, damage_reduction: float = 0.5,
                 break_callback: Optional[Callable] = None):
        """
        初始化护盾组件
        
        参数：
        - max_shield: 最大护盾值
        - damage_reduction: 伤害减免比例（默认0.5，即50%）
        - break_callback: 护盾破碎时的回调函数
        """
        super().__init__()
        self.current_shield = max_shield
        self.max_shield = max_shield
        self.damage_reduction = damage_reduction
        self.shield_break_callback = break_callback
        self.is_broken = False
    
    def absorb_damage(self, amount: float) -> Tuple[float, float]:
        """
        吸收伤害
        
        参数：
        - amount: 原始伤害量
        
        返回：
        - (穿透伤害, 护盾吸收量)
        """
        if self.current_shield <= 0:
            return amount, 0.0
        
        # 护盾吸收部分伤害
        absorbed = min(self.current_shield, amount)
        self.current_shield -= absorbed
        
        # 穿透伤害（考虑减伤）
        penetrated = (amount - absorbed) * (1 - self.damage_reduction)
        
        # 检查护盾是否破碎
        if self.current_shield <= 0 and not self.is_broken:
            self.is_broken = True
            if self.shield_break_callback:
                self.shield_break_callback(self.owner)
        
        return penetrated, absorbed
    
    def restore(self, amount: float) -> float:
        """
        恢复护盾
        
        参数：
        - amount: 恢复量
        
        返回：
        - 实际恢复量
        """
        old_shield = self.current_shield
        self.current_shield = min(self.max_shield, self.current_shield + amount)
        
        if self.current_shield > 0:
            self.is_broken = False
        
        return self.current_shield - old_shield
    
    def is_active(self) -> bool:
        """
        检查护盾是否激活
        """
        return self.current_shield > 0
    
    def get_shield_percent(self) -> float:
        """
        获取护盾百分比
        
        返回：
        - 0.0 ~ 1.0
        """
        if self.max_shield <= 0:
            return 0.0
        return self.current_shield / self.max_shield
    
    def set_damage_reduction(self, reduction: float):
        """
        设置伤害减免比例
        
        参数：
        - reduction: 减免比例 (0.0-1.0)
        """
        self.damage_reduction = max(0.0, min(1.0, reduction))
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        return {
            'current_shield': self.current_shield,
            'max_shield': self.max_shield,
            'damage_reduction': self.damage_reduction,
            'is_broken': self.is_broken
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """
        从字典反序列化
        """
        comp = cls(
            max_shield=data.get('max_shield', 100),
            damage_reduction=data.get('damage_reduction', 0.5)
        )
        comp.current_shield = data.get('current_shield', comp.max_shield)
        comp.is_broken = data.get('is_broken', False)
        return comp
