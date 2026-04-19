# buffs/base_buff.py
"""
状态基类 - 所有状态的模板

生命周期：
1. on_apply() - 施加时
2. update() - 每帧
3. on_remove() - 移除时
"""


class BaseBuff:
    """
    状态基类
    
    属性：
    - name: 状态名称
    - buff_type: 状态类型（用于唯一性检查）
    - category: 状态分类 ("buff", "debuff", "neutral")
    - duration: 持续时间（秒）
    - elapsed_time: 已经过时间
    - can_stack: 是否可叠加
    - max_stacks: 最大叠加层数
    - current_stacks: 当前层数
    """
    
    def __init__(self, name: str, duration: float, buff_type: str = "",
                 category: str = "neutral", can_stack: bool = False,
                 max_stacks: int = 1):
        """
        初始化状态
        
        参数：
        - name: 状态名称
        - duration: 持续时间（秒）
        - buff_type: 状态类型
        - category: 状态分类
        - can_stack: 是否可叠加
        - max_stacks: 最大叠加层数
        """
        self.name = name
        self.buff_type = buff_type or name
        self.category = category
        self.duration = duration
        self.elapsed_time = 0.0
        self.can_stack = can_stack
        self.max_stacks = max_stacks
        self.current_stacks = 1
        self.owner = None
    
    def on_apply(self, owner):
        """
        施加时调用
        
        参数：
        - owner: 状态拥有者
        """
        self.owner = owner
    
    def update(self, dt: float, effect_manager=None, dmg_font=None):
        """
        每帧更新
        
        参数：
        - dt: 帧时间（秒）
        - effect_manager: 特效管理器（可选）
        - dmg_font: 伤害数字字体（可选）
        """
        self.elapsed_time += dt
    
    def on_remove(self, owner):
        """
        移除时调用
        
        参数：
        - owner: 状态拥有者
        """
        pass
    
    def is_expired(self) -> bool:
        """
        检查是否过期
        """
        return self.elapsed_time >= self.duration
    
    def refresh(self):
        """
        刷新持续时间
        """
        self.elapsed_time = 0.0
    
    def add_stack(self) -> bool:
        """
        添加层数
        
        返回：
        - 是否成功添加
        """
        if self.can_stack and self.current_stacks < self.max_stacks:
            self.current_stacks += 1
            return True
        return False
    
    def remove_stack(self) -> bool:
        """
        移除层数
        
        返回：
        - 是否还有剩余层数
        """
        if self.current_stacks > 1:
            self.current_stacks -= 1
            return True
        return False
    
    def get_remaining_time(self) -> float:
        """
        获取剩余时间
        """
        return max(0, self.duration - self.elapsed_time)
    
    def get_remaining_percent(self) -> float:
        """
        获取剩余时间百分比
        """
        if self.duration <= 0:
            return 0.0
        return 1.0 - (self.elapsed_time / self.duration)
    
    def on_damage_taken(self, damage: float, damage_type: str = "physical") -> float:
        """
        修正受到的伤害
        
        参数：
        - damage: 原始伤害
        - damage_type: 伤害类型 ("physical", "ranged", "melee", "environment")
        
        返回：
        - 修正后的伤害
        """
        return damage
    
    def on_damage_dealt(self, damage: float) -> float:
        """
        修正造成的伤害
        
        参数：
        - damage: 原始伤害
        
        返回：
        - 修正后的伤害
        """
        return damage
    
    def on_heal_received(self, heal: float) -> float:
        """
        修正受到的治疗
        
        参数：
        - heal: 原始治疗量
        
        返回：
        - 修正后的治疗量
        """
        return heal
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        return {
            'name': self.name,
            'buff_type': self.buff_type,
            'category': self.category,
            'duration': self.duration,
            'elapsed_time': self.elapsed_time,
            'current_stacks': self.current_stacks
        }
