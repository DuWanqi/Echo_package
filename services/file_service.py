"""
文件处理服务
"""
import os
import uuid
from PIL import Image
import requests
from werkzeug.utils import secure_filename
from utils.validators import validate_image, sanitize_filename

class FileService:
    """文件处理服务类"""
    
    def __init__(self, upload_folder: str = "static/uploads"):
        self.upload_folder = upload_folder
        self.character_folder = os.path.join(upload_folder, "characters")
        self.portrait_folder = os.path.join(upload_folder, "portraits")
        self.allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
        
        # 确保目录存在
        self._ensure_directories()
    
    def _ensure_directories(self):
        """确保必要的目录存在"""
        for folder in [self.upload_folder, self.character_folder, self.portrait_folder]:
            os.makedirs(folder, exist_ok=True)
    
    def save_character_image(self, file, character_name: str = None) -> tuple[bool, str]:
        """保存角色图片"""
        try:
            # 验证文件
            is_valid, message = validate_image(file)
            if not is_valid:
                return False, message
            
            # 生成唯一文件名
            file_id = str(uuid.uuid4())
            file_ext = file.filename.rsplit('.', 1)[1].lower()
            filename = f"{file_id}.{file_ext}"
            file_path = os.path.join(self.character_folder, filename)
            
            # 处理图片
            image = Image.open(file)
            
            # 转换为RGB模式（处理RGBA和其他模式）
            if image.mode in ('RGBA', 'LA', 'P'):
                # 创建白色背景
                background = Image.new('RGB', image.size, (255, 255, 255))
                if image.mode == 'P':
                    image = image.convert('RGBA')
                background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
                image = background
            elif image.mode != 'RGB':
                image = image.convert('RGB')
            
            # 压缩图片（最大800x800像素）
            image.thumbnail((800, 800), Image.Resampling.LANCZOS)
            
            # 保存图片
            image.save(file_path, 'JPEG', quality=85, optimize=True)
            
            # 返回相对于static目录的路径，用于url_for
            relative_path = f"uploads/characters/{filename}"
            return True, relative_path
            
        except Exception as e:
            return False, f"保存图片失败: {str(e)}"
    
    def save_portrait_image(self, file, character_name: str = None) -> tuple[bool, str]:
        """保存角色立绘"""
        try:
            # 验证文件
            is_valid, message = validate_image(file)
            if not is_valid:
                return False, message
            
            # 生成唯一文件名
            file_id = str(uuid.uuid4())
            file_ext = file.filename.rsplit('.', 1)[1].lower()
            filename = f"portrait_{file_id}.{file_ext}"
            file_path = os.path.join(self.portrait_folder, filename)
            
            # 处理立绘图片
            image = Image.open(file)
            
            # 转换为RGB模式
            if image.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', image.size, (255, 255, 255))
                if image.mode == 'P':
                    image = image.convert('RGBA')
                background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
                image = background
            elif image.mode != 'RGB':
                image = image.convert('RGB')
            
            # 立绘通常比较大，限制在512x768
            max_width, max_height = 512, 768
            image.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
            
            # 保存图片
            image.save(file_path, 'JPEG', quality=90, optimize=True)
            
            # 返回相对于static目录的路径，用于url_for
            relative_path = f"uploads/portraits/{filename}"
            return True, relative_path
            
        except Exception as e:
            return False, f"保存立绘失败: {str(e)}"
    
    def download_and_save_image(self, image_url: str, save_type: str = "portrait") -> tuple[bool, str]:
        """从URL下载并保存图片"""
        try:
            # 下载图片
            response = requests.get(image_url, timeout=30)
            response.raise_for_status()
            
            # 生成文件名
            file_id = str(uuid.uuid4())
            filename = f"{save_type}_{file_id}.jpg"
            
            if save_type == "portrait":
                file_path = os.path.join(self.portrait_folder, filename)
            else:
                file_path = os.path.join(self.character_folder, filename)
            
            # 保存原始文件
            with open(file_path, 'wb') as f:
                f.write(response.content)
            
            # 处理图片
            image = Image.open(file_path)
            
            # 转换为RGB模式
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # 调整大小
            if save_type == "portrait":
                image.thumbnail((512, 768), Image.Resampling.LANCZOS)
            else:
                image.thumbnail((800, 800), Image.Resampling.LANCZOS)
            
            # 重新保存处理后的图片
            image.save(file_path, 'JPEG', quality=85, optimize=True)
            
            # 返回相对于static目录的路径，用于url_for
            if save_type == "portrait":
                relative_path = f"uploads/portraits/{filename}"
            else:
                relative_path = f"uploads/characters/{filename}"
            return True, relative_path
            
        except Exception as e:
            return False, f"下载图片失败: {str(e)}"
    
    def delete_file(self, file_path: str) -> bool:
        """删除文件"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception as e:
            print(f"删除文件失败: {e}")
            return False
    
    def get_file_info(self, file_path: str) -> dict:
        """获取文件信息"""
        try:
            if os.path.exists(file_path):
                stat = os.stat(file_path)
                return {
                    'exists': True,
                    'size': stat.st_size,
                    'created': stat.st_ctime,
                    'modified': stat.st_mtime
                }
            return {'exists': False}
        except Exception:
            return {'exists': False}