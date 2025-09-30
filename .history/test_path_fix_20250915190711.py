#!/usr/bin/env python3
"""
测试路径修复的脚本
"""
import os
import sys

def test_path_resolution():
    """测试路径解析功能"""
    print("=== 路径解析测试 ===")
    
    # 测试get_base_path函数
    if getattr(sys, 'frozen', False):
        # PyInstaller打包环境
        base_path = sys._MEIPASS
        print(f"PyInstaller环境，基础路径: {base_path}")
    else:
        # 普通Python环境
        base_path = os.path.dirname(os.path.abspath(__file__))
        print(f"Python环境，基础路径: {base_path}")
    
    # 构造数据目录路径
    data_dir = os.path.join(base_path, "data")
    db_path = os.path.join(data_dir, "game.db")
    
    print(f"数据目录: {data_dir}")
    print(f"数据库路径: {db_path}")
    
    # 检查目录是否存在
    if os.path.exists(data_dir):
        print("✓ 数据目录存在")
    else:
        print("⚠ 数据目录不存在，将尝试创建")
        try:
            os.makedirs(data_dir, exist_ok=True)
            print("✓ 数据目录创建成功")
        except Exception as e:
            print(f"❌ 数据目录创建失败: {e}")
    
    # 检查数据库文件
    if os.path.exists(db_path):
        print("✓ 数据库文件存在")
    else:
        print("⚠ 数据库文件不存在")

if __name__ == "__main__":
    test_path_resolution()