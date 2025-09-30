"""
主页路由
"""
from flask import Blueprint, render_template, jsonify
from models.character import Character
from models.adventure import AdventureLog
from models.database import get_or_create_user_config
from datetime import datetime, timedelta

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """主页"""
    try:
        # 获取统计数据
        stats = get_game_stats()
        
        # 获取最近活动
        recent_activities = get_recent_activities()
        
        return render_template('index.html', 
                             stats=stats, 
                             recent_activities=recent_activities)
    except Exception as e:
        print(f"主页加载错误: {e}")
        # 返回默认数据
        stats = {
            'characters': {'total': 0, 'awakened': 0},
            'adventures': {'completed': 0}
        }
        return render_template('index.html', 
                             stats=stats, 
                             recent_activities=[])

@main_bp.route('/api/stats')
def api_stats():
    """获取统计数据API"""
    try:
        stats = get_game_stats()
        return jsonify({'success': True, 'stats': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

def get_game_stats():
    """获取游戏统计数据"""
    try:
        # 角色统计
        total_characters = Character.query.count()
        awakened_characters = Character.query.filter_by(is_awakened=True).count()
        
        # 冒险统计
        total_adventures = AdventureLog.query.count()
        completed_adventures = AdventureLog.query.filter_by(is_completed=True).count()
        successful_adventures = AdventureLog.query.filter_by(is_successful=True).count()
        
        success_rate = 0
        if completed_adventures > 0:
            success_rate = (successful_adventures / completed_adventures) * 100
        
        return {
            'characters': {
                'total': total_characters,
                'awakened': awakened_characters,
                'unawakened': total_characters - awakened_characters
            },
            'adventures': {
                'total': total_adventures,
                'completed': completed_adventures,
                'successful': successful_adventures,
                'success_rate': round(success_rate, 1)
            }
        }
    except Exception as e:
        print(f"获取统计数据失败: {e}")
        return {
            'characters': {'total': 0, 'awakened': 0, 'unawakened': 0},
            'adventures': {'total': 0, 'completed': 0, 'successful': 0, 'success_rate': 0}
        }

def get_recent_activities(limit=6):
    """获取最近活动"""
    activities = []
    
    try:
        # 最近创建的角色
        recent_characters = Character.query.order_by(Character.created_at.desc()).limit(3).all()
        for char in recent_characters:
            activities.append({
                'type': 'character_created',
                'message': f'创建了角色「{char.name}」',
                'time': format_time_ago(char.created_at),
                'icon': 'user-plus',
                'color': 'success'
            })
        
        # 最近觉醒的角色
        recent_awakened = Character.query.filter_by(is_awakened=True).order_by(Character.created_at.desc()).limit(3).all()
        for char in recent_awakened:
            activities.append({
                'type': 'character_awakened',
                'message': f'角色「{char.name}」成功觉醒！',
                'time': format_time_ago(char.created_at),
                'icon': 'star',
                'color': 'warning'
            })
        
        # 最近完成的冒险
        recent_adventures = AdventureLog.query.filter_by(is_completed=True).order_by(AdventureLog.end_time.desc()).limit(3).all()
        for adv in recent_adventures:
            character = Character.query.get(adv.character_id)
            if character:
                status = "成功觉醒" if adv.is_successful else "觉醒失败"
                activities.append({
                    'type': 'adventure_completed',
                    'message': f'角色「{character.name}」完成了{adv.world_name}冒险，{status}',
                    'time': format_time_ago(adv.end_time),
                    'icon': 'flag-checkered',
                    'color': 'info'
                })
        
        # 按时间排序并限制数量
        activities.sort(key=lambda x: x['time'], reverse=True)
        return activities[:limit]
        
    except Exception as e:
        print(f"获取最近活动失败: {e}")
        return []

def format_time_ago(timestamp):
    """格式化时间为"几分钟前"的形式"""
    if not timestamp:
        return "未知时间"
    
    try:
        now = datetime.utcnow()
        diff = now - timestamp
        
        if diff.days > 0:
            return f"{diff.days}天前"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours}小时前"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes}分钟前"
        else:
            return "刚刚"
    except Exception:
        return "未知时间"