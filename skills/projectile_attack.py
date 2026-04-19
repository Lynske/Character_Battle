# skills/projectile_attack.py
"""
远程攻击技能 - 发射子弹

可配置：
- 子弹类型
- 伤害
- 速度
- 命中效果
"""

from typing import Callable, Optional
from .base_skill import BaseSkill


class ProjectileAttackSkill(BaseSkill):
    """
    远程攻击技能
    
    属性：
    - damage: 伤害值
    - projectile_speed: 子弹速度
    - projectile_image: 子弹图像名称
    - projectile_size: 子弹尺寸
    - on_hit_effect: 命中效果回调
    - sound: 音效路径
    """
    
    def __init__(self, name: str, cooldown: float, damage: float, 
                 projectile_speed: float, projectile_image: str,
                 projectile_size: int = 30, on_hit_effect: Optional[Callable] = None,
                 sound: str = ""):
        """
        初始化远程攻击技能
        
        参数：
        - name: 技能名称
        - cooldown: 冷却时间（毫秒）
        - damage: 伤害值
        - projectile_speed: 子弹速度
        - projectile_image: 子弹图像名称
        - projectile_size: 子弹尺寸
        - on_hit_effect: 命中效果回调
        - sound: 音效路径
        """
        super().__init__(name, "projectile", cooldown)
        self.damage = damage
        self.projectile_speed = projectile_speed
        self.projectile_image = projectile_image
        self.projectile_size = projectile_size
        self.on_hit_effect = on_hit_effect
        self.sound = sound
    
    def trigger(self, owner, target, event_bus=None):
        """
        触发技能（发射子弹）
        
        注意：实际创建子弹由 SkillSystem 处理
        """
        super().trigger(owner, target, event_bus)
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        data = super().to_dict()
        data.update({
            'damage': self.damage,
            'projectile_speed': self.projectile_speed,
            'projectile_image': self.projectile_image,
            'projectile_size': self.projectile_size
        })
        return data
