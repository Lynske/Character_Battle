# entities/__init__.py
"""
实体层 - 组件的组合

设计原则：
- 实体是组件的容器
- 实体本身不包含逻辑
- 通过标签系统快速筛选
"""

from .character import Character, create_character
from .projectile import Projectile, create_projectile
from .armor import Armor, create_armor

__all__ = [
    'Character', 'create_character',
    'Projectile', 'create_projectile',
    'Armor', 'create_armor'
]
