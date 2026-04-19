from abc import ABC, abstractmethod

class BaseProp(ABC):
    """道具基类"""
    
    def __init__(self, name: str, description: str, rarity: str = "common"):
        self.name = name
        self.description = description
        self.rarity = rarity
        self.owner = None
    
    def set_owner(self, entity):
        self.owner = entity
    
    @abstractmethod
    def on_use(self, target=None):
        pass
    
    @abstractmethod
    def on_pickup(self):
        pass
    
    @abstractmethod
    def on_drop(self):
        pass
    
    def get_description(self) -> str:
        return self.description
