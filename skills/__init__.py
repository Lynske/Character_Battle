# skills/__init__.py
"""
技能系统 - 可复用的技能定义

设计原则：
- 技能可复用，多个角色可使用同一技能模板
- 技能通过事件系统触发效果
- 技能支持冷却、消耗、触发条件
"""

from .base_skill import BaseSkill
from .projectile_attack import ProjectileAttackSkill
from .melee_attack import MeleeAttackSkill
from .passive_skill import PassiveSkill

__all__ = [
    'BaseSkill',
    'ProjectileAttackSkill',
    'MeleeAttackSkill',
    'PassiveSkill'
]
