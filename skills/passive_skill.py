# skills/passive_skill.py
"""
被动技能 - 条件触发

可配置：
- 触发条件
- 触发效果
"""

from typing import Callable, Optional
from .base_skill import BaseSkill


class PassiveSkill(BaseSkill):
    """
    被动技能
    
    属性：
    - trigger_condition: 触发条件检查器
    - effect: 触发效果
    - is_one_time: 是否一次性（只触发一次）
    - has_triggered: 是否已触发
    """
    
    def __init__(self, name: str, trigger_condition, effect,
                 is_one_time: bool = False):
        """
        初始化被动技能
        
        参数：
        - name: 技能名称
        - trigger_condition: 触发条件检查器（有 check 方法的对象）
        - effect: 触发效果（有 apply 方法的对象）
        - is_one_time: 是否只触发一次
        """
        super().__init__(name, "passive", 0)
        self.trigger_condition = trigger_condition
        self.effect = effect
        self.is_one_time = is_one_time
        self.has_triggered = False
    
    def check_and_trigger(self, owner, event_bus):
        """
        检查条件并触发
        
        参数：
        - owner: 技能拥有者
        - event_bus: 事件总线
        """
        if self.is_one_time and self.has_triggered:
            return
        
        if self.trigger_condition.check(owner):
            self.effect.apply(owner, event_bus)
            self.has_triggered = True
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        data = super().to_dict()
        data.update({
            'is_one_time': self.is_one_time,
            'has_triggered': self.has_triggered
        })
        return data


# ==============================================
# 触发条件定义
# ==============================================

class HealthBelowThreshold:
    """血量低于阈值"""
    
    def __init__(self, threshold: float):
        """
        初始化条件
        
        参数：
        - threshold: 阈值（绝对值或百分比）
        - is_percent: 是否为百分比
        """
        self.threshold = threshold
    
    def check(self, owner) -> bool:
        """检查条件"""
        from components import HealthComponent
        health = owner.get_component(HealthComponent)
        if health:
            return health.current_hp < self.threshold
        return False


class OnDamageTaken:
    """受伤时触发"""
    
    def __init__(self):
        pass
    
    def check(self, owner, event) -> bool:
        """检查条件"""
        return event.target == owner


class AlwaysActive:
    """始终激活"""
    
    def check(self, owner) -> bool:
        return True


# ==============================================
# 效果定义
# ==============================================

class SummonArmorEffect:
    """召唤护盾效果"""
    
    def __init__(self, armor_type: str, armor_hp: float, radius: float,
                 rotate_speed: float, image_name: str, image_size: int):
        """
        初始化效果
        
        参数：
        - armor_type: 护盾类型
        - armor_hp: 护盾血量
        - radius: 环绕半径
        - rotate_speed: 旋转速度
        - image_name: 图像名称
        - image_size: 图像尺寸
        """
        self.armor_type = armor_type
        self.armor_hp = armor_hp
        self.radius = radius
        self.rotate_speed = rotate_speed
        self.image_name = image_name
        self.image_size = image_size
    
    def apply(self, owner, event_bus):
        """应用效果"""
        # 标记已召唤
        owner.armor_summoned = True


class HealEffect:
    """治疗效果"""
    
    def __init__(self, amount: float):
        """
        初始化效果
        
        参数：
        - amount: 治疗量
        """
        self.amount = amount
    
    def apply(self, owner, event_bus):
        """应用效果"""
        from components import HealthComponent
        health = owner.get_component(HealthComponent)
        if health:
            health.heal(self.amount)


class GainRageEffect:
    """获得怒气效果"""
    
    def __init__(self, amount: float):
        """
        初始化效果
        
        参数：
        - amount: 怒气量
        """
        self.amount = amount
    
    def apply(self, owner, event_bus):
        """应用效果"""
        from components import RageComponent
        rage = owner.get_component(RageComponent)
        if rage:
            rage.add_rage(self.amount)
