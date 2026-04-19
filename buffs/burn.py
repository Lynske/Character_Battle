# buffs/burn.py
"""
燃烧状态 - 持续伤害 + 降低治疗

效果：
- 每秒造成伤害（普通环境伤害）
- 降低治疗效果
- 会触发承伤、减伤、脆弱等buff
- 显示伤害数字
"""

from .base_buff import BaseBuff


class BurnBuff(BaseBuff):
    """
    燃烧状态
    
    属性：
    - dps: 每秒伤害（点）
    - heal_reduction: 治疗降低比例
    """
    
    def __init__(self, dps: float, duration: float, heal_reduction: float = 0.5):
        """
        初始化燃烧状态
        
        参数：
        - dps: 每秒伤害（点）
        - duration: 持续时间（秒）
        - heal_reduction: 治疗降低比例（默认50%）
        """
        super().__init__(
            name="燃烧",
            duration=duration,
            buff_type="burn",
            category="debuff",
            can_stack=True,
            max_stacks=3
        )
        self.dps = dps
        self.heal_reduction = heal_reduction
        self._accumulated_time = 0.0
    
    def update(self, dt: float, effect_manager=None, dmg_font=None):
        """
        每帧更新
        """
        super().update(dt)
        
        self._accumulated_time += dt
        
        while self._accumulated_time >= 1.0:
            self._accumulated_time -= 1.0
            self._apply_damage(effect_manager, dmg_font)
    
    def _apply_damage(self, effect_manager=None, dmg_font=None):
        """
        应用伤害
        
        燃烧伤害是普通环境伤害，会触发：
        1. 承伤（转移伤害给护盾）
        2. 脆弱（伤害增加）
        3. 减伤（伤害减少）
        """
        if not self.owner:
            return
        
        from components import HealthComponent, PhysicsComponent, BuffContainerComponent
        
        health = self.owner.get_component(HealthComponent)
        if not health:
            return
        
        base_damage = self.dps * self.current_stacks
        
        physics = self.owner.get_component(PhysicsComponent)
        buff_container = self.owner.get_component(BuffContainerComponent)
        
        has_armor = (hasattr(self.owner, 'armor_entity') and 
                     self.owner.armor_entity and 
                     hasattr(self.owner.armor_entity, 'is_broken') and 
                     not self.owner.armor_entity.is_broken())
        
        if has_armor:
            armor_transfer_percent = getattr(self.owner, 'armor_transfer_percent', 2.0)
            armor_damage = base_damage * armor_transfer_percent
            self.owner.armor_entity.take_damage(armor_damage)
            
            if effect_manager and dmg_font:
                armor_physics = self.owner.armor_entity.get_component(PhysicsComponent)
                if armor_physics:
                    effect_manager.add_shield_damage_number(
                        armor_physics.get_position(), armor_damage, dmg_font
                    )
        
        final_damage = base_damage
        if buff_container:
            final_damage = buff_container.modify_damage_taken(base_damage)
        
        actual_damage = health.take_damage(final_damage)
        
        if effect_manager and dmg_font and physics and actual_damage > 0:
            pos = (physics.x, physics.y - 20)
            effect_manager.add_burn_damage_number(pos, actual_damage, dmg_font)
    
    def on_heal_received(self, heal: float) -> float:
        """
        修正受到的治疗
        
        参数：
        - heal: 原始治疗量
        
        返回：
        - 修正后的治疗量
        """
        return heal * (1 - self.heal_reduction)
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        data = super().to_dict()
        data['dps'] = self.dps
        data['heal_reduction'] = self.heal_reduction
        return data
