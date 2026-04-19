from typing import TYPE_CHECKING

from core.system import System
from core.event_bus import DamageEvent, DeathEvent, CollisionEvent
from components import HealthComponent, ShieldComponent, PhysicsComponent, BuffContainerComponent

if TYPE_CHECKING:
    from managers.entity_manager import EntityManager
    from managers.effect_manager import EffectManager
    from managers.sound_manager import SoundManager


class CombatSystem(System):
    
    def __init__(self, event_bus, entity_manager: 'EntityManager', 
                 effect_manager: 'EffectManager', sound_manager: 'SoundManager',
                 config, dmg_font):
        super().__init__(event_bus, entity_manager, priority=10)
        self.effect_manager = effect_manager
        self.sound_manager = sound_manager
        self.config = config
        self.dmg_font = dmg_font
        
        self.event_bus.subscribe(CollisionEvent, self._on_collision)
    
    def _on_collision(self, event: CollisionEvent):
        if event.collision_type != "character":
            return
        
        char_a = event.entity_a
        char_b = event.entity_b
        
        if not char_a or not char_b:
            return
        
        if not char_a.is_active() or not char_b.is_active():
            return
        
        self._process_melee_attack(char_a, char_b)
        self._process_melee_attack(char_b, char_a)
    
    def _process_melee_attack(self, attacker, target):
        if not hasattr(attacker, 'melee_damage') or attacker.melee_damage <= 0:
            return
        
        if hasattr(attacker, 'last_melee_time'):
            import pygame
            now = pygame.time.get_ticks()
            cooldown = getattr(attacker, 'melee_cooldown', 1000)
            if now - attacker.last_melee_time < cooldown:
                return
            attacker.last_melee_time = now
        
        damage = attacker.melee_damage
        
        if hasattr(attacker, 'dayun_state'):
            if attacker.dayun_state != "rushing":
                return
            
            weakness = getattr(attacker, 'dayun_weakness', 0)
            damage = int(damage * (1 - weakness))
            
            if damage <= 0:
                return
            
            target_id = target.id
            if target_id not in attacker.dayun_protection_used:
                target_health = target.get_component(HealthComponent)
                if target_health:
                    if target_health.current_hp <= damage:
                        damage = target_health.current_hp - 1
                        if damage < 0:
                            damage = 0
                        attacker.dayun_protection_used[target_id] = True
            attacker.dayun_weakness = 1.0
        
        attacker_buffs = attacker.get_component(BuffContainerComponent)
        if attacker_buffs:
            damage = attacker_buffs.modify_damage_dealt(damage)
        
        has_armor = (hasattr(target, 'armor_entity') and 
                     target.armor_entity and 
                     hasattr(target.armor_entity, 'is_broken') and 
                     not target.armor_entity.is_broken())
        
        if has_armor:
            target.armor_entity.take_damage(damage)
            
            armor_physics = target.armor_entity.get_component(PhysicsComponent)
            if armor_physics:
                self.effect_manager.add_shield_damage_number(
                    armor_physics.get_position(), damage, self.dmg_font
                )
        else:
            target_shield = target.get_component(ShieldComponent)
            if target_shield and target_shield.is_active():
                penetrated, absorbed = target_shield.absorb_damage(damage)
                
                if absorbed > 0:
                    physics = target.get_component(PhysicsComponent)
                    if physics:
                        self.effect_manager.add_shield_damage_number(
                            physics.get_position(), absorbed, self.dmg_font
                        )
                
                if penetrated > 0:
                    self._apply_damage(attacker, target, penetrated)
            else:
                self._apply_damage(attacker, target, damage)
        
        if hasattr(attacker, 'melee_sound'):
            self.sound_manager.play_path(attacker.melee_sound)
    
    def apply_damage(self, source, target, amount: float, damage_type: str = "physical"):
        self._apply_damage(source, target, amount, damage_type)
    
    def _apply_damage(self, source, target, amount: float, damage_type: str = "physical"):
        health = target.get_component(HealthComponent)
        if not health or health.is_invincible:
            return
        
        buff_container = target.get_component(BuffContainerComponent)
        if buff_container:
            amount = buff_container.modify_damage_taken(amount, damage_type)
        
        actual_damage = health.take_damage(amount)
        
        physics = target.get_component(PhysicsComponent)
        if physics and actual_damage > 0:
            self.effect_manager.add_damage_number(
                physics.get_position(), -actual_damage, self.dmg_font
            )
        
        self.event_bus.publish(DamageEvent(
            source=source,
            target=target,
            amount=actual_damage,
            damage_type=damage_type
        ))
        
        if health.is_dead():
            self.event_bus.publish(DeathEvent(
                entity=target,
                killer=source
            ))
    
    def apply_heal(self, source, target, amount: float):
        health = target.get_component(HealthComponent)
        if not health:
            return
        
        buff_container = target.get_component(BuffContainerComponent)
        if buff_container:
            amount = buff_container.modify_heal_received(amount)
        
        actual_heal = health.heal(amount)
        
        physics = target.get_component(PhysicsComponent)
        if physics and actual_heal > 0:
            self.effect_manager.add_heal_number(
                physics.get_position(), actual_heal, self.dmg_font
            )
        
        from core.event_bus import HealEvent
        self.event_bus.publish(HealEvent(
            source=source,
            target=target,
            amount=actual_heal
        ))
    
    def update(self, dt: float, speed_mult: float = 1.0):
        characters = self.entity_manager.get_entities_with_tag("character")
        for char in characters:
            health = char.get_component(HealthComponent)
            if health:
                health.update_invincible(dt * speed_mult)
