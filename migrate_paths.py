#!/usr/bin/env python3
"""
数据库路径格式迁移脚本
将旧的路径格式（static/uploads/...）转换为新格式（uploads/...）
"""
import os
from app import create_app
from models.character import Character
from models import db

def migrate_image_paths():
    """迁移图片路径格式"""
    app = create_app()
    
    with app.app_context():
        print("开始迁移图片路径格式...")
        
        characters = Character.query.all()
        updated_count = 0
        
        for character in characters:
            updated = False
            
            # 更新角色图片路径
            if character.image_path and character.image_path.startswith('static/'):
                old_path = character.image_path
                new_path = character.image_path[7:]  # 去掉 'static/' 前缀
                character.image_path = new_path
                print(f"角色 {character.name} - 图片路径: {old_path} -> {new_path}")
                updated = True
            
            # 更新立绘路径
            if character.portrait_path and character.portrait_path.startswith('static/'):
                old_path = character.portrait_path
                new_path = character.portrait_path[7:]  # 去掉 'static/' 前缀
                character.portrait_path = new_path
                print(f"角色 {character.name} - 立绘路径: {old_path} -> {new_path}")
                updated = True
            
            if updated:
                updated_count += 1
        
        if updated_count > 0:
            db.session.commit()
            print(f"✓ 成功更新 {updated_count} 个角色的路径格式")
        else:
            print("✓ 所有路径格式已是最新，无需更新")

def verify_files():
    """验证文件是否存在"""
    app = create_app()
    
    with app.app_context():
        print("\n验证文件存在性...")
        
        characters = Character.query.all()
        
        for character in characters:
            print(f"\n角色: {character.name}")
            
            # 检查角色图片
            if character.image_path:
                file_path = os.path.join('static', character.image_path)
                if os.path.exists(file_path):
                    print(f"  ✓ 角色图片存在: {file_path}")
                else:
                    print(f"  ❌ 角色图片缺失: {file_path}")
            
            # 检查立绘
            if character.portrait_path:
                file_path = os.path.join('static', character.portrait_path)
                if os.path.exists(file_path):
                    print(f"  ✓ 立绘存在: {file_path}")
                else:
                    print(f"  ❌ 立绘缺失: {file_path}")

if __name__ == "__main__":
    print("=" * 50)
    print("图片路径格式迁移工具")
    print("=" * 50)
    
    # 迁移路径格式
    migrate_image_paths()
    
    # 验证文件
    verify_files()
    
    print("\n迁移完成！")