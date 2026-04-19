# core/component.py
"""
组件基类 - 纯数据容器

设计原则：
- 组件只包含数据，不包含逻辑
- 组件通过 owner 属性引用所属实体
- 所有具体组件继承此类

组件示例：
- HealthComponent: 生命值数据
- PhysicsComponent: 物理数据（位置、速度）
- ShieldComponent: 护盾数据
- RageComponent: 怒气数据
"""


class Component:
    """
    组件基类
    
    所有组件的父类，定义通用接口
    
    属性：
    - owner: 所属实体（由 Entity.add_component 设置）
    """
    
    def __init__(self):
        self.owner = None
    
    def on_added(self):
        """
        组件被添加到实体时调用
        
        子类可重写此方法进行初始化
        """
        pass
    
    def on_removed(self):
        """
        组件从实体移除时调用
        
        子类可重写此方法进行清理
        """
        pass
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        
        用于存档系统
        """
        return {}
    
    @classmethod
    def from_dict(cls, data: dict):
        """
        从字典反序列化
        
        用于读档系统
        """
        return cls()
