from . import db
from datetime import datetime
import json

class AdventureLog(db.Model):
    """冒险记录模型"""
    __tablename__ = 'adventure_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    character_id = db.Column(db.Integer, db.ForeignKey('characters.id'), nullable=False)
    world_name = db.Column(db.String(100), nullable=False)  # 世界名称
    chat_history = db.Column(db.Text, default='[]')  # 对话历史(JSON)
    decisions_log = db.Column(db.Text, default='[]')  # 决策记录(JSON)
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    end_time = db.Column(db.DateTime, nullable=True)
    is_completed = db.Column(db.Boolean, default=False)  # 是否完成
    is_successful = db.Column(db.Boolean, default=False)  # 是否成功觉醒
    consistency_score = db.Column(db.Float, default=0.0)  # 一致性得分
    current_stage = db.Column(db.Integer, default=1)  # 当前关卡
    
    def __repr__(self):
        return f'<AdventureLog {self.id} - {self.world_name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'character_id': self.character_id,
            'world_name': self.world_name,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'is_completed': self.is_completed,
            'is_successful': self.is_successful,
            'consistency_score': self.consistency_score,
            'current_stage': self.current_stage
        }
    
    def get_chat_history(self):
        """获取解析后的对话历史"""
        try:
            return json.loads(self.chat_history) if self.chat_history else []
        except json.JSONDecodeError:
            return []
    
    def add_chat_message(self, role, content, stage=None):
        """添加对话消息"""
        history = self.get_chat_history()
        message = {
            'role': role,
            'content': content,
            'timestamp': datetime.utcnow().isoformat(),
            'stage': stage
        }
        history.append(message)
        self.chat_history = json.dumps(history, ensure_ascii=False)
    
    def get_decisions_log(self):
        """获取解析后的决策记录"""
        try:
            return json.loads(self.decisions_log) if self.decisions_log else []
        except json.JSONDecodeError:
            return []
    
    def add_decision(self, stage, decision_type, content):
        """添加决策记录"""
        decisions = self.get_decisions_log()
        decision = {
            'stage': stage,
            'type': decision_type,
            'content': content,
            'timestamp': datetime.utcnow().isoformat()
        }
        decisions.append(decision)
        self.decisions_log = json.dumps(decisions, ensure_ascii=False)