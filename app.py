from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
import os
from datetime import datetime
from config import config
from models import db
from models.database import init_database, get_or_create_user_config
from services.ai_service import AIService
from services.character_service import CharacterService
from services.adventure_service import AdventureService

def create_app(config_name='development'):
    """创建Flask应用"""
    app = Flask(__name__)
    
    # 加载配置
    app.config.from_object(config[config_name])
    
    # 初始化数据库
    init_database(app)
    
    # 注册蓝图
    from routes.main import main_bp
    from routes.character import character_bp
    from routes.adventure import adventure_bp
    from routes.settings import settings_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(character_bp, url_prefix='/character')
    app.register_blueprint(adventure_bp, url_prefix='/adventure')
    app.register_blueprint(settings_bp, url_prefix='/settings')
    
    # 错误处理
    @app.errorhandler(404)
    def not_found(error):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return render_template('errors/500.html'), 500
    
    # 模板上下文处理器
    @app.context_processor
    def inject_user():
        """注入用户配置到模板上下文"""
        user_config = get_or_create_user_config()
        return {'user_config': user_config}
    
    @app.template_filter('image_url')
    def image_url_filter(image_path):
        """处理图片路径，兼容旧格式"""
        if not image_path:
            return ''
        
        # 如果路径以static/开头，去掉static/前缀
        if image_path.startswith('static/'):
            return url_for('static', filename=image_path[7:])  # 去掉 'static/' 前缀
        else:
            # 新格式，直接使用
            return url_for('static', filename=image_path)
    
    return app

# 注意：请使用 run_game.py 启动应用，而不是直接运行此文件