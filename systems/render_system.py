import os
from typing import TYPE_CHECKING, Dict, Tuple
import pygame

from core.system import System
from components import RenderComponent, PhysicsComponent, HealthComponent, ShieldComponent

if TYPE_CHECKING:
    from managers.entity_manager import EntityManager
    from managers.effect_manager import EffectManager


class RenderSystem(System):
    
    def __init__(self, event_bus, entity_manager: 'EntityManager',
                 effect_manager: 'EffectManager', config, base_dir: str):
        super().__init__(event_bus, entity_manager, priority=100)
        self.effect_manager = effect_manager
        self.config = config
        self.base_dir = base_dir
        
        self.image_cache: Dict[str, pygame.Surface] = {}
        self.scaled_image_cache: Dict[int, pygame.Surface] = {}
        
        from utils.resource_path import get_resource_path
        self.image_dir = get_resource_path(getattr(config, 'IMG_DIR', 'assets/image'))
        
        self.hp_bar_width = getattr(config, 'HP_BAR_WIDTH', 100)
        self.hp_bar_height = getattr(config, 'HP_BAR_HEIGHT', 15)
        self.hp_bar_offset_y = getattr(config, 'HP_BAR_OFFSET_Y', 25)
        self._last_scale = None
    
    def load_image(self, image_name: str, size: int = None, scale: float = 1.0) -> pygame.Surface:
        cache_key = f"{image_name}_{size}_{scale}"
        if cache_key in self.image_cache:
            return self.image_cache[cache_key]
        
        path = os.path.join(self.image_dir, image_name + ".png")
        
        try:
            image = pygame.image.load(path).convert_alpha()
            
            if size:
                w, h = image.get_size()
                ratio = size / w
                new_size = (int(w * ratio * scale), int(h * ratio * scale))
                image = pygame.transform.smoothscale(image, new_size)
            
            self.image_cache[cache_key] = image
            return image
        except Exception as e:
            print(f"[RenderSystem] 加载图像失败: {image_name} - {e}")
            placeholder = pygame.Surface((30, 30))
            placeholder.fill((255, 0, 255))
            return placeholder
    
    def update(self, dt: float, speed_mult: float = 1.0):
        entities = self.entity_manager.get_entities_with_component(RenderComponent)
        
        for entity in entities:
            render = entity.get_component(RenderComponent)
            if render and render.image is None and render.image_name:
                render.image = self.load_image(render.image_name, render.size, render.scale)
    
    def render(self, surface: pygame.Surface, scale: float = 1.0):
        entities = self.entity_manager.get_entities_with_component(RenderComponent)
        sorted_entities = sorted(entities, key=lambda e: e.get_component(RenderComponent).layer)
        
        if scale != self._last_scale:
            self.scaled_image_cache.clear()
            self._last_scale = scale
        
        for entity in sorted_entities:
            if not entity.is_active():
                continue
            
            render = entity.get_component(RenderComponent)
            physics = entity.get_component(PhysicsComponent)
            
            if not render or not render.visible or not render.image:
                continue
            
            if physics:
                pos = physics.get_position()
                pos = (pos[0] * scale, pos[1] * scale)
                
                if hasattr(entity, 'dayun_shake_offset'):
                    shake_x, shake_y = entity.dayun_shake_offset
                    pos = (pos[0] + shake_x * scale, pos[1] + shake_y * scale)
                
                img_id = id(render.image)
                if img_id not in self.scaled_image_cache:
                    self.scaled_image_cache[img_id] = pygame.transform.smoothscale(
                        render.image,
                        (int(render.image.get_width() * scale), 
                         int(render.image.get_height() * scale))
                    )
                scaled_image = self.scaled_image_cache[img_id]
                rect = scaled_image.get_rect(center=pos)
                surface.blit(scaled_image, rect)
        
        armors = self.entity_manager.get_entities_with_tag("armor")
        for armor in armors:
            if armor.is_active():
                self._draw_armor_hp_bar(surface, armor, scale)
        
        characters = self.entity_manager.get_entities_with_tag("character")
        for char in characters:
            self._draw_health_bar(surface, char, scale)
        
        self.effect_manager.draw(surface, scale)
    
    def _draw_health_bar(self, surface: pygame.Surface, entity, scale: float = 1.0):
        health = entity.get_component(HealthComponent)
        physics = entity.get_component(PhysicsComponent)
        
        if not health or not physics:
            return
        
        x, y = physics.get_position()
        x, y = x * scale, y * scale
        bar_width = int(self.hp_bar_width * scale)
        bar_height = int(self.hp_bar_height * scale)
        bar_x = x - bar_width // 2
        bar_y = y - physics.radius * scale - int(self.hp_bar_offset_y * scale)
        
        pygame.draw.rect(surface, (50, 50, 50), 
                        (bar_x, bar_y, bar_width, bar_height))
        
        hp_percent = health.get_hp_percent()
        fill_width = int(bar_width * hp_percent)
        color = (0, 255, 0) if hp_percent > 0.3 else (255, 0, 0)
        pygame.draw.rect(surface, color, 
                        (bar_x, bar_y, fill_width, bar_height))
        
        pygame.draw.rect(surface, (255, 255, 255), 
                        (bar_x, bar_y, bar_width, bar_height), max(1, int(1 * scale)))
        
        font_size = max(12, int(12 * scale))
        font = pygame.font.SysFont("Arial", font_size, bold=True)
        hp_text = f"{int(health.current_hp)}/{int(health.max_hp)}"
        text_surf = font.render(hp_text, True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=(bar_x + bar_width // 2, 
                                                bar_y + bar_height // 2))
        surface.blit(text_surf, text_rect)
    
    def _draw_armor_hp_bar(self, surface: pygame.Surface, armor, scale: float = 1.0):
        health = armor.get_component(HealthComponent)
        physics = armor.get_component(PhysicsComponent)
        
        if not health or not physics:
            return
        
        x, y = physics.get_position()
        x, y = x * scale, y * scale
        
        bar_width = int(80 * scale)
        bar_height = int(4 * scale)
        bar_x = x - bar_width // 2
        bar_y = y - int(30 * scale)
        
        pygame.draw.rect(surface, (0, 0, 50), 
                        (bar_x, bar_y, bar_width, bar_height))
        
        hp_percent = health.get_hp_percent()
        fill_width = int(bar_width * hp_percent)
        pygame.draw.rect(surface, (0, 191, 255), 
                        (bar_x, bar_y, fill_width, bar_height))
        
        pygame.draw.rect(surface, (255, 255, 255), 
                        (bar_x, bar_y, bar_width, bar_height), max(1, int(1 * scale)))
    
    def clear_cache(self):
        self.image_cache.clear()
