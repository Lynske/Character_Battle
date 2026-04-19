# components/skill_container.py
"""
技能容器组件 - 管理实体的所有技能

包含：
- 技能列表
- 技能冷却管理
- 技能触发
"""

from typing import List, Dict, Optional, Callable

from core.component import Component


class SkillContainerComponent(Component):
    """
    技能容器组件
    
    属性：
    - skills: 技能列表
    - skill_slots: 技能槽位字典（按键名索引）
    - passive_skills: 被动技能列表
    - active_skills: 主动技能列表
    """
    
    def __init__(self, skills: Optional[List] = None):
        """
        初始化技能容器组件
        
        参数：
        - skills: 初始技能列表
        """
        super().__init__()
        self.skills: List = skills or []
        self.skill_slots: Dict[str, any] = {}  # {技能名: 技能实例}
        
        self.passive_skills: List = []  # 被动技能
        self.active_skills: List = []   # 主动技能
        
        # 初始化分类
        for skill in self.skills:
            self._classify_skill(skill)
    
    def _classify_skill(self, skill):
        """
        分类技能
        """
        skill_name = skill.name if hasattr(skill, 'name') else str(skill)
        self.skill_slots[skill_name] = skill
        
        if hasattr(skill, 'skill_type'):
            if skill.skill_type == 'passive':
                self.passive_skills.append(skill)
            else:
                self.active_skills.append(skill)
        else:
            self.active_skills.append(skill)
    
    def add_skill(self, skill) -> bool:
        """
        添加技能
        
        参数：
        - skill: 技能实例
        
        返回：
        - 是否成功添加
        """
        skill_name = skill.name if hasattr(skill, 'name') else str(skill)
        
        if skill_name in self.skill_slots:
            return False
        
        self.skills.append(skill)
        self._classify_skill(skill)
        return True
    
    def remove_skill(self, skill_name: str) -> bool:
        """
        移除技能
        
        参数：
        - skill_name: 技能名称
        
        返回：
        - 是否成功移除
        """
        if skill_name not in self.skill_slots:
            return False
        
        skill = self.skill_slots[skill_name]
        del self.skill_slots[skill_name]
        
        if skill in self.skills:
            self.skills.remove(skill)
        if skill in self.passive_skills:
            self.passive_skills.remove(skill)
        if skill in self.active_skills:
            self.active_skills.remove(skill)
        
        return True
    
    def get_skill(self, skill_name: str):
        """
        获取技能
        """
        return self.skill_slots.get(skill_name)
    
    def has_skill(self, skill_name: str) -> bool:
        """
        检查是否有技能
        """
        return skill_name in self.skill_slots
    
    def get_ready_skills(self) -> List:
        """
        获取所有就绪的技能
        
        返回：
        - 就绪技能列表
        """
        ready = []
        for skill in self.active_skills:
            if hasattr(skill, 'can_trigger') and skill.can_trigger(self.owner):
                ready.append(skill)
        return ready
    
    def trigger_skill(self, skill_name: str, target=None, event_bus=None) -> bool:
        """
        触发技能
        
        参数：
        - skill_name: 技能名称
        - target: 目标
        - event_bus: 事件总线
        
        返回：
        - 是否成功触发
        """
        skill = self.get_skill(skill_name)
        if skill is None:
            return False
        
        if hasattr(skill, 'can_trigger') and not skill.can_trigger(self.owner):
            return False
        
        if hasattr(skill, 'trigger'):
            skill.trigger(self.owner, target, event_bus)
            return True
        
        return False
    
    def update(self, dt: float, speed_mult: float = 1.0):
        """
        更新所有技能冷却
        
        参数：
        - dt: 帧时间（秒）
        - speed_mult: 速度倍率
        """
        for skill in self.skills:
            if hasattr(skill, 'update'):
                skill.update(dt * speed_mult)
    
    def check_passives(self, event_bus):
        """
        检查被动技能触发条件
        
        参数：
        - event_bus: 事件总线
        """
        for skill in self.passive_skills:
            if hasattr(skill, 'check_and_trigger'):
                skill.check_and_trigger(self.owner, event_bus)
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        return {
            'skills': [
                skill.to_dict() if hasattr(skill, 'to_dict') else {}
                for skill in self.skills
            ]
        }
