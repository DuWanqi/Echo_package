#!/usr/bin/env python3
"""
调试启动脚本 - 用于诊断初始化问题
"""
import os
import sys
import traceback

def debug_imports():
    """调试导入问题"""
    print("=== 调试导入过程 ===")
    
    try:
        print("1. 导入 Flask...")
        import flask
        print(f"   ✓ Flask 版本: {flask.__version__}")
        
        print("2. 导入 Flask-SQLAlchemy...")
        import flask_sqlalchemy
        print(f"   ✓ Flask-SQLAlchemy 版本: {flask_sqlalchemy.__version__}")
        
        print("3. 导入基础库...")
        import requests
        import datetime
        import json
        print("   ✓ 基础库导入成功")
        
        print("4. 导入项目配置...")
        from config import config
        print("   ✓ 配置导入成功")
        
        print("5. 导入模型基础...")
        from models import db
        print("   ✓ 数据库对象导入成功")
        
        print("6. 导入各个模型...")
        from models.user_config import UserConfig
        print("   ✓ UserConfig 模型导入成功")
        
        from models.character import Character
        print("   ✓ Character 模型导入成功")
        
        from models.adventure import AdventureLog
        print("   ✓ AdventureLog 模型导入成功")
        
        from models.battle import BattleRecord
        print("   ✓ BattleRecord 模型导入成功")
        
        print("7. 导入数据库初始化函数...")
        from models.database import init_database, get_or_create_user_config
        print("   ✓ 数据库函数导入成功")
        
        print("8. 导入服务层...")
        from services.ai_service import AIService
        print("   ✓ AI服务导入成功")
        
        return True
        
    except Exception as e:
        print(f"   ❌ 导入失败: {e}")
        traceback.print_exc()
        return False

def debug_app_creation():
    """调试应用创建过程"""
    print("\n=== 调试应用创建过程 ===")
    
    try:
        print("1. 创建 Flask 应用...")
        from flask import Flask
        app = Flask(__name__)
        print("   ✓ Flask 应用创建成功")
        
        print("2. 加载配置...")
        from config import config
        app.config.from_object(config['development'])
        print("   ✓ 配置加载成功")
        print(f"   - 数据库URI: {app.config['SQLALCHEMY_DATABASE_URI']}")
        print(f"   - SECRET_KEY: {app.config['SECRET_KEY'][:10]}...")
        
        print("3. 初始化数据库...")
        from models.database import init_database
        init_database(app)
        print("   ✓ 数据库初始化成功")
        
        print("4. 测试数据库连接...")
        with app.app_context():
            from models.database import get_or_create_user_config
            config_obj = get_or_create_user_config()
            print(f"   ✓ 数据库连接成功，用户配置ID: {config_obj.id}")
        
        print("5. 注册蓝图...")
        from routes.main import main_bp
        from routes.character import character_bp
        from routes.adventure import adventure_bp
        from routes.settings import settings_bp
        
        app.register_blueprint(main_bp)
        app.register_blueprint(character_bp, url_prefix='/character')
        app.register_blueprint(adventure_bp, url_prefix='/adventure')
        app.register_blueprint(settings_bp, url_prefix='/settings')
        print("   ✓ 蓝图注册成功")
        
        return app
        
    except Exception as e:
        print(f"   ❌ 应用创建失败: {e}")
        traceback.print_exc()
        return None

def main():
    """主调试函数"""
    print("🔍 AI异世界冒险游戏 - 启动调试工具")
    print("=" * 50)
    
    # 检查 Python 版本
    print(f"Python 版本: {sys.version}")
    print(f"工作目录: {os.getcwd()}")
    print()
    
    # 调试导入
    if not debug_imports():
        print("\n❌ 导入测试失败，请检查依赖安装")
        return
    
    # 调试应用创建
    app = debug_app_creation()
    if not app:
        print("\n❌ 应用创建失败")
        return
    
    print("\n✅ 所有调试测试通过！")
    print("\n是否要启动应用？(y/N): ", end="")
    response = input().strip().lower()
    
    if response in ['y', 'yes']:
        print("\n🚀 启动应用...")
        print("访问地址: http://localhost:5000")
        print("按 Ctrl+C 停止服务器")
        print()
        
        try:
            app.run(host='127.0.0.1', port=5000, debug=True)
        except KeyboardInterrupt:
            print("\n👋 服务器已停止")

if __name__ == "__main__":
    main()