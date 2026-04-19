# Character_Brawl - 人物大乱斗

一个使用 Python + Pygame 开发的 2D 自动战斗对战游戏。

## 游戏介绍

两个角色在地图内随机生成，然后在地图中反弹移动。角色会使用各自的攻击手段攻击敌人。

## 如何运行

### 方法1：直接运行打包版本（推荐，无需环境）
1. 进入 `游戏测试` 文件夹
2. 进入 `Character_Battle dit` 文件夹
3. 双击 `Start.exe` 启动游戏

### 方法2：从源码运行
```bash
pip install pygame
python main_new.py
```

## 操作说明

- **R**: 重新开始游戏
- **S**: 加速游戏进程
- **Space**: 暂停/继续游戏
- **ESC**: 返回主界面

## 角色

- 酒保 (Bartender) - 远程平衡型
- 骑士 (Knight) - 高血量近战坦克
- 疯狂厨师 (CrazyChef) - 爆发型技术位
- 十字牧师 (CrossPastor) - 防御回复型
- 大运 (Dayun) - 冲撞型坦克
- 变异奶龙 (NaiLong) - 特殊机制型

## 开发环境

- Python 3.13
- Pygame
