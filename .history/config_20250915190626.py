import os
import sys
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def get_base_path():
    """获取应用的基础路径，兼容PyInstaller打包环境"""
    if getattr(sys, 'frozen', False):
        # 如果是PyInstaller打包的exe环境
        base_path = sys._MEIPASS
    else:
        # 如果是普通Python环境
        base_path = os.path.dirname(os.path.abspath(__file__))
    return base_path

class Config:
    """基础配置类"""
    
    # Flask配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'ai-fantasy-adventure-secret-key-2024'
    
    # 数据库配置
    # 获取项目根目录
    BASE_DIR = get_base_path()
    DATABASE_PATH = os.path.join(BASE_DIR, 'data', 'game.db')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or f'sqlite:///{DATABASE_PATH}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 文件上传配置
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB最大文件大小
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    
    # AI服务配置
    OPENROUTER_API_BASE = 'https://openrouter.ai/api/v1'
    # DEFAULT_MODEL = 'anthropic/claude-3-haiku'
    DEFAULT_MODEL = 'deepseek/deepseek-chat-v3.1:free'
    
    # 游戏配置
    MAX_ADVENTURE_STAGES = 15
    SESSION_TIMEOUT = 3600  # 1小时
    
    # 安全配置
    ALLOWED_HOSTS = ['localhost', '127.0.0.1']
    
class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    
class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    
# 配置字典
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}