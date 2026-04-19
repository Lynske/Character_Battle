# main.py - 重构版
"""
Character_Brawl - 人物大乱斗

使用 ECS 架构重构，支持：
- 组件化设计
- 事件驱动
- 系统分离
- 易于扩展
"""

import pygame
import sys
import os
import math

# ==============================================
# 【路径设置】（必须在最前面）
# ==============================================
if getattr(sys, 'frozen', False):
    base_path = os.path.abspath(os.getcwd())
    launcher_path = os.path.join(base_path, ".launcher")
    if os.path.exists(launcher_path):
        sys.path.append(launcher_path)
        os.add_dll_directory(launcher_path) if hasattr(os, 'add_dll_directory') else None
        os.environ['PATH'] = launcher_path + os.pathsep + os.environ['PATH']

# ==============================================
# 【导入模块】
# ==============================================
import config

from core import EventBus, DeathEvent
from managers import EntityManager, EffectManager, SoundManager
from systems import (
    PhysicsSystem, CombatSystem, ProjectileSystem,
    BuffSystem, SkillSystem, RenderSystem, PropSystem
)
from characters import CHARACTER_REGISTRY, CHARACTER_INFO, dayun_update, dayun_render_indicator, nailong_update, nailong_render_indicator
from entities import create_projectile
from components import PhysicsComponent, HealthComponent, BuffContainerComponent, RenderComponent
from buffs import BurnBuff


# ==============================================
# 【UI 渲染工具】
# ==============================================

SKILL_DESCRIPTIONS = {
    "扔酒瓶": "投掷酒瓶攻击敌人，造成远程伤害65",
    "挥剑": "碰撞时造成近战伤害150",
    "遇强则强": "敌方最大生命值大于己方时，获得【强化100%】和【生机100%】",
    "三种配菜": "随机投掷培根50/番茄20/草莓20，连发3样食材",
    "合成大披萨": "在同一轮攻击时3种食材各发射一次后，投掷大披萨造成555伤害",
    "黄金十字架": "发射十字架子弹，伤害8，击中敌人后恢复3点生命",
    "神圣十字架": """
    生命值低于100时召唤【神圣十字架】，
    远程伤害：
        子弹打中护盾：护盾【承伤100%】
        子弹打中牧师（护盾存在）：牧师【减伤50%】，护盾【承伤200%】
    近战伤害：
        牧师获得【减伤100%】，护盾【承伤100%】
    """,
    "大运冲击": "蓄力6秒后冲撞，造成999点近战伤害",
    "刹车片": "致命伤只让敌人剩1血，每敌人触发一次",
    "为了生活": "冲撞时获得【特殊脆弱】：【远程脆弱1000%】，【近战脆弱400%】",
    "大运停车": "非冲撞时获得【虚弱100%】，【伤害减少100%】",
    "捧腹大笑": "随机在地图生成红色受击框，显示红色受击框2秒后进入大笑形态，在大笑形态时如果敌人处于受击框内，则赋予范围内敌人一层【死亡标记1】，敌人处于【死亡标记3】时，敌人1秒后被清空生命值",
    "一点也不好笑": "切换为愤怒形态，移动速度+4，获得【治愈100】",   
    "不好笑": "血量低于30%且敌人被死亡标记两次时触发，恢复100%生命，进入愤怒形态15秒，每场战斗触发一次",
    "很好笑": "每15秒切换形态：常规形态↔愤怒形态"
}

STATUS_DESCRIPTIONS = {
    "燃烧": "每秒受到X点环境伤害（不可叠加）",
    "治愈": "每秒恢复X点生命值（不可叠加）",
    "脆弱": "受到的所有伤害增加X%",
    "虚弱": "造成的所有伤害减少X%",
    "减伤": "受到的所有伤害减少X%",
    "承伤": "将X%的伤害转移给护盾目标",
    "强化": "造成的所有伤害增加X%",
    "生机": "最大生命值增加X%",
    "特殊减伤": "护盾存在时：远程伤害-50%，近战伤害-100%，环境伤害-50%",
    "特殊承伤": "护盾存在时：将100%伤害转移给护盾",
    "特殊脆弱": "冲撞时获得：【远程脆弱1000%】，【近战脆弱400%】",
    "死亡标记": "当【死亡标记】3层时，1秒后清空标记对象的所有血量"
}

def draw_text(surf, text, size, color, center_pos, font_name="Arial"):
    """绘制文本"""
    font = get_chinese_font(size, bold=config.FONT_BOLD)
    text_surf = font.render(text, True, color)
    surf.blit(text_surf, text_surf.get_rect(center=center_pos))


def draw_wrapped_text(surf, text, font, color, rect, line_spacing=2):
    """
    绘制自动换行的文本
    
    参数：
    - surf: 目标表面
    - text: 文本内容
    - font: 字体对象
    - color: 文本颜色
    - rect: (x, y, max_width, max_height) 矩形区域
    - line_spacing: 行间距
    """
    x, y, max_width, max_height = rect
    words = text
    lines = []
    current_line = ""
    
    for char in words:
        test_line = current_line + char
        test_surf = font.render(test_line, True, color)
        if test_surf.get_width() <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = char
    
    if current_line:
        lines.append(current_line)
    
    line_height = font.get_height() + line_spacing
    current_y = y
    
    for line in lines:
        if current_y + line_height > y + max_height:
            break
        line_surf = font.render(line, True, color)
        surf.blit(line_surf, (x, current_y))
        current_y += line_height
    
    return current_y - y


_font_cache = {}

def get_chinese_font(size, bold=False):
    """获取支持中文的字体（带缓存）- 优先加载本地字体文件"""
    import os
    from utils.resource_path import get_resource_path
    
    cache_key = (size, bold)
    if cache_key in _font_cache:
        return _font_cache[cache_key]
    
    font = None
    
    local_fonts = [
        "assets/fonts/simhei.ttf",
        "assets/fonts/msyh.ttc",
        "assets/fonts/simsun.ttc",
        "assets/fonts/SourceHanSansSC-VF.otf",
    ]
    
    for font_path in local_fonts:
        try:
            full_path = get_resource_path(font_path)
            if os.path.exists(full_path):
                font = pygame.font.Font(full_path, size)
                test_surface = font.render("测试中文", True, (255, 255, 255))
                if test_surface.get_width() > 10:
                    break
                else:
                    font = None
        except:
            font = None
            continue
    
    if font is None:
        chinese_fonts = [
            ("Microsoft YaHei", "微软雅黑"),
            ("SimHei", "黑体"),
            ("SimSun", "宋体"),
            ("NSimSun", "新宋体"),
            ("FangSong", "仿宋"),
            ("KaiTi", "楷体"),
            ("Arial Unicode MS", None),
        ]
        
        for font_name, _ in chinese_fonts:
            try:
                font = pygame.font.SysFont(font_name, size, bold=bold)
                test_surface = font.render("测试中文", True, (255, 255, 255))
                if test_surface.get_width() > 10:
                    break
            except:
                continue
    
    if font is None:
        try:
            all_fonts = pygame.font.get_fonts()
            for f in all_fonts:
                if any(keyword in f.lower() for keyword in ['yahei', 'hei', 'song', 'kai', 'fang', 'chinese', 'cjk', 'simsun', 'simhei']):
                    try:
                        font = pygame.font.SysFont(f, size, bold=bold)
                        test_surface = font.render("测试", True, (255, 255, 255))
                        if test_surface.get_width() > 5:
                            break
                    except:
                        continue
        except:
            pass
    
    if font is None:
        font = pygame.font.SysFont("Arial", size, bold=bold)
    
    _font_cache[cache_key] = font
    return font


def draw_tags(surf, tags, start_pos, font_size, align="left", max_height=100, col_width=85, col_gap=10, max_rows=4, scale=1.0):
    """
    绘制标签列表（按列排列）
    
    参数：
    - surf: 目标表面
    - tags: 标签列表 [(文本, 颜色, 类型), ...] 类型为"skill"或"status"
    - start_pos: 起始位置 (x, y) - 未缩放的坐标
    - font_size: 字体大小 - 未缩放的大小
    - align: 对齐方式 "left" 或 "right"
    - max_height: 最大高度（像素）- 未缩放
    - col_width: 每列宽度（像素）- 未缩放
    - col_gap: 列间距（像素）- 未缩放
    - max_rows: 每列最多行数
    - scale: 渲染缩放比例
    
    返回：
    - [(rect, text, tag_type), ...] 标签位置信息列表（rect为未缩放坐标）
    """
    if not tags:
        return []
    
    font = get_chinese_font(int(font_size * scale), bold=config.FONT_BOLD)
    x, y = start_pos
    
    line_height = max_height / max_rows
    col_width_scaled = col_width
    col_gap_scaled = col_gap
    
    items_per_col = max_rows
    max_cols = 4
    
    tag_rects = []
    
    for i, tag_item in enumerate(tags):
        if len(tag_item) >= 3:
            text, color, tag_type = tag_item[0], tag_item[1], tag_item[2]
        else:
            text, color, tag_type = tag_item[0], tag_item[1], "status"
        
        row = i % items_per_col
        current_col = i // items_per_col
        
        if current_col >= max_cols:
            break
        
        text_surf = font.render(text, True, color)
        
        if align == "right":
            draw_x = int((x - current_col * (col_width_scaled + col_gap_scaled)) * scale)
            draw_y = int((y + row * line_height) * scale)
            text_rect = text_surf.get_rect(topright=(draw_x, draw_y))
        else:
            draw_x = int((x + current_col * (col_width_scaled + col_gap_scaled)) * scale)
            draw_y = int((y + row * line_height) * scale)
            text_rect = text_surf.get_rect(topleft=(draw_x, draw_y))
        
        surf.blit(text_surf, text_rect)
        
        unscaled_rect = pygame.Rect(
            text_rect.x / scale,
            text_rect.y / scale,
            text_rect.width / scale,
            text_rect.height / scale
        )
        tag_rects.append((unscaled_rect, text, tag_type))
    
    return tag_rects


def get_character_status_tags(entity):
    """
    获取角色的状态标签列表
    
    返回：
    - [(文本, 颜色, 类型), ...]
    """
    tags = []
    
    from components import BuffContainerComponent
    buff_container = entity.get_component(BuffContainerComponent)
    if not buff_container:
        return tags
    
    has_armor_special = False
    
    for buff in buff_container.active_buffs:
        buff_name = getattr(buff, 'name', '')
        buff_type = getattr(buff, 'buff_type', '')
        
        if buff_name == "燃烧":
            dps = getattr(buff, 'dps', 0)
            stacks = getattr(buff, 'current_stacks', 1)
            damage = int(dps * stacks)
            if damage > 0:
                tags.append((f"【燃烧{damage}】", (255, 255, 255), "status"))
        
        elif buff_name == "治愈":
            hps = getattr(buff, 'hps', 0)
            stacks = getattr(buff, 'current_stacks', 1)
            heal_amount = int(hps * stacks)
            if heal_amount > 0:
                tags.append((f"【治愈{heal_amount}】", (255, 255, 255), "status"))
        
        elif buff_name == "脆弱":
            percent = getattr(buff, 'increase_percent', 0)
            if percent > 0:
                tags.append((f"【脆弱{int(percent * 100)}%】", (255, 255, 255), "status"))
        
        elif buff_name == "特殊脆弱":
            tags.append(("【特殊脆弱】", (255, 255, 255), "status"))
        
        elif buff_name == "虚弱":
            percent = getattr(buff, 'reduction_percent', 0)
            if percent > 0:
                tags.append((f"【虚弱{int(percent * 100)}%】", (255, 255, 255), "status"))
        
        elif buff_name == "减伤":
            if buff_type == "armor_damage_reduction":
                has_armor_special = True
            else:
                percent = getattr(buff, 'reduction_percent', 0)
                if percent > 0:
                    tags.append((f"【减伤{int(percent * 100)}%】", (255, 255, 255), "status"))
        
        elif buff_name == "承伤":
            percent = getattr(buff, 'transfer_percent', 0)
            if percent > 0:
                tags.append((f"【承伤{int(percent * 100)}%】", (255, 255, 255), "status"))
        
        elif buff_name == "强化":
            percent = getattr(buff, 'increase_percent', 0)
            if percent > 0:
                tags.append((f"【强化{int(percent * 100)}%】", (255, 255, 255), "status"))
        
        elif buff_name == "生机":
            percent = getattr(buff, 'increase_percent', 0)
            if percent > 0:
                tags.append((f"【生机{int(percent * 100)}%】", (255, 255, 255), "status"))
        
        elif buff_name == "mark":
            stacks = getattr(buff, 'stacks', 1)
            if stacks > 0:
                tags.append((f"【死亡标记{stacks}】", (255, 255, 255), "status"))
        
        elif buff_name == "理智":
            sanity_points = getattr(buff, 'sanity_points', 0)
            if sanity_points > 0:
                tags.append((f"【理智{sanity_points}】", (255, 255, 255), "status"))
        
        elif buff_name == "恐惧":
            sanity_drain = getattr(buff, 'sanity_drain', 0)
            stacks = getattr(buff, 'current_stacks', 1)
            total_drain = sanity_drain * stacks
            if total_drain > 0:
                tags.append((f"【恐惧{total_drain}】", (255, 255, 255), "status"))
        
        elif buff_name == "绝望":
            damage = getattr(buff, 'damage_per_tick', 0)
            interval = getattr(buff, 'tick_interval', 0.1)
            tags.append((f"【绝望{damage}/{interval}】", (255, 255, 255), "status"))
    
    if has_armor_special:
        tags.append(("【特殊减伤】", (255, 255, 255), "status"))
        tags.append(("【特殊承伤】", (255, 255, 255), "status"))
    
    return tags


def get_character_skill_tags(entity):
    """
    获取角色的技能标签列表
    
    返回：
    - [(文本, 颜色, 类型), ...]
    """
    tags = []
    skill_names = getattr(entity, 'skill_names', [])
    for name in skill_names:
        tags.append((f"【{name}】", (173, 216, 230), "skill"))
    return tags


# ==============================================
# 【游戏引擎】
# ==============================================
class GameEngine:
    """
    游戏引擎 - 重构版
    
    职责：
    - 初始化所有系统
    - 管理游戏状态
    - 协调各系统运行
    """
    
    def __init__(self):
        """初始化游戏引擎"""
        pygame.init()
        pygame.mixer.init()
        
        self.screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        pygame.display.set_caption("Character_Brawl - 人物大乱斗")
        self.clock = pygame.time.Clock()
        
        self.game_surface = pygame.Surface((config.INTERNAL_WIDTH, config.INTERNAL_HEIGHT))
        self.render_scale = config.RENDER_SCALE
        
        self.state = "SELECTION"
        self.fast_forward = False
        
        self.char_pool = list(CHARACTER_REGISTRY.keys())
        self.selected_indices = []
        self.map_pool = list(config.MAP_REGISTRY.keys())
        self.selected_map = None
        self.map_image = None
        self.map_image_with_alpha = None
        self.winner_name = ""
        self.battle_bg = None
        self._game_ended = False
        self._paused = False
        
        self._cached_overlay = None
        self._cached_gameover_overlay = None
        
        self.event_bus = EventBus()
        self.entity_manager = EntityManager()
        self.effect_manager = EffectManager()
        self.sound_manager = SoundManager(config.BASE_DIR)
        
        self.dmg_font = pygame.font.SysFont("Arial", int(14 * self.render_scale), bold=True)
        self.title_font_size = int(30 * self.render_scale)
        self.btn_font_size = int(20 * self.render_scale)
        self.start_font_size = int(28 * self.render_scale)
        
        # ==============================================
        # 【初始化游戏系统】
        # ==============================================
        
        # 物理系统
        self.physics_system = PhysicsSystem(
            self.event_bus, self.entity_manager, config
        )
        
        # 战斗系统
        self.combat_system = CombatSystem(
            self.event_bus, self.entity_manager,
            self.effect_manager, self.sound_manager,
            config, self.dmg_font
        )
        
        # 子弹系统
        self.projectile_system = ProjectileSystem(
            self.event_bus, self.entity_manager,
            self.effect_manager, self.sound_manager,
            config, self.dmg_font
        )
        
        # 状态系统
        self.buff_system = BuffSystem(
            self.event_bus, self.entity_manager,
            self.effect_manager, self.dmg_font
        )
        
        # 技能系统
        self.skill_system = SkillSystem(
            self.event_bus, self.entity_manager,
            self.sound_manager, self._create_projectile
        )
        
        # 渲染系统
        self.render_system = RenderSystem(
            self.event_bus, self.entity_manager,
            self.effect_manager, config, config.BASE_DIR
        )
        
        # 订阅死亡事件
        self.event_bus.subscribe(DeathEvent, self._on_death)
        
        # 玩家引用
        self.p1 = None
        self.p2 = None
        
        # 游戏结束计时器
        self.gameover_timer = 0
        self.gameover_sound_stopped = False
        
        # 道具系统
        self.prop_system = PropSystem(
            self.event_bus, self.entity_manager, config
        )
        self.prop_system.register_prop_handler("competitor_pistol", self._handle_pistol_pickup)
        self.prop_system.register_prop_handler("almond_water", self._handle_almond_water_pickup)
        
        # 手枪附件系统
        self.attached_pistols = {}
    
    def _create_projectile(self, owner, target_pos, damage, speed, image_name, 
                           image_size, on_hit_effect=None):
        """
        子弹工厂函数
        
        参数：
        - owner: 发射者
        - target_pos: 目标位置
        - damage: 伤害
        - speed: 速度
        - image_name: 图像名称
        - image_size: 尺寸
        - on_hit_effect: 命中效果
        
        返回：
        - 子弹实体
        """
        projectile = create_projectile(
            self.entity_manager, owner, target_pos,
            damage, speed, image_name, image_size, on_hit_effect
        )
        
        # 设置命中音效
        if hasattr(owner, 'bullet_hit_sound'):
            projectile.hit_sound = owner.bullet_hit_sound
        
        return projectile
    
    def _on_death(self, event: DeathEvent):
        self.gameover_timer = pygame.time.get_ticks()
        self.gameover_sound_stopped = False
        
        death_volume = config.SOUND_CONFIG.get(config.SND_DEATH, 0.7)
        self.sound_manager.play_path(config.SND_DEATH, death_volume)
        
        if event.entity == self.p1:
            self.winner_name = self.p2.name if self.p2 else ""
        else:
            self.winner_name = self.p1.name if self.p1 else ""
        
        self._game_ended = True
    
    def _handle_pistol_pickup(self, entity, prop_data):
        """处理手枪拾取"""
        self._attach_pistol(entity)
    
    def _handle_almond_water_pickup(self, entity, prop_data):
        """处理杏仁水拾取"""
        from buffs import SanityBuff
        
        buff_container = entity.get_component(BuffContainerComponent)
        if not buff_container:
            return
        
        sanity_buff = buff_container.get_buff("sanity")
        if sanity_buff:
            sanity_buff.add_sanity(config.ALMOND_WATER_SANITY)
        else:
            new_sanity = SanityBuff(sanity_points=config.ALMOND_WATER_SANITY)
            buff_container.add_buff(new_sanity)
    
    def _get_prop_tags(self, entity):
        """
        获取角色的道具标签列表
        
        参数：
        - entity: 角色实体
        
        返回：
        - [(文本, 颜色, 类型), ...]
        """
        tags = []
        entity_id = id(entity)
        
        if entity_id in self.attached_pistols:
            tags.append(("【竞争者手枪】", (173, 216, 230), "prop"))
        
        return tags
    
    def _attach_pistol(self, entity):
        """给角色附加手枪"""
        entity_id = id(entity)
        self.attached_pistols[entity_id] = {
            "entity": entity,
            "timer": 0,
            "duration": config.PISTOL_DURATION,
            "fire_timer": 0,
            "fire_interval": config.PISTOL_FIRE_INTERVAL,
            "bullet_speed": config.PISTOL_BULLET_SPEED,
            "bullet_damage": config.PISTOL_BULLET_DAMAGE
        }
    
    def _update_attached_pistols(self, dt: float, speed_mult: float):
        """更新附加的手枪"""
        to_remove = []
        
        for entity_id, pistol_data in self.attached_pistols.items():
            entity = pistol_data["entity"]
            
            pistol_data["timer"] += dt * speed_mult
            pistol_data["fire_timer"] += dt * speed_mult
            
            if pistol_data["timer"] >= pistol_data["duration"]:
                to_remove.append(entity_id)
                continue
            
            if pistol_data["fire_timer"] >= pistol_data["fire_interval"]:
                pistol_data["fire_timer"] = 0
                self._fire_pistol_bullet(entity, pistol_data)
        
        for entity_id in to_remove:
            del self.attached_pistols[entity_id]
    
    def _fire_pistol_bullet(self, owner, pistol_data):
        """发射手枪子弹"""
        from entities.projectile import create_projectile
        from components import PhysicsComponent
        
        physics = owner.get_component(PhysicsComponent)
        if physics is None:
            return
        
        target = self.p2 if owner == self.p1 else self.p1
        if target is None:
            return
        
        target_physics = target.get_component(PhysicsComponent)
        if target_physics is None:
            return
        
        bullet_size = config.PISTOL_BULLET_SIZE
        bullet_surf = pygame.Surface((bullet_size, bullet_size), pygame.SRCALPHA)
        pygame.draw.circle(bullet_surf, (0, 0, 0), (bullet_size // 2, bullet_size // 2), bullet_size // 2)
        
        bullet = create_projectile(
            self.entity_manager,
            owner,
            (target_physics.x, target_physics.y),
            pistol_data["bullet_damage"],
            pistol_data["bullet_speed"],
            "pistol_bullet",
            bullet_size
        )
        
        bullet_render = bullet.get_component(RenderComponent)
        if bullet_render:
            bullet_render.image = bullet_surf
        
        bullet.damage_type = "ranged"
        
        gun_volume = config.SOUND_CONFIG.get(config.SND_GUN_SHOT, 0.5)
        self.sound_manager.play_path(config.SND_GUN_SHOT, gun_volume)
    
    def _render_props(self, scale: float):
        """渲染地图上的道具"""
        from utils.resource_path import get_resource_path
        
        props_to_render = self.prop_system.get_props_for_render()
        
        for prop in props_to_render:
            x = int(prop.x * scale)
            y = int(prop.y * scale)
            size = int(prop.size * scale)
            
            if prop.type == "competitor_pistol":
                try:
                    img_path = get_resource_path("assets/prop/Weapon_Encore.png")
                    prop_img = pygame.image.load(img_path).convert_alpha()
                    original_width = 221
                    original_height = 85
                    ratio = original_width / original_height
                    prop_height = size
                    prop_width = int(prop_height * ratio)
                    prop_img = pygame.transform.smoothscale(prop_img, (prop_width, prop_height))
                    self.game_surface.blit(prop_img, (x - prop_width//2, y - prop_height//2))
                except Exception as e:
                    pygame.draw.rect(self.game_surface, (100, 100, 100), 
                                   (x - size//2, y - size//2, size, size))
                    pygame.draw.rect(self.game_surface, (50, 50, 50), 
                                   (x - size//2, y - size//2, size, size), 2)
                    font = get_chinese_font(int(10 * scale), bold=config.FONT_BOLD)
                    text = font.render("枪", True, (255, 255, 255))
                    text_rect = text.get_rect(center=(x, y))
                    self.game_surface.blit(text, text_rect)
            
            elif prop.type == "almond_water":
                try:
                    img_path = get_resource_path("assets/prop/Potion_AlmondWater.png")
                    prop_img = pygame.image.load(img_path).convert_alpha()
                    original_width = prop_img.get_width()
                    original_height = prop_img.get_height()
                    ratio = original_width / original_height
                    prop_height = size
                    prop_width = int(prop_height * ratio)
                    prop_img = pygame.transform.smoothscale(prop_img, (prop_width, prop_height))
                    self.game_surface.blit(prop_img, (x - prop_width//2, y - prop_height//2))
                except Exception as e:
                    pygame.draw.rect(self.game_surface, (200, 200, 255), 
                                   (x - size//2, y - size//2, size, size))
                    pygame.draw.rect(self.game_surface, (100, 100, 200), 
                                   (x - size//2, y - size//2, size, size), 2)
                    font = get_chinese_font(int(10 * scale), bold=config.FONT_BOLD)
                    text = font.render("水", True, (255, 255, 255))
                    text_rect = text.get_rect(center=(x, y))
                    self.game_surface.blit(text, text_rect)
    
    def _render_attached_pistols(self, scale: float):
        """渲染附加的手枪"""
        from components import RenderComponent
        from utils.resource_path import get_resource_path
        
        pistol_img = None
        try:
            img_path = get_resource_path("assets/prop/Weapon_Encore.png")
            pistol_img = pygame.image.load(img_path).convert_alpha()
            original_width = 221
            original_height = 85
            ratio = original_width / original_height
            pistol_height = int(config.PISTOL_SIZE * scale)
            pistol_width = int(pistol_height * ratio)
            pistol_img = pygame.transform.smoothscale(pistol_img, (pistol_width, pistol_height))
        except Exception as e:
            pass
        
        for entity_id, pistol_data in self.attached_pistols.items():
            entity = pistol_data["entity"]
            physics = entity.get_component(PhysicsComponent)
            if physics is None:
                continue
            
            render = entity.get_component(RenderComponent)
            offset_x = 30
            offset_y = 0
            
            x = int((physics.x + offset_x) * scale)
            y = int((physics.y + offset_y) * scale)
            
            if pistol_img:
                pistol_rect = pistol_img.get_rect(center=(x, y))
                self.game_surface.blit(pistol_img, pistol_rect)
            else:
                pistol_height = int(config.PISTOL_SIZE * scale)
                pistol_width = int(pistol_height * 2.6)
                pygame.draw.rect(self.game_surface, (80, 80, 80), 
                               (x - pistol_width//2, y - pistol_height//2, pistol_width, pistol_height))
                pygame.draw.rect(self.game_surface, (40, 40, 40), 
                               (x - pistol_width//2, y - pistol_height//2, pistol_width, pistol_height), 1)
    
    def reset_battle(self):
        """重置对战"""
        self.entity_manager.clear()
        self.effect_manager.clear()
        
        # 重置游戏结束计时器
        self.gameover_timer = 0
        self.gameover_sound_stopped = False
        self._game_ended = False
        self._paused = False
        self.fast_forward = False
        
        # 重置道具系统
        if self.selected_map:
            map_info = config.MAP_REGISTRY.get(self.selected_map, {})
            self.prop_system.set_map(self.selected_map, map_info)
        else:
            self.prop_system.reset()
        self.attached_pistols = {}
        
        # 记录战斗开始时间
        self.battle_start_time = pygame.time.get_ticks()
        self.battle_elapsed_time = 0  # 虚拟时间（毫秒），受快进影响
        
        self.map_image = None
        self.map_image_with_alpha = None
        if self.selected_map:
            map_info = config.MAP_REGISTRY[self.selected_map]
            if map_info.get("image"):
                try:
                    from utils.resource_path import get_resource_path
                    img_path = get_resource_path(f"assets/image/{map_info['image']}.png")
                    img = pygame.image.load(img_path).convert_alpha()
                    self.map_image = pygame.transform.smoothscale(
                        img, 
                        (int(config.MAP_WIDTH * self.render_scale), 
                         int(config.MAP_HEIGHT * self.render_scale))
                    )
                    if self.map_image and config.MAP_BATTLE_OPACITY < 255:
                        self.map_image_with_alpha = pygame.Surface(self.map_image.get_size(), pygame.SRCALPHA)
                        self.map_image_with_alpha.fill((255, 255, 255, config.MAP_BATTLE_OPACITY))
                        self.map_image_with_alpha.blit(self.map_image, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                except Exception as e:
                    print(f"[Map] 加载地图图片失败: {e}")
                    self.map_image = None
        
        char_names = [self.char_pool[i] for i in self.selected_indices]
        create_funcs = [CHARACTER_REGISTRY[name] for name in char_names]
        
        self.p1 = create_funcs[0](self.entity_manager, (250, 375))
        self.p2 = create_funcs[1](self.entity_manager, (500, 375))
        
        self.entity_manager.update_index_for_entity(self.p1)
        self.entity_manager.update_index_for_entity(self.p2)
        
        self._apply_passive_skills()
        
        self.state = "BATTLE"
    
    def _apply_passive_skills(self):
        """应用被动技能"""
        from components import HealthComponent, BuffContainerComponent
        from buffs import EmpowerBuff, VitalityBuff
        
        # 骑士被动：遇强则强
        for knight, enemy in [(self.p1, self.p2), (self.p2, self.p1)]:
            if hasattr(knight, 'has_passive_encounter_stronger') and knight.has_passive_encounter_stronger:
                knight_health = knight.get_component(HealthComponent)
                enemy_health = enemy.get_component(HealthComponent)
                
                if knight_health and enemy_health:
                    if enemy_health.max_hp > knight_health.max_hp:
                        buff_container = knight.get_component(BuffContainerComponent)
                        if buff_container:
                            buff_container.add_buff(EmpowerBuff(1.0))
                            buff_container.add_buff(VitalityBuff(1.0))
    
    def selection_screen(self):
        """选角界面"""
        scale = self.render_scale
        
        while self.state == "SELECTION":
            self.game_surface.fill((15, 15, 20))
            
            char_area_y = int(60 * scale)
            char_area_h = int(250 * scale)
            pygame.draw.rect(self.game_surface, (25, 25, 30), 
                           (int(20 * scale), char_area_y, config.INTERNAL_WIDTH - int(40 * scale), char_area_h))
            
            draw_text(self.game_surface, "选择角色", self.title_font_size, (255, 255, 255), 
                     (config.INTERNAL_WIDTH // 2, char_area_y + int(25 * scale)))
            
            w = config.INTERNAL_WIDTH
            cols = 4
            btn_w = int(140 * scale)
            btn_h = int(40 * scale)
            spacing_x = (w - int(40 * scale) - cols * btn_w) // (cols + 1)
            char_buttons = []
            
            for i, char_name in enumerate(self.char_pool):
                r, c = i // cols, i % cols
                x = int(20 * scale) + spacing_x + c * (btn_w + spacing_x)
                y = char_area_y + int(60 * scale) + r * int(55 * scale)
                rect = pygame.Rect(x, y, btn_w, btn_h)
                
                is_sel = i in self.selected_indices
                color = (255, 255, 0) if is_sel else (100, 100, 100)
                pygame.draw.rect(self.game_surface, (50, 50, 50), rect)
                pygame.draw.rect(self.game_surface, color, rect, int(3 * scale) if is_sel else int(1 * scale))
                draw_text(self.game_surface, char_name, self.btn_font_size, (255, 255, 255), rect.center)
                char_info = CHARACTER_INFO.get(char_name, {})
                char_buttons.append((rect, i, char_name, char_info))
            
            map_area_y = int(320 * scale)
            map_area_h = int(180 * scale)
            pygame.draw.rect(self.game_surface, (25, 25, 30), 
                           (int(20 * scale), map_area_y, w - int(40 * scale), map_area_h))
            
            draw_text(self.game_surface, "选择地图", self.title_font_size, (255, 255, 255), 
                     (config.INTERNAL_WIDTH // 2, map_area_y + int(25 * scale)))
            
            map_buttons = []
            map_cols = 4
            map_btn_w = int(140 * scale)
            map_btn_h = int(40 * scale)
            map_spacing_x = (w - int(40 * scale) - map_cols * map_btn_w) // (map_cols + 1)
            
            for i, map_key in enumerate(self.map_pool):
                map_info = config.MAP_REGISTRY[map_key]
                r, c = i // map_cols, i % map_cols
                x = int(20 * scale) + map_spacing_x + c * (map_btn_w + map_spacing_x)
                y = map_area_y + int(60 * scale) + r * int(55 * scale)
                rect = pygame.Rect(x, y, map_btn_w, map_btn_h)
                
                is_sel = map_key == self.selected_map
                color = (255, 255, 0) if is_sel else (100, 100, 100)
                pygame.draw.rect(self.game_surface, (60, 60, 60), rect)
                pygame.draw.rect(self.game_surface, color, rect, int(3 * scale) if is_sel else int(1 * scale))
                draw_text(self.game_surface, map_info["name"], self.btn_font_size, (255, 255, 255), rect.center)
                map_buttons.append((rect, map_key, map_info))
            
            can_start = len(self.selected_indices) == 2 and self.selected_map is not None
            start_btn = pygame.Rect(int(275 * scale), int(620 * scale), int(200 * scale), int(60 * scale))
            btn_col = (200, 50, 50) if can_start else (60, 60, 60)
            pygame.draw.rect(self.game_surface, btn_col, start_btn)
            draw_text(self.game_surface, "开始对决", self.start_font_size, 
                     (255, 255, 255) if can_start else (120, 120, 120), start_btn.center)
            
            mouse_pos_scaled = pygame.mouse.get_pos()
            mouse_pos = (mouse_pos_scaled[0] * scale, mouse_pos_scaled[1] * scale)
            
            hovered_char = None
            for rect, idx, char_name, char_info in char_buttons:
                if rect.collidepoint(mouse_pos):
                    hovered_char = (rect, char_name, char_info)
                    break
            
            if hovered_char:
                rect, char_name, char_info = hovered_char
                lines = [
                    f"生命: {char_info.get('hp', '未知')}",
                    f"类型: {char_info.get('type', '未知')}",
                    f"攻速: {char_info.get('attack_speed', '未知')}",
                    f"伤害: {char_info.get('damage', '未知')}",
                    f"机制: {char_info.get('mechanism', '未知')}"
                ]
                
                skills = char_info.get('skills', [])
                skill_tags = [f"【{skill}】" for skill in skills]
                
                tooltip_font = get_chinese_font(int(config.MAP_TOOLTIP_FONT_SIZE * scale), bold=config.FONT_BOLD)
                line_surfaces = [tooltip_font.render(line, True, (255, 255, 255)) for line in lines]
                skill_surfaces = [tooltip_font.render(tag, True, (173, 216, 230)) for tag in skill_tags]
                
                all_surfaces = line_surfaces + skill_surfaces
                
                padding = int(10 * scale)
                tooltip_w = max(surf.get_width() for surf in all_surfaces) + padding * 2
                tooltip_h = sum(surf.get_height() for surf in all_surfaces) + padding * 2 + int(5 * scale) * (len(all_surfaces) - 1)
                
                tooltip_x = rect.right + int(10 * scale)
                tooltip_y = rect.centery - tooltip_h // 2
                
                if tooltip_x + tooltip_w > config.INTERNAL_WIDTH:
                    tooltip_x = rect.left - tooltip_w - int(10 * scale)
                if tooltip_y < 0:
                    tooltip_y = 0
                if tooltip_y + tooltip_h > config.INTERNAL_HEIGHT:
                    tooltip_y = config.INTERNAL_HEIGHT - tooltip_h
                
                bg_surface = pygame.Surface((tooltip_w, tooltip_h), pygame.SRCALPHA)
                pygame.draw.rect(bg_surface, (0, 0, 0, config.MAP_TOOLTIP_OPACITY), (0, 0, tooltip_w, tooltip_h))
                pygame.draw.rect(bg_surface, (100, 100, 100), (0, 0, tooltip_w, tooltip_h), 1)
                self.game_surface.blit(bg_surface, (tooltip_x, tooltip_y))
                
                y_offset = padding
                for surf in all_surfaces:
                    self.game_surface.blit(surf, (tooltip_x + padding, tooltip_y + y_offset))
                    y_offset += surf.get_height() + int(5 * scale)
            
            hovered_map = None
            for rect, map_key, map_info in map_buttons:
                if rect.collidepoint(mouse_pos):
                    hovered_map = (rect, map_info)
                    break
            
            if hovered_map and not hovered_char:
                rect, map_info = hovered_map
                desc_text = map_info.get("description", "无描述")
                effect_text = map_info.get("effect", None)
                
                lines = [desc_text]
                if effect_text:
                    lines.append(effect_text)
                
                tooltip_font = get_chinese_font(int(config.MAP_TOOLTIP_FONT_SIZE * scale), bold=config.FONT_BOLD)
                line_surfaces = [tooltip_font.render(line, True, (255, 255, 255)) for line in lines]
                
                padding = int(10 * scale)
                tooltip_w = max(surf.get_width() for surf in line_surfaces) + padding * 2
                tooltip_h = sum(surf.get_height() for surf in line_surfaces) + padding * 2 + int(5 * scale) * (len(lines) - 1)
                
                tooltip_x = rect.right + int(10 * scale)
                tooltip_y = rect.centery - tooltip_h // 2
                
                if tooltip_x + tooltip_w > config.INTERNAL_WIDTH:
                    tooltip_x = rect.left - tooltip_w - int(10 * scale)
                if tooltip_y < 0:
                    tooltip_y = 0
                if tooltip_y + tooltip_h > config.INTERNAL_HEIGHT:
                    tooltip_y = config.INTERNAL_HEIGHT - tooltip_h
                
                bg_surface = pygame.Surface((tooltip_w, tooltip_h), pygame.SRCALPHA)
                pygame.draw.rect(bg_surface, (0, 0, 0, config.MAP_TOOLTIP_OPACITY), (0, 0, tooltip_w, tooltip_h))
                pygame.draw.rect(bg_surface, (100, 100, 100), (0, 0, tooltip_w, tooltip_h), 1)
                self.game_surface.blit(bg_surface, (tooltip_x, tooltip_y))
                
                y_offset = padding
                for surf in line_surfaces:
                    self.game_surface.blit(surf, (tooltip_x + padding, tooltip_y + y_offset))
                    y_offset += surf.get_height() + int(5 * scale)
            
            scaled_surface = pygame.transform.scale(self.game_surface, (config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
            self.screen.blit(scaled_surface, (0, 0))
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    for rect, idx, char_name, char_info in char_buttons:
                        if rect.collidepoint(mouse_pos):
                            if idx in self.selected_indices:
                                self.selected_indices.remove(idx)
                            elif len(self.selected_indices) < 2:
                                self.selected_indices.append(idx)
                    for rect, map_key, map_info in map_buttons:
                        if rect.collidepoint(mouse_pos):
                            self.selected_map = map_key
                    if can_start and start_btn.collidepoint(mouse_pos):
                        self.reset_battle()
            
            pygame.display.flip()
            self.clock.tick(60)
    
    def battle_loop(self):
        """战斗循环"""
        scale = self.render_scale
        
        while self.state == "BATTLE":
            dt = 1.0 / 60.0
            speed_mult = config.SPACE_SPEED_MULTIPLIER if self.fast_forward else 1.0
            
            # 更新虚拟时间
            self.battle_elapsed_time += dt * 1000 * speed_mult
            
            self.game_surface.fill((0, 0, 0))
            
            map_rect = (config.MAP_LEFT * scale, config.MAP_TOP * scale, 
                       config.MAP_WIDTH * scale, config.MAP_HEIGHT * scale)
            
            pygame.draw.rect(self.game_surface, (255, 255, 255), map_rect)
            
            if self.map_image:
                if self.map_image_with_alpha:
                    self.game_surface.blit(self.map_image_with_alpha, (config.MAP_LEFT * scale, config.MAP_TOP * scale))
                else:
                    self.game_surface.blit(self.map_image, (config.MAP_LEFT * scale, config.MAP_TOP * scale))
            
            title = f"{self.p1.name} VS {self.p2.name}"
            draw_text(self.game_surface, title, self.title_font_size, (255, 255, 255), 
                     (375 * scale, 35 * scale))
            
            # 显示对战时间
            if hasattr(self, 'battle_elapsed_time'):
                elapsed_ms = int(self.battle_elapsed_time)
                elapsed_seconds = elapsed_ms // 1000
                minutes = elapsed_seconds // 60
                seconds = elapsed_seconds % 60
                time_str = f"{minutes:02d}:{seconds:02d}"
                time_font_size = int(config.BATTLE_TIME_FONT_SIZE * scale)
                draw_text(self.game_surface, time_str, time_font_size, (255, 255, 255), 
                         (375 * scale, 65 * scale))
            
            if self.fast_forward:
                small_font_size = int(14 * scale)
                draw_text(self.game_surface, "(加速中)", small_font_size, (255, 255, 255), 
                         (375 * scale, 75 * scale))
            
            all_tag_rects = []
            
            if self.p1:
                p1_skills = get_character_skill_tags(self.p1)
                p1_status = get_character_status_tags(self.p1)
                p1_prop_tags = self._get_prop_tags(self.p1)
                p1_tags = p1_skills + p1_prop_tags + p1_status
                if p1_tags:
                    p1_rects = draw_tags(self.game_surface, p1_tags, 
                             (config.TAG_DISPLAY_P1_X, config.TAG_DISPLAY_Y), 
                             config.TAG_DISPLAY_FONT_SIZE, 
                             align="right", 
                             max_height=config.TAG_DISPLAY_MAX_HEIGHT,
                             col_width=config.TAG_DISPLAY_COL_WIDTH,
                             col_gap=config.TAG_DISPLAY_COL_GAP,
                             max_rows=config.TAG_DISPLAY_MAX_ROWS,
                             scale=scale)
                    all_tag_rects.extend(p1_rects)
            
            if self.p2:
                p2_skills = get_character_skill_tags(self.p2)
                p2_status = get_character_status_tags(self.p2)
                p2_prop_tags = self._get_prop_tags(self.p2)
                p2_tags = p2_skills + p2_prop_tags + p2_status
                if p2_tags:
                    p2_rects = draw_tags(self.game_surface, p2_tags, 
                             (config.TAG_DISPLAY_P2_X, config.TAG_DISPLAY_Y), 
                             config.TAG_DISPLAY_FONT_SIZE, 
                             align="left", 
                             max_height=config.TAG_DISPLAY_MAX_HEIGHT,
                             col_width=config.TAG_DISPLAY_COL_WIDTH,
                             col_gap=config.TAG_DISPLAY_COL_GAP,
                             max_rows=config.TAG_DISPLAY_MAX_ROWS,
                             scale=scale)
                    all_tag_rects.extend(p2_rects)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.reset_battle()
                        return
                    if event.key == pygame.K_s and not self._game_ended and not self._paused:
                        self.fast_forward = not self.fast_forward
                    if event.key == pygame.K_SPACE and not self._game_ended:
                        self._paused = not self._paused
                    if event.key == pygame.K_ESCAPE:
                        self.sound_manager.stop_all()
                        self.selected_indices = []
                        self.state = "SELECTION"
                        return
            
            mouse_pos = pygame.mouse.get_pos()
            hovered_tag = None
            
            for rect, text, tag_type in all_tag_rects:
                if rect.collidepoint(mouse_pos):
                    hovered_tag = (rect, text, tag_type)
                    break
            
            if hovered_tag:
                rect, text, tag_type = hovered_tag
                import re
                match = re.search(r'【(.+?)】', text)
                if match:
                    tag_name = match.group(1)
                    
                    name_match = re.match(r'^([^\d%]+)', tag_name)
                    base_name = name_match.group(1) if name_match else tag_name
                    
                    if tag_type == "skill":
                        desc = SKILL_DESCRIPTIONS.get(tag_name, f"技能效果：{tag_name}")
                    else:
                        desc = STATUS_DESCRIPTIONS.get(base_name, f"状态效果：{tag_name}")
                        if "X" in desc:
                            num_match = re.search(r'(\d+(?:\.\d+)?)', tag_name)
                            if num_match:
                                num = num_match.group(1)
                                desc = desc.replace("X", num)
                    
                    tooltip_font = get_chinese_font(int(14 * scale), bold=config.FONT_BOLD)
                    tooltip_padding = int(8 * scale)
                    max_tooltip_width = int(200 * scale)
                    
                    lines = []
                    current_line = ""
                    for char in desc:
                        test_line = current_line + char
                        test_surf = tooltip_font.render(test_line, True, (255, 255, 255))
                        if test_surf.get_width() <= max_tooltip_width - tooltip_padding * 2:
                            current_line = test_line
                        else:
                            if current_line:
                                lines.append(current_line)
                            current_line = char
                    if current_line:
                        lines.append(current_line)
                    
                    line_height = tooltip_font.get_height() + 2
                    tooltip_height = len(lines) * line_height + tooltip_padding * 2
                    tooltip_width = max_tooltip_width
                    
                    tooltip_x = int(rect.centerx * scale) - tooltip_width // 2
                    tooltip_y = int(rect.bottom * scale) + int(5 * scale)
                    
                    if tooltip_x < 0:
                        tooltip_x = 0
                    if tooltip_x + tooltip_width > config.INTERNAL_WIDTH:
                        tooltip_x = config.INTERNAL_WIDTH - tooltip_width
                    if tooltip_y + tooltip_height > config.INTERNAL_HEIGHT:
                        tooltip_y = int(rect.top * scale) - tooltip_height - int(5 * scale)
                    
                    tooltip_bg = pygame.Surface((tooltip_width, tooltip_height))
                    tooltip_bg.fill((30, 30, 30))
                    tooltip_bg.set_alpha(230)
                    self.game_surface.blit(tooltip_bg, (tooltip_x, tooltip_y))
                    pygame.draw.rect(self.game_surface, (100, 100, 100), 
                                   (tooltip_x, tooltip_y, tooltip_width, tooltip_height), 1)
                    
                    text_y = tooltip_y + tooltip_padding
                    for line in lines:
                        line_surf = tooltip_font.render(line, True, (255, 255, 255))
                        self.game_surface.blit(line_surf, (tooltip_x + tooltip_padding, text_y))
                        text_y += line_height
            
            if not self._game_ended and not self._paused:
                self.physics_system.update(dt, speed_mult)
                self._update_dayun_characters(dt, speed_mult, pygame.time.get_ticks())
                self._update_nailong_characters(dt, speed_mult, pygame.time.get_ticks())
                self._process_ai_attacks(pygame.time.get_ticks(), speed_mult)
                self.projectile_system.update(dt, speed_mult)
                self._apply_map_effects(dt, speed_mult)
                self.buff_system.update(dt, speed_mult)
                self.combat_system.update(dt, speed_mult)
                self.effect_manager.update(speed_mult)
                self.entity_manager.process_pending_removals()
                
                self.prop_system.update(dt, speed_mult, [self.p1, self.p2])
                self._update_attached_pistols(dt, speed_mult)
                
                self._update_status_sounds()
                
                self._check_death()
            
            self._render_dayun_indicators()
            self._render_nailong_indicators()
            self._render_props(scale)
            
            self.render_system.update(dt, speed_mult)
            self.render_system.render(self.game_surface, scale)
            
            self._render_attached_pistols(scale)
            
            scaled_surface = pygame.transform.scale(self.game_surface, (config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
            self.screen.blit(scaled_surface, (0, 0))
            
            if self._paused:
                if self._cached_overlay is None:
                    self._cached_overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
                    self._cached_overlay.set_alpha(128)
                    self._cached_overlay.fill((0, 0, 0))
                self.screen.blit(self._cached_overlay, (0, 0))
                
                draw_text(self.screen, "游戏暂停", 45, (255, 255, 255), (375, 280))
                draw_text(self.screen, "按 Space 继续游戏", 20, (200, 200, 200), (375, 340))
                draw_text(self.screen, "按 R 重新开始", 20, (200, 200, 200), (375, 370))
                draw_text(self.screen, "按 ESC 返回主界面", 20, (200, 200, 200), (375, 400))
            
            if self._game_ended:
                if not self.gameover_sound_stopped:
                    elapsed = pygame.time.get_ticks() - self.gameover_timer
                    if elapsed >= 1000:
                        self.sound_manager.stop_all()
                        self.gameover_sound_stopped = True
                
                if self._cached_gameover_overlay is None:
                    self._cached_gameover_overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
                    self._cached_gameover_overlay.set_alpha(51)
                    self._cached_gameover_overlay.fill((0, 0, 0))
                self.screen.blit(self._cached_gameover_overlay, (0, 0))
                
                draw_text(self.screen, f"胜利者: {self.winner_name}", 45, (255, 215, 0), (375, 300))
                
                re_btn = pygame.Rect(200, 450, 150, 50)
                back_btn = pygame.Rect(400, 450, 150, 50)
                
                pygame.draw.rect(self.screen, (80, 80, 80), re_btn)
                pygame.draw.rect(self.screen, (80, 80, 80), back_btn)
                draw_text(self.screen, "重新开始", 20, (255, 255, 255), re_btn.center)
                draw_text(self.screen, "返回主界面", 20, (255, 255, 255), back_btn.center)
                
                mouse_pos = pygame.mouse.get_pos()
                mouse_pressed = pygame.mouse.get_pressed()[0]
                
                if mouse_pressed:
                    if re_btn.collidepoint(mouse_pos):
                        self.reset_battle()
                        return
                    if back_btn.collidepoint(mouse_pos):
                        self.selected_indices = []
                        self.state = "SELECTION"
                        return
            
            pygame.display.flip()
            self.clock.tick(60)
    
    def _apply_map_effects(self, dt: float, speed_mult: float):
        """
        应用地图效果
        
        参数：
        - dt: 时间增量
        - speed_mult: 速度倍率
        """
        try:
            from buffs import RegenBuff
            
            characters = self.entity_manager.get_entities_with_tag("character")
            
            if self.selected_map == "volcano":
                for char in characters:
                    if not char.is_active():
                        continue
                    
                    buff_container = char.get_component(BuffContainerComponent)
                    if not buff_container:
                        continue
                    
                    has_volcano_burn = False
                    for buff in buff_container.active_buffs:
                        if hasattr(buff, 'name') and buff.name == "燃烧" and getattr(buff, 'is_volcano_effect', False):
                            has_volcano_burn = True
                            break
                    
                    if not has_volcano_burn:
                        burn = BurnBuff(
                            dps=config.MAP_VOLCANO_BURN_DAMAGE,
                            duration=999999,
                            heal_reduction=0
                        )
                        burn.is_volcano_effect = True
                        buff_container.add_buff(burn)
            
            elif self.selected_map == "sea_healing":
                for char in characters:
                    if not char.is_active():
                        continue
                    
                    buff_container = char.get_component(BuffContainerComponent)
                    if not buff_container:
                        continue
                    
                    has_sea_regen = False
                    for buff in buff_container.active_buffs:
                        if hasattr(buff, 'name') and buff.name == "治愈" and getattr(buff, 'is_sea_effect', False):
                            has_sea_regen = True
                            break
                    
                    if not has_sea_regen:
                        regen = RegenBuff(
                            hps=config.MAP_SEA_HEAL_AMOUNT,
                            duration=999999
                        )
                        regen.is_sea_effect = True
                        buff_container.add_buff(regen)
            
            elif self.selected_map == "backroom":
                from buffs import SanityBuff, FearBuff
                
                for char in characters:
                    if not char.is_active():
                        continue
                    
                    buff_container = char.get_component(BuffContainerComponent)
                    if not buff_container:
                        continue
                    
                    has_sanity = buff_container.get_buff("sanity")
                    if not has_sanity:
                        sanity = SanityBuff(sanity_points=config.BACKROOM_SANITY_INITIAL)
                        sanity.is_backroom_effect = True
                        buff_container.add_buff(sanity)
                    
                    has_fear = False
                    for buff in buff_container.active_buffs:
                        if hasattr(buff, 'name') and buff.name == "恐惧" and getattr(buff, 'is_backroom_effect', False):
                            has_fear = True
                            break
                    
                    if not has_fear:
                        fear = FearBuff(
                            sanity_drain=config.BACKROOM_FEAR_DRAIN,
                            duration=999999
                        )
                        fear.is_backroom_effect = True
                        buff_container.add_buff(fear)
        except Exception as e:
            print(f"[Map Effect] 应用地图效果失败: {e}")
    
    def _process_ai_attacks(self, now: int, speed_mult: float):
        """
        处理AI攻击
        
        参数：
        - now: 当前时间
        - speed_mult: 速度倍率
        """
        characters = self.entity_manager.get_entities_with_tag("character")
        
        for char in characters:
            if not char.is_active():
                continue
            
            # 找到目标
            target = None
            for other in characters:
                if other != char and other.is_active():
                    target = other
                    break
            
            if not target:
                continue
            
            # 获取目标位置
            target_physics = target.get_component(PhysicsComponent)
            if not target_physics:
                continue
            target_pos = target_physics.get_position()
            
            # 厨师特殊处理
            if hasattr(char, 'chef_attack'):
                char.chef_attack(char, target_pos, now, self._create_projectile, self.entity_manager)
                continue
            
            # 牧师特殊处理（护盾召唤）
            if hasattr(char, 'check_summon_armor'):
                if char.check_summon_armor(char, self.entity_manager, self.event_bus):
                    from characters.pastor import create_pastor_armor
                    char.armor_entity = create_pastor_armor(
                        self.entity_manager, char, config
                    )
                    if char.armor_entity:
                        self.entity_manager.update_index_for_entity(char.armor_entity)
            
            # 普通远程攻击
            from components import SkillContainerComponent
            skill_container = char.get_component(SkillContainerComponent)
            if skill_container:
                for skill in skill_container.active_skills:
                    if skill.skill_type == 'projectile':
                        self._trigger_projectile_skill(char, skill, target_pos, now)
    
    def _trigger_projectile_skill(self, entity, skill, target_pos, now: int):
        """
        触发远程技能
        
        参数：
        - entity: 实体
        - skill: 技能
        - target_pos: 目标位置
        - now: 当前时间
        """
        # 检查冷却
        if not skill.can_trigger(entity):
            return
        
        # 触发技能（更新冷却时间）
        skill.trigger(entity, None)
        
        # 检查是否有命中效果（如牧师回血）
        on_hit_effect = None
        if hasattr(entity, 'pastor_on_hit'):
            def on_hit_effect(owner, target):
                entity.pastor_on_hit(owner, target, self.event_bus, self.effect_manager, self.dmg_font)
        
        # 创建子弹（create_projectile 已经将实体添加到 entity_manager）
        projectile = self._create_projectile(
            owner=entity,
            target_pos=target_pos,
            damage=getattr(skill, 'damage', 10),
            speed=getattr(skill, 'projectile_speed', 8),
            image_name=getattr(skill, 'projectile_image', ''),
            image_size=getattr(skill, 'projectile_size', 30),
            on_hit_effect=on_hit_effect
        )
        
        # 播放音效
        if hasattr(skill, 'sound') and skill.sound:
            self.sound_manager.play_path(skill.sound)
    
    def _update_status_sounds(self):
        """更新状态音效（燃烧、绝望等）"""
        from components import BuffContainerComponent
        
        has_burn = False
        has_despair = False
        
        for char in [self.p1, self.p2]:
            if not char or not char.is_active():
                continue
            
            buff_container = char.get_component(BuffContainerComponent)
            if not buff_container:
                continue
            
            for buff in buff_container.active_buffs:
                if hasattr(buff, 'buff_type'):
                    if buff.buff_type == "burn":
                        has_burn = True
                    elif buff.buff_type == "despair":
                        has_despair = True
        
        if has_burn:
            if not hasattr(self, '_burn_sound_playing') or not self._burn_sound_playing:
                self._play_loop_sound(config.SND_BURN, '_burn_sound_playing')
        else:
            if hasattr(self, '_burn_sound_playing') and self._burn_sound_playing:
                self.sound_manager.stop_path(config.SND_BURN)
                self._burn_sound_playing = False
        
        if has_despair:
            if not hasattr(self, '_despair_sound_playing') or not self._despair_sound_playing:
                self._play_loop_sound(config.SND_DESPAIR, '_despair_sound_playing')
        else:
            if hasattr(self, '_despair_sound_playing') and self._despair_sound_playing:
                self.sound_manager.stop_path(config.SND_DESPAIR)
                self._despair_sound_playing = False
    
    def _play_loop_sound(self, path: str, flag_name: str):
        """播放循环音效"""
        try:
            import os
            from utils.resource_path import get_resource_path
            full_path = get_resource_path(path)
            
            if not os.path.exists(full_path):
                base_path = os.path.splitext(full_path)[0]
                for ext in ['.wav', '.ogg', '.mp3']:
                    alt_path = base_path + ext
                    if os.path.exists(alt_path):
                        full_path = alt_path
                        break
            
            if path not in self.sound_manager.sounds:
                self.sound_manager.sounds[path] = pygame.mixer.Sound(full_path)
                self.sound_manager.volumes[path] = 0.5
            
            sound = self.sound_manager.sounds[path]
            vol = self.sound_manager.volumes.get(path, 0.5)
            sound.set_volume(vol * self.sound_manager.master_volume)
            sound.play(loops=-1)
            setattr(self, flag_name, True)
        except Exception as e:
            print(f"[SoundManager] 播放循环音效失败: {path} - {e}")
    
    def _check_death(self):
        """检查死亡"""
        if self.p1 and self.p2:
            from components import HealthComponent
            health1 = self.p1.get_component(HealthComponent)
            health2 = self.p2.get_component(HealthComponent)
            
            if health1 and health1.is_dead():
                self.event_bus.publish(DeathEvent(entity=self.p1, killer=self.p2))
            elif health2 and health2.is_dead():
                self.event_bus.publish(DeathEvent(entity=self.p2, killer=self.p1))
    
    def _update_dayun_characters(self, dt: float, speed_mult: float, now: int):
        """
        更新大运角色
        
        参数：
        - dt: 时间增量
        - speed_mult: 速度倍率
        - now: 当前时间
        """
        dayun_chars = self.entity_manager.get_entities_with_tag("dayun")
        characters = self.entity_manager.get_entities_with_tag("character")
        
        for dayun in dayun_chars:
            if not dayun.is_active():
                continue
            
            if dayun.dayun_state == "charging":
                charge_progress = dayun.dayun_timer / dayun.dayun_charge_time
                is_red_phase = charge_progress >= (dayun.dayun_charge_time - 1000) / dayun.dayun_charge_time
                
                if not is_red_phase:
                    target = None
                    for other in characters:
                        if other != dayun and other.is_active():
                            target = other
                            break
                    
                    if target:
                        from components import PhysicsComponent
                        target_physics = target.get_component(PhysicsComponent)
                        my_physics = dayun.get_component(PhysicsComponent)
                        if target_physics and my_physics:
                            my_pos = my_physics.get_position()
                            target_pos = target_physics.get_position()
                            dx = target_pos[0] - my_pos[0]
                            dy = target_pos[1] - my_pos[1]
                            dist = math.sqrt(dx*dx + dy*dy)
                            if dist > 0:
                                dayun.dayun_target_dir = (dx/dist, dy/dist)
                            else:
                                dayun.dayun_target_dir = (1, 0)
            
            dayun_update(dayun, dt, speed_mult, now, 
                        self.entity_manager, self.event_bus, self.physics_system, self.sound_manager)
    
    def _render_dayun_indicators(self):
        """渲染大运指示器"""
        dayun_chars = self.entity_manager.get_entities_with_tag("dayun")
        for dayun in dayun_chars:
            if dayun.is_active():
                dayun_render_indicator(dayun, self.game_surface, self.render_scale)
    
    def _update_nailong_characters(self, dt: float, speed_mult: float, now: int):
        """
        更新奶龙角色
        
        参数：
        - dt: 时间增量
        - speed_mult: 速度倍率
        - now: 当前时间
        """
        nailong_chars = self.entity_manager.get_entities_with_tag("nailong")
        
        for nailong in nailong_chars:
            if not nailong.is_active():
                continue
            
            nailong_update(nailong, dt, speed_mult, now,
                          self.entity_manager, self.event_bus, self.physics_system, self.render_system, self.sound_manager)
    
    def _render_nailong_indicators(self):
        """渲染奶龙指示器"""
        nailong_chars = self.entity_manager.get_entities_with_tag("nailong")
        for nailong in nailong_chars:
            if nailong.is_active():
                nailong_render_indicator(nailong, self.game_surface, self.render_scale)
    
    def run(self):
        """运行游戏"""
        while True:
            if self.state == "SELECTION":
                self.selection_screen()
            elif self.state == "BATTLE":
                self.battle_loop()


if __name__ == "__main__":
    GameEngine().run()
