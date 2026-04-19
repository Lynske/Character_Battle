# characters/knight.py
"""
骑士角色定义

特点：
- 近战攻击
- 碰撞造成伤害
- 高血量
"""

from typing import Tuple
import config


def create_knight(entity_manager, pos: Tuple[float, float]):
    """
    创建骑士角色
    
    参数：
    - entity_manager: 实体管理器
    - pos: 初始位置
    
    返回：
    - 骑士实体
    """
    entity = entity_manager.create_entity("character")
    entity.name = "骑士"
    entity.skill_names = config.SKILL_NAMES_KNIGHT
    entity.add_tag("character")
    entity.add_tag("melee")  # 近战角色标签
    
    # ==============================================
    # 添加组件
    # ==============================================
    
    # 生命值组件
    from components import HealthComponent
    entity.add_component(HealthComponent(
        max_hp=config.KNIGHT_HP
    ))
    
    # 物理组件
    from components import PhysicsComponent
    entity.add_component(PhysicsComponent(
        pos=pos,
        speed=config.KNIGHT_SPEED,
        radius=config.RADIUS_CHAR_KNIGHT
    ))
    
    # 渲染组件
    from components import RenderComponent
    entity.add_component(RenderComponent(
        image_name="Knight",
        size=config.SIZE_CHAR_KNIGHT
    ))
    
    # 状态容器
    from components import BuffContainerComponent
    entity.add_component(BuffContainerComponent())
    
    # 技能容器（骑士没有主动技能，近战由碰撞触发）
    from components import SkillContainerComponent
    entity.add_component(SkillContainerComponent())
    
    # ==============================================
    # 近战属性
    # ==============================================
    entity.melee_damage = config.KNIGHT_DMG
    entity.melee_cooldown = config.KNIGHT_HIT_COOLDOWN
    entity.melee_sound = config.SND_SWORD
    entity.last_melee_time = 0
    
    # 被动技能：遇强则强
    entity.has_passive_encounter_stronger = True
    
    return entity
