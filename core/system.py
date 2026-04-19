# core/system.py
"""
系统基类 - 逻辑处理器

设计原则：
- 系统只关心组件，不关心具体实体
- 系统通过 EntityManager 查询实体
- 系统通过 EventBus 进行通信

系统示例：
- PhysicsSystem: 处理物理移动和碰撞
- CombatSystem: 处理伤害计算
- BuffSystem: 处理状态更新
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .event_bus import EventBus


class System:
    """
    系统基类
    
    所有系统的父类，定义通用接口
    
    属性：
    - event_bus: 事件总线引用
    - entity_manager: 实体管理器引用
    - priority: 系统优先级（数字越小越先执行）
    """
    
    def __init__(self, event_bus: 'EventBus', entity_manager, priority: int = 0):
        """
        初始化系统
        
        参数：
        - event_bus: 事件总线
        - entity_manager: 实体管理器
        - priority: 系统优先级（默认0）
        """
        self.event_bus = event_bus
        self.entity_manager = entity_manager
        self.priority = priority
        self._is_active = True
    
    def initialize(self):
        """
        初始化系统
        
        子类可重写此方法进行初始化，如订阅事件
        """
        pass
    
    def update(self, dt: float, speed_mult: float = 1.0):
        """
        更新系统
        
        子类必须重写此方法
        
        参数：
        - dt: 帧时间（秒）
        - speed_mult: 速度倍率
        """
        pass
    
    def shutdown(self):
        """
        关闭系统
        
        子类可重写此方法进行清理，如取消事件订阅
        """
        pass
    
    def is_active(self) -> bool:
        """
        检查系统是否激活
        """
        return self._is_active
    
    def set_active(self, active: bool):
        """
        设置系统激活状态
        """
        self._is_active = active
