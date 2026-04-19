# managers/entity_manager.py
"""
实体管理器 - 管理所有实体的生命周期

职责：
- 创建实体
- 销毁实体
- 查询实体（按组件、按标签）
- 更新实体索引
"""

from typing import Dict, List, Set, Type, Optional, TypeVar
from core.entity import Entity
from core.component import Component

T = TypeVar('T', bound=Component)


class EntityManager:
    """
    实体管理器
    
    属性：
    - entities: 所有实体字典 {id: entity}
    - component_index: 组件索引 {组件类型: [实体列表]}
    - tag_index: 标签索引 {标签: [实体列表]}
    """
    
    def __init__(self):
        """
        初始化实体管理器
        """
        self.entities: Dict[str, Entity] = {}
        self._component_index: Dict[type, List[Entity]] = {}
        self._tag_index: Dict[str, List[Entity]] = {}
        self._pending_removal: Set[str] = set()
        self._id_counter = 0
    
    def create_entity(self, entity_type: str = "entity") -> Entity:
        """
        创建实体
        
        参数：
        - entity_type: 实体类型前缀
        
        返回：
        - 新创建的实体
        """
        self._id_counter += 1
        entity_id = f"{entity_type}_{self._id_counter}"
        entity = Entity(entity_id)
        
        self.entities[entity_id] = entity
        return entity
    
    def add_entity(self, entity: Entity) -> bool:
        """
        添加已存在的实体
        
        参数：
        - entity: 实体实例
        
        返回：
        - 是否成功添加
        """
        if entity.id in self.entities:
            return False
        
        self.entities[entity.id] = entity
        
        # 更新索引
        for component_type in entity.get_all_components():
            self._add_to_component_index(component_type, entity)
        
        for tag in entity.tags:
            self._add_to_tag_index(tag, entity)
        
        return True
    
    def remove_entity(self, entity_id: str) -> bool:
        """
        移除实体（延迟到帧末执行）
        
        参数：
        - entity_id: 实体ID
        
        返回：
        - 是否成功标记移除
        """
        if entity_id not in self.entities:
            return False
        
        self._pending_removal.add(entity_id)
        return True
    
    def remove_entity_immediate(self, entity_id: str) -> bool:
        """
        立即移除实体
        
        参数：
        - entity_id: 实体ID
        
        返回：
        - 是否成功移除
        """
        if entity_id not in self.entities:
            return False
        
        entity = self.entities[entity_id]
        
        # 从索引中移除
        for component_type in entity.get_all_components():
            self._remove_from_component_index(component_type, entity)
        
        for tag in entity.tags:
            self._remove_from_tag_index(tag, entity)
        
        # 销毁实体
        entity.destroy()
        del self.entities[entity_id]
        
        return True
    
    def get_entity(self, entity_id: str) -> Optional[Entity]:
        """
        获取实体
        
        参数：
        - entity_id: 实体ID
        
        返回：
        - 实体实例，不存在则返回 None
        """
        return self.entities.get(entity_id)
    
    def get_all_entities(self) -> List[Entity]:
        """
        获取所有实体
        
        返回：
        - 实体列表
        """
        return list(self.entities.values())
    
    def get_entities_with_component(self, component_type: Type[T]) -> List[Entity]:
        """
        获取拥有指定组件的所有实体
        
        参数：
        - component_type: 组件类型
        
        返回：
        - 实体列表
        """
        if component_type in self._component_index and self._component_index[component_type]:
            return self._component_index[component_type].copy()
        
        result = []
        for entity in self.entities.values():
            if entity.has_component(component_type):
                result.append(entity)
                self._add_to_component_index(component_type, entity)
        return result
    
    def get_entities_with_components(self, *component_types: type) -> List[Entity]:
        """
        获取拥有所有指定组件的实体
        
        参数：
        - component_types: 组件类型列表
        
        返回：
        - 实体列表
        """
        if not component_types:
            return []
        
        result = set(self.get_entities_with_component(component_types[0]))
        for comp_type in component_types[1:]:
            result &= set(self.get_entities_with_component(comp_type))
        
        return list(result)
    
    def get_entities_with_tag(self, tag: str) -> List[Entity]:
        """
        获取拥有指定标签的所有实体
        
        参数：
        - tag: 标签名称
        
        返回：
        - 实体列表
        """
        if tag in self._tag_index and self._tag_index[tag]:
            return self._tag_index[tag].copy()
        
        result = []
        for entity in self.entities.values():
            if entity.has_tag(tag):
                result.append(entity)
                self._add_to_tag_index(tag, entity)
        return result
    
    def get_entities_with_tags(self, *tags: str) -> List[Entity]:
        """
        获取拥有所有指定标签的实体
        
        参数：
        - tags: 标签列表
        
        返回：
        - 实体列表
        """
        if not tags:
            return []
        
        result = set(self.get_entities_with_tag(tags[0]))
        for tag in tags[1:]:
            result &= set(self.get_entities_with_tag(tag))
        
        return list(result)
    
    def update_index_for_entity(self, entity: Entity):
        """
        更新实体的索引
        
        当实体添加/移除组件或标签时调用
        """
        # 重建该实体的所有索引
        for component_type in entity.get_all_components():
            self._add_to_component_index(component_type, entity)
        
        for tag in entity.tags:
            self._add_to_tag_index(tag, entity)
    
    def process_pending_removals(self):
        """
        处理待移除的实体
        
        应在每帧末尾调用
        """
        for entity_id in self._pending_removal:
            self.remove_entity_immediate(entity_id)
        self._pending_removal.clear()
    
    def clear(self):
        """
        清空所有实体
        """
        for entity_id in list(self.entities.keys()):
            self.remove_entity_immediate(entity_id)
        self._pending_removal.clear()
    
    def get_entity_count(self) -> int:
        """
        获取实体数量
        """
        return len(self.entities)
    
    def _add_to_component_index(self, component_type: type, entity: Entity):
        """
        添加到组件索引
        """
        if component_type not in self._component_index:
            self._component_index[component_type] = []
        if entity not in self._component_index[component_type]:
            self._component_index[component_type].append(entity)
    
    def _remove_from_component_index(self, component_type: type, entity: Entity):
        """
        从组件索引移除
        """
        if component_type in self._component_index:
            if entity in self._component_index[component_type]:
                self._component_index[component_type].remove(entity)
    
    def _add_to_tag_index(self, tag: str, entity: Entity):
        """
        添加到标签索引
        """
        if tag not in self._tag_index:
            self._tag_index[tag] = []
        if entity not in self._tag_index[tag]:
            self._tag_index[tag].append(entity)
    
    def _remove_from_tag_index(self, tag: str, entity: Entity):
        """
        从标签索引移除
        """
        if tag in self._tag_index:
            if entity in self._tag_index[tag]:
                self._tag_index[tag].remove(entity)
