# components/buff_container.py
"""
状态容器组件 - 管理实体身上的所有状态效果

包含：
- 活跃的状态列表
- 状态槽位（防止同类状态重复叠加）
"""

from typing import List, Dict, Optional, Type

from core.component import Component


class BuffContainerComponent(Component):
    """
    状态容器组件
    
    属性：
    - active_buffs: 活跃的状态列表
    - buff_slots: 状态槽位字典（用于唯一性检查）
    """
    
    def __init__(self):
        """
        初始化状态容器组件
        """
        super().__init__()
        self.active_buffs: List = []  # [Buff实例, ...]
        self.buff_slots: Dict[str, any] = {}  # {buff_type: buff实例}
    
    def add_buff(self, buff) -> bool:
        """
        添加状态
        
        参数：
        - buff: 状态实例
        
        返回：
        - 是否成功添加
        """
        buff_type = buff.buff_type if hasattr(buff, 'buff_type') else buff.name
        
        # 检查是否已存在同类状态
        if buff_type in self.buff_slots:
            existing_buff = self.buff_slots[buff_type]
            
            # 如果可叠加，刷新持续时间
            if hasattr(existing_buff, 'refresh') and existing_buff.can_stack:
                existing_buff.refresh()
                return False
            else:
                # 替换旧状态
                self.remove_buff(existing_buff)
        
        # 添加新状态
        self.active_buffs.append(buff)
        self.buff_slots[buff_type] = buff
        
        # 触发状态施加事件
        if hasattr(buff, 'on_apply'):
            buff.on_apply(self.owner)
        
        return True
    
    def remove_buff(self, buff) -> bool:
        """
        移除状态
        
        参数：
        - buff: 状态实例
        
        返回：
        - 是否成功移除
        """
        if buff in self.active_buffs:
            # 触发状态移除事件
            if hasattr(buff, 'on_remove'):
                buff.on_remove(self.owner)
            
            self.active_buffs.remove(buff)
            
            buff_type = buff.buff_type if hasattr(buff, 'buff_type') else buff.name
            if buff_type in self.buff_slots and self.buff_slots[buff_type] == buff:
                del self.buff_slots[buff_type]
            
            return True
        return False
    
    def remove_buff_by_type(self, buff_type: str) -> bool:
        """
        按类型移除状态
        
        参数：
        - buff_type: 状态类型
        
        返回：
        - 是否成功移除
        """
        if buff_type in self.buff_slots:
            return self.remove_buff(self.buff_slots[buff_type])
        return False
    
    def has_buff(self, buff_type: str) -> bool:
        """
        检查是否有指定类型的状态
        """
        return buff_type in self.buff_slots
    
    def get_buff(self, buff_type: str):
        """
        获取指定类型的状态
        """
        return self.buff_slots.get(buff_type)
    
    def get_buffs_by_category(self, category: str) -> List:
        """
        按分类获取状态
        
        参数：
        - category: 状态分类（如 "debuff", "buff"）
        
        返回：
        - 状态列表
        """
        return [
            buff for buff in self.active_buffs
            if hasattr(buff, 'category') and buff.category == category
        ]
    
    def clear_all_buffs(self):
        """
        清除所有状态
        """
        for buff in self.active_buffs[:]:  # 复制列表，允许遍历时修改
            self.remove_buff(buff)
    
    def clear_debuffs(self):
        """
        清除所有负面状态
        """
        for buff in self.active_buffs[:]:
            if hasattr(buff, 'category') and buff.category == 'debuff':
                self.remove_buff(buff)
    
    def clear_buffs(self):
        """
        清除所有正面状态
        """
        for buff in self.active_buffs[:]:
            if hasattr(buff, 'category') and buff.category == 'buff':
                self.remove_buff(buff)
    
    def update(self, dt: float, speed_mult: float = 1.0, effect_manager=None, dmg_font=None):
        """
        更新所有状态
        
        参数：
        - dt: 帧时间（秒）
        - speed_mult: 速度倍率
        - effect_manager: 特效管理器
        - dmg_font: 伤害数字字体
        """
        for buff in self.active_buffs[:]:  # 复制列表，允许遍历时修改
            if hasattr(buff, 'update'):
                buff.update(dt * speed_mult, effect_manager, dmg_font)
            
            # 检查是否过期
            if hasattr(buff, 'is_expired') and buff.is_expired():
                self.remove_buff(buff)
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        return {
            'active_buffs': [
                buff.to_dict() if hasattr(buff, 'to_dict') else {}
                for buff in self.active_buffs
            ]
        }
    
    def modify_damage_taken(self, damage: float, damage_type: str = "physical") -> float:
        """
        修正受到的伤害
        
        参数：
        - damage: 原始伤害
        - damage_type: 伤害类型 ("physical", "ranged", "melee", "environment")
        
        返回：
        - 修正后的伤害
        """
        result = damage
        for buff in self.active_buffs:
            if hasattr(buff, 'on_damage_taken'):
                result = buff.on_damage_taken(result, damage_type)
        return result
    
    def modify_damage_dealt(self, damage: float) -> float:
        """
        修正造成的伤害
        
        参数：
        - damage: 原始伤害
        
        返回：
        - 修正后的伤害
        """
        result = damage
        for buff in self.active_buffs:
            if hasattr(buff, 'on_damage_dealt'):
                result = buff.on_damage_dealt(result)
        return result
    
    def modify_heal_received(self, heal: float) -> float:
        """
        修正受到的治疗
        
        参数：
        - heal: 原始治疗量
        
        返回：
        - 修正后的治疗量
        """
        result = heal
        for buff in self.active_buffs:
            if hasattr(buff, 'on_heal_received'):
                result = buff.on_heal_received(result)
        return result
