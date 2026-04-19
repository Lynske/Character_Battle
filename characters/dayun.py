from typing import Tuple
import math
import random
import config


def create_dayun(entity_manager, pos: Tuple[float, float]):
    entity = entity_manager.create_entity("character")
    entity.name = "大运"
    entity.add_tag("character")
    entity.add_tag("melee")
    entity.add_tag("dayun")
    
    entity.skill_names = config.SKILL_NAMES_DAYUN
    
    from components import HealthComponent
    entity.add_component(HealthComponent(
        max_hp=config.DAYUN_HP
    ))
    
    from components import PhysicsComponent
    entity.add_component(PhysicsComponent(
        pos=pos,
        speed=config.DAYUN_SPEED,
        radius=config.RADIUS_CHAR_DAYUN
    ))
    
    from components import RenderComponent
    entity.add_component(RenderComponent(
        image_name="dayun",
        size=config.SIZE_CHAR_DAYUN
    ))
    
    from components import BuffContainerComponent
    entity.add_component(BuffContainerComponent())
    
    from components import SkillContainerComponent
    entity.add_component(SkillContainerComponent())
    
    entity.melee_damage = config.DAYUN_DMG
    entity.melee_cooldown = 0
    entity.melee_sound = config.SND_DAYUN_HIT
    entity.last_melee_time = 0
    
    entity.dayun_state = "charging"
    entity.dayun_timer = 0
    entity.dayun_target_dir = (1, 0)
    entity.dayun_charge_time = config.DAYUN_CHARGE_TIME
    entity.dayun_rush_time = config.DAYUN_RUSH_TIME
    entity.dayun_rush_speed = config.DAYUN_SPEED
    
    entity.dayun_base_pos = pos
    entity.dayun_shake_offset = (0, 0)
    entity.dayun_protection_used = {}
    entity.dayun_rush_started = False
    entity.dayun_weakness = 1.0
    
    from buffs import WeaknessBuff, SpecialVulnerabilityBuff
    buff_container = entity.get_component(BuffContainerComponent)
    
    weakness_buff = WeaknessBuff(reduction_percent=1.0)
    buff_container.add_buff(weakness_buff)
    
    vulnerability_buff = SpecialVulnerabilityBuff(
        ranged_percent=config.DAYUN_CHARGING_VULNERABILITY,
        melee_percent=config.DAYUN_CHARGING_VULNERABILITY
    )
    vulnerability_buff.buff_type = "dayun_vulnerability"
    buff_container.add_buff(vulnerability_buff)
    
    return entity


def dayun_update(entity, dt: float, speed_mult: float, now: int, 
                 entity_manager, event_bus, physics_system, sound_manager=None):
    from components import PhysicsComponent, BuffContainerComponent
    from buffs import WeaknessBuff, VulnerabilityBuff
    
    physics = entity.get_component(PhysicsComponent)
    if not physics:
        return
    
    buff_container = entity.get_component(BuffContainerComponent)
    
    entity.dayun_timer += dt * 1000 * speed_mult
    
    if entity.dayun_state == "charging":
        physics.set_velocity(0, 0)
        entity.dayun_rush_started = False
        
        if buff_container:
            weakness_buff = buff_container.get_buff("weakness")
            if weakness_buff:
                weakness_buff.reduction_percent = 1.0
            
            vulnerability_buff = buff_container.get_buff("dayun_vulnerability")
            if vulnerability_buff:
                vulnerability_buff.ranged_percent = config.DAYUN_CHARGING_VULNERABILITY
                vulnerability_buff.melee_percent = config.DAYUN_CHARGING_VULNERABILITY
        
        if not getattr(entity, 'dayun_charge_sound_played', False):
            if sound_manager:
                sound_manager.play_path(config.SND_DAYUN_CHARGE)
            entity.dayun_charge_sound_played = True
        
        shake_intensity = 3 + (entity.dayun_timer / entity.dayun_charge_time) * 5
        shake_x = random.uniform(-shake_intensity, shake_intensity)
        shake_y = random.uniform(-shake_intensity, shake_intensity)
        entity.dayun_shake_offset = (shake_x, shake_y)
        
        if entity.dayun_timer >= entity.dayun_charge_time:
            entity.dayun_state = "rushing"
            entity.dayun_timer = 0
            entity.dayun_shake_offset = (0, 0)
            entity.dayun_base_pos = physics.get_position()
            entity.dayun_charge_sound_played = False
            entity.dayun_weakness = 0.0
            
            if buff_container:
                weakness_buff = buff_container.get_buff("weakness")
                if weakness_buff:
                    weakness_buff.reduction_percent = 0.0
                
                vulnerability_buff = buff_container.get_buff("dayun_vulnerability")
                if vulnerability_buff:
                    vulnerability_buff.ranged_percent = config.DAYUN_RANGED_VULNERABILITY
                    vulnerability_buff.melee_percent = config.DAYUN_MELEE_VULNERABILITY
            
            if sound_manager:
                sound_manager.play_path(config.SND_DAYUN_RUSH)
    
    elif entity.dayun_state == "rushing":
        entity.dayun_shake_offset = (0, 0)
        
        if not getattr(entity, 'dayun_rush_started', False):
            dx, dy = entity.dayun_target_dir
            speed = entity.dayun_rush_speed
            physics.set_velocity(dx * speed, dy * speed)
            entity.dayun_rush_started = True
        
        if entity.dayun_timer >= entity.dayun_rush_time:
            entity.dayun_state = "charging"
            entity.dayun_timer = 0
            entity.dayun_rush_started = False
            entity.dayun_weakness = 1.0
            physics.set_velocity(0, 0)
            
            if buff_container:
                weakness_buff = buff_container.get_buff("weakness")
                if weakness_buff:
                    weakness_buff.reduction_percent = 1.0
                
                vulnerability_buff = buff_container.get_buff("dayun_vulnerability")
                if vulnerability_buff:
                    vulnerability_buff.ranged_percent = config.DAYUN_CHARGING_VULNERABILITY
                    vulnerability_buff.melee_percent = config.DAYUN_CHARGING_VULNERABILITY
            
            target = _find_target(entity, entity_manager)
            if target:
                target_physics = target.get_component(PhysicsComponent)
                if target_physics:
                    my_pos = physics.get_position()
                    target_pos = target_physics.get_position()
                    dx = target_pos[0] - my_pos[0]
                    dy = target_pos[1] - my_pos[1]
                    dist = math.sqrt(dx*dx + dy*dy)
                    if dist > 0:
                        entity.dayun_target_dir = (dx/dist, dy/dist)
                    else:
                        entity.dayun_target_dir = (1, 0)


def dayun_render_indicator(entity, screen, scale: float = 1.0):
    if entity.dayun_state not in ["charging", "rushing"]:
        return
    
    from components import PhysicsComponent
    physics = entity.get_component(PhysicsComponent)
    if not physics:
        return
    
    if entity.dayun_state == "rushing":
        my_pos = entity.dayun_base_pos
    else:
        my_pos = physics.get_position()
    
    my_pos = (my_pos[0] * scale, my_pos[1] * scale)
    
    dx, dy = entity.dayun_target_dir
    
    if entity.dayun_state == "charging":
        charge_progress = entity.dayun_timer / entity.dayun_charge_time
        if charge_progress >= (entity.dayun_charge_time - 1000) / entity.dayun_charge_time:
            color = (255, 0, 0, 128)
        else:
            color = (0, 255, 0, 128)
    else:
        color = (255, 0, 0, 128)
    
    indicator_width = 60 * scale
    
    min_dist = float('inf')
    
    if dx > 0:
        dist_x = (config.MAP_RIGHT * scale - my_pos[0]) / dx
        min_dist = min(min_dist, dist_x)
    elif dx < 0:
        dist_x = (config.MAP_LEFT * scale - my_pos[0]) / dx
        min_dist = min(min_dist, dist_x)
    
    if dy > 0:
        dist_y = (config.MAP_BOTTOM * scale - my_pos[1]) / dy
        min_dist = min(min_dist, dist_y)
    elif dy < 0:
        dist_y = (config.MAP_TOP * scale - my_pos[1]) / dy
        min_dist = min(min_dist, dist_y)
    
    if min_dist == float('inf') or min_dist < 0:
        min_dist = 0
    
    indicator_length = min_dist
    
    end_x = my_pos[0] + dx * indicator_length
    end_y = my_pos[1] + dy * indicator_length
    
    perp_x = -dy
    perp_y = dx
    
    half_width = indicator_width / 2
    
    points = [
        (my_pos[0] + perp_x * half_width, my_pos[1] + perp_y * half_width),
        (my_pos[0] - perp_x * half_width, my_pos[1] - perp_y * half_width),
        (end_x - perp_x * half_width, end_y - perp_y * half_width),
        (end_x + perp_x * half_width, end_y + perp_y * half_width),
    ]
    
    indicator_surface = pygame.Surface((config.INTERNAL_WIDTH, config.INTERNAL_HEIGHT), pygame.SRCALPHA)
    pygame.draw.polygon(indicator_surface, color, points)
    screen.blit(indicator_surface, (0, 0))


def dayun_check_collision(entity, other, entity_manager, event_bus, effect_manager, dmg_font, sound_manager=None):
    if entity.dayun_state != "rushing":
        return False
    
    if not other.is_active():
        return False
    
    from components import HealthComponent, PhysicsComponent
    
    other_health = other.get_component(HealthComponent)
    other_physics = other.get_component(PhysicsComponent)
    my_physics = entity.get_component(PhysicsComponent)
    
    if not other_health or not other_physics or not my_physics:
        return False
    
    my_pos = my_physics.get_position()
    other_pos = other_physics.get_position()
    
    dx = other_pos[0] - my_pos[0]
    dy = other_pos[1] - my_pos[1]
    dist = math.sqrt(dx*dx + dy*dy)
    
    collision_dist = my_physics.radius + other_physics.radius
    
    if dist < collision_dist:
        weakness = getattr(entity, 'dayun_weakness', 0)
        damage = int(entity.melee_damage * (1 - weakness))
        
        if damage <= 0:
            return False
        
        other_id = other.id
        if other_id not in entity.dayun_protection_used:
            if other_health.current_hp <= damage:
                damage = other_health.current_hp - 1
                if damage < 0:
                    damage = 0
                entity.dayun_protection_used[other_id] = True
        
        other_health.take_damage(damage)
        entity.dayun_weakness = 1.0
        
        from components import BuffContainerComponent
        buff_container = entity.get_component(BuffContainerComponent)
        if buff_container:
            weakness_buff = buff_container.get_buff("weakness")
            if weakness_buff:
                weakness_buff.reduction_percent = 1.0
        
        if sound_manager:
            sound_manager.play_path(config.SND_DAYUN_HIT)
        
        effect_manager.add_damage_number(
            (other_pos[0], other_pos[1] - 30), damage, dmg_font
        )
        
        if dist > 0:
            push_dx = dx / dist
            push_dy = dy / dist
        else:
            push_dx, push_dy = 1, 0
        
        push_dist = collision_dist - dist + 10
        new_x = other_pos[0] + push_dx * push_dist
        new_y = other_pos[1] + push_dy * push_dist
        
        new_x = max(config.MAP_LEFT + other_physics.radius, 
                   min(config.MAP_RIGHT - other_physics.radius, new_x))
        new_y = max(config.MAP_TOP + other_physics.radius, 
                   min(config.MAP_BOTTOM - other_physics.radius, new_y))
        
        other_physics.set_position(new_x, new_y)
        
        return True
    
    return False


def dayun_get_shake_offset(entity):
    return entity.dayun_shake_offset if hasattr(entity, 'dayun_shake_offset') else (0, 0)


def _find_target(entity, entity_manager):
    characters = entity_manager.get_entities_with_tag("character")
    for char in characters:
        if char != entity and char.is_active():
            return char
    return None


import pygame
