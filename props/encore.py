from .base_prop import BaseProp
import pygame
import random

class CompetitorPistol(BaseProp):
    """竞争者手枪 - 拾取后自动射击的道具"""
    
    def __init__(self):
        super().__init__(
            name="竞争者手枪",
            description="拾取后跟随角色，每2秒发射子弹造成200远程伤害，持续5秒",
            rarity="rare"
        )
        self.duration = 5.0
        self.fire_interval = 2.0
        self.bullet_speed = 10
        self.bullet_damage = 200
    
    def on_use(self, target=None):
        return True
    
    def on_pickup(self):
        pass
    
    def on_drop(self):
        pass
    
    def get_description(self) -> str:
        return f"拾取后每{self.fire_interval}秒发射子弹，造成{self.bullet_damage}远程伤害，持续{self.duration}秒"
