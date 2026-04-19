# core/__init__.py
"""
核心层 - 框架无关的基础设施

包含：
- EventBus: 事件总线，发布-订阅模式
- Component: 组件基类
- Entity: 实体基类
- System: 系统基类
"""

from .event_bus import EventBus, Event, DamageEvent, DeathEvent, CollisionEvent, SkillTriggerEvent, BuffApplyEvent
from .component import Component
from .entity import Entity
from .system import System

__all__ = [
    'EventBus', 'Event', 'DamageEvent', 'DeathEvent', 'CollisionEvent', 
    'SkillTriggerEvent', 'BuffApplyEvent',
    'Component', 'Entity', 'System'
]
