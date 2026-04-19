from abc import ABC, abstractmethod

class BaseRelic(ABC):
    """遗物基类"""
    
    def __init__(self, name: str, description: str, rarity: str = "common"):
        self.name = name
        self.description = description
        self.rarity = rarity
        self.owner = None
    
    def set_owner(self, entity):
        self.owner = entity
    
    @abstractmethod
    def on_equip(self):
        pass
    
    @abstractmethod
    def on_unequip(self):
        pass
    
    @abstractmethod
    def on_battle_start(self):
        pass
    
    @abstractmethod
    def on_battle_end(self):
        pass
    
    def get_description(self) -> str:
        return self.description
