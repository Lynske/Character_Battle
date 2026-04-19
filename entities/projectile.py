# entities/projectile.py
"""
子弹实体 - 远程攻击投射物

包含：
- PhysicsComponent: 物理属性
- RenderComponent: 渲染属性
- 子弹特有属性：伤害、归属、命中效果
"""

from typing import Tuple, Optional, Callable, Any

from core.entity import Entity
from components import PhysicsComponent, RenderComponent


class Projectile(Entity):
    """
    子弹实体
    
    属性：
    - damage: 伤害值
    - owner: 发射者实体
    - on_hit_effect: 命中效果
    - is_alive: 是否存活
    """
    
    def __init__(self, entity_id: Optional[str] = None, 
                 owner: Any = None, target_pos: Tuple[float, float] = (0, 0),
                 damage: float = 10, speed: float = 8,
                 image_name: str = "", image_size: int = 30):
        """
        初始化子弹实体
        
        参数：
        - entity_id: 实体ID
        - owner: 发射者实体
        - target_pos: 目标位置
        - damage: 伤害值
        - speed: 飞行速度
        - image_name: 图像资源名称
        - image_size: 图像尺寸
        """
        super().__init__(entity_id)
        
        self.damage = damage
        self.owner = owner
        self.on_hit_effect = None
        self._is_alive = True
        
        self.add_tag("projectile")
        
        # 计算发射位置（偏移50像素避免自伤）
        if owner:
            owner_physics = owner.get_component(PhysicsComponent)
            if owner_physics:
                start_pos = owner_physics.get_position()
            else:
                start_pos = (0, 0)
        else:
            start_pos = (0, 0)
        
        # 计算方向并偏移
        import math
        dx = target_pos[0] - start_pos[0]
        dy = target_pos[1] - start_pos[1]
        dist = math.hypot(dx, dy)
        
        if dist > 0:
            offset_x = (dx / dist) * 50
            offset_y = (dy / dist) * 50
            spawn_pos = (start_pos[0] + offset_x, start_pos[1] + offset_y)
        else:
            spawn_pos = start_pos
        
        # 添加组件
        physics = PhysicsComponent(spawn_pos, speed)
        
        # 设置速度方向
        if dist > 0:
            physics.vx = (dx / dist) * speed
            physics.vy = (dy / dist) * speed
        
        self.add_component(physics)
        self.add_component(RenderComponent(image_name, image_size))
    
    def is_alive(self) -> bool:
        """检查是否存活"""
        return self._is_alive
    
    def kill(self):
        """销毁子弹"""
        self._is_alive = False
    
    def on_hit(self, target):
        """
        命中时的处理
        
        参数：
        - target: 被命中的目标
        """
        if self.on_hit_effect:
            self.on_hit_effect(self.owner, target)
        self.kill()


def create_projectile(entity_manager, owner, target_pos: Tuple[float, float],
                      damage: float, speed: float, image_name: str, 
                      image_size: int, on_hit_effect: Optional[Callable] = None) -> Projectile:
    """
    创建子弹实体的工厂函数
    
    参数：
    - entity_manager: 实体管理器
    - owner: 发射者实体
    - target_pos: 目标位置
    - damage: 伤害值
    - speed: 飞行速度
    - image_name: 图像资源名称
    - image_size: 图像尺寸
    - on_hit_effect: 命中效果回调
    
    返回：
    - 子弹实体
    """
    entity = entity_manager.create_entity("projectile")
    entity.name = image_name
    entity.add_tag("projectile")
    
    # 计算发射位置
    from components import PhysicsComponent
    if owner:
        owner_physics = owner.get_component(PhysicsComponent)
        if owner_physics:
            start_pos = owner_physics.get_position()
        else:
            start_pos = (0, 0)
    else:
        start_pos = (0, 0)
    
    # 计算方向并偏移
    import math
    dx = target_pos[0] - start_pos[0]
    dy = target_pos[1] - start_pos[1]
    dist = math.hypot(dx, dy)
    
    if dist > 0:
        offset_x = (dx / dist) * 50
        offset_y = (dy / dist) * 50
        spawn_pos = (start_pos[0] + offset_x, start_pos[1] + offset_y)
    else:
        spawn_pos = start_pos
    
    # 添加物理组件
    physics = PhysicsComponent(spawn_pos, speed, radius=image_size // 2)
    if dist > 0:
        physics.vx = (dx / dist) * speed
        physics.vy = (dy / dist) * speed
    
    entity.add_component(physics)
    entity.add_component(RenderComponent(image_name, image_size))
    
    # 设置子弹属性
    entity.damage = damage
    entity.owner = owner
    entity.on_hit_effect = on_hit_effect
    entity._is_alive = True
    
    # 添加方法
    entity.is_alive = lambda: entity._is_alive
    entity.kill = lambda: setattr(entity, '_is_alive', False)
    
    def projectile_on_hit(target):
        """子弹命中处理"""
        if entity.on_hit_effect:
            entity.on_hit_effect(entity.owner, target)
        entity.kill()
    
    entity.on_hit = projectile_on_hit
    
    # 更新索引
    entity_manager.update_index_for_entity(entity)
    
    return entity
