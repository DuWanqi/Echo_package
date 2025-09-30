from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

# 初始化SQLAlchemy
db = SQLAlchemy()

def init_db(app):
    """初始化数据库"""
    db.init_app(app)
    
    with app.app_context():
        # 确保数据目录存在
        db_path = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # 创建所有表
        db.create_all()
        print("数据库初始化完成")

def get_db():
    """获取数据库实例"""
    return db