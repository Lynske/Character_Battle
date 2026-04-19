# buffs/fear.py
"""
恐惧状态 - 持续消耗理智值

效果：
- 每秒减少理智值
- 当理智值为0时触发绝望状态
"""

from .base_buff import BaseBuff


class FearBuff(BaseBuff):
    """
    恐惧状态
    
    属性：
    - sanity_drain: 每秒减少的理智值
    """
    
    def __init__(self, sanity_drain: int, duration: float):
        """
        初始化恐惧状态
        
        参数：
        - sanity_drain: 每秒减少的理智值
        - duration: 持续时间（秒）
        """
        super().__init__(
            name="恐惧",
            duration=duration,
            buff_type="fear",
            category="debuff",
            can_stack=True,
            max_stacks=10
        )
        self.sanity_drain = sanity_drain
        self._accumulated_time = 0.0
    
    def update(self, dt: float, effect_manager=None, dmg_font=None):
        """
        每帧更新
        """
        super().update(dt)
        
        self._accumulated_time += dt
        
        while self._accumulated_time >= 1.0:
            self._accumulated_time -= 1.0
            self._drain_sanity()
    
    def _drain_sanity(self):
        """
        消耗理智值
        """
        if not self.owner:
            return
        
        from components import BuffContainerComponent
        from buffs import SanityBuff
        
        buff_container = self.owner.get_component(BuffContainerComponent)
        if not buff_container:
            return
        
        sanity_buff = buff_container.get_buff("sanity")
        if sanity_buff and isinstance(sanity_buff, SanityBuff):
            drain_amount = self.sanity_drain * self.current_stacks
            sanity_buff.reduce_sanity(drain_amount)
            
            if sanity_buff.is_zero():
                self._apply_despair(buff_container)
    
    def _apply_despair(self, buff_container):
        """
        应用绝望状态
        """
        from buffs import DespairBuff
        import config
        
        existing_despair = buff_container.get_buff("despair")
        if not existing_despair:
            despair = DespairBuff(
                damage_percent=config.BACKROOM_DESPAIR_PERCENT,
                tick_interval=config.BACKROOM_DESPAIR_INTERVAL
            )
            buff_container.add_buff(despair)
    
    def get_display_name(self) -> str:
        """
        获取显示名称
        
        返回：
        - 显示名称，如"恐惧2"
        """
        return f"恐惧{self.sanity_drain * self.current_stacks}"
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        data = super().to_dict()
        data['sanity_drain'] = self.sanity_drain
        return data
