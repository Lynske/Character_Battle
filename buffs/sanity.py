# buffs/sanity.py
"""
理智状态 - 理智值系统

效果：
- 拥有理智值，可叠加
- 当理智值为0时，赋予【绝望1/0.1】状态
- 理智值可以被恐惧状态消耗
"""

from .base_buff import BaseBuff


class SanityBuff(BaseBuff):
    """
    理智状态
    
    属性：
    - sanity_points: 理智点数
    """
    
    def __init__(self, sanity_points: int):
        """
        初始化理智状态
        
        参数：
        - sanity_points: 理智点数
        """
        super().__init__(
            name="理智",
            duration=999999,
            buff_type="sanity",
            category="neutral",
            can_stack=True,
            max_stacks=999
        )
        self.sanity_points = sanity_points
    
    def add_sanity(self, amount: int):
        """
        增加理智值
        
        参数：
        - amount: 增加的理智值
        """
        was_zero = self.sanity_points <= 0
        self.sanity_points += amount
        if self.sanity_points < 0:
            self.sanity_points = 0
        
        if was_zero and self.sanity_points > 0:
            self._remove_despair()
    
    def _remove_despair(self):
        """
        移除绝望状态（当理智恢复时）
        """
        if not self.owner:
            return
        
        from components import BuffContainerComponent
        
        buff_container = self.owner.get_component(BuffContainerComponent)
        if not buff_container:
            return
        
        buff_container.remove_buff_by_type("despair")
    
    def reduce_sanity(self, amount: int) -> int:
        """
        减少理智值
        
        参数：
        - amount: 减少的理智值
        
        返回：
        - 实际减少的理智值
        """
        actual_reduction = min(amount, self.sanity_points)
        self.sanity_points -= actual_reduction
        return actual_reduction
    
    def is_zero(self) -> bool:
        """
        检查理智值是否为0
        """
        return self.sanity_points <= 0
    
    def get_display_name(self) -> str:
        """
        获取显示名称
        
        返回：
        - 显示名称，如"理智100"
        """
        return f"理智{self.sanity_points}"
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        data = super().to_dict()
        data['sanity_points'] = self.sanity_points
        return data
