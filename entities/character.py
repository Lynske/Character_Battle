# entities/character.py
"""
角色实体 - 预定义组件组合

所有角色都包含：
- HealthComponent: 生命值
- PhysicsComponent: 物理属性
- RenderComponent: 渲染属性
- BuffContainerComponent: 状态容器
- SkillContainerComponent: 技能容器
"""

from typing import Tuple, Optional, List

from core.entity import Entity
from components import (
    HealthComponent, PhysicsComponent, RenderComponent,
    BuffContainerComponent, SkillContainerComponent
)


class Character(Entity):
    """
    角色实体基类
    
    预装组件：
    - HealthComponent
    - PhysicsComponent
    - RenderComponent
    - BuffContainerComponent
    - SkillContainerComponent
    
    预设标签：
    - "character"
    """
    
    def __init__(self, entity_id: Optional[str] = None, name: str = "",
                 pos: Tuple[float, float] = (0, 0), max_hp: float = 100,
                 speed: float = 3.0, image_name: str = "", image_size: int = 80):
        """
        初始化角色实体
        
        参数：
        - entity_id: 实体ID
        - name: 角色名称
        - pos: 初始位置
        - max_hp: 最大生命值
        - speed: 移动速度
        - image_name: 图像资源名称
        - image_size: 图像尺寸
        """
        super().__init__(entity_id)
        
        self.name = name
        self.add_tag("character")
        
        # 添加必备组件
        self.add_component(HealthComponent(max_hp))
        self.add_component(PhysicsComponent(pos, speed))
        self.add_component(RenderComponent(image_name, image_size))
        self.add_component(BuffContainerComponent())
        self.add_component(SkillContainerComponent())
    
    def get_hp(self) -> float:
        """获取当前血量"""
        health = self.get_component(HealthComponent)
        return health.current_hp if health else 0
    
    def get_max_hp(self) -> float:
        """获取最大血量"""
        health = self.get_component(HealthComponent)
        return health.max_hp if health else 0
    
    def get_position(self) -> Tuple[float, float]:
        """获取位置"""
        physics = self.get_component(PhysicsComponent)
        return physics.get_position() if physics else (0, 0)
    
    def is_alive(self) -> bool:
        """检查是否存活"""
        health = self.get_component(HealthComponent)
        return health.is_alive() if health else False
    
    def is_dead(self) -> bool:
        """检查是否死亡"""
        health = self.get_component(HealthComponent)
        return health.is_dead() if health else True


def create_character(entity_manager, name: str, pos: Tuple[float, float],
                     max_hp: float, speed: float, image_name: str, 
                     image_size: int, skills: Optional[List] = None,
                     has_shield: bool = False, shield_hp: float = 0,
                     has_rage: bool = False, max_rage: float = 100,
                     rage_thresholds: Optional[List[float]] = None) -> Character:
    """
    创建角色实体的工厂函数
    
    参数：
    - entity_manager: 实体管理器
    - name: 角色名称
    - pos: 初始位置
    - max_hp: 最大生命值
    - speed: 移动速度
    - image_name: 图像资源名称
    - image_size: 图像尺寸
    - skills: 技能列表
    - has_shield: 是否有护盾
    - shield_hp: 护盾血量
    - has_rage: 是否有怒气
    - max_rage: 最大怒气
    - rage_thresholds: 怒气挡位
    
    返回：
    - 角色实体
    """
    entity = entity_manager.create_entity("character")
    entity.name = name
    entity.add_tag("character")
    
    # 必备组件
    entity.add_component(HealthComponent(max_hp))
    entity.add_component(PhysicsComponent(pos, speed))
    entity.add_component(RenderComponent(image_name, image_size))
    entity.add_component(BuffContainerComponent())
    
    # 技能组件
    if skills:
        entity.add_component(SkillContainerComponent(skills))
    else:
        entity.add_component(SkillContainerComponent())
    
    # 可选：护盾
    if has_shield and shield_hp > 0:
        from components import ShieldComponent
        entity.add_component(ShieldComponent(shield_hp))
    
    # 可选：怒气
    if has_rage:
        from components import RageComponent
        entity.add_component(RageComponent(max_rage, rage_thresholds))
    
    return entity
