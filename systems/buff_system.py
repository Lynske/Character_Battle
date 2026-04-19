# systems/buff_system.py
"""
状态系统 - 管理所有buff的生命周期

职责：
- 更新buff持续时间
- 触发buff效果
- 移除过期buff
"""

from typing import TYPE_CHECKING

from core.system import System
from components import BuffContainerComponent

if TYPE_CHECKING:
    from managers.entity_manager import EntityManager
    from managers.effect_manager import EffectManager


class BuffSystem(System):
    """
    状态系统
    
    处理所有实体的状态效果
    """
    
    def __init__(self, event_bus, entity_manager: 'EntityManager', 
                 effect_manager: 'EffectManager' = None, dmg_font=None):
        """
        初始化状态系统
        
        参数：
        - event_bus: 事件总线
        - entity_manager: 实体管理器
        - effect_manager: 特效管理器（用于显示伤害数字）
        - dmg_font: 伤害数字字体
        """
        super().__init__(event_bus, entity_manager, priority=15)
        self.effect_manager = effect_manager
        self.dmg_font = dmg_font
    
    def update(self, dt: float, speed_mult: float = 1.0):
        """
        更新状态系统
        
        参数：
        - dt: 帧时间（秒）
        - speed_mult: 速度倍率
        """
        entities = self.entity_manager.get_entities_with_component(BuffContainerComponent)
        
        for entity in entities:
            if not entity.is_active():
                continue
            
            buff_container = entity.get_component(BuffContainerComponent)
            if buff_container:
                buff_container.update(dt, speed_mult, self.effect_manager, self.dmg_font)
