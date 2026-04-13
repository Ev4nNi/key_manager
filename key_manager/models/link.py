# -*- coding: utf-8 -*-
"""
Link 数据模型

定义链接相关的数据结构，用于存储与密钥条目关联的外部链接信息。
"""

from enum import Enum
from typing import Optional, Dict, Any

from pydantic import BaseModel


class LinkType(str, Enum):
    """
    链接类型枚举
    
    定义不同类型的链接，用于分类管理外部资源。
    
    Attributes:
        website: 网站链接
        database: 数据库连接
        application: 应用程序链接
        other: 其他类型链接
    """
    website = "website"
    database = "database"
    application = "application"
    other = "other"


class Link(BaseModel):
    """
    链接数据模型
    
    用于存储与密钥条目关联的外部链接信息，支持多种链接类型。
    
    Attributes:
        type: 链接类型
        url: 链接地址
        description: 链接描述（可选）
    
    Example:
        >>> link = Link(
        ...     type=LinkType.website,
        ...     url="https://example.com",
        ...     description="示例网站"
        ... )
        >>> link.to_dict()
        {'type': 'website', 'url': 'https://example.com', 'description': '示例网站'}
    """
    
    type: LinkType
    url: str
    description: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """
        将 Link 对象序列化为字典
        
        Returns:
            Dict[str, Any]: 包含链接信息的字典，其中 type 字段转换为字符串值
        
        Example:
            >>> link = Link(type=LinkType.website, url="https://example.com")
            >>> link.to_dict()
            {'type': 'website', 'url': 'https://example.com', 'description': None}
        """
        return {
            "type": self.type.value,
            "url": self.url,
            "description": self.description
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Link":
        """
        从字典反序列化为 Link 对象
        
        Args:
            data: 包含链接信息的字典，必须包含 'type' 和 'url' 字段
        
        Returns:
            Link: 反序列化后的 Link 对象
        
        Raises:
            ValidationError: 当数据验证失败时抛出
        
        Example:
            >>> data = {'type': 'website', 'url': 'https://example.com', 'description': '示例'}
            >>> link = Link.from_dict(data)
            >>> link.type
            <LinkType.website: 'website'>
        """
        return cls(
            type=LinkType(data["type"]),
            url=data["url"],
            description=data.get("description")
        )
