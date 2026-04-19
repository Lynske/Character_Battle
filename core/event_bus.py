# core/event_bus.py
"""
事件总线 - 发布订阅模式

使用场景：
- 角色受伤 → 发布 DamageEvent
- 遗物监听 DamageEvent → 触发"受伤回血"效果
- UI 监听 DamageEvent → 更新血条动画
- 音效系统监听 DamageEvent → 播放受伤音效

优势：
- 解耦模块间通信
- 支持连锁触发
- 新增效果只需订阅事件，无需修改现有代码
"""

from typing import Dict, List, Callable, Any


class Event:
    """事件基类"""
    pass


class DamageEvent(Event):
    """
    伤害事件
    
    属性：
    - source: 造成伤害的实体
    - target: 受伤的实体
    - amount: 伤害数值
    - damage_type: 伤害类型 ("physical", "magic", "true", "poison", "burn")
    """
    def __init__(self, source, target, amount: float, damage_type: str = "physical"):
        self.source = source
        self.target = target
        self.amount = amount
        self.damage_type = damage_type


class DeathEvent(Event):
    """
    死亡事件
    
    属性：
    - entity: 死亡的实体
    - killer: 击杀者
    """
    def __init__(self, entity, killer=None):
        self.entity = entity
        self.killer = killer


class CollisionEvent(Event):
    """
    碰撞事件
    
    属性：
    - entity_a: 碰撞实体A
    - entity_b: 碰撞实体B
    - collision_type: 碰撞类型 ("character", "projectile", "wall")
    """
    def __init__(self, entity_a, entity_b, collision_type: str = "character"):
        self.entity_a = entity_a
        self.entity_b = entity_b
        self.collision_type = collision_type


class SkillTriggerEvent(Event):
    """
    技能触发事件
    
    属性：
    - caster: 施法者
    - skill: 技能对象
    - target: 目标（可以是位置或实体）
    """
    def __init__(self, caster, skill, target=None):
        self.caster = caster
        self.skill = skill
        self.target = target


class BuffApplyEvent(Event):
    """
    状态施加事件
    
    属性：
    - target: 目标实体
    - buff: 状态对象
    - source: 来源实体（可选）
    """
    def __init__(self, target, buff, source=None):
        self.target = target
        self.buff = buff
        self.source = source


class HealEvent(Event):
    """
    治疗事件
    
    属性：
    - source: 治疗来源
    - target: 被治疗者
    - amount: 治疗量
    """
    def __init__(self, source, target, amount: float):
        self.source = source
        self.target = target
        self.amount = amount


class EventBus:
    """
    事件总线 - 发布订阅模式
    
    使用方法：
    1. 订阅事件：event_bus.subscribe(DamageEvent, self.on_damage)
    2. 发布事件：event_bus.publish(DamageEvent(source, target, 100))
    3. 取消订阅：event_bus.unsubscribe(DamageEvent, self.on_damage)
    """
    
    def __init__(self):
        self._listeners: Dict[type, List[Callable]] = {}
        self._once_listeners: Dict[type, List[Callable]] = {}
    
    def subscribe(self, event_type: type, callback: Callable):
        """
        订阅事件
        
        参数：
        - event_type: 事件类型（如 DamageEvent）
        - callback: 回调函数，接收事件对象作为参数
        """
        if event_type not in self._listeners:
            self._listeners[event_type] = []
        if callback not in self._listeners[event_type]:
            self._listeners[event_type].append(callback)
    
    def subscribe_once(self, event_type: type, callback: Callable):
        """
        订阅事件（只触发一次）
        
        触发后自动取消订阅
        """
        if event_type not in self._once_listeners:
            self._once_listeners[event_type] = []
        if callback not in self._once_listeners[event_type]:
            self._once_listeners[event_type].append(callback)
    
    def unsubscribe(self, event_type: type, callback: Callable):
        """
        取消订阅事件
        """
        if event_type in self._listeners:
            if callback in self._listeners[event_type]:
                self._listeners[event_type].remove(callback)
        if event_type in self._once_listeners:
            if callback in self._once_listeners[event_type]:
                self._once_listeners[event_type].remove(callback)
    
    def publish(self, event: Event):
        """
        发布事件
        
        会依次调用所有订阅了该事件类型的回调函数
        """
        event_type = type(event)
        
        # 调用持久订阅者
        if event_type in self._listeners:
            for callback in self._listeners[event_type][:]:  # 复制列表，允许遍历时修改
                try:
                    callback(event)
                except Exception as e:
                    print(f"[EventBus] 回调执行错误: {e}")
        
        # 调用一次性订阅者
        if event_type in self._once_listeners:
            for callback in self._once_listeners[event_type][:]:
                try:
                    callback(event)
                except Exception as e:
                    print(f"[EventBus] 回调执行错误: {e}")
            self._once_listeners[event_type].clear()
    
    def clear(self):
        """
        清空所有订阅
        """
        self._listeners.clear()
        self._once_listeners.clear()
    
    def get_listener_count(self, event_type: type) -> int:
        """
        获取某事件类型的订阅者数量
        """
        count = 0
        if event_type in self._listeners:
            count += len(self._listeners[event_type])
        if event_type in self._once_listeners:
            count += len(self._once_listeners[event_type])
        return count
