from . import db
from datetime import datetime
import json

class Character(db.Model):
    """角色模型"""
    __tablename__ = 'characters'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # 角色名称
    image_path = db.Column(db.String(255), nullable=True)  # 原始图片路径
    portrait_path = db.Column(db.String(255), nullable=True)  # 立绘图片路径
    background_story = db.Column(db.Text, nullable=False)  # 角色背景故事
    personality_settings = db.Column(db.Text, nullable=False)  # 性格设定
    system_prompt = db.Column(db.Text, nullable=True)  # AI系统提示词
    is_awakened = db.Column(db.Boolean, default=False)  # 是否已觉醒
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关联关系
    adventure_logs = db.relationship('AdventureLog', backref='character', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Character {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'image_path': self.image_path,
            'portrait_path': self.portrait_path,
            'background_story': self.background_story,
            'personality_settings': self.personality_settings,
            'is_awakened': self.is_awakened,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def get_battle_records(self):
        """获取所有对战记录"""
        from .battle import BattleRecord
        return BattleRecord.query.filter(
            (BattleRecord.character_a_id == self.id) | 
            (BattleRecord.character_b_id == self.id)
        ).all()