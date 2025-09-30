from app import create_app
from models import db
from models.character import Character
from models.battle import BattleRecord

app = create_app()

with app.app_context():
    # 检查表是否存在
    inspector = db.inspect(db.engine)
    tables = inspector.get_table_names()
    print("数据库中的表:", tables)
    
    # 检查BattleRecord表的列
    if 'battle_records' in tables:
        columns = inspector.get_columns('battle_records')
        print("\nBattleRecord表的列:")
        for column in columns:
            print(f"  {column['name']}: {column['type']}")
    
    # 检查Character表的列
    if 'characters' in tables:
        columns = inspector.get_columns('characters')
        print("\nCharacter表的列:")
        for column in columns:
            print(f"  {column['name']}: {column['type']}")
    
    print("\n测试完成")