"""
冒险系统路由
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app, session
from models import db
from models.character import Character
from models.adventure import AdventureLog
from models.database import get_or_create_user_config
from services.ai_service import AIService
from services.character_service import CharacterService
from services.adventure_service import AdventureService

adventure_bp = Blueprint('adventure', __name__)

def get_services():
    """获取服务实例"""
    user_config = get_or_create_user_config()
    print(f"🔴 [调试] 获取用户配置: ID={user_config.id if user_config else 'None'}")
    print(f"🔴 [调试] API密钥长度: {len(user_config.api_key) if user_config and user_config.api_key else 0}")
    print(f"🔴 [调试] API密钥前10位: {user_config.api_key[:10] if user_config and user_config.api_key else '无'}")
    
    ai_service = None
    if user_config.api_key:
        print(f"🔴 [调试] 正在初始化AI服务...")
        ai_service = AIService(user_config.api_key, current_app.config['OPENROUTER_API_BASE'])
        print(f"🔴 [调试] AI服务初始化完成")
    else:
        print(f"🔴 [调试] API密钥为空，AI服务为None")
    
    character_service = CharacterService(ai_service)
    adventure_service = AdventureService(ai_service, character_service)
    
    return ai_service, character_service, adventure_service

@adventure_bp.route('/world-select')
@adventure_bp.route('/world-select/<int:character_id>')
def world_select(character_id=None):
    """世界选择页面"""
    try:
        _, character_service, _ = get_services()
        
        # 获取所有未觉醒的角色
        unawakened_characters = character_service.get_unawakened_characters()
        
        selected_character = None
        if character_id:
            selected_character = character_service.get_character_by_id(character_id)
            if selected_character and selected_character.is_awakened:
                flash('该角色已经觉醒，无需再次冒险', 'warning')
                return redirect(url_for('character.detail', character_id=character_id))
        
        # 可用世界列表
        worlds = [
            {
                'id': 'harry_potter',
                'name': '哈利波特魔法世界',
                'description': '进入霍格沃茨魔法学校，从九又四分之三站台开始你的魔法冒险。在这个神奇的世界中，你将面临各种选择和挑战，最终觉醒你的角色记忆。',
                'features': ['魔法学院', '奇幻冒险', '友谊考验'],
                'stages': 15,
                'difficulty': '中等'
            }
        ]
        
        return render_template('adventure/world_select.html',
                             characters=unawakened_characters,
                             selected_character=selected_character,
                             worlds=worlds)
    except Exception as e:
        flash(f'加载世界选择页面失败：{str(e)}', 'error')
        return redirect(url_for('main.index'))

@adventure_bp.route('/start', methods=['POST'])
def start():
    """开始冒险"""
    try:
        # 获取参数
        character_id = request.form.get('character_id', type=int)
        world_name = request.form.get('world_name', 'harry_potter')
        
        if not character_id:
            flash('请选择一个角色', 'error')
            return redirect(url_for('adventure.world_select'))
        
        # 检查API配置
        user_config = get_or_create_user_config()
        if not user_config.api_key:
            flash('请先在设置中配置API密钥', 'warning')
            return redirect(url_for('settings.index'))
        
        # 获取服务
        ai_service, character_service, adventure_service = get_services()
        
        if not ai_service:
            flash('AI服务初始化失败，请检查API配置', 'error')
            return redirect(url_for('settings.index'))
        
        # 开始冒险
        success, message, adventure = adventure_service.start_adventure(character_id, world_name)
        
        if success:
            flash('冒险开始！', 'success')
            return redirect(url_for('adventure.task', adventure_id=adventure.id))
        else:
            if adventure:  # 如果是因为已有冒险，提供选择
                print(f"🔴 [调试] 发现已有冒险 - ID: {adventure.id}")
                flash(f'{message}，是否继续之前的冒险？', 'warning')
                # 直接跳转到现有冒险
                return redirect(url_for('adventure.task', adventure_id=adventure.id))
            else:
                flash(f'开始冒险失败：{message}', 'error')
                return redirect(url_for('adventure.world_select', character_id=character_id))
                return redirect(url_for('adventure.task', adventure_id=adventure.id))
            return redirect(url_for('adventure.world_select'))
            
    except Exception as e:
        flash(f'开始冒险时发生错误：{str(e)}', 'error')
        return redirect(url_for('adventure.world_select'))

@adventure_bp.route('/task/<int:adventure_id>')
def task(adventure_id):
    """当前任务页面"""
    try:
        ai_service, character_service, adventure_service = get_services()
        
        if not ai_service:
            flash('AI服务未配置，请先设置API密钥', 'warning')
            return redirect(url_for('settings.index'))
        
        # 获取当前任务
        success, message, task_data = adventure_service.get_current_task(adventure_id)
        
        if not success:
            flash(f'获取任务失败：{message}', 'error')
            return redirect(url_for('adventure.world_select'))
        
        # 获取冒险信息
        adventure = adventure_service.get_adventure_by_id(adventure_id)
        if not adventure:
            flash('冒险记录不存在', 'error')
            return redirect(url_for('adventure.world_select'))
        
        # 获取角色信息（包括立绘）
        character = character_service.get_character_by_id(adventure.character_id)
        if not character:
            flash('角色信息不存在', 'error')
            return redirect(url_for('adventure.world_select'))
        
        # 调试角色信息
        print(f"🔴 [调试] 角色信息 - ID: {character.id}, 名称: {character.name}")
        print(f"🔴 [调试] 角色立绘路径: {character.portrait_path}")
        print(f"🔴 [调试] 角色图片路径: {character.image_path}")
        
        # 根据任务类型渲染不同模板
        if task_data.get('type') == 'choice':
            return render_template('adventure/choice_task.html',
                                 task=task_data,
                                 adventure_id=adventure_id,
                                 adventure=adventure,
                                 character=character)
        else:
            return render_template('adventure/open_task.html',
                                 task=task_data,
                                 adventure_id=adventure_id,
                                 adventure=adventure,
                                 character=character)
            
    except Exception as e:
        flash(f'加载任务页面失败：{str(e)}', 'error')
        return redirect(url_for('adventure.world_select'))

@adventure_bp.route('/submit', methods=['POST'])
def submit_decision():
    """提交决策"""
    try:
        # 获取参数
        adventure_id = request.form.get('adventure_id', type=int)
        decision_type = request.form.get('decision_type')
        decision_content = request.form.get('decision_content', '').strip()
        
        if not all([adventure_id, decision_type, decision_content]):
            return jsonify({'success': False, 'message': '参数不完整'})
        
        # 获取服务
        ai_service, character_service, adventure_service = get_services()
        
        if not ai_service:
            return jsonify({'success': False, 'message': 'AI服务未配置'})
        
        # 提交决策
        success, message, result_data = adventure_service.submit_decision(
            adventure_id=adventure_id,
            decision_type=decision_type,
            decision_content=decision_content
        )
        
        if success:
            if result_data and 'adventure_id' in result_data:
                # 冒险完成
                return jsonify({
                    'success': True,
                    'adventure_complete': True,
                    'result_url': url_for('adventure.result', adventure_id=adventure_id)
                })
            else:
                # 继续下一个任务
                return jsonify({
                    'success': True,
                    'next_task': True,
                    'redirect_url': url_for('adventure.task', adventure_id=adventure_id)
                })
        else:
            return jsonify({'success': False, 'message': message})
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'提交失败：{str(e)}'})

@adventure_bp.route('/abandon', methods=['POST'])
def abandon():
    """放弃冒险 - 增强版本"""
    try:
        print(f"🔴 [调试] 接收到退出冒险请求")
        
        adventure_id = request.form.get('adventure_id', type=int)
        save_progress = request.form.get('save_progress') == 'true'
        
        print(f"🔴 [调试] 请求参数 - adventure_id: {adventure_id}, save_progress: {save_progress}")
        
        if not adventure_id:
            print(f"🔴 [调试] 错误: adventure_id 参数缺失")
            return jsonify({'success': False, 'message': 'adventure_id参数错误'})
        
        # 获取服务
        ai_service, character_service, adventure_service = get_services()
        print(f"🔴 [调试] 服务初始化完成")
        
        # 放弃冒险
        success, message = adventure_service.abandon_adventure(adventure_id, save_progress)
        print(f"🔴 [调试] 放弃冒险结果 - success: {success}, message: {message}")
        
        if success:
            redirect_url = url_for('character.library')
            print(f"🔴 [调试] 操作成功，返回结果 - redirect_url: {redirect_url}")
            return jsonify({
                'success': True, 
                'message': message,
                'redirect_url': redirect_url
            })
        else:
            print(f"🔴 [调试] 操作失败 - {message}")
            return jsonify({'success': False, 'message': message})
            
    except Exception as e:
        error_msg = f'放弃冒险失败：{str(e)}'
        print(f"🔴 [调试] 路由层异常: {error_msg}")
        import traceback
        print(f"🔴 [调试] 详细错误: {traceback.format_exc()}")
        return jsonify({'success': False, 'message': error_msg})
@adventure_bp.route('/result/<int:adventure_id>')
def result(adventure_id):
    """冒险结果页面"""
    try:
        ai_service, character_service, adventure_service = get_services()
        
        # 获取冒险记录
        adventure = adventure_service.get_adventure_by_id(adventure_id)
        if not adventure:
            flash('冒险记录不存在', 'error')
            return redirect(url_for('adventure.world_select'))
        
        if not adventure.is_completed:
            flash('冒险尚未完成', 'warning')
            return redirect(url_for('adventure.task', adventure_id=adventure_id))
        
        # 获取角色信息
        character = character_service.get_character_by_id(adventure.character_id)
        
        # 获取决策记录
        decisions = adventure.get_decisions_log()
        
        # 如果冒险已完成，重新获取AI的feedback分析
        feedback = ""
        if adventure.is_completed and ai_service:
            try:
                # 重新调用AI判断来获取feedback
                judgment_result = ai_service.judge_character_consistency(
                    background=character.background_story,
                    personality=character.personality_settings,
                    decisions=decisions
                )
                feedback = judgment_result.get('feedback', '')
                print(f"🔴 [调试] 重新获取feedback: {feedback[:100]}...")
            except Exception as e:
                print(f"⚠️ [调试] 获取feedback失败: {e}")
                feedback = "无法获取详细分析说明"
        
        # 准备结果数据
        result_data = {
            'adventure': adventure,
            'character': character,
            'decisions_count': len(decisions),
            'is_successful': adventure.is_successful,
            'consistency_score': adventure.consistency_score,
            'world_name': adventure.world_name,
            'feedback': feedback  # 添加feedback字段
        }
        
        return render_template('adventure/result.html', **result_data)
        
    except Exception as e:
        flash(f'加载结果页面失败：{str(e)}', 'error')
        return redirect(url_for('adventure.world_select'))

@adventure_bp.route('/restart/<int:character_id>')
def restart(character_id):
    """重新开始冒险"""
    try:
        ai_service, character_service, adventure_service = get_services()
        
        # 重新开始冒险
        success, message, adventure = adventure_service.restart_adventure(character_id)
        
        if success:
            flash('重新开始冒险！', 'success')
            return redirect(url_for('adventure.task', adventure_id=adventure.id))
        else:
            flash(f'重新开始失败：{message}', 'error')
            return redirect(url_for('adventure.world_select', character_id=character_id))
            
    except Exception as e:
        flash(f'重新开始冒险失败：{str(e)}', 'error')
        return redirect(url_for('adventure.world_select', character_id=character_id))

@adventure_bp.route('/progress/<int:adventure_id>')
def progress(adventure_id):
    """获取冒险进度API"""
    try:
        ai_service, character_service, adventure_service = get_services()
        progress_data = adventure_service.get_adventure_progress(adventure_id)
        return jsonify({'success': True, 'progress': progress_data})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@adventure_bp.route('/api/stats')
def api_stats():
    """获取冒险统计API"""
    try:
        ai_service, character_service, adventure_service = get_services()
        stats = adventure_service.get_adventure_stats()
        return jsonify({'success': True, 'stats': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})