# -*- coding: utf-8 -*-
"""
密码条目数据模型

定义 PasswordEntry 类，用于表示一个密码条目，包含标题、用户名、密码、链接、分类、标签等信息。
"""

from datetime import datetime
from typing import List, Optional
from uuid import uuid4

from pydantic import BaseModel

from .link import Link, LinkType


class PasswordEntry(BaseModel):
    """
    密码条目模型

    用于存储和管理单个密码条目的所有相关信息，包括：
    - 基本信息：标题、用户名、密码
    - 关联链接：支持多个链接（网站、应用等）
    - 组织信息：分类和标签
    - 元数据：创建和更新时间
    """

    # 条目唯一标识符，使用 UUID 格式
    id: str
    # 条目标题
    title: str
    # 用户名（可选）
    username: Optional[str] = None
    # 加密后的密码
    password: str
    # 关联的链接列表
    links: List[Link] = []
    # 分类，默认为 "default"
    category: str = "default"
    # 标签列表
    tags: List[str] = []
    # 备注信息
    notes: str = ""
    # 创建时间
    created_at: datetime
    # 更新时间
    updated_at: datetime

    def to_dict(self) -> dict:
        """
        将 PasswordEntry 实例序列化为字典

        用于数据持久化存储或 JSON 序列化。

        Returns:
            dict: 包含所有字段数据的字典，其中 datetime 字段转换为 ISO 格式字符串
        """
        return {
            "id": self.id,
            "title": self.title,
            "username": self.username,
            "password": self.password,
            "links": [link.model_dump() for link in self.links],
            "category": self.category,
            "tags": self.tags,
            "notes": self.notes,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "PasswordEntry":
        """
        从字典反序列化创建 PasswordEntry 实例

        用于从存储中加载数据或从 JSON 反序列化。

        Args:
            data: 包含字段数据的字典，datetime 字段可以是字符串或 datetime 对象

        Returns:
            PasswordEntry: 新创建的 PasswordEntry 实例
        """
        # 处理 datetime 字段
        if isinstance(data.get("created_at"), str):
            data["created_at"] = datetime.fromisoformat(data["created_at"])
        if isinstance(data.get("updated_at"), str):
            data["updated_at"] = datetime.fromisoformat(data["updated_at"])

        # 处理 links 字段，将字典转换为 Link 对象
        if "links" in data and isinstance(data["links"], list):
            data["links"] = [Link(**link) if isinstance(link, dict) else link for link in data["links"]]

        return cls(**data)

    @classmethod
    def generate_id(cls) -> str:
        """
        生成唯一的 UUID 标识符

        用于创建新的 PasswordEntry 实例时生成唯一 ID。

        Returns:
            str: UUID 格式的字符串标识符
        """
        return str(uuid4())

    def update_timestamp(self) -> None:
        """
        更新条目的更新时间戳

        在修改条目信息后调用，自动将 updated_at 设置为当前时间。
        """
        self.updated_at = datetime.now()
