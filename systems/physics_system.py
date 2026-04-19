# systems/physics_system.py
"""
物理系统 - 处理移动、边界碰撞、角色间碰撞

职责：
- 更新实体位置
- 处理边界反弹
- 处理角色间碰撞反弹
- 发布碰撞事件
"""

import math
import random
from typing import TYPE_CHECKING

from core.system import System
from core.event_bus import CollisionEvent
from components import PhysicsComponent

if TYPE_CHECKING:
    from managers.entity_manager import EntityManager


class PhysicsSystem(System):
    """
    物理系统
    
    处理所有实体的物理运动和碰撞
    """
    
    def __init__(self, event_bus, entity_manager: 'EntityManager', config):
        """
        初始化物理系统
        
        参数：
        - event_bus: 事件总线
        - entity_manager: 实体管理器
        - config: 物理配置（边界、反弹角度等）
        """
        super().__init__(event_bus, entity_manager, priority=0)
        self.config = config
        
        # 地图边界
        self.map_left = getattr(config, 'MAP_LEFT', 100)
        self.map_right = getattr(config, 'MAP_RIGHT', 650)
        self.map_top = getattr(config, 'MAP_TOP', 100)
        self.map_bottom = getattr(config, 'MAP_BOTTOM', 650)
        
        # 反弹角度偏移（弧度）
        self.bounce_angle_offset = getattr(config, 'BOUNCE_ANGLE_OFFSET', math.radians(20))
    
    def update(self, dt: float, speed_mult: float = 1.0):
        """
        更新物理系统
        
        参数：
        - dt: 帧时间（秒）
        - speed_mult: 速度倍率
        """
        characters = self.entity_manager.get_entities_with_tag("character")
        for char in characters:
            if not char.is_active():
                continue
            
            physics = char.get_component(PhysicsComponent)
            if not physics or physics.is_static:
                continue
            
            physics.move(dt, speed_mult)
            
            self._handle_boundary(physics)
        
        self._handle_character_collisions(characters, speed_mult)
        
        armors = self.entity_manager.get_entities_with_tag("armor")
        for armor in armors:
            if armor.is_active() and hasattr(armor, 'update_position'):
                armor.update_position(speed_mult)
    
    def _handle_boundary(self, physics: PhysicsComponent):
        """
        处理边界碰撞
        
        参数：
        - physics: 物理组件
        """
        hit_wall = False
        
        # 左右边界
        if physics.x - physics.radius < self.map_left:
            physics.x = self.map_left + physics.radius + 2
            physics.reverse_velocity_x()
            hit_wall = True
        elif physics.x + physics.radius > self.map_right:
            physics.x = self.map_right - physics.radius - 2
            physics.reverse_velocity_x()
            hit_wall = True
        
        # 上下边界
        if physics.y - physics.radius < self.map_top:
            physics.y = self.map_top + physics.radius + 2
            physics.reverse_velocity_y()
            hit_wall = True
        elif physics.y + physics.radius > self.map_bottom:
            physics.y = self.map_bottom - physics.radius - 2
            physics.reverse_velocity_y()
            hit_wall = True
        
        # 随机偏转
        if hit_wall:
            physics.add_random_angle_offset(self.bounce_angle_offset)
    
    def _handle_character_collisions(self, characters: list, speed_mult: float):
        """
        处理角色间碰撞
        
        参数：
        - characters: 角色列表
        - speed_mult: 速度倍率
        """
        for i, char_a in enumerate(characters):
            if not char_a.is_active():
                continue
            
            physics_a = char_a.get_component(PhysicsComponent)
            if not physics_a:
                continue
            
            for char_b in characters[i + 1:]:
                if not char_b.is_active():
                    continue
                
                physics_b = char_b.get_component(PhysicsComponent)
                if not physics_b:
                    continue
                
                if physics_a.is_colliding_with(physics_b):
                    self._resolve_collision(physics_a, physics_b, speed_mult)
                    
                    self.event_bus.publish(CollisionEvent(
                        entity_a=char_a,
                        entity_b=char_b,
                        collision_type="character"
                    ))
    
    def _resolve_collision(self, physics_a: PhysicsComponent, physics_b: PhysicsComponent, 
                           speed_mult: float):
        """
        解决碰撞 - 反弹并分离
        
        参数：
        - physics_a: 实体A的物理组件
        - physics_b: 实体B的物理组件
        - speed_mult: 速度倍率
        """
        physics_a.reverse_velocity()
        physics_b.reverse_velocity()
        
        push_dist = 4 * speed_mult
        
        # 计算分离方向
        dx = physics_b.x - physics_a.x
        dy = physics_b.y - physics_a.y
        dist = math.hypot(dx, dy)
        
        if dist > 0:
            # 沿碰撞方向分离
            physics_a.x -= (dx / dist) * push_dist
            physics_a.y -= (dy / dist) * push_dist
            physics_b.x += (dx / dist) * push_dist
            physics_b.y += (dy / dist) * push_dist
        else:
            # 重叠时随机分离
            physics_a.x -= push_dist
            physics_b.x += push_dist
        
        # 边界保护
        self._clamp_to_map(physics_a)
        self._clamp_to_map(physics_b)
    
    def _clamp_to_map(self, physics: PhysicsComponent):
        """
        将物理组件限制在地图范围内
        
        参数：
        - physics: 物理组件
        """
        physics.x = max(self.map_left + physics.radius, 
                       min(self.map_right - physics.radius, physics.x))
        physics.y = max(self.map_top + physics.radius, 
                       min(self.map_bottom - physics.radius, physics.y))
