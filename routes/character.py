"""
角色管理路由
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
import os
from models import db
from models.character import Character
from models.database import get_or_create_user_config
from services.ai_service import AIService
from services.character_service import CharacterService
from services.battle_service import BattleService

character_bp = Blueprint('character', __name__)

def get_ai_service():
    """获取AI服务实例"""
    user_config = get_or_create_user_config()
    if not user_config.api_key:
        return None
    return AIService(user_config.api_key, current_app.config['OPENROUTER_API_BASE'])

@character_bp.route('/create', methods=['GET', 'POST'])
def create():
    """创建角色"""
    if request.method == 'GET':
        return render_template('character/create.html')
    
    try:
        # 获取表单数据
        character_data = {
            'name': request.form.get('character_name', '').strip(),
            'background_story': request.form.get('background_story', '').strip(),
            'personality_settings': request.form.get('personality_settings', '').strip(),
            'generate_portrait': request.form.get('generate_portrait') == 'true'
        }
        
        # 获取上传的文件
        character_image = request.files.get('character_image')
        portrait_image = request.files.get('portrait_image')
        
        # 验证必填字段
        if not all([character_data['name'], character_data['background_story'], character_data['personality_settings']]):
            flash('请填写所有必填字段', 'error')
            return render_template('character/create.html')
        
        if not character_image:
            flash('请上传角色图片', 'error')
            return render_template('character/create.html')
        
        # 创建角色服务
        ai_service = get_ai_service()
        character_service = CharacterService(ai_service)
        
        # 创建角色
        success, message, character = character_service.create_character(
            character_data=character_data,
            image_file=character_image,
            portrait_file=portrait_image
        )
        
        if success:
            flash(f'角色「{character.name}」创建成功！', 'success')
            return redirect(url_for('adventure.world_select', character_id=character.id))
        else:
            flash(f'创建失败：{message}', 'error')
            return render_template('character/create.html')
            
    except Exception as e:
        flash(f'创建角色时发生错误：{str(e)}', 'error')
        return render_template('character/create.html')

@character_bp.route('/library')
def library():
    """角色库"""
    try:
        character_service = CharacterService()
        
        # 获取查询参数
        search_query = request.args.get('search', '').strip()
        awakened_only = request.args.get('awakened_only', 'false') == 'true'
        
        # 获取角色列表
        if search_query or awakened_only:
            characters = character_service.search_characters(search_query, awakened_only)
        else:
            characters = character_service.get_all_characters()
        
        # 获取统计信息
        stats = character_service.get_character_stats()
        
        return render_template('character/library.html', 
                             characters=characters,
                             stats=stats,
                             search_query=search_query,
                             awakened_only=awakened_only)
    except Exception as e:
        flash(f'加载角色库失败：{str(e)}', 'error')
        return render_template('character/library.html', 
                             characters=[],
                             stats={'total': 0, 'awakened': 0, 'unawakened': 0})

@character_bp.route('/<int:character_id>')
def detail(character_id):
    """角色详情"""
    try:
        character_service = CharacterService()
        character = character_service.get_character_by_id(character_id)
        
        if not character:
            flash('角色不存在', 'error')
            return redirect(url_for('character.library'))
        
        # 获取冒险历史
        adventure_summary = character_service.get_character_adventure_summary(character_id)
        
        return render_template('character/detail.html', 
                             character=character,
                             adventure_summary=adventure_summary)
    except Exception as e:
        flash(f'加载角色详情失败：{str(e)}', 'error')
        return redirect(url_for('character.library'))

@character_bp.route('/<int:character_id>/chat', methods=['GET', 'POST'])
def chat(character_id):
    """与角色对话"""
    try:
        character_service = CharacterService()
        character = character_service.get_character_by_id(character_id)
        
        if not character:
            flash('角色不存在', 'error')
            return redirect(url_for('character.library'))
        
        if not character.is_awakened:
            flash('该角色尚未觉醒，无法对话', 'warning')
            return redirect(url_for('character.detail', character_id=character_id))
        
        if request.method == 'GET':
            # 初始化对话历史
            chat_history = []
            return render_template('character/chat.html', 
                                 character=character,
                                 chat_history=chat_history)
        
        # 处理POST请求 - 发送消息
        user_message = request.form.get('message', '').strip()
        if not user_message:
            return jsonify({'success': False, 'error': '消息不能为空'})
        
        # 获取AI服务
        ai_service = get_ai_service()
        if not ai_service:
            return jsonify({'success': False, 'error': 'AI服务未配置'})
        
        # 获取历史对话
        chat_history = request.form.get('chat_history', '[]')
        try:
            import json
            chat_history = json.loads(chat_history)
        except:
            chat_history = []
        
        # 调用AI生成回复
        response = ai_service.chat_with_character(
            system_prompt=character.system_prompt,
            user_message=user_message,
            chat_history=chat_history
        )
        
        return jsonify({
            'success': True,
            'response': response,
            'character_name': character.name
        })
        
    except Exception as e:
        if request.method == 'POST':
            return jsonify({'success': False, 'error': str(e)})
        else:
            flash(f'加载对话页面失败：{str(e)}', 'error')
            return redirect(url_for('character.library'))

@character_bp.route('/<int:character_id>/delete', methods=['POST'])
def delete(character_id):
    """删除角色"""
    try:
        character_service = CharacterService()
        character = character_service.get_character_by_id(character_id)
        
        if not character:
            flash('角色不存在', 'error')
            return redirect(url_for('character.library'))
        
        success, message = character_service.delete_character(character_id)
        
        if success:
            flash(f'角色「{character.name}」已删除', 'success')
        else:
            flash(f'删除失败：{message}', 'error')
        
        return redirect(url_for('character.library'))
        
    except Exception as e:
        flash(f'删除角色失败：{str(e)}', 'error')
        return redirect(url_for('character.library'))

@character_bp.route('/battle/fresh/test')
def battle_fresh_test():
    """测试全新的对战页面"""
    # 创建一个测试的对战记录
    from models.battle import BattleRecord
    from models.character import Character
    
    # 获取两个测试角色
    character_a = Character.query.first()
    character_b = Character.query.offset(1).first()
    
    if not character_a or not character_b:
        flash('请先创建至少两个角色', 'error')
        return redirect(url_for('character.library'))
    
    # 创建测试对战记录
    battle_record = BattleRecord(
        character_a_id=character_a.id,
        character_b_id=character_b.id,
        battle_story="这是测试的对战故事内容，用来验证全新的对战界面是否正常工作。",
        battle_summary="测试对战概要",
        winner_id=character_a.id,
        winner_reason="测试获胜原因",
        highlights='["测试精彩片段1", "测试精彩片段2"]'
    )
    
    return render_template('character/battle_fresh.html', battle=battle_record)

@character_bp.route('/battle/fresh/<int:character_a_id>/<int:character_b_id>')
def battle_fresh(character_a_id, character_b_id):
    """全新的对战页面"""
    try:
        # 获取服务
        ai_service = get_ai_service()
        if not ai_service:
            flash('AI服务未配置', 'error')
            return redirect(url_for('character.library'))
        
        character_service = CharacterService(ai_service)
        battle_service = BattleService(ai_service, character_service)
        
        # 创建对战
        success, message, battle_record = battle_service.create_battle(character_a_id, character_b_id)
        
        if success:
            return render_template('character/battle_fresh.html', battle=battle_record)
        else:
            flash(message, 'error')
            return redirect(url_for('character.library'))
            
    except Exception as e:
        flash(f'对战失败：{str(e)}', 'error')
        return redirect(url_for('character.library'))

@character_bp.route('/battle/new', methods=['GET'])
def new_battle():
    """新的对战页面"""
    return render_template('character/battle_new.html')

@character_bp.route('/battle', methods=['POST'])
def battle():
    """角色对战"""
    try:
        character_a_id = request.form.get('character_a_id', type=int)
        character_b_id = request.form.get('character_b_id', type=int)
        
        if not character_a_id or not character_b_id:
            flash('请选择两个角色', 'error')
            return redirect(url_for('character.library'))
        
        # 获取服务
        ai_service = get_ai_service()
        if not ai_service:
            flash('AI服务未配置', 'error')
            return redirect(url_for('character.library'))
        
        character_service = CharacterService(ai_service)
        battle_service = BattleService(ai_service, character_service)
        
        # 创建对战
        success, message, battle_record = battle_service.create_battle(character_a_id, character_b_id)
        
        if success:
            # 重定向到全新的对战结果页面
            return redirect(url_for('character.battle_fresh', character_a_id=character_a_id, character_b_id=character_b_id))
        else:
            flash(message, 'error')
            return redirect(url_for('character.library'))
            
    except Exception as e:
        flash(f'对战失败：{str(e)}', 'error')
        return redirect(url_for('character.library'))

@character_bp.route('/battle/result/<int:battle_id>')
def battle_result_new(battle_id):
    """新的对战结果页面"""
    try:
        battle_service = BattleService(None, None)  # 不需要AI服务
        battle_record = battle_service.get_battle_by_id(battle_id)
        
        if not battle_record:
            flash('对战记录不存在', 'error')
            return redirect(url_for('character.library'))
        
        return render_template('character/battle_new.html', battle=battle_record)
    except Exception as e:
        flash(f'加载对战结果失败：{str(e)}', 'error')
        return redirect(url_for('character.library'))

@character_bp.route('/battle/<int:battle_id>')
def battle_result(battle_id):
    """对战结果页面"""
    try:
        battle_service = BattleService(None, None)  # 不需要AI服务
        battle_record = battle_service.get_battle_by_id(battle_id)
        
        if not battle_record:
            flash('对战记录不存在', 'error')
            return redirect(url_for('character.library'))
        
        return render_template('character/battle_result.html', battle=battle_record)
    except Exception as e:
        flash(f'加载对战结果失败：{str(e)}', 'error')
        return redirect(url_for('character.library'))

@character_bp.route('/api/stats')
def api_stats():
    """获取角色统计API"""
    try:
        character_service = CharacterService()
        stats = character_service.get_character_stats()
        return jsonify({'success': True, 'stats': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})