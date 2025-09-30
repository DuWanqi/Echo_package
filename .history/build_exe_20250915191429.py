#!/usr/bin/env python3
"""
AI异世界冒险游戏打包脚本
用于将Flask应用打包成Windows可执行文件
"""
import os
import sys
import subprocess
from pathlib import Path

def get_base_path():
    """获取应用的基础路径"""
    return os.path.dirname(os.path.abspath(__file__))

def create_spec_file():
    """创建PyInstaller spec文件"""
    project_root = get_base_path()
    data_dir = os.path.join(project_root, 'data')
    static_dir = os.path.join(project_root, 'static')
    templates_dir = os.path.join(project_root, 'templates')
    
    spec_content = f'''
# -*- mode: python ; coding: utf-8 -*-

import os
import sys
from pathlib import Path

# 获取项目根目录
project_root = r'{project_root}'
data_dir = r'{data_dir}'
static_dir = r'{static_dir}'
templates_dir = r'{templates_dir}'

block_cipher = None

a = Analysis(
    ['run_game.py'],
    pathex=[project_root],
    binaries=[],
    datas=[
        (data_dir, 'data'),
        (static_dir, 'static'),
        (templates_dir, 'templates'),
    ],
    hiddenimports=[
        'flask',
        'flask_sqlalchemy',
        'requests',
        'PIL',
        'aiohttp',
        'dotenv',
        'uuid',
        'routes.main',
        'routes.character',
        'routes.adventure',
        'routes.settings',
        'models.character',
        'models.adventure',
        'models.battle',
        'models.user_config',
        'models.database',
        'services.ai_service',
        'services.character_service',
        'services.adventure_service',
        'services.battle_service',
        'services.file_service',
        'utils.prompts',
        'utils.validators',
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='AI异世界冒险游戏',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='static/images/icons/game_icon.ico'  # 如果有图标文件的话
)
'''
    
    with open('game.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    print("✓ 创建spec文件完成")

def check_icon_file():
    """检查图标文件是否存在，如果不存在则创建一个简单的"""
    icon_dir = Path('static/images/icons')
    icon_dir.mkdir(parents=True, exist_ok=True)
    icon_path = icon_dir / 'game_icon.ico'
    
    # 如果图标文件不存在，我们创建一个简单的文本文件作为占位
    # 实际使用中，你应该提供一个真正的.ico文件
    if not icon_path.exists():
        print("⚠️  图标文件不存在，将使用默认图标")
        # 这里我们简单地创建一个空文件作为占位
        icon_path.touch()
    
    return str(icon_path)

def main():
    """主函数"""
    print("=== AI异世界冒险游戏打包工具 ===")
    print()
    
    # 检查PyInstaller是否已安装
    try:
        import PyInstaller
        print("✓ PyInstaller已安装")
    except ImportError:
        print("❌ 未找到PyInstaller，请先安装：pip install pyinstaller")
        sys.exit(1)
    
    # 创建必要的目录
    dirs_to_create = [
        'dist',
        'build',
        'data',
        'static/uploads/characters',
        'static/uploads/portraits',
        'static/images/backgrounds',
        'static/images/ui',
        'static/images/icons'
    ]
    
    for dir_path in dirs_to_create:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"✓ 确保目录存在: {dir_path}")
    
    # 检查图标文件
    icon_path = check_icon_file()
    
    # 创建spec文件
    create_spec_file()
    
    print("\n=== 开始打包 ===")
    try:
        # 使用PyInstaller打包
        subprocess.run([
            sys.executable, '-m', 'PyInstaller',
            '--name', 'AI异世界冒险游戏',
            '--onefile',
            '--console',
            '--add-data', 'data;data',
            '--add-data', 'static;static',
            '--add-data', 'templates;templates',
            '--hidden-import', 'flask',
            '--hidden-import', 'flask_sqlalchemy',
            '--hidden-import', 'requests',
            '--hidden-import', 'PIL',
            '--hidden-import', 'aiohttp',
            '--hidden-import', 'dotenv',
            '--hidden-import', 'uuid',
            '--hidden-import', 'routes.main',
            '--hidden-import', 'routes.character',
            '--hidden-import', 'routes.adventure',
            '--hidden-import', 'routes.settings',
            '--hidden-import', 'models.character',
            '--hidden-import', 'models.adventure',
            '--hidden-import', 'models.battle',
            '--hidden-import', 'models.user_config',
            '--hidden-import', 'models.database',
            '--hidden-import', 'services.ai_service',
            '--hidden-import', 'services.character_service',
            '--hidden-import', 'services.adventure_service',
            '--hidden-import', 'services.battle_service',
            '--hidden-import', 'services.file_service',
            '--hidden-import', 'utils.prompts',
            '--hidden-import', 'utils.validators',
            'run_game.py'
        ], check=True)
        
        print("\n✅ 打包完成！")
        print("可执行文件位置: dist/AI异世界冒险游戏.exe")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 打包失败: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 打包过程中出现错误: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()