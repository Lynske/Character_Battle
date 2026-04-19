# managers/__init__.py
"""
管理层 - 全局状态管理

包含：
- EntityManager: 实体管理器
- EffectManager: 特效管理器
- SoundManager: 音效管理器
"""

from .entity_manager import EntityManager
from .effect_manager import EffectManager
from .sound_manager import SoundManager

__all__ = [
    'EntityManager',
    'EffectManager',
    'SoundManager'
]
