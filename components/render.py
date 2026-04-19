# components/render.py
"""
渲染组件 - 管理实体的视觉表现

包含：
- 图像资源
- 图像尺寸
- 动画状态
- 可见性
"""

from typing import Optional, Tuple

from core.component import Component


class RenderComponent(Component):
    """
    渲染组件
    
    属性：
    - image_name: 图像资源名称
    - image: pygame.Surface 对象（由渲染系统加载）
    - size: 图像尺寸（宽度）
    - scale: 缩放倍率
    - visible: 是否可见
    - layer: 渲染层级（数字越大越靠上）
    - rotation: 旋转角度
    - alpha: 透明度 (0-255)
    """
    
    def __init__(self, image_name: str = "", size: int = 80, scale: float = 1.0,
                 visible: bool = True, layer: int = 0):
        """
        初始化渲染组件
        
        参数：
        - image_name: 图像资源名称（不含扩展名）
        - size: 图像尺寸（宽度，像素）
        - scale: 缩放倍率
        - visible: 是否可见
        - layer: 渲染层级
        """
        super().__init__()
        self.image_name = image_name
        self.image = None  # 由渲染系统加载
        self.size = size
        self.scale = scale
        self.visible = visible
        self.layer = layer
        self.rotation = 0.0
        self.alpha = 255
        
        # 动画相关
        self.animation_name = ""
        self.animation_frame = 0
        self.animation_timer = 0.0
    
    def set_image(self, image):
        """
        设置图像（由渲染系统调用）
        """
        self.image = image
    
    def get_rect(self) -> Optional[Tuple[int, int, int, int]]:
        """
        获取图像矩形
        
        返回：
        - (x, y, width, height) 或 None
        """
        if self.image:
            return self.image.get_rect()
        return None
    
    def set_visible(self, visible: bool):
        """
        设置可见性
        """
        self.visible = visible
    
    def set_alpha(self, alpha: int):
        """
        设置透明度
        
        参数：
        - alpha: 透明度 (0-255)
        """
        self.alpha = max(0, min(255, alpha))
        if self.image:
            self.image.set_alpha(self.alpha)
    
    def set_rotation(self, angle: float):
        """
        设置旋转角度
        
        参数：
        - angle: 角度（度）
        """
        self.rotation = angle
    
    def to_dict(self) -> dict:
        """
        序列化为字典
        """
        return {
            'image_name': self.image_name,
            'size': self.size,
            'scale': self.scale,
            'visible': self.visible,
            'layer': self.layer,
            'rotation': self.rotation,
            'alpha': self.alpha
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """
        从字典反序列化
        """
        comp = cls(
            image_name=data.get('image_name', ''),
            size=data.get('size', 80),
            scale=data.get('scale', 1.0),
            visible=data.get('visible', True),
            layer=data.get('layer', 0)
        )
        comp.rotation = data.get('rotation', 0.0)
        comp.alpha = data.get('alpha', 255)
        return comp
