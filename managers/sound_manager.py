# managers/sound_manager.py
"""
音效管理器 - 统一管理音效播放

职责：
- 加载音效
- 播放音效
- 音量控制
- 音效缓存
"""

import os
import pygame
from typing import Dict, Optional


class SoundManager:
    """
    音效管理器
    
    属性：
    - sounds: 音效缓存字典
    - volumes: 音量配置字典
    - master_volume: 主音量
    - enabled: 是否启用音效
    """
    
    def __init__(self, base_dir: str, sound_dir: str = "assets/sound"):
        """
        初始化音效管理器
        
        参数：
        - base_dir: 项目根目录
        - sound_dir: 音效目录相对路径
        """
        self.base_dir = base_dir
        self.sound_dir = os.path.join(base_dir, sound_dir)
        self.sounds: Dict[str, pygame.mixer.Sound] = {}
        self.volumes: Dict[str, float] = {}
        self.master_volume = 1.0
        self.enabled = True
        
        # 初始化混音器
        if not pygame.mixer.get_init():
            pygame.mixer.init()
    
    def load_sound(self, sound_name: str, volume: float = 0.5) -> bool:
        """
        加载音效
        
        参数：
        - sound_name: 音效文件名（不含扩展名）
        - volume: 音量 (0.0-1.0)
        
        返回：
        - 是否成功加载
        """
        # 尝试多种扩展名
        extensions = ['.mp3', '.wav', '.ogg']
        
        for ext in extensions:
            path = os.path.join(self.sound_dir, sound_name + ext)
            if os.path.exists(path):
                try:
                    sound = pygame.mixer.Sound(path)
                    sound.set_volume(volume * self.master_volume)
                    self.sounds[sound_name] = sound
                    self.volumes[sound_name] = volume
                    return True
                except Exception as e:
                    print(f"[SoundManager] 加载音效失败: {sound_name} - {e}")
        
        print(f"[SoundManager] 音效文件不存在: {sound_name}")
        return False
    
    def play(self, sound_name: str, volume: Optional[float] = None) -> bool:
        """
        播放音效
        
        参数：
        - sound_name: 音效名称
        - volume: 音量（可选，不指定则使用默认）
        
        返回：
        - 是否成功播放
        """
        if not self.enabled:
            return False
        
        # 如果未加载，尝试加载
        if sound_name not in self.sounds:
            if not self.load_sound(sound_name, volume or 0.5):
                return False
        
        try:
            sound = self.sounds[sound_name]
            if volume is not None:
                sound.set_volume(volume * self.master_volume)
            sound.play()
            return True
        except Exception as e:
            print(f"[SoundManager] 播放音效失败: {sound_name} - {e}")
            return False
    
    def play_path(self, path: str, volume: Optional[float] = None, loops: int = 0) -> bool:
        if not self.enabled:
            return False
        
        from utils.resource_path import get_resource_path
        full_path = get_resource_path(path)
        
        if not os.path.exists(full_path):
            base_path = os.path.splitext(full_path)[0]
            for ext in ['.wav', '.ogg', '.mp3']:
                alt_path = base_path + ext
                if os.path.exists(alt_path):
                    full_path = alt_path
                    break
            else:
                print(f"[SoundManager] 音效文件不存在: {full_path}")
                return False
        
        try:
            if path not in self.sounds:
                self.sounds[path] = pygame.mixer.Sound(full_path)
                self.volumes[path] = 0.5
            
            sound = self.sounds[path]
            vol = volume if volume is not None else self.volumes.get(path, 0.5)
            sound.set_volume(vol * self.master_volume)
            sound.play(loops=loops)
            return True
        except Exception as e:
            print(f"[SoundManager] 播放音效失败: {path} - {e}")
            return False
    
    def stop_path(self, path: str) -> bool:
        """
        停止指定音效
        
        参数：
        - path: 音效路径
        
        返回：
        - 是否成功停止
        """
        if path in self.sounds:
            try:
                self.sounds[path].stop()
                return True
            except Exception as e:
                print(f"[SoundManager] 停止音效失败: {path} - {e}")
                return False
        return False
    
    def set_volume(self, sound_name: str, volume: float):
        """
        设置音效音量
        
        参数：
        - sound_name: 音效名称
        - volume: 音量 (0.0-1.0)
        """
        if sound_name in self.sounds:
            self.sounds[sound_name].set_volume(volume * self.master_volume)
            self.volumes[sound_name] = volume
    
    def set_master_volume(self, volume: float):
        """
        设置主音量
        
        参数：
        - volume: 音量 (0.0-1.0)
        """
        self.master_volume = max(0.0, min(1.0, volume))
        
        # 更新所有已加载音效的音量
        for sound_name, sound in self.sounds.items():
            base_volume = self.volumes.get(sound_name, 0.5)
            sound.set_volume(base_volume * self.master_volume)
    
    def stop_all(self):
        """
        停止所有音效
        """
        pygame.mixer.stop()
    
    def fadeout_all(self, duration_ms: int = 1000):
        """
        淡出所有音效
        
        参数：
        - duration_ms: 淡出时间（毫秒）
        """
        pygame.mixer.fadeout(duration_ms)
    
    def pause_all(self):
        """
        暂停所有音效
        """
        pygame.mixer.pause()
    
    def resume_all(self):
        """
        恢复所有音效
        """
        pygame.mixer.unpause()
    
    def enable(self):
        """
        启用音效
        """
        self.enabled = True
    
    def disable(self):
        """
        禁用音效
        """
        self.enabled = False
    
    def preload_sounds(self, sound_configs: Dict[str, float]):
        """
        预加载音效
        
        参数：
        - sound_configs: 音效配置字典 {音效名: 音量}
        """
        for sound_name, volume in sound_configs.items():
            self.load_sound(sound_name, volume)
    
    def clear_cache(self):
        """
        清空音效缓存
        """
        self.sounds.clear()
