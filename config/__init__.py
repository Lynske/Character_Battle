# config/__init__.py
"""
配置层 - 模块化配置

设计原则：
- 配置按功能模块化
- 开发者可轻松修改数值
- 配置与代码分离
"""

import os
import sys
import math

# ==============================================
# 【路径设置】
# ==============================================
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.abspath(os.getcwd())      # 打包环境：根目录
else:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 开发环境

# ==============================================
# 【全局游戏设置】
# ==============================================
SCREEN_WIDTH = 750              # 屏幕宽度（像素）
SCREEN_HEIGHT = 750             # 屏幕高度（像素）
FPS = 60                        # 帧率（每秒帧数）

RENDER_SCALE = 2                # 渲染分辨率倍率（1=原始, 2=2倍, 3=3倍）
INTERNAL_WIDTH = SCREEN_WIDTH * RENDER_SCALE   # 内部渲染宽度
INTERNAL_HEIGHT = SCREEN_HEIGHT * RENDER_SCALE # 内部渲染高度

# 地图设置（以屏幕左上角为原点，地图左上角为锚点）
MAP_X = 60                     # 地图左上角X坐标
MAP_Y = 110                     # 地图左上角Y坐标
MAP_WIDTH = 630                 # 地图宽度
MAP_HEIGHT = 630                # 地图高度

# 地图边界（自动计算，无需修改）
MAP_LEFT = MAP_X
MAP_RIGHT = MAP_X + MAP_WIDTH
MAP_TOP = MAP_Y
MAP_BOTTOM = MAP_Y + MAP_HEIGHT

# 倍速倍率
SPACE_SPEED_MULTIPLIER = 3.0    # 按住空格时的游戏速度倍率

# 反弹偏移角度
BOUNCE_ANGLE_OFFSET = math.radians(20)  # 碰撞后随机偏移角度（弧度制，当前20度）
# 可选值参考：15度=0.262, 20度=0.349, 25度=0.436, 30度=0.524

# ==============================================
# 【UI 设置】
# ==============================================
HP_BAR_WIDTH = 100              # 血条宽度（像素）
HP_BAR_HEIGHT = 15              # 血条高度（像素）
HP_BAR_OFFSET_Y = 25            # 血条距离角色头顶的偏移（像素）

# ==============================================
# 【资源路径】
# ==============================================
IMG_DIR = "assets/image"        # 图片资源目录
SOUND_DIR = "assets/sound"      # 音效资源目录

# ==============================================
# 【音效配置】
# ==============================================
SND_THROW = "assets/sound/floraphonic-swing-whoosh-5-198498.mp3"        # 扔东西音效
SND_GLASS_BREAK = "assets/sound/11325622-glass-breaking-sound-effect-240679.mp3"  # 酒瓶破碎音效
SND_SWORD = "assets/sound/dragon-studio-sword-slice-393847.mp3"         # 挥剑音效
SND_DEATH = "assets/sound/universfield-single-church-bell-156463.mp3"    # 死亡钟声音效
SND_DAYUN_RUSH = "assets/sound/dayun-chongzhuang----audiopapkin-truck-signal-298077.mp3"  # 大运冲撞音效
SND_DAYUN_CHARGE = "assets/sound/dayun-xuli----spinopel-step-on-the-gas-381840.mp3"  # 大运蓄力音效
SND_DAYUN_HIT = "assets/sound/dayun-zhuangji----dragon-studio-car-crash-sound-effect-376874.mp3"  # 大运撞击音效
SND_NAILONG_LAUGH = "assets/sound/NaiLong_PengFuDaXiao.mp3"  # 奶龙大笑音效
SND_GUN_SHOT = "assets/sound/gun.mp3"  # 枪击音效
SND_BURN = "assets/sound/fire----vanzetpictures-fire-457848.mp3"  # 燃烧状态音效
SND_DESPAIR = "assets/sound/juewang----universfield-creaky-darkness-and-eerie-emptiness-152492.mp3"  # 绝望状态音效

# 音量配置（0.0 - 1.0）
SOUND_CONFIG = {
    SND_THROW: 0.5,             # 扔东西音量
    SND_GLASS_BREAK: 0.5,       # 酒瓶破碎音量
    SND_SWORD: 0.5,             # 挥剑音量
    SND_DEATH: 0.7,             # 死亡钟声音量
    SND_DAYUN_RUSH: 0.6,        # 大运冲撞音量
    SND_DAYUN_CHARGE: 0.5,      # 大运蓄力音量
    SND_DAYUN_HIT: 0.7,         # 大运撞击音量
    SND_NAILONG_LAUGH: 0.6,     # 奶龙大笑音量
    SND_GUN_SHOT: 0.5,          # 枪击音量
    SND_BURN: 0.4,              # 燃烧状态音量
    SND_DESPAIR: 0.5            # 绝望状态音量
}

# ==============================================
# 【角色尺寸表】
# ==============================================
SIZE_CHAR_BARTENDER = 80        # 酒保图片尺寸（像素）
SIZE_CHAR_KNIGHT = 90           # 骑士图片尺寸（像素）
SIZE_CHAR_CHEF = 90             # 厨师图片尺寸（像素）
SIZE_CHAR_PASTOR = 80           # 牧师图片尺寸（像素）
SIZE_CHAR_DAYUN = 120           # 大运图片尺寸（像素）
SIZE_CHAR_NAILONG = 80          # 奶龙图片尺寸（像素）

# ==============================================
# 【角色碰撞半径】
# ==============================================
RADIUS_CHAR_BARTENDER = 40      # 酒保碰撞半径（建议为图片尺寸的一半）
RADIUS_CHAR_KNIGHT = 45         # 骑士碰撞半径
RADIUS_CHAR_CHEF = 45           # 厨师碰撞半径
RADIUS_CHAR_PASTOR = 40         # 牧师碰撞半径
RADIUS_CHAR_DAYUN = 60          # 大运碰撞半径
RADIUS_CHAR_NAILONG = 40        # 奶龙碰撞半径

# ==============================================
# 【子弹尺寸表】
# ==============================================
SIZE_BULLET_BOTTLE = 18         # 酒瓶子弹尺寸（像素）
SIZE_BULLET_BACON = 35          # 培根子弹尺寸（像素）
SIZE_BULLET_TOMATO = 30         # 番茄子弹尺寸（像素）
SIZE_BULLET_STRAWBERRY = 25     # 草莓子弹尺寸（像素）
SIZE_BULLET_PIZZA_BASE = 40     # 披萨基础尺寸（像素）
SIZE_BULLET_PIZZA_SCALE = 3.0   # 披萨缩放倍率
SIZE_BULLET_GOLDENCROSS = 30    # 黄金十字架子弹尺寸（像素）

# ==============================================
# 【防具尺寸表】
# ==============================================
SIZE_ARMOR_HOLYCROSS = 110      # 神圣十字架护盾尺寸（像素）

# ==============================================
# 【角色数值定义】
# ==============================================

# 酒保 Bartender
BARTENDER_HP = 910              # 酒保生命值
BARTENDER_ATTACK_INTERVAL = 650 # 酒保攻击间隔（毫秒）
BARTENDER_BULLET_DMG = 65       # 酒瓶伤害
BARTENDER_BULLET_SPEED = 8      # 酒瓶飞行速度

# 骑士 Knight
KNIGHT_HP = 2300                # 骑士生命值
KNIGHT_SPEED = 4                # 骑士移动速度
KNIGHT_DMG = 150                # 骑士近战伤害
KNIGHT_HIT_COOLDOWN = 1000      # 骑士碰撞冷却（毫秒）

# 疯狂厨师 CrazyChef
CHEF_HP = 760                   # 厨师生命值
CHEF_DMG_BACON = 50             # 培根伤害
CHEF_DMG_TOMATO = 20            # 番茄伤害
CHEF_DMG_STRAWBERRY = 20        # 草莓伤害
CHEF_DMG_PIZZA = 555            # 披萨伤害（大招）
CHEF_BULLET_SPEED = 8           # 食材飞行速度
CHEF_COMBO_COOLDOWN = 2000      # 连招冷却（毫秒）
CHEF_COMBO_SUB_INTERVAL = 200   # 连发间隔（毫秒）
CHEF_PIZZA_DELAY = 500          # 披萨触发延迟（毫秒）

# 十字牧师 CrossPastor
PASTOR_HP = 460                 # 牧师生命值
PASTOR_SPEED = 4                # 牧师移动速度
PASTOR_SHOT_INTERVAL = 360      # 牧师攻击间隔（毫秒）
PASTOR_BULLET_DMG = 8           # 黄金十字架伤害
PASTOR_HEAL_ON_HIT = 3          # 命中回血量
PASTOR_SUMMON_THRESHOLD = 400   # 召唤护盾的血量阈值

# 大运 Dayun
DAYUN_HP = 9999                 # 大运生命值
DAYUN_SPEED = 10                 # 大运冲撞速度
DAYUN_DMG = 999                 # 大运近战伤害
DAYUN_CHARGE_TIME = 6000       # 大运蓄力时间（毫秒）
DAYUN_RUSH_TIME = 3000          # 大运冲撞时间（毫秒）
DAYUN_RANGED_VULNERABILITY = 10.0   # 大运冲撞时远程受伤加成倍率（10.0=增加1000%伤害）
DAYUN_MELEE_VULNERABILITY = 10.0     # 大运冲撞时近战受伤加成倍率（4.0=增加400%伤害）
DAYUN_CHARGING_VULNERABILITY = 1.0  # 大运蓄力时受伤加成倍率（1.0=增加100%伤害）

# 变异奶龙 NaiLong
NAILONG_HP = 1500                    # 奶龙生命值
NAILONG_SPEED_NORMAL = 6             # 奶龙常规形态移动速度
NAILONG_SPEED_ANGRY = 15              # 奶龙愤怒形态移动速度
NAILONG_FORM_SWITCH_INTERVAL = 18000 # 奶龙常规形态持续时间（毫秒）
NAILONG_ANGRY_FORM_DURATION = 5000   # 奶龙愤怒形态持续时间（毫秒）
NAILONG_REGEN_AMOUNT = 50           # 奶龙愤怒形态回复量（每秒）
NAILONG_LAUGH_CD = 4000              # 捧腹大笑冷却时间（毫秒）
NAILONG_LAUGH_BOX_DURATION = 2000    # 捧腹大笑受击框显示时间（毫秒）
NAILONG_LAUGH_BOX_SIZE = 150          # 捧腹大笑受击框大小（像素）
NAILONG_LAUGH_DURATION = 6000        # 捧腹大笑持续时间（毫秒）
NAILONG_LAUGH_MARK_WINDOW = 100      # 捧腹大笑标记检测窗口（毫秒）
NAILONG_LAUGH_SCALE_AMPLITUDE = 0.02 # 捧腹大笑红色框缩放幅度（0.02 = 2%）
NAILONG_NOT_FUNNY_HP_THRESHOLD = 0.3   # 不好笑触发血量阈值（30%）
NAILONG_NOT_FUNNY_MARK_THRESHOLD = 2   # 不好笑触发标记层数阈值
NAILONG_NOT_FUNNY_ANGRY_DURATION = 15000  # 不好笑愤怒形态持续时间（毫秒）

# ==============================================
# 【图像资源名称】
# ==============================================
IMG_PASTOR = "CrossPastor"              # 牧师图片名
IMG_BULLET_CROSS = "Bullets_GoldenCross"  # 黄金十字架子弹图片名
IMG_ARMOR_CROSS = "Armor_HolyCross"      # 神圣十字架护盾图片名

# ==============================================
# 【地图资源】
# ==============================================
MAP_TOOLTIP_OPACITY = 255               # 选角界面提示框不透明度（0-255，128=50%）
MAP_TOOLTIP_FONT_SIZE = 14             # 选角界面提示框字体大小（像素）
MAP_BATTLE_OPACITY = 200               # 战斗地图图片不透明度（0-255，255=完全不透明）

# ==============================================
# 【字体配置】
# ==============================================
FONT_BOLD = True                       # 字体是否使用粗体

# ==============================================
# 【标签显示区配置】
# ==============================================
TAG_DISPLAY_FONT_SIZE = 16             # 标签字体大小
TAG_DISPLAY_MAX_HEIGHT = 100           # 标签显示区最大高度（像素）
TAG_DISPLAY_COL_WIDTH = 85             # 每列宽度（像素）
TAG_DISPLAY_COL_GAP = 10               # 列间距（像素）
TAG_DISPLAY_MAX_ROWS = 4               # 每列最多行数
TAG_DISPLAY_P1_X = 200                 # 玩家1标签区X坐标（右对齐，避免与中间vs重叠）
TAG_DISPLAY_P2_X = 550                 # 玩家2标签区X坐标（左对齐，避免与中间vs重叠）
TAG_DISPLAY_Y = 15                     # 标签区Y坐标
BATTLE_TIME_FONT_SIZE = 18             # 对战时间字体大小

# ==============================================
# 【技能名称配置】
# ==============================================
SKILL_NAMES_BARTENDER = ["扔酒瓶"]
SKILL_NAMES_KNIGHT = ["挥剑", "遇强则强"]
SKILL_NAMES_CHEF = ["三种配菜", "合成大披萨"]
SKILL_NAMES_PASTOR = ["黄金十字架", "神圣十字架"]
SKILL_NAMES_DAYUN = ["大运冲击", "刹车片", "为了生活", "大运停车"]
SKILL_NAMES_NAILONG = ["捧腹大笑", "一点也不好笑", "不好笑", "很好笑"]

# ==============================================
# 【道具配置】
# ==============================================
# 通用道具配置（默认值）
PROP_SIZE = 40                         # 地图上道具尺寸（像素）
PROP_PICKUP_RADIUS = 60                # 道具拾取范围（像素）

# 道具独立配置
PROP_CONFIG = {
    "competitor_pistol": {  #手枪
        "spawn_interval": 10000,       # 生成间隔（毫秒）
        "max_on_map": 3,               # 地图上最大数量
        "size": 40,                    # 地图上尺寸（像素）
        "pickup_radius": 60,           # 拾取范围（像素）
        "despawn_time": 5000,          # 消失时间（毫秒）
    },
    "almond_water": {   #杏仁水
        "spawn_interval": 10000,       # 生成间隔（毫秒）
        "max_on_map": 5,               # 地图上最大数量
        "size": 60,                    # 地图上尺寸（像素）
        "pickup_radius": 60,           # 拾取范围（像素）
        "despawn_time": 12000,         # 消失时间（毫秒）
    }
}

# 竞争者手枪
PISTOL_SIZE = 40                       # 角色手中手枪尺寸（像素）
PISTOL_DURATION = 5.0                  # 手枪持续时间（秒）
PISTOL_FIRE_INTERVAL = 2.0             # 手枪射击间隔（秒）
PISTOL_BULLET_SPEED = 20               # 手枪子弹速度
PISTOL_BULLET_DAMAGE = 200             # 手枪子弹伤害
PISTOL_BULLET_SIZE = 20                # 手枪子弹尺寸（像素）

# 杏仁水
ALMOND_WATER_SANITY = 20               # 杏仁水恢复的理智值

MAP_REGISTRY = {
    "white": {
        "name": "白色空间",
        "image": None,
        "description": "默认地图，无任何加成",
        "effect": None,            # 无状态效果
        "prop_spawn": None         # 无道具生成
    },
    "western_world": {
        "name": "西部世界",
        "image": "Map_WesternWorld",
        "description": "每隔10秒在地图上生成一个【竞争者手枪】，拾取后自动射击",
        "effect": None,            # 无状态效果
        "prop_spawn": {
            "types": ["competitor_pistol"],
            "first_delay": 2000,
            "interval": 10000,
            "max_on_map": 3
        }
    },
    "volcano": {
        "name": "奔腾火山",
        "image": "Map_Volcano",
        "description": "所有角色持续燃烧",
        "effect": "每秒-10生命值",
        "prop_spawn": None,        # 无道具生成
        "burn_damage": 10          # 赋予【燃烧10】
    },
    "sea_healing": {
        "name": "治愈之海",
        "image": "Map_SeaHealing",
        "description": "所有角色持续回复",
        "effect": "每秒+20生命值",
        "prop_spawn": None,        # 无道具生成
        "heal_amount": 20          # 赋予【治愈20】
    },
    "backroom": {
        "name": "后室",
        "image": "Map_BackRoom",
        "description": "赋予【理智100】和【恐惧2】，理智归零时获得【绝望】",
        "effect": None,            # 无直接状态效果
        "prop_spawn": {
            "types": ["almond_water"],
            "first_delay": 2000,
            "interval": 10000,
            "max_on_map": 3
        },
        "sanity_initial": 100,     # 赋予【理智100】
        "fear_drain": 3,           # 赋予【恐惧3】
        "despair_percent": 1.0,    # 绝望伤害：每0.1秒扣最大血量的0.1%
        "despair_interval": 0.5    # 绝望间隔：0.1秒
    }
}

# ==============================================
# 【地图状态效果配置】
# 注意：以下变量从MAP_REGISTRY中获取，修改时请修改MAP_REGISTRY中对应的值
# ==============================================
# 奔腾火山：赋予【燃烧10】
MAP_VOLCANO_BURN_DAMAGE = MAP_REGISTRY["volcano"]["burn_damage"]  # 火山地图燃烧伤害（每秒）

# 治愈之海：赋予【治愈20】
MAP_SEA_HEAL_AMOUNT = MAP_REGISTRY["sea_healing"]["heal_amount"]  # 治愈之海回复量（每秒）

# 后室：赋予【理智100】【恐惧3】
BACKROOM_SANITY_INITIAL = MAP_REGISTRY["backroom"]["sanity_initial"]      # 初始理智值
BACKROOM_FEAR_DRAIN = MAP_REGISTRY["backroom"]["fear_drain"]              # 恐惧每秒消耗理智值
BACKROOM_DESPAIR_PERCENT = MAP_REGISTRY["backroom"]["despair_percent"]    # 绝望每次扣除最大血量的百分比
BACKROOM_DESPAIR_INTERVAL = MAP_REGISTRY["backroom"]["despair_interval"]  # 绝望扣除间隔（秒）
ALMOND_WATER_SANITY = 20                # 杏仁水恢复理智值

# ==============================================
# 【护盾数值】
# ==============================================
ARMOR_HOLYCROSS_HP_MAX = 2000           # 护盾最大生命值
ARMOR_HOLYCROSS_ORBIT_RADIUS = 80       # 护盾环绕半径（像素）
ARMOR_HOLYCROSS_ROTATE_SPEED = 0.10     # 护盾旋转速度（弧度/帧）
