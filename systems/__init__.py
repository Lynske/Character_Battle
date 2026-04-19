# systems/__init__.py
"""
系统层 - 核心逻辑处理器

设计原则：
- 系统只关心组件，不关心具体实体
- 系统通过 EntityManager 查询实体
- 系统通过 EventBus 进行通信
"""

from .physics_system import PhysicsSystem
from .combat_system import CombatSystem
from .projectile_system import ProjectileSystem
from .buff_system import BuffSystem
from .skill_system import SkillSystem
from .render_system import RenderSystem
from .prop_system import PropSystem

__all__ = [
    'PhysicsSystem',
    'CombatSystem',
    'ProjectileSystem',
    'BuffSystem',
    'SkillSystem',
    'RenderSystem',
    'PropSystem'
]
