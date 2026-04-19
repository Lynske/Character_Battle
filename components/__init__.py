# components/__init__.py
"""
组件层 - 纯数据容器

设计原则：
- 组件只包含数据，不包含逻辑
- 所有具体组件继承 Component 基类
- 组件通过 owner 属性引用所属实体
"""

from .health import HealthComponent
from .physics import PhysicsComponent
from .render import RenderComponent
from .shield import ShieldComponent
from .rage import RageComponent
from .buff_container import BuffContainerComponent
from .skill_container import SkillContainerComponent

__all__ = [
    'HealthComponent',
    'PhysicsComponent',
    'RenderComponent',
    'ShieldComponent',
    'RageComponent',
    'BuffContainerComponent',
    'SkillContainerComponent'
]
