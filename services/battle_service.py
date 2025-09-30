"""
对战系统服务
"""
import json
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from models import db
from models.character import Character
from models.battle import BattleRecord
from services.ai_service import AIService
from services.character_service import CharacterService

class BattleService:
    """对战系统服务类"""
    
    def __init__(self, ai_service: AIService, character_service: CharacterService):
        self.ai_service = ai_service
        self.character_service = character_service
    
    def create_battle(self, character_a_id: int, character_b_id: int) -> Tuple[bool, str, Optional[BattleRecord]]:
        """创建角色对战"""
        try:
            # 获取角色信息
            character_a = Character.query.get(character_a_id)
            character_b = Character.query.get(character_b_id)
            
            if not character_a or not character_b:
                return False, "角色不存在", None
            
            if not character_a.is_awakened or not character_b.is_awakened:
                return False, "只有已觉醒的角色才能对战", None
            
            if character_a_id == character_b_id:
                return False, "不能与自己对战", None
            
            # 准备角色数据
            character_a_data = {
                'name': character_a.name,
                'background_story': character_a.background_story,
                'adventure_summary': self.character_service.get_character_adventure_summary(character_a_id)
            }
            
            character_b_data = {
                'name': character_b.name,
                'background_story': character_b.background_story,
                'adventure_summary': self.character_service.get_character_adventure_summary(character_b_id)
            }
            
            # 调用AI生成对战故事
            battle_story = self.ai_service.generate_battle_story(character_a_data, character_b_data)
            
            # 确定获胜者
            winner_id = None
            if battle_story.get('winner'):
                if battle_story['winner'] == character_a.name:
                    winner_id = character_a_id
                elif battle_story['winner'] == character_b.name:
                    winner_id = character_b_id
            
            # 创建对战记录
            battle_record = BattleRecord(
                character_a_id=character_a_id,
                character_b_id=character_b_id,
                battle_story=battle_story.get('story', ''),
                battle_summary=battle_story.get('battle_summary', ''),
                winner_id=winner_id,
                winner_reason=battle_story.get('reason', ''),
                highlights=json.dumps(battle_story.get('highlights', []), ensure_ascii=False),
                created_at=datetime.utcnow()
            )
            
            db.session.add(battle_record)
            db.session.commit()
            
            return True, "对战创建成功", battle_record
            
        except Exception as e:
            db.session.rollback()
            return False, f"创建对战失败: {str(e)}", None
    
    def get_battle_by_id(self, battle_id: int) -> Optional[BattleRecord]:
        """根据ID获取对战记录"""
        return BattleRecord.query.get(battle_id)
    
    def get_character_battles(self, character_id: int) -> List[BattleRecord]:
        """获取角色的所有对战记录"""
        return BattleRecord.query.filter(
            (BattleRecord.character_a_id == character_id) | 
            (BattleRecord.character_b_id == character_id)
        ).order_by(BattleRecord.created_at.desc()).all()
    
    def get_recent_battles(self, limit: int = 10) -> List[BattleRecord]:
        """获取最近的对战记录"""
        return BattleRecord.query.order_by(BattleRecord.created_at.desc()).limit(limit).all()
    
    def get_battle_stats(self) -> Dict:
        """获取对战统计信息"""
        try:
            total_battles = BattleRecord.query.count()
            
            # 获取最活跃的角色
            from sqlalchemy import func, or_
            active_characters = db.session.query(
                Character.id,
                Character.name,
                func.count(BattleRecord.id).label('battle_count')
            ).join(
                BattleRecord,
                or_(
                    BattleRecord.character_a_id == Character.id,
                    BattleRecord.character_b_id == Character.id
                )
            ).group_by(Character.id, Character.name).order_by(
                func.count(BattleRecord.id).desc()
            ).limit(5).all()
            
            return {
                'total_battles': total_battles,
                'active_characters': [
                    {'name': char.name, 'battle_count': char.battle_count}
                    for char in active_characters
                ]
            }
        except Exception as e:
            print(f"获取对战统计失败: {e}")
            return {
                'total_battles': 0,
                'active_characters': []
            }
    
    def delete_battle(self, battle_id: int) -> Tuple[bool, str]:
        """删除对战记录"""
        try:
            battle = BattleRecord.query.get(battle_id)
            if not battle:
                return False, "对战记录不存在"
            
            db.session.delete(battle)
            db.session.commit()
            
            return True, "对战记录删除成功"
            
        except Exception as e:
            db.session.rollback()
            return False, f"删除对战记录失败: {str(e)}"