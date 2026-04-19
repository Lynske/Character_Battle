import math
from typing import TYPE_CHECKING

from core.system import System
from core.event_bus import DamageEvent, DeathEvent
from components import PhysicsComponent, HealthComponent, ShieldComponent, BuffContainerComponent

if TYPE_CHECKING:
    from managers.entity_manager import EntityManager
    from managers.effect_manager import EffectManager
    from managers.sound_manager import SoundManager


class ProjectileSystem(System):
    
    def __init__(self, event_bus, entity_manager: 'EntityManager',
                 effect_manager: 'EffectManager', sound_manager: 'SoundManager',
                 config, dmg_font):
        super().__init__(event_bus, entity_manager, priority=5)
        self.effect_manager = effect_manager
        self.sound_manager = sound_manager
        self.config = config
        self.dmg_font = dmg_font
        
        self.map_left = getattr(config, 'MAP_LEFT', 100)
        self.map_right = getattr(config, 'MAP_RIGHT', 650)
        self.map_top = getattr(config, 'MAP_TOP', 100)
        self.map_bottom = getattr(config, 'MAP_BOTTOM', 650)
    
    def update(self, dt: float, speed_mult: float = 1.0):
        projectiles = self.entity_manager.get_entities_with_tag("projectile")
        characters = self.entity_manager.get_entities_with_tag("character")
        armors = self.entity_manager.get_entities_with_tag("armor")
        
        for projectile in projectiles[:]:
            if not hasattr(projectile, 'is_alive') or not projectile.is_alive():
                self.entity_manager.remove_entity(projectile.id)
                continue
            
            physics = projectile.get_component(PhysicsComponent)
            if physics:
                physics.move(dt, speed_mult)
                
                if self._is_out_of_bounds(physics):
                    if hasattr(projectile, 'kill'):
                        projectile.kill()
                    self.entity_manager.remove_entity(projectile.id)
                    continue
            
            hit_shield = False
            for armor in armors:
                if self._check_projectile_armor_collision(projectile, armor):
                    self._handle_armor_hit(projectile, armor)
                    hit_shield = True
                    break
            
            if hit_shield:
                continue
            
            for char in characters:
                if hasattr(projectile, 'owner') and projectile.owner == char:
                    continue
                
                if self._check_projectile_character_collision(projectile, char):
                    self._handle_character_hit(projectile, char)
                    break
    
    def _is_out_of_bounds(self, physics: PhysicsComponent) -> bool:
        return (physics.x < self.map_left or physics.x > self.map_right or
                physics.y < self.map_top or physics.y > self.map_bottom)
    
    def _check_projectile_armor_collision(self, projectile, armor) -> bool:
        if hasattr(projectile, 'owner') and hasattr(armor, 'owner'):
            if projectile.owner == armor.owner:
                return False
        
        physics_p = projectile.get_component(PhysicsComponent)
        physics_a = armor.get_component(PhysicsComponent)
        
        if physics_p and physics_a:
            return physics_p.is_colliding_with(physics_a)
        return False
    
    def _check_projectile_character_collision(self, projectile, char) -> bool:
        physics_p = projectile.get_component(PhysicsComponent)
        physics_c = char.get_component(PhysicsComponent)
        
        if physics_p and physics_c:
            return physics_p.is_colliding_with(physics_c)
        return False
    
    def _handle_armor_hit(self, projectile, armor):
        damage = getattr(projectile, 'damage', 0)
        
        if hasattr(armor, 'take_damage'):
            armor.take_damage(damage)
        
        physics = armor.get_component(PhysicsComponent)
        if physics:
            self.effect_manager.add_shield_damage_number(
                physics.get_position(), damage, self.dmg_font
            )
        
        self.sound_manager.play_path(self.config.SND_GLASS_BREAK)
        
        if hasattr(projectile, 'kill'):
            projectile.kill()
        self.entity_manager.remove_entity(projectile.id)
    
    def _handle_character_hit(self, projectile, char):
        damage = getattr(projectile, 'damage', 0)
        
        buff_container = char.get_component(BuffContainerComponent)
        if buff_container:
            damage = buff_container.modify_damage_taken(damage)
        
        has_armor = (hasattr(char, 'armor_entity') and 
                     char.armor_entity and 
                     hasattr(char.armor_entity, 'is_broken') and 
                     not char.armor_entity.is_broken())
        
        if has_armor:
            actual_damage = damage * 0.5
            shield_damage = damage * 2.0
            
            health = char.get_component(HealthComponent)
            if health:
                health.take_damage(actual_damage)
                
                physics = char.get_component(PhysicsComponent)
                if physics:
                    self.effect_manager.add_damage_number(
                        physics.get_position(), -actual_damage, self.dmg_font
                    )
            
            char.armor_entity.take_damage(shield_damage)
            armor_physics = char.armor_entity.get_component(PhysicsComponent)
            if armor_physics:
                self.effect_manager.add_shield_damage_number(
                    armor_physics.get_position(), shield_damage, self.dmg_font
                )
        else:
            health = char.get_component(HealthComponent)
            if health:
                actual_damage = health.take_damage(damage)
                
                physics = char.get_component(PhysicsComponent)
                if physics:
                    self.effect_manager.add_damage_number(
                        physics.get_position(), -actual_damage, self.dmg_font
                    )
                
                if health.is_dead():
                    self.event_bus.publish(DeathEvent(
                        entity=char,
                        killer=getattr(projectile, 'owner', None)
                    ))
        
        if hasattr(projectile, 'on_hit'):
            projectile.on_hit(char)
        
        if hasattr(projectile, 'hit_sound'):
            self.sound_manager.play_path(projectile.hit_sound)
        
        if hasattr(projectile, 'kill'):
            projectile.kill()
        self.entity_manager.remove_entity(projectile.id)
