# characters/pastor.py
"""
十字牧师角色定义

特点：
- 远程攻击（黄金十字架）
- 命中回血
- 血量低于100时召唤护盾
- 护盾环绕旋转
"""

from typing import Tuple
import pygame
import config


def create_pastor(entity_manager, pos: Tuple[float, float]):
    """
    创建十字牧师角色
    
    参数：
    - entity_manager: 实体管理器
    - pos: 初始位置
    
    返回：
    - 牧师实体
    """
    entity = entity_manager.create_entity("character")
    entity.name = "十字牧师"
    entity.skill_names = config.SKILL_NAMES_PASTOR
    entity.add_tag("character")
    entity.add_tag("ranged")
    
    # ==============================================
    # 添加组件
    # ==============================================
    
    # 生命值组件
    from components import HealthComponent
    entity.add_component(HealthComponent(
        max_hp=config.PASTOR_HP
    ))
    
    # 物理组件
    from components import PhysicsComponent
    entity.add_component(PhysicsComponent(
        pos=pos,
        speed=config.PASTOR_SPEED,
        radius=config.RADIUS_CHAR_PASTOR
    ))
    
    # 渲染组件
    from components import RenderComponent
    entity.add_component(RenderComponent(
        image_name=config.IMG_PASTOR,
        size=config.SIZE_CHAR_PASTOR
    ))
    
    # 状态容器
    from components import BuffContainerComponent
    entity.add_component(BuffContainerComponent())
    
    # 技能容器
    from components import SkillContainerComponent
    from skills import ProjectileAttackSkill
    
    # 黄金十字架技能
    skills = [
        ProjectileAttackSkill(
            name="黄金十字架",
            cooldown=config.PASTOR_SHOT_INTERVAL,
            damage=config.PASTOR_BULLET_DMG,
            projectile_speed=8,
            projectile_image=config.IMG_BULLET_CROSS,
            projectile_size=config.SIZE_BULLET_GOLDENCROSS,
            sound=config.SND_THROW
        )
    ]
    
    entity.add_component(SkillContainerComponent(skills))
    
    # ==============================================
    # 牧师特殊属性
    # ==============================================
    entity.armor_summoned = False
    entity.armor_entity = None
    entity.heal_on_hit = config.PASTOR_HEAL_ON_HIT
    
    # ==============================================
    # 牧师攻击逻辑（命中回血）
    # ==============================================
    def pastor_on_hit(entity, target, event_bus, effect_manager, dmg_font):
        """牧师命中回血"""
        from components import HealthComponent
        health = entity.get_component(HealthComponent)
        if health:
            heal_amount = entity.heal_on_hit
            actual_heal = health.heal(heal_amount)
            
            # 显示回血数字
            from components import PhysicsComponent
            physics = entity.get_component(PhysicsComponent)
            if physics and actual_heal > 0:
                effect_manager.add_heal_number(
                    physics.get_position(), actual_heal, dmg_font
                )
    
    entity.pastor_on_hit = pastor_on_hit
    
    # ==============================================
    # 护盾召唤逻辑
    # ==============================================
    def check_summon_armor(entity, entity_manager, event_bus):
        """检查是否召唤护盾"""
        from components import HealthComponent
        health = entity.get_component(HealthComponent)
        
        if health and health.current_hp < config.PASTOR_SUMMON_THRESHOLD and not entity.armor_summoned:
            entity.armor_summoned = True
            return True
        return False
    
    entity.check_summon_armor = check_summon_armor
    
    return entity


def create_pastor_armor(entity_manager, owner, config):
    """
    创建牧师护盾
    
    参数：
    - entity_manager: 实体管理器
    - owner: 护盾拥有者
    - config: 配置对象
    
    返回：
    - 护盾实体
    """
    from entities import create_armor
    from buffs import DamageReductionBuff
    
    def on_armor_break(owner, armor):
        """护盾破碎时回满血"""
        from components import HealthComponent
        from utils.resource_path import get_resource_path
        
        if not owner:
            return
        
        # 播放破碎音效
        try:
            glass_break_path = get_resource_path("assets/sound/11325622-glass-breaking-sound-effect-240679.mp3")
            glass_break_sound = pygame.mixer.Sound(glass_break_path)
            glass_break_sound.set_volume(0.5)
            glass_break_sound.play()
        except Exception as e:
            print(f"[Pastor] 播放护盾破碎音效失败: {e}")
        
        health = owner.get_component(HealthComponent)
        if health:
            health.current_hp = health.max_hp
        owner.armor_entity = None
        if hasattr(owner, 'armor_transfer_percent'):
            delattr(owner, 'armor_transfer_percent')
        
        buff_container = owner.get_component(BuffContainerComponent)
        if buff_container:
            buff_container.remove_buff_by_type("armor_damage_reduction")
    
    armor = create_armor(
        entity_manager=entity_manager,
        owner=owner,
        max_hp=config.ARMOR_HOLYCROSS_HP_MAX,
        radius=config.ARMOR_HOLYCROSS_ORBIT_RADIUS,
        rotate_speed=config.ARMOR_HOLYCROSS_ROTATE_SPEED,
        image_name=config.IMG_ARMOR_CROSS,
        image_size=config.SIZE_ARMOR_HOLYCROSS,
        on_break_callback=on_armor_break
    )
    
    owner.armor_transfer_percent = 1.0
    
    from components import BuffContainerComponent
    buff_container = owner.get_component(BuffContainerComponent)
    if buff_container:
        reduction_buff = DamageReductionBuff(
            reduction_percent=0.5,
            duration=float('inf')
        )
        reduction_buff.buff_type = "armor_damage_reduction"
        buff_container.add_buff(reduction_buff)
    
    return armor
