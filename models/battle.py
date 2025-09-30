from . import db
from datetime import datetime

class BattleRecord(db.Model):
    """对战记录模型"""
    __tablename__ = 'battle_records'
    
    id = db.Column(db.Integer, primary_key=True)
    character_a_id = db.Column(db.Integer, db.ForeignKey('characters.id'), nullable=False)
    character_b_id = db.Column(db.Integer, db.ForeignKey('characters.id'), nullable=False)
    battle_story = db.Column(db.Text, nullable=False)  # 对战故事
    battle_summary = db.Column(db.Text, nullable=True)  # 战斗概要
    winner_id = db.Column(db.Integer, db.ForeignKey('characters.id'), nullable=True)
    winner_reason = db.Column(db.Text, nullable=True)  # 获胜原因
    highlights = db.Column(db.Text, nullable=True)  # 精彩片段(JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关联关系
    character_a = db.relationship('Character', foreign_keys=[character_a_id], backref='battles_as_a')
    character_b = db.relationship('Character', foreign_keys=[character_b_id], backref='battles_as_b')
    winner = db.relationship('Character', foreign_keys=[winner_id], backref='won_battles')
    
    def __repr__(self):
        return f'<BattleRecord {self.id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'character_a_id': self.character_a_id,
            'character_b_id': self.character_b_id,
            'battle_story': self.battle_story,
            'battle_summary': self.battle_summary,
            'winner_id': self.winner_id,
            'winner_reason': self.winner_reason,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def get_highlights(self):
        """获取精彩片段列表"""
        import json
        try:
            return json.loads(self.highlights) if self.highlights else []
        except json.JSONDecodeError:
            return []