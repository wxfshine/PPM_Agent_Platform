"""
文件工具类
统一文件操作，支持文件上传、下载、加密、验证
"""
import os
import hashlib
import shutil
from pathlib import Path
from typing import Optional, List, Tuple
from datetime import datetime
from loguru import logger

from app.config import settings


class FileUtil:
    """文件工具类"""
    
    def __init__(self):
        """初始化文件工具"""
        self.storage_path = Path(settings.file_storage.file_storage_path)
        self.max_size = settings.file_storage.file_max_size
        self.allowed_extensions = settings.file_storage.file_allowed_extensions
        
        # 确保存储目录存在
        self.storage_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"File storage initialized: {self.storage_path}")
    
    def validate_file(self, file_path: str) -> Tuple[bool, str]:
        """
        验证文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            Tuple[bool, str]: (是否验证通过, 错误信息)
        """
        path = Path(file_path)
        
        # 检查文件是否存在
        if not path.exists():
            return False, "File not found"
        
        # 检查文件大小
        file_size = path.stat().st_size
        if file_size > self.max_size:
            return False, f"File size exceeds maximum allowed size ({self.max_size} bytes)"
        
        # 检查文件扩展名
        file_extension = path.suffix.lower()
        if file_extension not in self.allowed_extensions:
            return False, f"File extension not allowed. Allowed: {', '.join(self.allowed_extensions)}"
        
        return True, ""
    
    def generate_file_id(self, filename: str) -> str:
        """
        生成唯一文件ID
        
        Args:
            filename: 文件名
            
        Returns:
            str: 文件ID
        """
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        filename_hash = hashlib.md5(filename.encode()).hexdigest()[:8]
        return f"{timestamp}_{filename_hash}"
    
    def generate_file_path(self, file_id: str, original_filename: str) -> Path:
        """
        生成文件存储路径
        
        Args:
            file_id: 文件ID
            original_filename: 原始文件名
            
        Returns:
            Path: 文件存储路径
        """
        # 使用文件ID的前两位作为子目录，避免单个目录文件过多
        subdir = file_id[:2]
        file_dir = self.storage_path / subdir
        file_dir.mkdir(parents=True, exist_ok=True)
        
        # 保留原始文件扩展名
        file_extension = Path(original_filename).suffix
        return file_dir / f"{file_id}{file_extension}"
    
    def save_file(
        self,
        file_content: bytes,
        file_id: str,
        original_filename: str,
        encrypt: bool = False
    ) -> Tuple[bool, str, Optional[Path]]:
        """
        保存文件
        
        Args:
            file_content: 文件内容
            file_id: 文件ID
            original_filename: 原始文件名
            encrypt: 是否加密存储
            
        Returns:
            Tuple[bool, str, Optional[Path]]: (是否成功, 错误信息, 文件路径)
        """
        try:
            # 验证文件大小
            if len(file_content) > self.max_size:
                return False, f"File size exceeds maximum allowed size", None
            
            # 验证文件扩展名
            file_extension = Path(original_filename).suffix.lower()
            if file_extension not in self.allowed_extensions:
                return False, f"File extension not allowed", None
            
            # 生成文件路径
            file_path = self.generate_file_path(file_id, original_filename)
            
            # 加密文件内容（如果需要）
            if encrypt:
                from app.security.encrypt import EncryptManager
                encrypt_manager = EncryptManager()
                file_content = encrypt_manager.encrypt_data(file_content)
            
            # 保存文件
            file_path.write_bytes(file_content)
            
            logger.info(f"File saved successfully: {file_path}")
            return True, "", file_path
            
        except Exception as e:
            logger.error(f"Failed to save file: {str(e)}")
            return False, f"Failed to save file: {str(e)}", None
    
    def read_file(self, file_path: str, decrypt: bool = False) -> Optional[bytes]:
        """
        读取文件
        
        Args:
            file_path: 文件路径
            decrypt: 是否解密
            
        Returns:
            Optional[bytes]: 文件内容
        """
        try:
            path = Path(file_path)
            
            if not path.exists():
                logger.error(f"File not found: {file_path}")
                return None
            
            file_content = path.read_bytes()
            
            # 解密文件内容（如果需要）
            if decrypt:
                from app.security.encrypt import EncryptManager
                encrypt_manager = EncryptManager()
                file_content = encrypt_manager.decrypt_data(file_content)
            
            return file_content
            
        except Exception as e:
            logger.error(f"Failed to read file: {str(e)}")
            return None
    
    def delete_file(self, file_path: str) -> bool:
        """
        删除文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            bool: 是否删除成功
        """
        try:
            path = Path(file_path)
            
            if not path.exists():
                logger.warning(f"File not found for deletion: {file_path}")
                return True
            
            path.unlink()
            logger.info(f"File deleted successfully: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete file: {str(e)}")
            return False
    
    def copy_file(self, src_path: str, dst_path: str) -> bool:
        """
        复制文件
        
        Args:
            src_path: 源文件路径
            dst_path: 目标文件路径
            
        Returns:
            bool: 是否复制成功
        """
        try:
            src = Path(src_path)
            dst = Path(dst_path)
            
            if not src.exists():
                logger.error(f"Source file not found: {src_path}")
                return False
            
            # 确保目标目录存在
            dst.parent.mkdir(parents=True, exist_ok=True)
            
            # 复制文件
            shutil.copy2(src, dst)
            
            logger.info(f"File copied successfully: {src_path} -> {dst_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to copy file: {str(e)}")
            return False
    
    def move_file(self, src_path: str, dst_path: str) -> bool:
        """
        移动文件
        
        Args:
            src_path: 源文件路径
            dst_path: 目标文件路径
            
        Returns:
            bool: 是否移动成功
        """
        try:
            src = Path(src_path)
            dst = Path(dst_path)
            
            if not src.exists():
                logger.error(f"Source file not found: {src_path}")
                return False
            
            # 确保目标目录存在
            dst.parent.mkdir(parents=True, exist_ok=True)
            
            # 移动文件
            shutil.move(src, dst)
            
            logger.info(f"File moved successfully: {src_path} -> {dst_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to move file: {str(e)}")
            return False
    
    def get_file_info(self, file_path: str) -> Optional[dict]:
        """
        获取文件信息
        
        Args:
            file_path: 文件路径
            
        Returns:
            Optional[dict]: 文件信息
        """
        try:
            path = Path(file_path)
            
            if not path.exists():
                return None
            
            stat = path.stat()
            
            return {
                "path": str(path),
                "name": path.name,
                "size": stat.st_size,
                "extension": path.suffix.lower(),
                "created_time": datetime.fromtimestamp(stat.st_ctime),
                "modified_time": datetime.fromtimestamp(stat.st_mtime),
                "is_file": path.is_file(),
                "is_directory": path.is_dir()
            }
            
        except Exception as e:
            logger.error(f"Failed to get file info: {str(e)}")
            return None
    
    def list_files(self, directory: str = None, pattern: str = "*") -> List[str]:
        """
        列出目录中的文件
        
        Args:
            directory: 目录路径（默认为存储根目录）
            pattern: 文件匹配模式
            
        Returns:
            List[str]: 文件路径列表
        """
        try:
            if directory is None:
                directory = self.storage_path
            
            dir_path = Path(directory)
            
            if not dir_path.exists():
                logger.error(f"Directory not found: {directory}")
                return []
            
            files = list(dir_path.glob(pattern))
            return [str(f) for f in files if f.is_file()]
            
        except Exception as e:
            logger.error(f"Failed to list files: {str(e)}")
            return []
    
    def calculate_file_hash(self, file_path: str, algorithm: str = "sha256") -> Optional[str]:
        """
        计算文件哈希值
        
        Args:
            file_path: 文件路径
            algorithm: 哈希算法（sha256, md5等）
            
        Returns:
            Optional[str]: 文件哈希值
        """
        try:
            path = Path(file_path)
            
            if not path.exists():
                return None
            
            hash_obj = hashlib.new(algorithm)
            
            with open(path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_obj.update(chunk)
            
            return hash_obj.hexdigest()
            
        except Exception as e:
            logger.error(f"Failed to calculate file hash: {str(e)}")
            return None


# 全局文件工具实例
file_util = FileUtil()