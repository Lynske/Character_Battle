# characters/__init__.py
"""
角色定义层 - 具体角色配置

设计原则：
- 新增角色只需添加配置文件
- 不需要修改任何系统代码
- 不需要继承任何类
"""

import config

from .bartender import create_bartender
from .knight import create_knight
from .chef import create_chef
from .pastor import create_pastor
from .dayun import create_dayun, dayun_update, dayun_render_indicator, dayun_check_collision, dayun_get_shake_offset
from .nailong import create_nailong, nailong_update, nailong_render_indicator

CHARACTER_REGISTRY = {
    "酒保": create_bartender,
    "骑士": create_knight,
    "疯狂厨师": create_chef,
    "十字牧师": create_pastor,
    "大运": create_dayun,
    "变异奶龙": create_nailong
}

CHARACTER_INFO = {
    "酒保": {
        "hp": config.BARTENDER_HP,
        "type": "远程",
        "attack_speed": "中等",
        "damage": str(config.BARTENDER_BULLET_DMG),
        "mechanism": "投掷酒瓶攻击敌人",
        "skills": config.SKILL_NAMES_BARTENDER
    },
    "骑士": {
        "hp": config.KNIGHT_HP,
        "type": "近战",
        "attack_speed": "快",
        "damage": str(config.KNIGHT_DMG),
        "mechanism": "碰撞时造成近战伤害",
        "skills": config.SKILL_NAMES_KNIGHT
    },
    "疯狂厨师": {
        "hp": config.CHEF_HP,
        "type": "远程",
        "attack_speed": "快",
        "damage": f"{config.CHEF_DMG_TOMATO}-{config.CHEF_DMG_PIZZA}",
        "mechanism": "投掷食材攻击敌人",
        "skills": config.SKILL_NAMES_CHEF
    },
    "十字牧师": {
        "hp": config.PASTOR_HP,
        "type": "远程",
        "attack_speed": "中等",
        "damage": str(config.PASTOR_BULLET_DMG),
        "mechanism": "发射十字架并召唤护盾",
        "skills": config.SKILL_NAMES_PASTOR
    },
    "大运": {
        "hp": config.DAYUN_HP,
        "type": "近战",
        "attack_speed": "慢",
        "damage": str(config.DAYUN_DMG),
        "mechanism": "蓄力后冲撞造成巨额伤害",
        "skills": config.SKILL_NAMES_DAYUN
    },
    "变异奶龙": {
        "hp": config.NAILONG_HP,
        "type": "特殊",
        "attack_speed": "无",
        "damage": "0",
        "mechanism": "形态切换机制，无攻击伤害",
        "skills": config.SKILL_NAMES_NAILONG
    }
}

__all__ = [
    'create_bartender',
    'create_knight',
    'create_chef',
    'create_pastor',
    'create_dayun',
    'create_nailong',
    'dayun_update',
    'dayun_render_indicator',
    'dayun_check_collision',
    'nailong_update',
    'nailong_render_indicator',
    'CHARACTER_REGISTRY',
    'CHARACTER_INFO'
]
