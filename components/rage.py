# components/rage.py
"""
怒气组件 - 管理实体的怒气值和挡位触发

包含：
- 当前怒气值
- 最大怒气值
- 挡位阈值
- 挡位触发回调
"""

from typing import List, Dict, Callable, Optional, Set

from core.component import Component


class RageComponent(Component):
    """
    怒气组件
    
    属性：
    - current_rage: 当前怒气值
    - max_rage: 最大怒气值
    - thresholds: 挡位阈值列表（如 [50, 100] 表示50触发小招，100触发大招）
    - on_threshold_callbacks: 挡位触发回调字典
    - triggered_thresholds: 已触发的挡位集合
    - decay_rate: 怒气衰减速率（每秒）
    """
    
    def __init__(self, max_rage: float = 100, thresholds: Optional[List[float]] = None,
                 decay_rate: float = 0):
        """
        初始化怒气组件
        
        参数：
        - max_rage: 最大怒气值（默认100）
        - thresholds: 挡位阈值列表（默认 [50, 100]）
        - decay_rate: 怒气衰减速率（每秒，默认0不衰减）
        """
        super().__init__()
        self.current_rage = 0.0
        self.max_rage = max_rage
        self.thresholds = thresholds or [50.0, 100.0]
        self.decay_rate = decay_rate
        
        # 挡位回调：{阈值: 回调函数}
        self.on_threshold_callbacks: Dict[float, Callable] = {}
        
        # 已触发的挡位（防止重复触发）
        self.triggered_thresholds: Set[float] = set()
    
    def add_rage(self, amount: float) -> List[float]:
        """
        增加怒气
        
        参数：
        - amount: 增加量
        
        返回：
        - 触发的挡位列表
        """
        old_rage = self.current_rage
        self.current_rage = min(self.max_rage, self.current_rage + amount)
        
        # 检查是否触发挡位
        triggered = []
        for threshold in self.thresholds:
            if old_rage < threshold <= self.current_rage:
                if threshold not in self.triggered_thresholds:
                    triggered.append(threshold)
                    self.triggered_thresholds.add(threshold)
        
        return triggered
    
    def consume_rage(self, amount: float) -> bool:
        """
        消耗怒气
        
        参数：
        - amount: 消耗量
        
        返回：
        - 是否成功消耗
        """
        if self.current_rage >= amount:
            self.current_rage -= amount
            return True
        return False
    
    def consume_threshold(self, threshold: float) -> bool:
        """
        消耗指定挡位的怒气
        
        参数：
        - threshold: 挡位阈值
        
        返回：
        - 是否成功消耗
        """
        if threshold in self.triggered_thresholds:
            self.current_rage -= threshold
            self.triggered_thresholds.discard(threshold)
            self.current_rage = max(0, self.current_rage)
            return True
        return False
    
    def reset_rage(self):
        """
        重置怒气（清空并清除所有触发状态）
        """
        self.current_rage = 0.0
        self.triggered_thresholds.clear()
    
    def set_threshold_callback(self, threshold: float, callback: Callable):
        """
        设置挡位触发回调
        
        参数：
        - threshold: 挡位阈值
        - callback: 回调函数，接收 owner 作为参数
        """
        self.on_threshold_callbacks[threshold] = callback
    
    def get_highest_triggered_threshold(self) -> Optional[float]:
        """
        获取最高已触发挡位
        
        返回：
        - 最高挡位阈值，无则返回 None
        """
        if not self.triggered_thresholds:
            return None
        return max(self.triggered_thresholds)
    
    def is_threshold_triggered(self, threshold: float) -> bool:
        """
        检查挡位是否已触发
        """
        return threshold in self.triggered_thresholds
    
    def get_rage_percent(self) -> float:
        """
        获取怒气百分比
        """
        if self.max_rage <= 0:
            return 0.0
        return self.current_rage / self.max_rage
    
    def update_decay(self, dt: float):
        """
        更新怒气衰减
        
        参数：
        - dt: 帧时间（秒）
        """
        if self.decay_rate > 0:
            self.current_rage = max(0, self.current_rage - self.decay_rate * dt)
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        return {
            'current_rage': self.current_rage,
            'max_rage': self.max_rage,
            'thresholds': self.thresholds,
            'triggered_thresholds': list(self.triggered_thresholds),
            'decay_rate': self.decay_rate
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """
        从字典反序列化
        """
        comp = cls(
            max_rage=data.get('max_rage', 100),
            thresholds=data.get('thresholds', [50.0, 100.0]),
            decay_rate=data.get('decay_rate', 0)
        )
        comp.current_rage = data.get('current_rage', 0)
        comp.triggered_thresholds = set(data.get('triggered_thresholds', []))
        return comp
