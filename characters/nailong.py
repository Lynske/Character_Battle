# characters/nailong.py
"""
变异奶龙角色定义

特点：
- 特殊机制型角色
- 无攻击伤害
- 形态切换机制
- 每15秒切换形态
- 捧腹大笑技能
"""

from typing import Tuple
import random
import config


def create_nailong(entity_manager, pos: Tuple[float, float]):
    """
    创建变异奶龙角色
    
    参数：
    - entity_manager: 实体管理器
    - pos: 初始位置
    
    返回：
    - 奶龙实体
    """
    entity = entity_manager.create_entity("character")
    entity.name = "变异奶龙"
    entity.skill_names = config.SKILL_NAMES_NAILONG
    entity.add_tag("character")
    entity.add_tag("nailong")
    
    from components import HealthComponent
    entity.add_component(HealthComponent(
        max_hp=config.NAILONG_HP
    ))
    
    from components import PhysicsComponent
    entity.add_component(PhysicsComponent(
        pos=pos,
        speed=config.NAILONG_SPEED_NORMAL,
        radius=config.RADIUS_CHAR_NAILONG
    ))
    
    from components import RenderComponent
    entity.add_component(RenderComponent(
        image_name="NaiLong_ChangGui",
        size=config.SIZE_CHAR_NAILONG
    ))
    
    from components import BuffContainerComponent
    entity.add_component(BuffContainerComponent())
    
    from components import SkillContainerComponent
    entity.add_component(SkillContainerComponent())
    
    entity.nailong_form = "normal"
    entity.nailong_base_form = "normal"
    entity.nailong_form_timer = 0
    entity.nailong_form_switch_interval = config.NAILONG_FORM_SWITCH_INTERVAL
    entity.nailong_angry_form_duration = config.NAILONG_ANGRY_FORM_DURATION
    entity.nailong_base_speed = config.NAILONG_SPEED_NORMAL
    
    entity.nailong_laugh_cd = 0
    entity.nailong_laugh_cd_max = config.NAILONG_LAUGH_CD
    entity.nailong_laugh_state = "idle"
    entity.nailong_laugh_timer = 0
    entity.nailong_laugh_box_timer = 0
    entity.nailong_laugh_box_duration = config.NAILONG_LAUGH_BOX_DURATION
    entity.nailong_laugh_box_x = 0
    entity.nailong_laugh_box_y = 0
    entity.nailong_laugh_marked = False
    entity.nailong_laugh_kill_timer = 0
    entity.nailong_laugh_target_to_kill = None
    entity.nailong_laugh_sound_playing = False
    entity.nailong_laugh_cooldown_timer = 0
    entity.nailong_laugh_mark_checked = False
    
    entity.nailong_not_funny_used = False
    entity.nailong_not_funny_active = False
    entity.nailong_not_funny_timer = 0
    
    return entity


def nailong_update(entity, dt: float, speed_mult: float, now: int,
                   entity_manager, event_bus, physics_system, render_system, sound_manager=None):
    """
    更新奶龙状态
    
    参数：
    - entity: 奶龙实体
    - dt: 时间增量
    - speed_mult: 速度倍率
    - now: 当前时间
    - entity_manager: 实体管理器
    - event_bus: 事件总线
    - physics_system: 物理系统
    - render_system: 渲染系统
    - sound_manager: 音效管理器
    """
    from components import PhysicsComponent, HealthComponent, BuffContainerComponent, RenderComponent
    from buffs import RegenBuff, MarkBuff
    
    physics = entity.get_component(PhysicsComponent)
    health = entity.get_component(HealthComponent)
    buff_container = entity.get_component(BuffContainerComponent)
    render = entity.get_component(RenderComponent)
    
    if not physics or not health:
        return
    
    if health.is_dead():
        if entity.nailong_form != "dead":
            entity.nailong_form = "dead"
            entity.add_tag("dead")
            if physics:
                physics.set_velocity(0, 0)
            if buff_container:
                regen_buff = buff_container.get_buff("nailong_regen")
                if regen_buff:
                    buff_container.remove_buff(regen_buff)
            if render and render_system:
                render.image_name = "NaiLong_SiWang"
                render.image = render_system.load_image(render.image_name, render.size, render.scale)
        return
    
    if entity.nailong_laugh_kill_timer > 0:
        entity.nailong_laugh_kill_timer -= dt * 1000 * speed_mult
        if entity.nailong_laugh_kill_timer <= 0:
            if entity.nailong_laugh_target_to_kill:
                target = entity.nailong_laugh_target_to_kill
                if target.is_active():
                    target_health = target.get_component(HealthComponent)
                    if target_health:
                        target_health.current_hp = 0
            entity.nailong_laugh_target_to_kill = None
    
    _update_form_switch(entity, dt, speed_mult, physics, buff_container, render, render_system)
    
    _update_not_funny_skill(entity, dt, speed_mult, entity_manager, physics, buff_container, render, render_system)
    
    _update_laugh_skill(entity, dt, speed_mult, entity_manager, physics_system, 
                        buff_container, render, render_system, sound_manager)


def _update_form_switch(entity, dt, speed_mult, physics, buff_container, render, render_system):
    """更新形态切换"""
    from buffs import RegenBuff
    
    entity.nailong_form_timer += dt * 1000 * speed_mult
    
    current_interval = entity.nailong_form_switch_interval
    if entity.nailong_base_form == "angry":
        current_interval = entity.nailong_angry_form_duration
    
    if entity.nailong_form_timer >= current_interval:
        entity.nailong_form_timer = 0
        
        if entity.nailong_base_form == "normal":
            entity.nailong_base_form = "angry"
            
            if entity.nailong_form != "laughing":
                entity.nailong_form = "angry"
                physics.set_speed(config.NAILONG_SPEED_ANGRY)
                
                if buff_container:
                    regen_buff = RegenBuff(
                        hps=config.NAILONG_REGEN_AMOUNT,
                        duration=999999
                    )
                    regen_buff.buff_type = "nailong_regen"
                    buff_container.add_buff(regen_buff)
                
                if render and render_system:
                    render.image_name = "NaiLong_FenNu"
                    render.image = render_system.load_image(render.image_name, render.size, render.scale)
        
        elif entity.nailong_base_form == "angry":
            entity.nailong_base_form = "normal"
            
            if entity.nailong_form != "laughing":
                entity.nailong_form = "normal"
                physics.set_speed(config.NAILONG_SPEED_NORMAL)
                
                if buff_container:
                    regen_buff = buff_container.get_buff("nailong_regen")
                    if regen_buff:
                        buff_container.remove_buff(regen_buff)
                
                if render and render_system:
                    render.image_name = "NaiLong_ChangGui"
                    render.image = render_system.load_image(render.image_name, render.size, render.scale)


def _update_not_funny_skill(entity, dt, speed_mult, entity_manager, physics, buff_container, render, render_system):
    """更新不好笑技能"""
    from components import HealthComponent, BuffContainerComponent
    from buffs import RegenBuff
    
    if entity.nailong_not_funny_used:
        if entity.nailong_not_funny_active:
            entity.nailong_not_funny_timer -= dt * 1000 * speed_mult
            
            if entity.nailong_not_funny_timer <= 0:
                entity.nailong_not_funny_active = False
                entity.nailong_form = "normal"
                physics.set_speed(config.NAILONG_SPEED_NORMAL)
                
                if buff_container:
                    regen_buff = buff_container.get_buff("nailong_regen")
                    if regen_buff:
                        buff_container.remove_buff(regen_buff)
                
                if render and render_system:
                    render.image_name = "NaiLong_ChangGui"
                    render.image = render_system.load_image(render.image_name, render.size, render.scale)
        return
    
    health = entity.get_component(HealthComponent)
    if not health:
        return
    
    hp_ratio = health.current_hp / health.max_hp
    if hp_ratio > config.NAILONG_NOT_FUNNY_HP_THRESHOLD:
        return
    
    characters = entity_manager.get_entities_with_tag("character")
    for char in characters:
        if char != entity and char.is_active():
            target_buff_container = char.get_component(BuffContainerComponent)
            if target_buff_container:
                mark_buff = target_buff_container.get_buff("mark")
                if mark_buff and mark_buff.stacks >= config.NAILONG_NOT_FUNNY_MARK_THRESHOLD:
                    health.current_hp = health.max_hp
                    
                    entity.nailong_not_funny_used = True
                    entity.nailong_not_funny_active = True
                    entity.nailong_not_funny_timer = config.NAILONG_NOT_FUNNY_ANGRY_DURATION
                    entity.nailong_form_timer = 0
                    
                    entity.nailong_form = "angry"
                    physics.set_speed(config.NAILONG_SPEED_ANGRY)
                    
                    if buff_container:
                        regen_buff = RegenBuff(
                            hps=config.NAILONG_REGEN_AMOUNT,
                            duration=999999
                        )
                        regen_buff.buff_type = "nailong_regen"
                        buff_container.add_buff(regen_buff)
                    
                    if render and render_system:
                        render.image_name = "NaiLong_FenNu"
                        render.image = render_system.load_image(render.image_name, render.size, render.scale)
                    
                    break


def _update_laugh_skill(entity, dt, speed_mult, entity_manager, physics_system,
                        buff_container, render, render_system, sound_manager):
    """更新捧腹大笑技能"""
    from buffs import MarkBuff
    from components import PhysicsComponent, HealthComponent, BuffContainerComponent
    
    if entity.nailong_base_form == "angry":
        if entity.nailong_laugh_state == "laughing":
            if entity.nailong_laugh_sound_playing and sound_manager:
                sound_manager.stop_path(config.SND_NAILONG_LAUGH)
                entity.nailong_laugh_sound_playing = False
            
            entity.nailong_laugh_state = "idle"
            entity.nailong_laugh_cd = entity.nailong_laugh_cd_max
            entity.nailong_laugh_marked = False
            entity.nailong_laugh_mark_checked = False
            entity.nailong_form = "angry"
            
            if render and render_system:
                render.image_name = "NaiLong_FenNu"
                render.image = render_system.load_image(render.image_name, render.size, render.scale)
        return
    
    if entity.nailong_laugh_cd > 0:
        entity.nailong_laugh_cd -= dt * 1000 * speed_mult
    
    if entity.nailong_laugh_state == "idle":
        if entity.nailong_laugh_cd <= 0:
            entity.nailong_laugh_state = "laughing"
            entity.nailong_laugh_timer = 0
            entity.nailong_laugh_marked = False
            entity.nailong_laugh_target_to_kill = None
            entity.nailong_laugh_kill_timer = 0
            entity.nailong_laugh_sound_playing = False
            entity.nailong_laugh_mark_checked = False
            entity.nailong_form = "laughing"
            
            box_size = config.NAILONG_LAUGH_BOX_SIZE
            map_width = config.MAP_WIDTH
            map_height = config.MAP_HEIGHT
            map_left = config.MAP_LEFT
            map_top = config.MAP_TOP
            
            entity.nailong_laugh_box_x = random.randint(
                int(map_left + box_size), 
                int(map_left + map_width - box_size)
            )
            entity.nailong_laugh_box_y = random.randint(
                int(map_top + box_size), 
                int(map_top + map_height - box_size)
            )
            
            if render and render_system:
                render.image_name = "NaiLong_DaXiao"
                render.image = render_system.load_image(render.image_name, render.size, render.scale)
            
            if sound_manager:
                sound_manager.play_path(config.SND_NAILONG_LAUGH)
                entity.nailong_laugh_sound_playing = True
    
    elif entity.nailong_laugh_state == "laughing":
        entity.nailong_laugh_timer += dt * 1000 * speed_mult
        
        mark_window_start = config.NAILONG_LAUGH_DURATION
        mark_window_end = config.NAILONG_LAUGH_DURATION + config.NAILONG_LAUGH_MARK_WINDOW
        
        if not entity.nailong_laugh_mark_checked and mark_window_start <= entity.nailong_laugh_timer < mark_window_end:
            entity.nailong_laugh_mark_checked = True
            
            if not entity.nailong_laugh_marked:
                box_x = entity.nailong_laugh_box_x
                box_y = entity.nailong_laugh_box_y
                box_size = config.NAILONG_LAUGH_BOX_SIZE
                
                characters = entity_manager.get_entities_with_tag("character")
                for char in characters:
                    if char != entity and char.is_active():
                        target_physics = char.get_component(PhysicsComponent)
                        if target_physics:
                            target_pos = target_physics.get_position()
                            
                            dx = abs(target_pos[0] - box_x)
                            dy = abs(target_pos[1] - box_y)
                            
                            if dx <= box_size and dy <= box_size:
                                target_buff_container = char.get_component(BuffContainerComponent)
                                if target_buff_container:
                                    mark_buff = target_buff_container.get_buff("mark")
                                    if mark_buff:
                                        mark_buff.stacks = min(mark_buff.stacks + 1, mark_buff.max_stacks)
                                        if mark_buff.stacks >= 3:
                                            entity.nailong_laugh_target_to_kill = char
                                            entity.nailong_laugh_kill_timer = 1000
                                    else:
                                        new_mark = MarkBuff(stacks=1)
                                        target_buff_container.add_buff(new_mark)
                                    
                                    entity.nailong_laugh_marked = True
                                    break
        
        if entity.nailong_laugh_timer >= mark_window_end:
            if entity.nailong_laugh_sound_playing and sound_manager:
                sound_manager.stop_path(config.SND_NAILONG_LAUGH)
                entity.nailong_laugh_sound_playing = False
            
            entity.nailong_laugh_state = "idle"
            entity.nailong_laugh_cd = entity.nailong_laugh_cd_max
            entity.nailong_form = entity.nailong_base_form
            entity.nailong_laugh_marked = False
            entity.nailong_laugh_mark_checked = False
            
            if render and render_system:
                if entity.nailong_base_form == "angry":
                    render.image_name = "NaiLong_FenNu"
                else:
                    render.image_name = "NaiLong_ChangGui"
                render.image = render_system.load_image(render.image_name, render.size, render.scale)


def nailong_render_indicator(entity, surf, scale):
    """
    渲染奶龙形态指示器和捧腹大笑技能指示
    
    参数：
    - entity: 奶龙实体
    - surf: 目标表面
    - scale: 缩放比例
    """
    import pygame
    import math
    
    if entity.nailong_laugh_state == "laughing":
        box_x = entity.nailong_laugh_box_x * scale
        box_y = entity.nailong_laugh_box_y * scale
        box_size = config.NAILONG_LAUGH_BOX_SIZE * scale
        
        timer = entity.nailong_laugh_timer
        duration = config.NAILONG_LAUGH_DURATION
        mark_window = config.NAILONG_LAUGH_MARK_WINDOW
        
        shake_speed = 5
        if timer >= duration - 1000:
            shake_speed = 15
        
        time_factor = pygame.time.get_ticks() / 1000.0
        scale_factor = 1.0 + math.sin(time_factor * shake_speed * 2 * math.pi) * config.NAILONG_LAUGH_SCALE_AMPLITUDE
        
        base_opacity = 80
        if duration <= timer < duration + mark_window:
            base_opacity = 200
        
        current_box_size = box_size * scale_factor
        
        box_surface = pygame.Surface((int(current_box_size * 2), int(current_box_size * 2)), pygame.SRCALPHA)
        box_surface.fill((255, 0, 0, base_opacity))
        
        surf.blit(box_surface, (box_x - current_box_size, box_y - current_box_size))
        
        pygame.draw.rect(surf, (255, 0, 0), 
                        (box_x - current_box_size, box_y - current_box_size, 
                         current_box_size * 2, current_box_size * 2), 2)
