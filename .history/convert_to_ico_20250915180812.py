from PIL import Image

def convert_jpg_to_ico(jpg_path, ico_path, size=(256, 256)):
    """将 JPG 图像转换为 ICO 格式"""
    # 打开 JPG 图像
    image = Image.open(jpg_path)
    
    # 调整图像大小（可选）
    image = image.resize(size, Image.ANTIALIAS)
    
    # 保存为 ICO 格式
    image.save(ico_path, format='ICO', sizes=[size])
    
    print(f"✓ 图标文件已保存为: {ico_path}")

if __name__ == '__main__':
    jpg_path = 'd:/deepseekGame/Echo_package/static/images/icons/game_icon.jpg'
    ico_path = 'd:/deepseekGame/Echo_package/static/images/icons/game_icon.ico'
    convert_jpg_to_ico(jpg_path, ico_path)