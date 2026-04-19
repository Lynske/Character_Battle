# components/physics.py
"""
物理组件 - 管理实体的位置、速度和碰撞

包含：
- 位置 (x, y)
- 速度向量 (vx, vy)
- 移动速度
- 质量（影响碰撞）
- 碰撞半径
"""

import math
import random
from typing import Tuple, Optional

from core.component import Component


class PhysicsComponent(Component):
    """
    物理组件
    
    属性：
    - x, y: 位置坐标
    - vx, vy: 速度向量
    - speed: 移动速度标量
    - mass: 质量（影响碰撞反弹）
    - radius: 碰撞半径
    - is_static: 是否静态（不移动）
    """
    
    def __init__(self, pos: Tuple[float, float], speed: float = 3.0, 
                 mass: float = 1.0, radius: float = 20.0):
        """
        初始化物理组件
        
        参数：
        - pos: 初始位置 (x, y)
        - speed: 移动速度（默认3）
        - mass: 质量（默认1）
        - radius: 碰撞半径（默认20）
        """
        super().__init__()
        self.x, self.y = pos
        self.speed = speed
        self.mass = mass
        self.radius = radius
        self.is_static = False
        
        # 初始化随机速度方向
        angle = random.uniform(0, 2 * math.pi)
        self.vx = math.cos(angle) * self.speed
        self.vy = math.sin(angle) * self.speed
    
    def set_position(self, x: float, y: float):
        """
        设置位置
        """
        self.x = x
        self.y = y
    
    def get_position(self) -> Tuple[float, float]:
        """
        获取位置
        """
        return (self.x, self.y)
    
    def set_velocity(self, vx: float, vy: float):
        """
        设置速度向量
        
        注意：会自动归一化以保持 speed 不变
        """
        dist = math.hypot(vx, vy)
        if dist > 0:
            self.vx = (vx / dist) * self.speed
            self.vy = (vy / dist) * self.speed
        else:
            self.vx = 0
            self.vy = 0
    
    def set_velocity_raw(self, vx: float, vy: float):
        """
        设置速度向量（不归一化）
        """
        self.vx = vx
        self.vy = vy
    
    def get_velocity(self) -> Tuple[float, float]:
        """
        获取速度向量
        """
        return (self.vx, self.vy)
    
    def get_velocity_angle(self) -> float:
        """
        获取速度方向角度（弧度）
        """
        return math.atan2(self.vy, self.vx)
    
    def reverse_velocity(self):
        """
        反转速度方向
        """
        self.vx = -self.vx
        self.vy = -self.vy
    
    def reverse_velocity_x(self):
        """
        反转X方向速度
        """
        self.vx = -self.vx
    
    def reverse_velocity_y(self):
        """
        反转Y方向速度
        """
        self.vy = -self.vy
    
    def set_speed(self, new_speed: float):
        """
        设置移动速度并同步更新速度向量
        
        参数：
        - new_speed: 新的移动速度
        """
        old_speed = self.speed
        self.speed = new_speed
        if old_speed > 0:
            ratio = new_speed / old_speed
            self.vx *= ratio
            self.vy *= ratio
    
    def add_random_angle_offset(self, max_offset: float):
        """
        添加随机角度偏移
        
        参数：
        - max_offset: 最大偏移角度（弧度）
        """
        offset = random.uniform(-max_offset, max_offset)
        current_angle = self.get_velocity_angle()
        new_angle = current_angle + offset
        self.vx = math.cos(new_angle) * self.speed
        self.vy = math.sin(new_angle) * self.speed
    
    def move(self, dt: float, speed_mult: float = 1.0):
        """
        根据速度移动
        
        参数：
        - dt: 帧时间（秒）
        - speed_mult: 速度倍率
        """
        if self.is_static:
            return
        
        self.x += self.vx * speed_mult
        self.y += self.vy * speed_mult
    
    def distance_to(self, other: 'PhysicsComponent') -> float:
        """
        计算与另一个物理组件的距离
        
        参数：
        - other: 另一个物理组件
        
        返回：
        - 距离
        """
        return math.hypot(self.x - other.x, self.y - other.y)
    
    def is_colliding_with(self, other: 'PhysicsComponent') -> bool:
        """
        检测是否与另一个物理组件碰撞
        
        参数：
        - other: 另一个物理组件
        
        返回：
        - 是否碰撞
        """
        dist = self.distance_to(other)
        return dist < (self.radius + other.radius)
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        return {
            'x': self.x,
            'y': self.y,
            'vx': self.vx,
            'vy': self.vy,
            'speed': self.speed,
            'mass': self.mass,
            'radius': self.radius,
            'is_static': self.is_static
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """
        从字典反序列化
        """
        comp = cls(
            pos=(data.get('x', 0), data.get('y', 0)),
            speed=data.get('speed', 3.0),
            mass=data.get('mass', 1.0),
            radius=data.get('radius', 20.0)
        )
        comp.vx = data.get('vx', comp.vx)
        comp.vy = data.get('vy', comp.vy)
        comp.is_static = data.get('is_static', False)
        return comp
