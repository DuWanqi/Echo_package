"""
数据验证工具
"""
import os
import re
from PIL import Image
from werkzeug.utils import secure_filename

def validate_image(file) -> tuple[bool, str]:
    """验证上传的图片文件"""
    if not file:
        return False, "未选择文件"
    
    if file.filename == '':
        return False, "文件名为空"
    
    # 检查文件扩展名
    allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
    if not ('.' in file.filename and 
            file.filename.rsplit('.', 1)[1].lower() in allowed_extensions):
        return False, "不支持的文件格式，请上传PNG、JPG、JPEG或GIF格式的图片"
    
    # 检查文件大小（16MB限制）
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)
    
    if file_size > 16 * 1024 * 1024:
        return False, "文件大小不能超过16MB"
    
    # 验证是否为有效图片
    try:
        image = Image.open(file)
        image.verify()
        file.seek(0)  # 重置文件指针
        return True, "验证通过"
    except Exception as e:
        return False, f"无效的图片文件: {str(e)}"

def validate_character_name(name: str) -> tuple[bool, str]:
    """验证角色名称"""
    if not name or not name.strip():
        return False, "角色名称不能为空"
    
    name = name.strip()
    
    if len(name) < 1:
        return False, "角色名称不能为空"
    
    if len(name) > 50:
        return False, "角色名称不能超过50个字符"
    
    # 检查是否包含非法字符
    if re.search(r'[<>:"/\\|?*]', name):
        return False, "角色名称包含非法字符"
    
    return True, "验证通过"

def validate_text_field(text: str, field_name: str, min_length: int = 10, max_length: int = 2000) -> tuple[bool, str]:
    """验证文本字段"""
    if not text or not text.strip():
        return False, f"{field_name}不能为空"
    
    text = text.strip()
    
    if len(text) < min_length:
        return False, f"{field_name}至少需要{min_length}个字符"
    
    if len(text) > max_length:
        return False, f"{field_name}不能超过{max_length}个字符"
    
    return True, "验证通过"

def sanitize_filename(filename: str) -> str:
    """清理文件名"""
    return secure_filename(filename)

def validate_api_key(api_key: str) -> tuple[bool, str]:
    """验证API密钥格式"""
    if not api_key or not api_key.strip():
        return False, "API密钥不能为空"
    
    api_key = api_key.strip()
    
    # OpenRouter API密钥通常以sk-or-开头，但也可能有其他格式
    # 放宽验证条件以支持更多API密钥格式
    if not (api_key.startswith('sk-or-') or api_key.startswith('sk-')):
        return False, "无效的API密钥格式"
    
    if len(api_key) < 10:
        return False, "API密钥长度不足"
    
    return True, "验证通过"