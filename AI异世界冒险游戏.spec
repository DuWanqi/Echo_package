# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['run_game.py'],
    pathex=[],
    binaries=[],
    datas=[('data', 'data'), ('static', 'static'), ('templates', 'templates')],
    hiddenimports=['flask', 'flask_sqlalchemy', 'requests', 'PIL', 'aiohttp', 'dotenv', 'uuid', 'routes.main', 'routes.character', 'routes.adventure', 'routes.settings', 'models.character', 'models.adventure', 'models.battle', 'models.user_config', 'models.database', 'services.ai_service', 'services.character_service', 'services.adventure_service', 'services.battle_service', 'services.file_service', 'utils.prompts', 'utils.validators'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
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
)
