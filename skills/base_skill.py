# skills/base_skill.py
"""
技能基类 - 所有技能的模板

设计原则：
- 技能包含冷却、消耗、触发条件
- 技能通过 trigger 方法触发效果
- 技能可订阅事件实现被动效果
"""


class BaseSkill:
    """
    技能基类
    
    属性：
    - name: 技能名称
    - skill_type: 技能类型 ("active", "passive", "ultimate")
    - cooldown: 冷却时间（毫秒）
    - current_cooldown: 当前冷却
    - last_trigger_time: 上次触发时间
    """
    
    def __init__(self, name: str, skill_type: str = "active", cooldown: float = 0):
        """
        初始化技能
        
        参数：
        - name: 技能名称
        - skill_type: 技能类型
        - cooldown: 冷却时间（毫秒）
        """
        self.name = name
        self.skill_type = skill_type
        self.cooldown = cooldown
        self.current_cooldown = 0
        self.last_trigger_time = 0
    
    def can_trigger(self, owner) -> bool:
        """
        检查是否可以触发
        
        参数：
        - owner: 技能拥有者
        
        返回：
        - 是否可以触发
        """
        import pygame
        now = pygame.time.get_ticks()
        return now - self.last_trigger_time >= self.cooldown
    
    def trigger(self, owner, target, event_bus=None):
        """
        触发技能
        
        参数：
        - owner: 技能拥有者
        - target: 目标
        - event_bus: 事件总线
        """
        import pygame
        self.last_trigger_time = pygame.time.get_ticks()
    
    def update(self, dt: float):
        """
        更新技能状态
        
        参数：
        - dt: 帧时间（秒）
        """
        if self.current_cooldown > 0:
            self.current_cooldown -= dt * 1000  # 转换为毫秒
            self.current_cooldown = max(0, self.current_cooldown)
    
    def get_cooldown_percent(self) -> float:
        """
        获取冷却百分比
        
        返回：
        - 0.0 ~ 1.0
        """
        if self.cooldown <= 0:
            return 0.0
        return self.current_cooldown / self.cooldown
    
    def is_ready(self) -> bool:
        """
        检查是否就绪
        """
        return self.current_cooldown <= 0
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        return {
            'name': self.name,
            'skill_type': self.skill_type,
            'cooldown': self.cooldown
        }
