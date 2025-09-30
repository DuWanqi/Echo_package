"""
设置页面路由
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from models import db
from models.database import get_or_create_user_config
from utils.validators import validate_api_key
from services.ai_service import AIService

settings_bp = Blueprint('settings', __name__)

@settings_bp.route('/')
def index():
    """设置页面"""
    try:
        user_config = get_or_create_user_config()
        print(f"🔴 [调试] 设置页面 - 用户配置 ID: {user_config.id if user_config else 'None'}")
        print(f"🔴 [调试] API密钥状态: {'已设置' if user_config and user_config.api_key else '未设置'}")
        print(f"🔴 [调试] API密钥长度: {len(user_config.api_key) if user_config and user_config.api_key else 0}")
        return render_template('settings/config.html', user_config=user_config)
    except Exception as e:
        print(f"🔴 [调试] 加载设置页面失败: {str(e)}")
        flash(f'加载设置页面失败：{str(e)}', 'error')
        return render_template('settings/config.html', user_config=None)

@settings_bp.route('/config')
def config():
    """设置页面（兼容路由）"""
    return index()

@settings_bp.route('/update', methods=['POST'])
def update():
    """更新设置"""
    try:
        user_config = get_or_create_user_config()
        print(f"🔴 [调试] 更新设置 - 当前配置 ID: {user_config.id}")
        print(f"🔴 [调试] 更新前 API密钥长度: {len(user_config.api_key) if user_config.api_key else 0}")
        
        # 获取表单数据
        api_key = request.form.get('api_key', '').strip()
        preferred_model = request.form.get('preferred_model', 'anthropic/claude-3-haiku').strip()
        
        print(f"🔴 [调试] 提交的API密钥长度: {len(api_key) if api_key else 0}")
        print(f"🔴 [调试] 提交的API密钥前10位: {api_key[:10] if api_key else '无'}")
        
        # 验证API密钥
        if api_key:
            is_valid, error_msg = validate_api_key(api_key)
            if not is_valid:
                flash(f'API密钥无效：{error_msg}', 'error')
                return redirect(url_for('settings.index'))
        
        # 更新配置
        user_config.api_key = api_key if api_key else None
        user_config.preferred_model = preferred_model
        
        db.session.commit()
        
        print(f"🔴 [调试] 更新后API密钥长度: {len(user_config.api_key) if user_config.api_key else 0}")
        print(f"🔴 [调试] 数据库提交成功")
        
        flash('设置已保存', 'success')
        return redirect(url_for('settings.index'))
        
    except Exception as e:
        db.session.rollback()
        print(f"🔴 [调试] 保存设置失败: {str(e)}")
        flash(f'保存设置失败：{str(e)}', 'error')
        return redirect(url_for('settings.index'))

@settings_bp.route('/test-api', methods=['POST'])
def test_api():
    """测试API连接"""
    try:
        api_key = request.form.get('api_key', '').strip()
        
        if not api_key:
            return jsonify({'success': False, 'message': 'API密钥不能为空'})
        
        # 验证API密钥格式
        is_valid, error_msg = validate_api_key(api_key)
        if not is_valid:
            return jsonify({'success': False, 'message': f'API密钥格式错误：{error_msg}'})
        
        # 测试API连接
        ai_service = AIService(api_key)
        is_connected = ai_service.test_connection()
        
        if is_connected:
            return jsonify({'success': True, 'message': 'API连接测试成功！'})
        else:
            return jsonify({'success': False, 'message': 'API连接测试失败，请检查密钥是否正确'})
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'测试失败：{str(e)}'})

@settings_bp.route('/reset', methods=['POST'])
def reset():
    """重置设置"""
    try:
        user_config = get_or_create_user_config()
        
        # 重置为默认值
        user_config.api_key = None
        user_config.preferred_model = 'anthropic/claude-3-haiku'
        user_config.game_settings = '{"theme": "magic", "difficulty": "normal"}'
        
        db.session.commit()
        
        flash('设置已重置为默认值', 'success')
        return redirect(url_for('settings.index'))
        
    except Exception as e:
        db.session.rollback()
        flash(f'重置设置失败：{str(e)}', 'error')
        return redirect(url_for('settings.index'))