"""
角色管理服务
"""
import os
import json
from datetime import datetime
from typing import Dict, List, Optional
from models import db
from models.character import Character
from models.adventure import AdventureLog
from services.ai_service import AIService
from services.file_service import FileService
from utils.validators import validate_character_name, validate_text_field

class CharacterService:
    """角色管理服务类"""
    
    def __init__(self, ai_service: AIService = None):
        self.ai_service = ai_service
        self.file_service = FileService()
    
    def create_character(self, character_data: Dict, image_file=None, portrait_file=None) -> tuple[bool, str, Character]:
        """创建新角色"""
        try:
            # 验证输入数据
            is_valid, error_msg = self._validate_character_data(character_data)
            if not is_valid:
                return False, error_msg, None
            
            # 处理角色图片
            image_path = None
            if image_file:
                success, result = self.file_service.save_character_image(image_file, character_data['name'])
                if success:
                    image_path = result
                else:
                    return False, f"图片保存失败: {result}", None
            
            # 处理立绘图片
            portrait_path = None
            if portrait_file:
                success, result = self.file_service.save_portrait_image(portrait_file, character_data['name'])
                if success:
                    portrait_path = result
                else:
                    return False, f"立绘保存失败: {result}", None
            elif character_data.get('generate_portrait') and self.ai_service:
                # AI生成立绘
                try:
                    portrait_url = self.ai_service.generate_portrait(
                        character_data['name'],
                        character_data['background_story']
                    )
                    if portrait_url:
                        # 如果有生成的URL，保存为文件（这里暂时设为None）
                        portrait_path = None  # 等待图像下载功能实现
                    else:
                        portrait_path = None
                        print("立绘生成失败或不支持，使用默认设置")
                except Exception as e:
                    print(f"AI立绘生成失败: {e}")
                    portrait_path = None
            
            # 创建角色记录
            character = Character(
                name=character_data['name'].strip(),
                image_path=image_path,
                portrait_path=portrait_path,
                background_story=character_data['background_story'].strip(),
                personality_settings=character_data['personality_settings'].strip(),
                is_awakened=False,
                created_at=datetime.utcnow()
            )
            
            db.session.add(character)
            db.session.commit()
            
            return True, "角色创建成功", character
            
        except Exception as e:
            db.session.rollback()
            return False, f"创建角色失败: {str(e)}", None
    
    def get_character_by_id(self, character_id: int) -> Optional[Character]:
        """根据ID获取角色"""
        return Character.query.get(character_id)
    
    def get_all_characters(self) -> List[Character]:
        """获取所有角色"""
        return Character.query.order_by(Character.created_at.desc()).all()
    
    def get_awakened_characters(self) -> List[Character]:
        """获取已觉醒的角色"""
        return Character.query.filter_by(is_awakened=True).order_by(Character.created_at.desc()).all()
    
    def get_unawakened_characters(self) -> List[Character]:
        """获取未觉醒的角色"""
        return Character.query.filter_by(is_awakened=False).order_by(Character.created_at.desc()).all()
    
    def update_character(self, character_id: int, update_data: Dict) -> tuple[bool, str]:
        """更新角色信息"""
        try:
            character = Character.query.get(character_id)
            if not character:
                return False, "角色不存在"
            
            # 验证更新数据
            if 'name' in update_data:
                is_valid, error_msg = validate_character_name(update_data['name'])
                if not is_valid:
                    return False, error_msg
                character.name = update_data['name'].strip()
            
            if 'background_story' in update_data:
                is_valid, error_msg = validate_text_field(
                    update_data['background_story'], 
                    "角色背景", 
                    min_length=10, 
                    max_length=2000
                )
                if not is_valid:
                    return False, error_msg
                character.background_story = update_data['background_story'].strip()
            
            if 'personality_settings' in update_data:
                is_valid, error_msg = validate_text_field(
                    update_data['personality_settings'], 
                    "性格设定", 
                    min_length=10, 
                    max_length=1000
                )
                if not is_valid:
                    return False, error_msg
                character.personality_settings = update_data['personality_settings'].strip()
            
            if 'system_prompt' in update_data:
                character.system_prompt = update_data['system_prompt']
            
            if 'is_awakened' in update_data:
                character.is_awakened = bool(update_data['is_awakened'])
            
            db.session.commit()
            return True, "角色更新成功"
            
        except Exception as e:
            db.session.rollback()
            return False, f"更新角色失败: {str(e)}"
    
    def delete_character(self, character_id: int) -> tuple[bool, str]:
        """删除角色"""
        try:
            character = Character.query.get(character_id)
            if not character:
                return False, "角色不存在"
            
            # 删除关联的文件
            if character.image_path:
                self.file_service.delete_file(character.image_path)
            if character.portrait_path:
                self.file_service.delete_file(character.portrait_path)
            
            # 删除数据库记录（级联删除会自动删除相关的冒险记录和对战记录）
            db.session.delete(character)
            db.session.commit()
            
            return True, "角色删除成功"
            
        except Exception as e:
            db.session.rollback()
            return False, f"删除角色失败: {str(e)}"
    
    def awaken_character(self, character_id: int, system_prompt: str) -> tuple[bool, str]:
        """觉醒角色"""
        try:
            character = Character.query.get(character_id)
            if not character:
                return False, "角色不存在"
            
            character.is_awakened = True
            character.system_prompt = system_prompt
            db.session.commit()
            
            return True, "角色觉醒成功"
            
        except Exception as e:
            db.session.rollback()
            return False, f"角色觉醒失败: {str(e)}"
    
    def get_character_adventure_summary(self, character_id: int) -> str:
        """获取角色冒险经历摘要"""
        character = Character.query.get(character_id)
        if not character:
            return ""
        
        # 获取最新的完成冒险记录
        latest_adventure = AdventureLog.query.filter_by(
            character_id=character_id,
            is_completed=True
        ).order_by(AdventureLog.end_time.desc()).first()
        
        if not latest_adventure:
            return "角色尚未完成任何冒险"
        
        decisions = latest_adventure.get_decisions_log()
        adventure_summary = f"在{latest_adventure.world_name}中完成了{len(decisions)}个关卡的冒险，"
        
        if latest_adventure.is_successful:
            adventure_summary += "成功觉醒了记忆。"
        else:
            adventure_summary += "但未能觉醒记忆。"
        
        # 添加一些决策摘要
        if decisions:
            key_decisions = [d['content'][:50] + "..." for d in decisions[:3]]
            adventure_summary += f"关键决策包括：{'; '.join(key_decisions)}"
        
        return adventure_summary
    
    def _validate_character_data(self, data: Dict) -> tuple[bool, str]:
        """验证角色数据"""
        required_fields = ['name', 'background_story', 'personality_settings']
        
        for field in required_fields:
            if field not in data or not data[field]:
                return False, f"缺少必填字段: {field}"
        
        # 验证角色名称
        is_valid, error_msg = validate_character_name(data['name'])
        if not is_valid:
            return False, error_msg
        
        # 验证背景故事
        is_valid, error_msg = validate_text_field(
            data['background_story'], 
            "角色背景", 
            min_length=10, 
            max_length=2000
        )
        if not is_valid:
            return False, error_msg
        
        # 验证性格设定
        is_valid, error_msg = validate_text_field(
            data['personality_settings'], 
            "性格设定", 
            min_length=10, 
            max_length=1000
        )
        if not is_valid:
            return False, error_msg
        
        return True, "验证通过"
    
    def search_characters(self, query: str, awakened_only: bool = False) -> List[Character]:
        """搜索角色"""
        base_query = Character.query
        
        if awakened_only:
            base_query = base_query.filter_by(is_awakened=True)
        
        if query:
            search_filter = Character.name.contains(query) | \
                          Character.background_story.contains(query) | \
                          Character.personality_settings.contains(query)
            base_query = base_query.filter(search_filter)
        
        return base_query.order_by(Character.created_at.desc()).all()
    
    def get_character_stats(self) -> Dict:
        """获取角色统计信息"""
        total_characters = Character.query.count()
        awakened_characters = Character.query.filter_by(is_awakened=True).count()
        unawakened_characters = total_characters - awakened_characters
        
        return {
            'total': total_characters,
            'awakened': awakened_characters,
            'unawakened': unawakened_characters
        }