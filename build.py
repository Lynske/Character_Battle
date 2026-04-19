import os
import shutil
import PyInstaller.__main__
from win32com.client import Dispatch

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)

EXE_NAME = "Start"
MAIN_FILE = "main_new.py"
GAME_NAME = "Character_Battle"
GAME_DIR = os.path.join(BASE_DIR, f"{GAME_NAME} dit")

print(f"--- 开始打包 ---")

PyInstaller.__main__.run([
    MAIN_FILE,
    '--onedir',
    '--windowed',
    f'--name={EXE_NAME}',
    '--clean',
    '--noconfirm',
    f'--distpath={os.path.join(BASE_DIR, "dist")}',
    f'--workpath={os.path.join(BASE_DIR, "build")}',
    '--add-data=assets;assets',
])

generated_path = os.path.join(BASE_DIR, "dist", EXE_NAME)

if os.path.exists(generated_path):
    if os.path.exists(GAME_DIR):
        shutil.rmtree(GAME_DIR)
    
    shutil.move(generated_path, GAME_DIR)
    
    shortcut_path = os.path.join(BASE_DIR, "开始游戏.lnk")
    target_exe = os.path.join(GAME_DIR, f"{EXE_NAME}.exe")
    
    shell = Dispatch('WScript.Shell')
    shortcut = shell.CreateShortCut(shortcut_path)
    shortcut.Targetpath = target_exe
    shortcut.WorkingDirectory = GAME_DIR
    shortcut.IconLocation = target_exe
    shortcut.save()
    
    shutil.rmtree(os.path.join(BASE_DIR, "dist"), ignore_errors=True)
    shutil.rmtree(os.path.join(BASE_DIR, "build"), ignore_errors=True)
    for file in os.listdir(BASE_DIR):
        if file.endswith(".spec"):
            os.remove(os.path.join(BASE_DIR, file))

    print("\n" + "="*50)
    print("打包完成！")
    print(f"游戏文件目录: {GAME_DIR}")
    print(f"快捷方式: {shortcut_path}")
    print("目录结构:")
    print(f"  {GAME_NAME} dit/")
    print(f"    ├── Start.exe        (启动程序)")
    print(f"    └── _internal/       (依赖文件)")
    print("双击【开始游戏.lnk】即可启动游戏")
    print("="*50)
else:
    print("打包失败！")
