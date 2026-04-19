# entities/armor.py
"""
防具实体 - 环绕角色的防护装置

包含：
- PhysicsComponent: 物理属性（环绕运动）
- RenderComponent: 渲染属性
- HealthComponent: 护盾血量
"""

from typing import Tuple, Optional, Callable
import math

from core.entity import Entity
from components import PhysicsComponent, RenderComponent, HealthComponent


class Armor(Entity):
    """
    防具实体
    
    属性：
    - owner: 所属角色
    - radius: 环绕半径
    - rotate_speed: 旋转速度（弧度/帧）
    - angle: 当前角度
    - on_break_callback: 破碎回调
    """
    
    def __init__(self, entity_id: Optional[str] = None,
                 owner: Optional[Entity] = None,
                 max_hp: float = 100,
                 radius: float = 50,
                 rotate_speed: float = 0.05,
                 image_name: str = "",
                 image_size: int = 110):
        """
        初始化防具实体
        
        参数：
        - entity_id: 实体ID
        - owner: 所属角色
        - max_hp: 护盾血量
        - radius: 环绕半径
        - rotate_speed: 旋转速度
        - image_name: 图像资源名称
        - image_size: 图像尺寸
        """
        super().__init__(entity_id)
        
        self.owner = owner
        self.radius = radius
        self.rotate_speed = rotate_speed
        self.angle = 0.0
        self.on_break_callback = None
        
        self.add_tag("armor")
        
        # 添加组件
        self.add_component(HealthComponent(max_hp))
        self.add_component(RenderComponent(image_name, image_size))
        
        # 物理组件（初始位置由 owner 决定）
        if owner:
            owner_physics = owner.get_component(PhysicsComponent)
            if owner_physics:
                pos = owner_physics.get_position()
            else:
                pos = (0, 0)
        else:
            pos = (0, 0)
        
        self.add_component(PhysicsComponent(pos, speed=0))
    
    def update_position(self, speed_mult: float = 1.0):
        """
        更新环绕位置
        
        参数：
        - speed_mult: 速度倍率
        """
        if not self.owner:
            return
        
        owner_physics = self.owner.get_component(PhysicsComponent)
        if not owner_physics:
            return
        
        # 更新角度
        self.angle += self.rotate_speed * speed_mult
        
        # 计算新位置
        owner_pos = owner_physics.get_position()
        new_x = owner_pos[0] + math.cos(self.angle) * self.radius
        new_y = owner_pos[1] + math.sin(self.angle) * self.radius
        
        # 更新物理组件位置
        physics = self.get_component(PhysicsComponent)
        if physics:
            physics.set_position(new_x, new_y)
    
    def take_damage(self, amount: float) -> float:
        """
        受到伤害
        
        参数：
        - amount: 伤害量
        
        返回：
        - 实际受到的伤害
        """
        health = self.get_component(HealthComponent)
        if not health:
            return 0
        
        actual_damage = health.take_damage(amount)
        
        # 检查是否破碎
        if health.is_dead() and self.on_break_callback:
            self.on_break_callback(self.owner)
        
        return actual_damage
    
    def is_broken(self) -> bool:
        """检查是否破碎"""
        health = self.get_component(HealthComponent)
        return health.is_dead() if health else True
    
    def get_hp_percent(self) -> float:
        """获取血量百分比"""
        health = self.get_component(HealthComponent)
        return health.get_hp_percent() if health else 0


def create_armor(entity_manager, owner, max_hp: float, radius: float,
                 rotate_speed: float, image_name: str, 
                 image_size: int, on_break_callback: Optional[Callable] = None) -> Armor:
    """
    创建防具实体的工厂函数
    
    参数：
    - entity_manager: 实体管理器
    - owner: 所属角色
    - max_hp: 护盾血量
    - radius: 环绕半径
    - rotate_speed: 旋转速度
    - image_name: 图像资源名称
    - image_size: 图像尺寸
    - on_break_callback: 破碎回调
    
    返回：
    - 防具实体
    """
    entity = entity_manager.create_entity("armor")
    entity.name = image_name
    entity.add_tag("armor")
    
    entity.owner = owner
    entity.radius = radius
    entity.rotate_speed = rotate_speed
    entity.angle = 0.0
    entity.on_break_callback = on_break_callback
    
    # 添加组件
    entity.add_component(HealthComponent(max_hp))
    entity.add_component(RenderComponent(image_name, image_size))
    
    # 物理组件
    if owner:
        owner_physics = owner.get_component(PhysicsComponent)
        if owner_physics:
            pos = owner_physics.get_position()
        else:
            pos = (0, 0)
    else:
        pos = (0, 0)
    
    entity.add_component(PhysicsComponent(pos, speed=0, radius=55))
    
    # 标记为静态（不自动移动）
    physics = entity.get_component(PhysicsComponent)
    if physics:
        physics.is_static = True
    
    # 添加方法
    entity.update_position = lambda speed_mult=1.0: _update_armor_position(entity, speed_mult)
    entity.take_damage = lambda amount: _armor_take_damage(entity, amount)
    entity.is_broken = lambda: _armor_is_broken(entity)
    entity.get_hp_percent = lambda: _armor_get_hp_percent(entity)
    
    return entity


def _update_armor_position(armor, speed_mult: float = 1.0):
    """更新防具位置"""
    if not armor.owner:
        return
    
    owner_physics = armor.owner.get_component(PhysicsComponent)
    if not owner_physics:
        return
    
    armor.angle += armor.rotate_speed * speed_mult
    
    owner_pos = owner_physics.get_position()
    new_x = owner_pos[0] + math.cos(armor.angle) * armor.radius
    new_y = owner_pos[1] + math.sin(armor.angle) * armor.radius
    
    physics = armor.get_component(PhysicsComponent)
    if physics:
        physics.set_position(new_x, new_y)


def _armor_take_damage(armor, amount: float) -> float:
    """防具受到伤害"""
    health = armor.get_component(HealthComponent)
    if not health:
        return 0
    
    actual_damage = health.take_damage(amount)
    
    if health.is_dead():
        armor.set_active(False)
        if armor.on_break_callback:
            armor.on_break_callback(armor.owner, armor)
    
    return actual_damage


def _armor_is_broken(armor) -> bool:
    """检查防具是否破碎"""
    health = armor.get_component(HealthComponent)
    return health.is_dead() if health else True


def _armor_get_hp_percent(armor) -> float:
    """获取防具血量百分比"""
    health = armor.get_component(HealthComponent)
    return health.get_hp_percent() if health else 0
