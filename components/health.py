# components/health.py
"""
生命值组件 - 管理实体的生命值

包含：
- 当前血量
- 最大血量
- 生命恢复速率
- 无敌状态
"""

from core.component import Component


class HealthComponent(Component):
    """
    生命值组件
    
    属性：
    - current_hp: 当前血量
    - max_hp: 最大血量
    - regen_rate: 生命恢复速率（每秒）
    - is_invincible: 是否无敌
    - invincible_duration: 无敌持续时间
    """
    
    def __init__(self, max_hp: float, regen_rate: float = 0):
        """
        初始化生命值组件
        
        参数：
        - max_hp: 最大血量
        - regen_rate: 生命恢复速率（每秒恢复量，默认0）
        """
        super().__init__()
        self.current_hp = max_hp
        self.max_hp = max_hp
        self.regen_rate = regen_rate
        self.is_invincible = False
        self.invincible_duration = 0.0
        self._invincible_timer = 0.0
    
    def take_damage(self, amount: float) -> float:
        """
        受到伤害
        
        参数：
        - amount: 伤害量
        
        返回：
        - 实际受到的伤害（考虑无敌状态）
        """
        if self.is_invincible:
            return 0.0
        
        actual_damage = min(amount, self.current_hp)
        self.current_hp -= actual_damage
        self.current_hp = max(0, self.current_hp)
        return actual_damage
    
    def heal(self, amount: float) -> float:
        """
        恢复生命
        
        参数：
        - amount: 恢复量
        
        返回：
        - 实际恢复量
        """
        old_hp = self.current_hp
        self.current_hp = min(self.max_hp, self.current_hp + amount)
        return self.current_hp - old_hp
    
    def is_dead(self) -> bool:
        """
        检查是否死亡
        """
        return self.current_hp <= 0
    
    def is_alive(self) -> bool:
        """
        检查是否存活
        """
        return self.current_hp > 0
    
    def get_hp_percent(self) -> float:
        """
        获取血量百分比
        
        返回：
        - 0.0 ~ 1.0
        """
        if self.max_hp <= 0:
            return 0.0
        return self.current_hp / self.max_hp
    
    def set_invincible(self, duration: float):
        """
        设置无敌状态
        
        参数：
        - duration: 无敌持续时间（秒）
        """
        self.is_invincible = True
        self.invincible_duration = duration
        self._invincible_timer = 0.0
    
    def update_invincible(self, dt: float):
        """
        更新无敌状态
        
        参数：
        - dt: 帧时间（秒）
        """
        if self.is_invincible:
            self._invincible_timer += dt
            if self._invincible_timer >= self.invincible_duration:
                self.is_invincible = False
                self._invincible_timer = 0.0
    
    def update_regen(self, dt: float):
        """
        更新生命恢复
        
        参数：
        - dt: 帧时间（秒）
        """
        if self.regen_rate > 0 and self.is_alive():
            self.heal(self.regen_rate * dt)
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        return {
            'current_hp': self.current_hp,
            'max_hp': self.max_hp,
            'regen_rate': self.regen_rate,
            'is_invincible': self.is_invincible
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """
        从字典反序列化
        """
        comp = cls(data.get('max_hp', 100), data.get('regen_rate', 0))
        comp.current_hp = data.get('current_hp', comp.max_hp)
        comp.is_invincible = data.get('is_invincible', False)
        return comp
