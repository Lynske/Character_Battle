# core/entity.py
"""
实体基类 - 组件容器

设计原则：
- 实体是组件的容器
- 实体本身不包含逻辑，只提供组件管理接口
- 通过标签系统快速筛选实体

使用方法：
    entity = Entity("character_001")
    entity.add_component(HealthComponent(100))
    entity.add_component(PhysicsComponent(pos))
    
    health = entity.get_component(HealthComponent)
    if entity.has_component(ShieldComponent):
        ...
"""

from typing import Dict, Set, Type, TypeVar, Optional
from .component import Component

T = TypeVar('T', bound=Component)


class Entity:
    """
    实体基类 - 组件容器
    
    核心方法：
    - add_component(): 添加组件
    - get_component(): 获取组件
    - has_component(): 检查组件存在
    - remove_component(): 移除组件
    
    属性：
    - id: 实体唯一标识
    - name: 实体名称
    - tags: 标签集合（用于快速筛选）
    - components: 组件字典
    """
    
    _id_counter = 0
    
    def __init__(self, entity_id: Optional[str] = None):
        """
        初始化实体
        
        参数：
        - entity_id: 实体ID，不提供则自动生成
        """
        if entity_id is None:
            Entity._id_counter += 1
            self.id = f"entity_{Entity._id_counter}"
        else:
            self.id = entity_id
        
        self.name: str = ""
        self.tags: Set[str] = set()
        self._components: Dict[type, Component] = {}
        self._is_active: bool = True
    
    def add_component(self, component: Component) -> Component:
        """
        添加组件
        
        参数：
        - component: 组件实例
        
        返回：
        - 添加的组件实例
        """
        component_type = type(component)
        if component_type in self._components:
            print(f"[Entity] 警告: 实体 {self.id} 已有组件 {component_type.__name__}，将被覆盖")
        
        component.owner = self
        self._components[component_type] = component
        component.on_added()
        return component
    
    def get_component(self, component_type: Type[T]) -> Optional[T]:
        """
        获取组件
        
        参数：
        - component_type: 组件类型
        
        返回：
        - 组件实例，不存在则返回 None
        """
        return self._components.get(component_type)
    
    def has_component(self, component_type: type) -> bool:
        """
        检查组件是否存在
        
        参数：
        - component_type: 组件类型
        
        返回：
        - 是否存在
        """
        return component_type in self._components
    
    def remove_component(self, component_type: type) -> Optional[Component]:
        """
        移除组件
        
        参数：
        - component_type: 组件类型
        
        返回：
        - 被移除的组件实例，不存在则返回 None
        """
        if component_type not in self._components:
            return None
        
        component = self._components.pop(component_type)
        component.on_removed()
        component.owner = None
        return component
    
    def get_all_components(self) -> Dict[type, Component]:
        """
        获取所有组件
        
        返回：
        - 组件字典
        """
        return self._components.copy()
    
    def add_tag(self, tag: str):
        """
        添加标签
        
        参数：
        - tag: 标签名称
        """
        self.tags.add(tag)
    
    def remove_tag(self, tag: str):
        """
        移除标签
        
        参数：
        - tag: 标签名称
        """
        self.tags.discard(tag)
    
    def has_tag(self, tag: str) -> bool:
        """
        检查标签是否存在
        
        参数：
        - tag: 标签名称
        
        返回：
        - 是否存在
        """
        return tag in self.tags
    
    def is_active(self) -> bool:
        """
        检查实体是否激活
        """
        return self._is_active
    
    def set_active(self, active: bool):
        """
        设置实体激活状态
        """
        self._is_active = active
    
    def destroy(self):
        """
        销毁实体
        
        清理所有组件
        """
        for component in list(self._components.values()):
            component.on_removed()
            component.owner = None
        self._components.clear()
        self.tags.clear()
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        
        用于存档系统
        """
        return {
            'id': self.id,
            'name': self.name,
            'tags': list(self.tags),
            'components': {
                comp_type.__name__: comp.to_dict()
                for comp_type, comp in self._components.items()
            }
        }
    
    def __repr__(self):
        return f"Entity(id={self.id}, name={self.name}, tags={self.tags})"
