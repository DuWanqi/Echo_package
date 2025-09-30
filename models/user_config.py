from . import db
from datetime import datetime
from sqlalchemy import text
from . import db

class UserConfig(db.Model):
    """用户配置模型"""
    __tablename__ = 'user_config'
    
    id = db.Column(db.Integer, primary_key=True)
    api_key = db.Column(db.Text, nullable=True)  # OpenRouter API密钥
    preferred_model = db.Column(db.String(100), default='anthropic/claude-3-haiku')
    game_settings = db.Column(db.Text, nullable=True)  # JSON格式的游戏设置
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<UserConfig {self.id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'api_key': self.api_key[:10] + '...' if self.api_key else None,
            'preferred_model': self.preferred_model,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }