# characters/chef.py
"""
疯狂厨师角色定义

特点：
- 连发3种食材
- 3种食材各命中一次后触发大招披萨
- 披萨伤害极高
"""

from typing import Tuple
import pygame
import random
import config
import os


def create_chef(entity_manager, pos: Tuple[float, float]):
    """
    创建疯狂厨师角色
    
    参数：
    - entity_manager: 实体管理器
    - pos: 初始位置
    
    返回：
    - 厨师实体
    """
    entity = entity_manager.create_entity("character")
    entity.name = "疯狂厨师"
    entity.skill_names = config.SKILL_NAMES_CHEF
    entity.add_tag("character")
    entity.add_tag("ranged")
    
    # ==============================================
    # 添加组件
    # ==============================================
    
    # 生命值组件
    from components import HealthComponent
    entity.add_component(HealthComponent(
        max_hp=config.CHEF_HP
    ))
    
    # 物理组件
    from components import PhysicsComponent
    entity.add_component(PhysicsComponent(
        pos=pos,
        speed=3.0,
        radius=config.RADIUS_CHAR_CHEF
    ))
    
    # 渲染组件
    from components import RenderComponent
    entity.add_component(RenderComponent(
        image_name="CrazyChef",
        size=config.SIZE_CHAR_CHEF
    ))
    
    # 状态容器
    from components import BuffContainerComponent
    entity.add_component(BuffContainerComponent())
    
    # 技能容器
    from components import SkillContainerComponent
    entity.add_component(SkillContainerComponent())
    
    # ==============================================
    # 厨师特殊属性（连招系统）
    # ==============================================
    entity.last_combo_time = 0
    entity.combo_count = 0
    entity.last_sub_shot = 0
    entity.current_foods = []
    entity.big_move_pending = False
    entity.big_move_time = 0
    
    # 食材配置
    entity.food_types = ["Bacon", "Tomato", "Strawberry"]
    entity.food_damages = {
        "Bacon": config.CHEF_DMG_BACON,
        "Tomato": config.CHEF_DMG_TOMATO,
        "Strawberry": config.CHEF_DMG_STRAWBERRY
    }
    entity.food_sizes = {
        "Bacon": config.SIZE_BULLET_BACON,
        "Tomato": config.SIZE_BULLET_TOMATO,
        "Strawberry": config.SIZE_BULLET_STRAWBERRY
    }
    
    # ==============================================
    # 厨师攻击逻辑（需要在系统中特殊处理）
    # ==============================================
    def chef_attack(entity, target_pos, now, projectile_factory, entity_manager):
        """厨师攻击逻辑"""
        # 大招披萨
        if entity.big_move_pending and now > entity.big_move_time:
            create_chef_projectile(
                entity_manager, projectile_factory, entity, target_pos,
                "Pizza", config.CHEF_DMG_PIZZA, 
                config.SIZE_BULLET_PIZZA_BASE, config.SIZE_BULLET_PIZZA_SCALE
            )
            entity.big_move_pending = False
            return
        
        # 连招逻辑
        if now - entity.last_combo_time > config.CHEF_COMBO_COOLDOWN:
            if entity.combo_count < 3:
                if now - entity.last_sub_shot > config.CHEF_COMBO_SUB_INTERVAL:
                    food = random.choice(entity.food_types)
                    create_chef_projectile(
                        entity_manager, projectile_factory, entity, target_pos,
                        food, entity.food_damages[food],
                        entity.food_sizes[food], 1.0
                    )
                    entity.current_foods.append(food)
                    entity.last_sub_shot = now
                    entity.combo_count += 1
                    
                    if entity.combo_count == 3:
                        # 检查是否三种食材各一种
                        if len(set(entity.current_foods)) == 3:
                            entity.big_move_pending = True
                            entity.big_move_time = now + config.CHEF_PIZZA_DELAY
                        entity.last_combo_time = now
                        entity.combo_count = 0
                        entity.current_foods = []
    
    entity.chef_attack = chef_attack
    
    return entity


def create_chef_projectile(entity_manager, projectile_factory, owner, target_pos, 
                           food_type, damage, size, scale):
    """
    创建厨师子弹
    
    参数：
    - entity_manager: 实体管理器
    - projectile_factory: 子弹工厂
    - owner: 发射者
    - target_pos: 目标位置
    - food_type: 食材类型
    - damage: 伤害
    - size: 尺寸
    - scale: 缩放
    """
    if projectile_factory:
        from components import RenderComponent
        projectile = projectile_factory(
            owner=owner,
            target_pos=target_pos,
            damage=damage,
            speed=config.CHEF_BULLET_SPEED,
            image_name=f"Bullet_{food_type}",
            image_size=size
        )
        if projectile:
            if scale != 1.0:
                render = projectile.get_component(RenderComponent)
                if render:
                    render.scale = scale
            
            entity_manager.add_entity(projectile)
            entity_manager.update_index_for_entity(projectile)
        
        try:
            from utils.resource_path import get_resource_path
            sound_path = get_resource_path(config.SND_THROW)
            if os.path.exists(sound_path):
                sound = pygame.mixer.Sound(sound_path)
                vol = config.SOUND_CONFIG.get(config.SND_THROW, 0.5)
                sound.set_volume(vol)
                sound.play()
        except Exception as e:
            print(f"音效播放失败: {e}")
