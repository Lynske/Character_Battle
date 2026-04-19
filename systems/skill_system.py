# systems/skill_system.py
"""
技能系统 - 管理技能冷却和触发

职责：
- 更新技能冷却
- 触发主动技能
- 检查被动技能条件
"""

from typing import TYPE_CHECKING
import pygame

from core.system import System
from core.event_bus import SkillTriggerEvent
from components import SkillContainerComponent, PhysicsComponent

if TYPE_CHECKING:
    from managers.entity_manager import EntityManager
    from managers.sound_manager import SoundManager


class SkillSystem(System):
    """
    技能系统
    
    处理所有实体的技能
    """
    
    def __init__(self, event_bus, entity_manager: 'EntityManager',
                 sound_manager: 'SoundManager', projectile_factory):
        """
        初始化技能系统
        
        参数：
        - event_bus: 事件总线
        - entity_manager: 实体管理器
        - sound_manager: 音效管理器
        - projectile_factory: 子弹工厂函数
        """
        super().__init__(event_bus, entity_manager, priority=20)
        self.sound_manager = sound_manager
        self.projectile_factory = projectile_factory
    
    def update(self, dt: float, speed_mult: float = 1.0):
        """
        更新技能系统
        
        参数：
        - dt: 帧时间（秒）
        - speed_mult: 速度倍率
        """
        now = pygame.time.get_ticks()
        
        # 获取所有有技能容器的实体
        entities = self.entity_manager.get_entities_with_component(SkillContainerComponent)
        
        for entity in entities:
            if not entity.is_active():
                continue
            
            skill_container = entity.get_component(SkillContainerComponent)
            if not skill_container:
                continue
            
            # 更新技能冷却
            skill_container.update(dt, speed_mult)
            
            # 检查被动技能
            skill_container.check_passives(self.event_bus)
            
            # 处理主动技能（AI自动攻击）
            self._process_ai_skills(entity, skill_container, now, speed_mult)
    
    def _process_ai_skills(self, entity, skill_container, now: int, speed_mult: float):
        """
        处理AI技能（自动攻击）
        
        参数：
        - entity: 实体
        - skill_container: 技能容器
        - now: 当前时间
        - speed_mult: 速度倍率
        """
        # 获取目标（敌人）
        target = self._find_target(entity)
        if not target:
            return
        
        target_physics = target.get_component(PhysicsComponent)
        if not target_physics:
            return
        
        target_pos = target_physics.get_position()
        
        # 遍历所有主动技能
        for skill in skill_container.active_skills:
            if not hasattr(skill, 'can_trigger'):
                continue
            
            if not skill.can_trigger(entity):
                continue
            
            # 检查技能类型
            skill_type = getattr(skill, 'skill_type', 'active')
            
            if skill_type == 'projectile':
                # 远程攻击
                self._trigger_projectile_skill(entity, skill, target_pos, now)
            
            elif skill_type == 'melee':
                # 近战攻击由碰撞系统处理
                pass
    
    def _trigger_projectile_skill(self, entity, skill, target_pos, now: int):
        """
        触发远程技能
        
        参数：
        - entity: 实体
        - skill: 技能
        - target_pos: 目标位置
        - now: 当前时间
        """
        # 检查冷却
        if hasattr(skill, 'last_trigger_time'):
            cooldown = getattr(skill, 'cooldown', 1000)
            if now - skill.last_trigger_time < cooldown:
                return
        
        # 创建子弹
        if self.projectile_factory:
            projectile = self.projectile_factory(
                owner=entity,
                target_pos=target_pos,
                damage=getattr(skill, 'damage', 10),
                speed=getattr(skill, 'projectile_speed', 8),
                image_name=getattr(skill, 'projectile_image', ''),
                image_size=getattr(skill, 'projectile_size', 30),
                on_hit_effect=getattr(skill, 'on_hit_effect', None)
            )
            
            if projectile:
                self.entity_manager.add_entity(projectile)
        
        # 更新冷却
        if hasattr(skill, 'last_trigger_time'):
            skill.last_trigger_time = now
        else:
            skill.last_trigger_time = now
        
        # 播放音效
        if hasattr(skill, 'sound'):
            self.sound_manager.play_path(skill.sound)
        
        # 发布技能触发事件
        self.event_bus.publish(SkillTriggerEvent(
            caster=entity,
            skill=skill,
            target=target_pos
        ))
    
    def _find_target(self, entity):
        """
        寻找目标
        
        参数：
        - entity: 当前实体
        
        返回：
        - 目标实体
        """
        characters = self.entity_manager.get_entities_with_tag("character")
        
        for char in characters:
            if char != entity and char.is_active():
                return char
        
        return None
