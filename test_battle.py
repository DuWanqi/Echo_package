from app import create_app
from models import db
from models.character import Character
from models.battle import BattleRecord
from services.battle_service import BattleService
from services.ai_service import AIService

app = create_app()

with app.app_context():
    # 检查是否有角色
    characters = Character.query.all()
    print(f"找到 {len(characters)} 个角色")
    
    if len(characters) >= 2:
        # 测试对战服务
        ai_service = AIService("test-key")  # 使用测试key
        # 我们不会实际调用AI，只是测试数据库操作
        
        # 创建一个简单的测试
        character_a = characters[0]
        character_b = characters[1]
        
        print(f"测试角色A: {character_a.name}")
        print(f"测试角色B: {character_b.name}")
        
        # 创建对战记录（使用默认故事）
        battle_record = BattleRecord(
            character_a_id=character_a.id,
            character_b_id=character_b.id,
            battle_story="这是一个测试对战故事",
            battle_summary="测试对战概要",
            winner_id=character_a.id,
            winner_reason="测试获胜原因",
            highlights='["测试精彩片段1", "测试精彩片段2"]'
        )
        
        try:
            db.session.add(battle_record)
            db.session.commit()
            print("✅ 对战记录创建成功")
            
            # 查询对战记录
            retrieved_battle = BattleRecord.query.get(battle_record.id)
            if retrieved_battle:
                print(f"✅ 对战记录查询成功: {retrieved_battle.battle_story}")
                
                # 测试关系
                if retrieved_battle.character_a:
                    print(f"✅ 关联角色A成功: {retrieved_battle.character_a.name}")
                if retrieved_battle.character_b:
                    print(f"✅ 关联角色B成功: {retrieved_battle.character_b.name}")
                if retrieved_battle.winner:
                    print(f"✅ 关联获胜者成功: {retrieved_battle.winner.name}")
                
            # 删除测试记录
            db.session.delete(battle_record)
            db.session.commit()
            print("✅ 测试记录清理成功")
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ 对战记录操作失败: {e}")
    else:
        print("❌ 需要至少2个角色才能测试对战功能")