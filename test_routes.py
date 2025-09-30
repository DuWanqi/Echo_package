from app import create_app

app = create_app()

# 测试新路由
with app.test_request_context():
    from flask import url_for
    
    # 测试新对战页面路由
    try:
        new_battle_url = url_for('character.new_battle')
        print(f"新对战页面URL: {new_battle_url}")
    except Exception as e:
        print(f"新对战页面路由错误: {e}")
    
    # 测试对战结果路由
    try:
        battle_result_url = url_for('character.battle_result', battle_id=1)
        print(f"对战结果页面URL: {battle_result_url}")
    except Exception as e:
        print(f"对战结果页面路由错误: {e}")
        
print("路由测试完成")