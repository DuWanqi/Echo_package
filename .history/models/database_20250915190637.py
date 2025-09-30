from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
import sys

def get_base_path():
    """获取应用的基础路径，兼容PyInstaller打包环境"""
    if getattr(sys, 'frozen', False):
        # 如果是PyInstaller打包的exe环境
        base_path = sys._MEIPASS
    else:
        # 如果是普通Python环境
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return base_path

def init_database(app):
    """初始化数据库"""
    from . import db
    
    # 延迟导入模型，避免循环依赖
    from .user_config import UserConfig
    from .character import Character
    from .adventure import AdventureLog
    from .battle import BattleRecord
    
    db.init_app(app)
    
    with app.app_context():
        # 确保数据目录存在
        db_uri = app.config['SQLALCHEMY_DATABASE_URI']
        if db_uri.startswith('sqlite:///'):
            db_path = db_uri.replace('sqlite:///', '')
            
            # 如果是相对路径，转换为绝对路径
            if not os.path.isabs(db_path):
                # 获取项目根目录
                project_root = get_base_path()
                db_path = os.path.join(project_root, db_path)
            
            # 确保目录存在
            db_dir = os.path.dirname(db_path)
            if db_dir:
                os.makedirs(db_dir, exist_ok=True)
                print(f"数据库目录: {db_dir}")
                print(f"数据库文件路径: {db_path}")
                
                # 检查目录权限
                if not os.access(db_dir, os.W_OK):
                    raise PermissionError(f"无法写入数据库目录: {db_dir}")
        
        # 创建所有表
        db.create_all()
        
        # 创建默认用户配置（如果不存在）
        if not UserConfig.query.first():
            default_config = UserConfig(
                preferred_model='anthropic/claude-3-haiku',
                game_settings='{"theme": "magic", "difficulty": "normal"}'
            )
            db.session.add(default_config)
            db.session.commit()
            print("已创建默认用户配置")
        
        print("数据库初始化完成")

def get_or_create_user_config():
    """获取或创建用户配置"""
    from .user_config import UserConfig
    from . import db
    
    config = UserConfig.query.first()
    if not config:
        config = UserConfig(
            preferred_model='anthropic/claude-3-haiku',
            game_settings='{"theme": "magic", "difficulty": "normal"}'
        )
        db.session.add(config)
        db.session.commit()
    return config