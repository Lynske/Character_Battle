# characters/bartender.py
"""
酒保角色定义

特点：
- 远程攻击
- 扔出酒瓶子弹
- 酒瓶破碎音效
"""

from typing import Tuple
import config


def create_bartender(entity_manager, pos: Tuple[float, float]):
    """
    创建酒保角色
    
    参数：
    - entity_manager: 实体管理器
    - pos: 初始位置
    
    返回：
    - 酒保实体
    """
    entity = entity_manager.create_entity("character")
    entity.name = "酒保"
    entity.skill_names = config.SKILL_NAMES_BARTENDER
    entity.add_tag("character")
    entity.add_tag("ranged")  # 远程角色标签
    
    # ==============================================
    # 添加组件
    # ==============================================
    
    # 生命值组件
    from components import HealthComponent
    entity.add_component(HealthComponent(
        max_hp=config.BARTENDER_HP
    ))
    
    # 物理组件
    from components import PhysicsComponent
    entity.add_component(PhysicsComponent(
        pos=pos,
        speed=3.0,
        radius=config.RADIUS_CHAR_BARTENDER
    ))
    
    # 渲染组件
    from components import RenderComponent
    entity.add_component(RenderComponent(
        image_name="Bartender",
        size=config.SIZE_CHAR_BARTENDER
    ))
    
    # 状态容器
    from components import BuffContainerComponent
    entity.add_component(BuffContainerComponent())
    
    # 技能容器
    from components import SkillContainerComponent
    from skills import ProjectileAttackSkill
    
    skills = [
        ProjectileAttackSkill(
            name="扔酒瓶",
            cooldown=config.BARTENDER_ATTACK_INTERVAL,
            damage=config.BARTENDER_BULLET_DMG,
            projectile_speed=config.BARTENDER_BULLET_SPEED,
            projectile_image="Bullet_WineBottle",
            projectile_size=config.SIZE_BULLET_BOTTLE,
            sound=config.SND_THROW
        )
    ]
    
    entity.add_component(SkillContainerComponent(skills))
    
    # ==============================================
    # 酒瓶破碎音效（子弹命中时）
    # ==============================================
    entity.bullet_hit_sound = config.SND_GLASS_BREAK
    
    return entity
