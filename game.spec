
# -*- mode: python ; coding: utf-8 -*-

import os
import sys
from pathlib import Path

# 获取项目根目录
project_root = r'D:\deepseekGame\Echo_package'
data_dir = r'D:\deepseekGame\Echo_package\data'
static_dir = r'D:\deepseekGame\Echo_package\static'
templates_dir = r'D:\deepseekGame\Echo_package\templates'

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
    hooksconfig={},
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
