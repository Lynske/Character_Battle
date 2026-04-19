# skills/melee_attack.py
"""
近战攻击技能 - 碰撞造成伤害

可配置：
- 伤害值
- 攻击冷却
- 攻击范围
"""

from .base_skill import BaseSkill


class MeleeAttackSkill(BaseSkill):
    """
    近战攻击技能
    
    属性：
    - damage: 伤害值
    - range: 攻击范围（0表示接触即触发）
    - sound: 音效路径
    """
    
    def __init__(self, name: str, damage: float, cooldown: float = 0,
                 attack_range: float = 0, sound: str = ""):
        """
        初始化近战攻击技能
        
        参数：
        - name: 技能名称
        - damage: 伤害值
        - cooldown: 攻击冷却（毫秒）
        - attack_range: 攻击范围
        - sound: 音效路径
        """
        super().__init__(name, "melee", cooldown)
        self.damage = damage
        self.attack_range = attack_range
        self.sound = sound
    
    def trigger(self, owner, target, event_bus=None):
        """
        触发技能（近战攻击）
        
        注意：实际伤害由 CombatSystem 在碰撞时处理
        """
        super().trigger(owner, target, event_bus)
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        data = super().to_dict()
        data.update({
            'damage': self.damage,
            'attack_range': self.attack_range
        })
        return data
