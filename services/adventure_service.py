"""
冒险流程服务
"""
import json
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from models import db
from models.character import Character
from models.adventure import AdventureLog
from services.ai_service import AIService
from services.character_service import CharacterService

class AdventureService:
    """冒险流程服务类"""
    
    def __init__(self, ai_service: AIService, character_service: CharacterService):
        self.ai_service = ai_service
        self.character_service = character_service
        self.max_stages = 15
        self.worlds = {
            'harry_potter': '哈利波特魔法世界'
        }
    
    def start_adventure(self, character_id: int, world_name: str = 'harry_potter') -> Tuple[bool, str, Optional[AdventureLog]]:
        """开始冒险 - 增强版本"""
        try:
            # 验证角色存在
            character = Character.query.get(character_id)
            if not character:
                return False, "角色不存在", None
            
            # 检查角色是否已经觉醒
            if character.is_awakened:
                return False, "该角色已经觉醒，无需再次冒险", None
            
            # 检查是否有未完成的冒险
            existing_adventure = AdventureLog.query.filter_by(
                character_id=character_id,
                is_completed=False
            ).first()
            
            print(f"🔴 [调试] 检查存在的冒险 - 角色ID: {character_id}")
            
            if existing_adventure:
                print(f"🔴 [调试] 发现未完成的冒险 - ID: {existing_adventure.id}")
                print(f"🔴 [调试] 冒险状态 - 关卡: {existing_adventure.current_stage}, 完成: {existing_adventure.is_completed}")
                
                # 返回存在的冒险记录，让前端处理
                return False, "角色已有进行中的冒险", existing_adventure
            
            print(f"🔴 [调试] 没有发现未完成的冒险，开始创建新冒险")
            
            # 创建新的冒险记录
            adventure = AdventureLog(
                character_id=character_id,
                world_name=self.worlds.get(world_name, '未知世界'),
                chat_history="[]",
                decisions_log="[]",
                start_time=datetime.utcnow(),
                is_completed=False,
                is_successful=False,
                current_stage=1
            )
            
            db.session.add(adventure)
            db.session.commit()
            
            print(f"🔴 [调试] 新冒险创建成功 - ID: {adventure.id}")
            
            return True, "冒险开始成功", adventure
            
        except Exception as e:
            db.session.rollback()
            print(f"🔴 [调试] 开始冒险异常: {str(e)}")
            import traceback
            print(f"🔴 [调试] 详细错误: {traceback.format_exc()}")
            return False, f"开始冒险失败: {str(e)}", None
    
    def get_current_task(self, adventure_id: int) -> Tuple[bool, str, Optional[Dict]]:
        """获取当前任务"""
        try:
            adventure = AdventureLog.query.get(adventure_id)
            if not adventure:
                return False, "冒险记录不存在", None
            
            if adventure.is_completed:
                return False, "冒险已完成", None
            
            character = Character.query.get(adventure.character_id)
            if not character:
                return False, "角色不存在", None
            
            # 获取对话历史
            chat_history = adventure.get_chat_history()
            
            # 调用AI生成任务
            task = self.ai_service.generate_task(
                character_name=character.name,
                character_background=character.background_story,
                chat_history=chat_history,
                current_stage=adventure.current_stage
            )
            
            # 验证任务数据
            if not task or 'stage' not in task:
                return False, "任务生成失败", None
            
            return True, "获取任务成功", task
            
        except Exception as e:
            return False, f"获取任务失败: {str(e)}", None
    
    def submit_decision(self, adventure_id: int, decision_type: str, decision_content: str) -> Tuple[bool, str, Optional[Dict]]:
        """提交决策"""
        try:
            adventure = AdventureLog.query.get(adventure_id)
            if not adventure:
                return False, "冒险记录不存在", None
            
            if adventure.is_completed:
                return False, "冒险已完成", None
            
            # 添加决策记录
            adventure.add_decision(
                stage=adventure.current_stage,
                decision_type=decision_type,
                content=decision_content
            )
            
            # 添加到对话历史
            adventure.add_chat_message(
                role="user",
                content=decision_content,
                stage=adventure.current_stage
            )
            
            # 推进到下一关卡
            adventure.current_stage += 1
            
            # 检查是否完成所有关卡
            if adventure.current_stage > self.max_stages:
                return self._complete_adventure(adventure_id)
            
            db.session.commit()
            
            # 获取下一个任务
            success, message, next_task = self.get_current_task(adventure_id)
            if success:
                return True, "决策提交成功", next_task
            else:
                return False, f"获取下一任务失败: {message}", None
            
        except Exception as e:
            db.session.rollback()
            return False, f"提交决策失败: {str(e)}", None
    
    def _complete_adventure(self, adventure_id: int) -> Tuple[bool, str, Optional[Dict]]:
        """完成冒险并判断觉醒"""
        try:
            adventure = AdventureLog.query.get(adventure_id)
            character = Character.query.get(adventure.character_id)
            
            # 标记冒险完成
            adventure.is_completed = True
            adventure.end_time = datetime.utcnow()
            
            # 获取决策记录
            decisions = adventure.get_decisions_log()
            
            # 调用AI判断角色一致性
            judgment_result = self.ai_service.judge_character_consistency(
                background=character.background_story,
                personality=character.personality_settings,
                decisions=decisions
            )
            
            # 更新冒险结果
            adventure.is_successful = judgment_result.get('is_consistent', False)
            adventure.consistency_score = judgment_result.get('consistency_score', 0.0)
            
            result_data = {
                'adventure_id': adventure_id,
                'is_successful': adventure.is_successful,
                'consistency_score': adventure.consistency_score,
                'feedback': judgment_result.get('feedback', ''),
                'awakening_result': judgment_result.get('awakening_result', '觉醒失败')
            }
            
            # 如果觉醒成功，更新角色状态
            if adventure.is_successful:
                # 生成角色系统提示词
                adventure_summary = self.character_service.get_character_adventure_summary(character.id)
                system_prompt = self.ai_service.generate_character_system_prompt(
                    character_name=character.name,
                    background=character.background_story,
                    personality=character.personality_settings,
                    adventure_summary=adventure_summary
                )
                
                # 觉醒角色
                success, message = self.character_service.awaken_character(
                    character_id=character.id,
                    system_prompt=system_prompt
                )
                
                if success:
                    result_data['system_prompt'] = system_prompt
                    result_data['message'] = "恭喜！角色成功觉醒，已加入角色库！"
                else:
                    result_data['message'] = f"角色觉醒处理失败: {message}"
            else:
                result_data['message'] = "很遗憾，角色未能觉醒。你可以重新开始冒险。"
            
            db.session.commit()
            
            return True, "冒险完成", result_data
            
        except Exception as e:
            db.session.rollback()
            return False, f"完成冒险失败: {str(e)}", None
    
    def abandon_adventure(self, adventure_id: int, save_progress: bool = False) -> Tuple[bool, str]:
        """放弃冒险 - 业界最佳实践 强化版
        
        Args:
            adventure_id: 冒险ID
            save_progress: 是否保存进度
        """
        try:
            print(f"🔴 [调试] 开始退出冒险 - ID: {adventure_id}, 保存进度: {save_progress}")
            
            adventure = AdventureLog.query.get(adventure_id)
            if not adventure:
                print(f"🔴 [调试] 错误: 冒险记录不存在 - ID: {adventure_id}")
                return False, "冒险记录不存在"
            
            print(f"🔴 [调试] 找到冒险记录 - 角色ID: {adventure.character_id}, 关卡: {adventure.current_stage}")
            
            if save_progress:
                # 保存进度：保持冒险状态不变
                print(f"🔴 [调试] 选择保存进度 - 保留冒险记录")
                return True, "进度已保存，下次可以继续冒险"
            else:
                # 不保存进度：彻底删除冒险记录
                print(f"🔴 [调试] 选择不保存进度 - 开始删除冒险记录")
                
                character_id = adventure.character_id
                
                # 使用事务确保数据一致性
                try:
                    # 删除冒险记录
                    db.session.delete(adventure)
                    db.session.flush()  # 刷新但不提交，便于验证
                    
                    # 验证删除操作
                    verify_adventure = AdventureLog.query.get(adventure_id)
                    if verify_adventure is not None:
                        print(f"🔴 [调试] 警告: flush后仍能查到记录，继续删除")
                    
                    # 提交事务
                    db.session.commit()
                    print(f"🔴 [调试] 数据库事务已提交")
                    
                    # 二次验证：新的数据库连接中查询
                    final_check = AdventureLog.query.get(adventure_id)
                    if final_check is None:
                        print(f"🔴 [调试] ✅ 验证成功 - 冒险记录已完全删除")
                        
                        # 三重验证：检查该角色是否还有其他未完成的冒险
                        remaining_adventures = AdventureLog.query.filter_by(
                            character_id=character_id,
                            is_completed=False
                        ).count()
                        print(f"🔴 [调试] 角色 {character_id} 剩余未完成冒险数: {remaining_adventures}")
                        
                        return True, "冒险已彻底退出，可以重新开始冒险"
                    else:
                        print(f"🔴 [调试] ❌ 验证失败 - 冒险记录仍然存在")
                        # 强制再次删除
                        db.session.delete(final_check)
                        db.session.commit()
                        return True, "冒险已强制删除，可以重新开始"
                        
                except Exception as delete_error:
                    print(f"🔴 [调试] 删除操作异常: {delete_error}")
                    db.session.rollback()
                    raise delete_error
                
        except Exception as e:
            db.session.rollback()
            print(f"🔴 [调试] 放弃冒险异常: {str(e)}")
            import traceback
            print(f"🔴 [调试] 详细错误: {traceback.format_exc()}")
            return False, f"放弃冒险失败: {str(e)}"
    
    def get_adventure_by_id(self, adventure_id: int) -> Optional[AdventureLog]:
        """根据ID获取冒险记录"""
        return AdventureLog.query.get(adventure_id)
    
    def get_character_adventures(self, character_id: int) -> List[AdventureLog]:
        """获取角色的所有冒险记录"""
        return AdventureLog.query.filter_by(character_id=character_id).order_by(AdventureLog.start_time.desc()).all()
    
    def get_current_adventure(self, character_id: int) -> Optional[AdventureLog]:
        """获取角色当前的冒险"""
        return AdventureLog.query.filter_by(
            character_id=character_id,
            is_completed=False
        ).first()
    
    def restart_adventure(self, character_id: int) -> Tuple[bool, str, Optional[AdventureLog]]:
        """重新开始冒险"""
        try:
            # 删除未完成的冒险记录
            existing_adventure = AdventureLog.query.filter_by(
                character_id=character_id,
                is_completed=False
            ).first()
            
            if existing_adventure:
                db.session.delete(existing_adventure)
                db.session.commit()
            
            # 开始新的冒险
            return self.start_adventure(character_id)
            
        except Exception as e:
            db.session.rollback()
            return False, f"重新开始冒险失败: {str(e)}", None
    
    def get_adventure_progress(self, adventure_id: int) -> Dict:
        """获取冒险进度"""
        adventure = AdventureLog.query.get(adventure_id)
        if not adventure:
            return {}
        
        decisions = adventure.get_decisions_log()
        
        return {
            'adventure_id': adventure_id,
            'current_stage': adventure.current_stage,
            'max_stages': self.max_stages,
            'progress_percentage': min((adventure.current_stage - 1) / self.max_stages * 100, 100),
            'decisions_count': len(decisions),
            'is_completed': adventure.is_completed,
            'world_name': adventure.world_name,
            'start_time': adventure.start_time.isoformat() if adventure.start_time else None
        }
    
    def get_adventure_stats(self) -> Dict:
        """获取冒险统计信息"""
        total_adventures = AdventureLog.query.count()
        completed_adventures = AdventureLog.query.filter_by(is_completed=True).count()
        successful_adventures = AdventureLog.query.filter_by(is_successful=True).count()
        ongoing_adventures = AdventureLog.query.filter_by(is_completed=False).count()
        
        return {
            'total': total_adventures,
            'completed': completed_adventures,
            'successful': successful_adventures,
            'ongoing': ongoing_adventures,
            'success_rate': (successful_adventures / completed_adventures * 100) if completed_adventures > 0 else 0
        }