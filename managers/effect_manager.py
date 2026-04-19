# managers/effect_manager.py
"""
特效管理器 - 管理视觉特效

职责：
- 伤害数字
- 粒子效果
- 动画效果
"""

from typing import List, Tuple, Optional, Dict
import pygame
import math


class DamageNumber:
    """
    伤害数字特效
    
    属性：
    - x, y: 位置
    - amount: 数值
    - color: 颜色
    - alpha: 透明度
    - y_speed: Y方向速度
    """
    
    def __init__(self, pos: Tuple[float, float], amount: float, 
                 font: pygame.font.Font, color: Tuple[int, int, int] = (255, 255, 0)):
        """
        初始化伤害数字
        
        参数：
        - pos: 位置
        - amount: 数值
        - font: 字体
        - color: 颜色（默认黄色）
        """
        self.x, self.y = pos
        self.amount = amount
        self.color = color
        self.y_speed = -2
        self.alpha = 255
        
        display_text = str(int(amount))
        
        self.image = font.render(display_text, True, color).convert_alpha()
        self.rect = self.image.get_rect(center=pos)
    
    def update(self, speed_mult: float = 1.0):
        """
        更新位置和透明度
        
        参数：
        - speed_mult: 速度倍率
        """
        self.y += self.y_speed * speed_mult
        self.rect.centery = self.y
        
        self.alpha -= 5
        if self.alpha > 0:
            self.image.set_alpha(self.alpha)
    
    def is_alive(self) -> bool:
        """检查是否存活"""
        return self.alpha > 0
    
    def draw(self, surface: pygame.Surface):
        """绘制"""
        if self.alpha > 0:
            surface.blit(self.image, self.rect)


class ShieldDamageNumber(DamageNumber):
    """
    护盾伤害数字（蓝色）
    """
    
    def __init__(self, pos: Tuple[float, float], amount: float, 
                 font: pygame.font.Font):
        """
        初始化护盾伤害数字
        
        参数：
        - pos: 位置
        - amount: 数值
        - font: 字体
        """
        # 蓝色
        super().__init__(pos, -abs(amount), font, (0, 191, 255))


class HealNumber(DamageNumber):
    """
    治疗数字（绿色）
    """
    
    def __init__(self, pos: Tuple[float, float], amount: float, 
                 font: pygame.font.Font):
        """
        初始化治疗数字
        
        参数：
        - pos: 位置
        - amount: 数值
        - font: 字体
        """
        self.x, self.y = pos
        self.amount = abs(amount)
        self.color = (0, 255, 0)
        self.y_speed = -2
        self.alpha = 255
        
        display_text = f"+{int(self.amount)}"
        
        self.image = font.render(display_text, True, self.color).convert_alpha()
        self.rect = self.image.get_rect(center=pos)


class BurnDamageNumber(DamageNumber):
    """
    燃烧伤害数字（红色）
    """
    
    def __init__(self, pos: Tuple[float, float], amount: float, 
                 font: pygame.font.Font):
        """
        初始化燃烧伤害数字
        
        参数：
        - pos: 位置
        - amount: 数值
        - font: 字体
        """
        super().__init__(pos, -abs(amount), font, (255, 50, 50))


class DespairDamageNumber(DamageNumber):
    """
    绝望伤害数字（紫色）
    """
    
    def __init__(self, pos: Tuple[float, float], amount: float, 
                 font: pygame.font.Font):
        """
        初始化绝望伤害数字
        
        参数：
        - pos: 位置
        - amount: 数值
        - font: 字体
        """
        super().__init__(pos, -abs(amount), font, (180, 50, 255))


class EffectManager:
    """
    特效管理器
    
    属性：
    - damage_numbers: 伤害数字列表
    - particles: 粒子列表
    """
    
    def __init__(self):
        """
        初始化特效管理器
        """
        self.damage_numbers: List[DamageNumber] = []
        self.particles: List = []
        self._scaled_image_cache: Dict[int, pygame.Surface] = {}
        self._last_scale: float = None
    
    def add_damage_number(self, pos: Tuple[float, float], amount: float,
                          font: pygame.font.Font, color: Tuple[int, int, int] = (255, 255, 0)):
        """
        添加伤害数字
        
        参数：
        - pos: 位置
        - amount: 数值
        - font: 字体
        - color: 颜色
        """
        self.damage_numbers.append(DamageNumber(pos, amount, font, color))
    
    def add_shield_damage_number(self, pos: Tuple[float, float], amount: float,
                                  font: pygame.font.Font):
        """
        添加护盾伤害数字（蓝色）
        """
        self.damage_numbers.append(ShieldDamageNumber(pos, amount, font))
    
    def add_heal_number(self, pos: Tuple[float, float], amount: float,
                        font: pygame.font.Font):
        """
        添加治疗数字（绿色）
        """
        self.damage_numbers.append(HealNumber(pos, amount, font))
    
    def add_burn_damage_number(self, pos: Tuple[float, float], amount: float,
                               font: pygame.font.Font):
        """
        添加燃烧伤害数字（红色）
        """
        self.damage_numbers.append(BurnDamageNumber(pos, amount, font))
    
    def add_despair_damage_number(self, pos: Tuple[float, float], amount: float,
                                  font: pygame.font.Font):
        """
        添加绝望伤害数字（紫色）
        """
        self.damage_numbers.append(DespairDamageNumber(pos, amount, font))
    
    def update(self, speed_mult: float = 1.0):
        """
        更新所有特效
        
        参数：
        - speed_mult: 速度倍率
        """
        # 更新伤害数字
        for dmg_num in self.damage_numbers[:]:
            dmg_num.update(speed_mult)
            if not dmg_num.is_alive():
                self.damage_numbers.remove(dmg_num)
        
        # 更新粒子
        for particle in self.particles[:]:
            if hasattr(particle, 'update'):
                particle.update(speed_mult)
            if hasattr(particle, 'is_alive') and not particle.is_alive():
                self.particles.remove(particle)
    
    def draw(self, surface: pygame.Surface, scale: float = 1.0):
        """
        绘制所有特效
        
        参数：
        - surface: 绘制目标
        - scale: 缩放倍率
        """
        if scale != self._last_scale:
            self._scaled_image_cache.clear()
            self._last_scale = scale
        
        for dmg_num in self.damage_numbers:
            scaled_x = dmg_num.x * scale
            scaled_y = dmg_num.y * scale
            img_id = id(dmg_num.image)
            if img_id not in self._scaled_image_cache:
                self._scaled_image_cache[img_id] = pygame.transform.smoothscale(
                    dmg_num.image,
                    (int(dmg_num.image.get_width() * scale),
                     int(dmg_num.image.get_height() * scale))
                )
            scaled_image = self._scaled_image_cache[img_id]
            scaled_rect = scaled_image.get_rect(center=(scaled_x, scaled_y))
            scaled_image.set_alpha(dmg_num.alpha)
            surface.blit(scaled_image, scaled_rect)
        
        for particle in self.particles:
            if hasattr(particle, 'draw'):
                particle.draw(surface)
    
    def clear(self):
        """
        清空所有特效
        """
        self.damage_numbers.clear()
        self.particles.clear()
