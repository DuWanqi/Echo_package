#!/usr/bin/env python3
"""
AI异世界冒险游戏启动脚本
"""
import os
import sys
import subprocess
from pathlib import Path

def get_base_path():
    """获取应用的基础路径，兼容PyInstaller打包环境"""
    if getattr(sys, 'frozen', False):
        # 如果是PyInstaller打包的exe环境
        base_path = sys._MEIPASS
    else:
        # 如果是普通Python环境
        base_path = os.path.dirname(os.path.abspath(__file__))
    return base_path

def check_python_version():
    """检查Python版本"""
    if sys.version_info < (3, 8):
        print("错误：需要Python 3.8或更高版本")
        sys.exit(1)
    print(f"✓ Python版本: {sys.version}")

def install_dependencies():
    """安装依赖包"""
    print("正在检查依赖包...")
    try:
        # 检查关键依赖是否已安装
        import flask, flask_sqlalchemy, requests
        print("✓ 关键依赖包已安装")
    except ImportError:
        print("正在安装依赖包...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            print("✓ 依赖包安装完成")
        except subprocess.CalledProcessError as e:
            print(f"错误：依赖包安装失败 - {e}")
            sys.exit(1)

def setup_directories():
    """创建必要的目录"""
    # 获取项目根目录
    base_dir = get_base_path()
    
    directories = [
        os.path.join(base_dir, "data"),
        os.path.join(base_dir, "static", "uploads", "characters"),
        os.path.join(base_dir, "static", "uploads", "portraits"),
        os.path.join(base_dir, "static", "images", "backgrounds"),
        os.path.join(base_dir, "static", "images", "ui"),
        os.path.join(base_dir, "static", "images", "icons")
    ]
    
    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            print(f"✓ 确保目录存在: {os.path.relpath(directory, base_dir)}")
        except Exception as e:
            print(f"错误：无法创建目录 {directory} - {e}")
            sys.exit(1)
    
    print("✓ 目录结构检查完成")

def initialize_database():
    """动态创建并初始化数据库"""
    base_dir = get_base_path()
    db_file = os.path.join(base_dir, "data", "game.db")
    
    # 检查数据库文件是否存在
    if os.path.exists(db_file):
        print("✓ 数据库文件已存在")
        # 检查文件是否可访问
        try:
            # 尝试打开文件检查是否被占用
            with open(db_file, 'r+b') as f:
                pass
            print("✓ 数据库文件可访问")
        except (PermissionError, OSError) as e:
            print(f"⚠️  数据库文件被占用: {e}")
            print("解决方案:")
            print("1. 关闭所有Python进程和SQLite工具")
            print("2. 重启计算机")
            print("3. 或者手动删除 data/game.db 文件")
            return False
    else:
        print("✓ 数据库文件不存在，将自动创建")
    
    # 初始化Flask应用以创建数据库
    try:
        from app import create_app
        app = create_app()
        
        # 在应用上下文中初始化数据库
        with app.app_context():
            from models.database import get_or_create_user_config
            from models.user_config import UserConfig  # 确保模型已导入
            config = get_or_create_user_config()
            print(f"✓ 数据库初始化成功，用户配置ID: {config.id}")
            
        print("✓ 数据库创建并初始化完成")
        return True
    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("=== AI异世界冒险游戏启动器 ===")
    print()
    
    try:
        # 检查Python版本
        check_python_version()
        
        # 检查是否需要安装依赖
        if not Path("venv").exists() and not Path(".venv").exists():
            print("\n建议：创建虚拟环境")
            print("python -m venv venv")
            print("# Windows: venv\\Scripts\\activate")
            print("# Linux/Mac: source venv/bin/activate")
            print()
        
        # 安装依赖
        install_dependencies()
        
        # 设置目录
        setup_directories()
        
        # 动态创建并初始化数据库
        if not initialize_database():
            return
        
        print("\n=== 启动游戏服务器 ===")
        print("请打开浏览器访问地址开始游戏！: http://localhost:5000")
        print("首次使用请在设置页面配置 OpenRouter API Key")
        print("按 Ctrl+C 停止服务器")
        print()
        
        # 启动Flask应用
        from app import create_app
        app = create_app()
        
        print("\n🚀 启动成功！正在启动Web服务器...")
        
        app.run(
            host='127.0.0.1',
            port=5000,
            debug=False,  # 关闭 debug 模式防止重复启动
            use_reloader=False  # 关闭自动重载
        )
        
    except KeyboardInterrupt:
        print("\n👋 游戏服务器已停止")
    except ImportError as e:
        print(f"\n❌ 导入错误: {e}")
        print("请检查是否已正确安装所有依赖包")
        print("尝试运行: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 启动失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()