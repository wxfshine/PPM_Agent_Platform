"""
基础模型类
所有数据库模型都应继承此类
"""
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, Integer, DateTime, Boolean, Text, Float
from datetime import datetime
from typing import Optional


class Base(DeclarativeBase):
    """所有模型的基类"""
    
    pass


class BaseModel(Base):
    """
    基础模型类
    提供通用字段和方法
    """
    
    __abstract__ = True
    
    # 主键
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    
    # 审计字段
    created_by: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="创建人")
    updated_by: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="更新人")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否删除（软删除）")
    
    def to_dict(self) -> dict:
        """
        将模型转换为字典
        
        Returns:
            dict: 模型字段字典
        """
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
    
    def to_dict_exclude_fields(self, exclude_fields: list = None) -> dict:
        """
        将模型转换为字典，排除指定字段
        
        Args:
            exclude_fields: 要排除的字段列表
            
        Returns:
            dict: 模型字段字典（排除指定字段）
        """
        if exclude_fields is None:
            exclude_fields = []
        
        return {
            c.name: getattr(self, c.name) 
            for c in self.__table__.columns 
            if c.name not in exclude_fields
        }
    
    def to_dict_include_fields(self, include_fields: list) -> dict:
        """
        将模型转换为字典，仅包含指定字段
        
        Args:
            include_fields: 要包含的字段列表
            
        Returns:
            dict: 模型字段字典（仅包含指定字段）
        """
        return {
            c.name: getattr(self, c.name) 
            for c in self.__table__.columns 
            if c.name in include_fields
        }
    
    def update_from_dict(self, data: dict, exclude_fields: list = None):
        """
        从字典更新模型字段
        
        Args:
            data: 字典数据
            exclude_fields: 要排除更新的字段列表
        """
        if exclude_fields is None:
            exclude_fields = ['id', 'created_at', 'created_by']
        
        for key, value in data.items():
            if hasattr(self, key) and key not in exclude_fields:
                setattr(self, key, value)
    
    @classmethod
    def from_dict(cls, data: dict):
        """
        从字典创建模型实例
        
        Args:
            data: 字典数据
            
        Returns:
            cls: 模型实例
        """
        return cls(**data)
    
    def __repr__(self) -> str:
        """
        字符串表示
        
        Returns:
            str: 模型的字符串表示
        """
        class_name = self.__class__.__name__
        return f"<{class_name}(id={self.id})>"
    
    def __str__(self) -> str:
        """
        字符串表示
        
        Returns:
            str: 模型的字符串表示
        """
        return self.__repr__()