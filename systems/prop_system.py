# systems/prop_system.py
"""
道具系统 - 管理地图上道具的生成、消失和拾取

职责：
- 道具生成逻辑
- 道具消失计时
- 道具拾取检测
- 道具效果触发
"""

import random
from typing import TYPE_CHECKING, Dict, List, Callable, Optional, Any

import pygame

from core.system import System
from components import PhysicsComponent

if TYPE_CHECKING:
    from managers.entity_manager import EntityManager
    from components import PhysicsComponent
    import config


class PropData:
    """道具数据类"""
    
    def __init__(self, prop_type: str, x: float, y: float, size: int):
        self.type = prop_type
        self.x = x
        self.y = y
        self.size = size
        self.collected = False
        self.spawn_time = pygame.time.get_ticks()
    
    def get_position(self) -> tuple:
        return (self.x, self.y)
    
    def get_age(self) -> int:
        """获取道具存在时间（毫秒）"""
        return pygame.time.get_ticks() - self.spawn_time
    
    def is_expired(self, despawn_time: int) -> bool:
        """检查是否过期"""
        return self.get_age() >= despawn_time


class PropSystem(System):
    """
    道具系统
    
    属性：
    - map_props: 地图上的道具列表
    - spawn_timer: 生成计时器
    - prop_handlers: 道具处理器字典
    - map_config: 当前地图配置
    """
    
    def __init__(self, event_bus, entity_manager: 'EntityManager', config_module):
        super().__init__(event_bus, entity_manager, priority=6)
        self.config = config_module
        self.map_props: List[PropData] = []
        self.spawn_timer = 0
        self.prop_handlers: Dict[str, Callable] = {}
        self.map_config: Optional[Dict] = None
        self.current_map: str = ""
    
    def register_prop_handler(self, prop_type: str, handler: Callable):
        """
        注册道具处理器
        
        参数：
        - prop_type: 道具类型
        - handler: 处理函数，接收(entity, prop_data)参数
        """
        self.prop_handlers[prop_type] = handler
    
    def set_map(self, map_name: str, map_config: Dict):
        """
        设置当前地图
        
        参数：
        - map_name: 地图名称
        - map_config: 地图配置
        """
        self.current_map = map_name
        self.map_config = map_config
        self.reset()
    
    def reset(self):
        """重置道具系统"""
        self.map_props.clear()
        self.spawn_timer = 0
    
    def update(self, dt: float, speed_mult: float = 1.0, entities: List[Any] = None):
        """
        更新道具系统
        
        参数：
        - dt: 帧时间
        - speed_mult: 速度倍率
        - entities: 可拾取道具的实体列表
        """
        if not self.map_config:
            return
        
        now = pygame.time.get_ticks()
        
        self._handle_spawning(dt, speed_mult)
        self._handle_expiration()
        self._handle_collection(entities)
    
    def _handle_spawning(self, dt: float, speed_mult: float):
        """处理道具生成"""
        spawn_config = self.map_config.get("prop_spawn", {})
        if not spawn_config:
            return
        
        prop_types = spawn_config.get("types", [])
        if not prop_types:
            return
        
        self.spawn_timer += dt * 1000 * speed_mult
        
        first_spawn_delay = spawn_config.get("first_delay", 2000)
        
        prop_type = prop_types[0] if prop_types else "competitor_pistol"
        prop_config = self.config.PROP_CONFIG.get(prop_type, {})
        spawn_interval = prop_config.get("spawn_interval", 10000)
        max_props = prop_config.get("max_on_map", 3)
        
        if len(self.map_props) == 0:
            if self.spawn_timer >= first_spawn_delay:
                if len(self.map_props) < max_props:
                    self._spawn_random_prop(prop_types)
                self.spawn_timer = 0
        else:
            if self.spawn_timer >= spawn_interval:
                if len(self.map_props) < max_props:
                    self._spawn_random_prop(prop_types)
                self.spawn_timer = 0
    
    def _spawn_random_prop(self, prop_types: List[str]):
        """
        随机生成道具
        
        参数：
        - prop_types: 可生成的道具类型列表
        """
        prop_type = random.choice(prop_types)
        self.spawn_prop(prop_type)
    
    def spawn_prop(self, prop_type: str, x: float = None, y: float = None):
        """
        生成指定道具
        
        参数：
        - prop_type: 道具类型
        - x: X坐标（可选，不指定则随机）
        - y: Y坐标（可选，不指定则随机）
        """
        if x is None:
            x = random.randint(self.config.MAP_LEFT + 50, self.config.MAP_RIGHT - 50)
        if y is None:
            y = random.randint(self.config.MAP_TOP + 50, self.config.MAP_BOTTOM - 50)
        
        prop_config = self.config.PROP_CONFIG.get(prop_type, {})
        size = prop_config.get("size", self.config.PROP_SIZE)
        
        prop_data = PropData(prop_type, x, y, size)
        self.map_props.append(prop_data)
    
    def _handle_expiration(self):
        """处理道具过期消失"""
        for prop in self.map_props[:]:
            if prop.collected:
                self.map_props.remove(prop)
                continue
            
            prop_config = self.config.PROP_CONFIG.get(prop.type, {})
            despawn_time = prop_config.get("despawn_time", 5000)
            
            if prop.is_expired(despawn_time):
                self.map_props.remove(prop)
    
    def _handle_collection(self, entities: List[Any]):
        """
        处理道具拾取
        
        参数：
        - entities: 可拾取道具的实体列表
        """
        if not entities:
            return
        
        for prop in self.map_props[:]:
            if prop.collected:
                continue
            
            prop_config = self.config.PROP_CONFIG.get(prop.type, {})
            pickup_radius = prop_config.get("pickup_radius", self.config.PROP_PICKUP_RADIUS)
            
            for entity in entities:
                if entity is None:
                    continue
                
                physics = entity.get_component(PhysicsComponent) if hasattr(entity, 'get_component') else None
                if physics is None:
                    continue
                
                dx = physics.x - prop.x
                dy = physics.y - prop.y
                dist = (dx * dx + dy * dy) ** 0.5
                
                if dist < pickup_radius:
                    self._collect_prop(prop, entity)
                    break
    
    def _collect_prop(self, prop: PropData, entity: Any):
        """
        拾取道具
        
        参数：
        - prop: 道具数据
        - entity: 拾取者
        """
        prop.collected = True
        
        handler = self.prop_handlers.get(prop.type)
        if handler:
            handler(entity, prop)
    
    def get_props_for_render(self) -> List[PropData]:
        """获取用于渲染的道具列表"""
        return [p for p in self.map_props if not p.collected]
    
    def remove_collected_props(self):
        """移除已拾取的道具"""
        self.map_props = [p for p in self.map_props if not p.collected]


def create_prop_system(event_bus, entity_manager, config) -> PropSystem:
    """
    创建道具系统的工厂函数
    
    参数：
    - event_bus: 事件总线
    - entity_manager: 实体管理器
    - config: 配置模块
    
    返回：
    - 道具系统实例
    """
    return PropSystem(event_bus, entity_manager, config)
