# -*- coding: utf-8 -*-
"""
Obsidian 存储模块

提供基于 Obsidian vault 的密码条目存储功能，使用 Markdown 文件和 YAML frontmatter 存储数据。
"""

import os
import re
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import yaml

from ..core.encryption import Encryptor, EncryptionError, DecryptionError
from ..models.password_entry import PasswordEntry
from ..models.link import Link


class ObsidianStorage:
    """
    Obsidian 存储类

    使用 Obsidian vault 作为存储后端，将密码条目保存为 Markdown 文件。
    每个条目文件包含 YAML frontmatter（存储元数据）和正文内容（存储备注）。
    """

    def __init__(self, vault_path: str, encryptor: Encryptor):
        """
        初始化 Obsidian 存储

        Args:
            vault_path: Obsidian vault 的根目录路径
            encryptor: 加密器实例，用于加密/解密密码字段

        Raises:
            ValueError: vault_path 不存在或不是目录时抛出
        """
        self.vault_path = Path(vault_path)
        self.encryptor = encryptor

        # 验证 vault 路径
        if not self.vault_path.exists():
            raise ValueError(f"Vault 路径不存在: {vault_path}")
        if not self.vault_path.is_dir():
            raise ValueError(f"Vault 路径不是目录: {vault_path}")

        # 创建条目存储目录
        self.entries_dir = self.vault_path / "password_entries"
        self.entries_dir.mkdir(exist_ok=True)

    def add_entry(self, entry: PasswordEntry) -> str:
        """
        保存新条目到 vault

        将密码条目保存为 Markdown 文件，密码字段会被加密存储。

        Args:
            entry: 要保存的密码条目对象

        Returns:
            str: 条目的唯一标识符

        Raises:
            EncryptionError: 加密密码失败时抛出
            IOError: 文件写入失败时抛出
        """
        # 加密密码字段
        encrypted_password = self.encryptor.encrypt(entry.password)

        # 准备 frontmatter 数据
        frontmatter = {
            "id": entry.id,
            "title": entry.title,
            "username": entry.username,
            "password": encrypted_password,
            "links": [link.to_dict() for link in entry.links],
            "category": entry.category,
            "tags": entry.tags,
            "created_at": entry.created_at.isoformat(),
            "updated_at": entry.updated_at.isoformat(),
        }

        # 创建 Markdown 内容
        content = self._create_markdown_content(frontmatter, entry.notes)

        # 写入文件
        file_path = self.entries_dir / f"{entry.id}.md"
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
        except IOError as e:
            raise IOError(f"写入条目文件失败: {str(e)}") from e

        return entry.id

    def get_entry(self, entry_id: str) -> Optional[PasswordEntry]:
        """
        读取条目文件

        从 Markdown 文件中读取条目数据，解析 frontmatter 和内容，并解密密码字段。

        Args:
            entry_id: 条目的唯一标识符

        Returns:
            Optional[PasswordEntry]: 条目对象，如果条目不存在则返回 None

        Raises:
            DecryptionError: 解密密码失败时抛出
        """
        file_path = self.entries_dir / f"{entry_id}.md"

        # 检查文件是否存在
        if not file_path.exists():
            return None

        # 读取文件内容
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
        except IOError as e:
            raise IOError(f"读取条目文件失败: {str(e)}") from e

        # 解析 frontmatter 和正文
        frontmatter, notes = self._parse_markdown_content(content)

        if not frontmatter:
            return None

        # 解密密码字段
        try:
            decrypted_password = self.encryptor.decrypt(frontmatter["password"])
        except DecryptionError as e:
            raise DecryptionError(f"解密密码失败: {str(e)}") from e

        # 构建 PasswordEntry 对象
        entry_data = {
            "id": frontmatter["id"],
            "title": frontmatter["title"],
            "username": frontmatter.get("username"),
            "password": decrypted_password,
            "links": [Link(**link) if isinstance(link, dict) else link
                     for link in frontmatter.get("links", [])],
            "category": frontmatter.get("category", "default"),
            "tags": frontmatter.get("tags", []),
            "notes": notes,
            "created_at": datetime.fromisoformat(frontmatter["created_at"]),
            "updated_at": datetime.fromisoformat(frontmatter["updated_at"]),
        }

        return PasswordEntry(**entry_data)

    def update_entry(self, entry: PasswordEntry) -> bool:
        """
        更新现有条目

        更新条目文件，自动更新时间戳。

        Args:
            entry: 要更新的密码条目对象

        Returns:
            bool: 更新是否成功

        Raises:
            EncryptionError: 加密密码失败时抛出
            IOError: 文件写入失败时抛出
        """
        # 检查条目是否存在
        file_path = self.entries_dir / f"{entry.id}.md"
        if not file_path.exists():
            return False

        # 更新时间戳
        entry.update_timestamp()

        # 加密密码字段
        encrypted_password = self.encryptor.encrypt(entry.password)

        # 准备 frontmatter 数据
        frontmatter = {
            "id": entry.id,
            "title": entry.title,
            "username": entry.username,
            "password": encrypted_password,
            "links": [link.to_dict() for link in entry.links],
            "category": entry.category,
            "tags": entry.tags,
            "created_at": entry.created_at.isoformat(),
            "updated_at": entry.updated_at.isoformat(),
        }

        # 创建 Markdown 内容
        content = self._create_markdown_content(frontmatter, entry.notes)

        # 写入文件
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
        except IOError as e:
            raise IOError(f"写入条目文件失败: {str(e)}") from e

        return True

    def delete_entry(self, entry_id: str) -> bool:
        """
        删除条目文件

        从 vault 中删除指定的条目文件。

        Args:
            entry_id: 条目的唯一标识符

        Returns:
            bool: 删除是否成功
        """
        file_path = self.entries_dir / f"{entry_id}.md"

        # 检查文件是否存在
        if not file_path.exists():
            return False

        # 删除文件
        try:
            os.remove(file_path)
            return True
        except OSError:
            return False

    def list_entries(self) -> List[PasswordEntry]:
        """
        列出所有条目

        返回所有条目的列表，注意：密码字段不会被解密，返回的是加密后的密码。

        Returns:
            List[PasswordEntry]: 条目列表
        """
        entries = []

        # 遍历条目目录
        for file_path in self.entries_dir.glob("*.md"):
            try:
                # 读取文件内容
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()

                # 解析 frontmatter 和正文
                frontmatter, notes = self._parse_markdown_content(content)

                if not frontmatter:
                    continue

                # 构建条目对象（不解密密码）
                entry_data = {
                    "id": frontmatter["id"],
                    "title": frontmatter["title"],
                    "username": frontmatter.get("username"),
                    "password": frontmatter["password"],  # 保持加密状态
                    "links": [Link(**link) if isinstance(link, dict) else link
                             for link in frontmatter.get("links", [])],
                    "category": frontmatter.get("category", "default"),
                    "tags": frontmatter.get("tags", []),
                    "notes": notes,
                    "created_at": datetime.fromisoformat(frontmatter["created_at"]),
                    "updated_at": datetime.fromisoformat(frontmatter["updated_at"]),
                }

                entries.append(PasswordEntry(**entry_data))

            except Exception:
                # 跳过解析失败的条目
                continue

        return entries

    def search_entries(self, query: str) -> List[PasswordEntry]:
        """
        按标题和标签搜索

        在条目的标题和标签中搜索匹配的条目，支持不区分大小写的搜索。

        Args:
            query: 搜索关键词

        Returns:
            List[PasswordEntry]: 匹配的条目列表（密码字段保持加密状态）
        """
        # 获取所有条目
        all_entries = self.list_entries()

        # 转换查询为小写，用于不区分大小写的搜索
        query_lower = query.lower()

        # 过滤匹配的条目
        matched_entries = []
        for entry in all_entries:
            # 检查标题是否匹配
            if query_lower in entry.title.lower():
                matched_entries.append(entry)
                continue

            # 检查标签是否匹配
            for tag in entry.tags:
                if query_lower in tag.lower():
                    matched_entries.append(entry)
                    break

        return matched_entries

    def _create_markdown_content(self, frontmatter: dict, notes: str = "") -> str:
        """
        创建 Markdown 文件内容

        将 frontmatter 和正文内容组合成完整的 Markdown 文件内容。

        Args:
            frontmatter: YAML frontmatter 数据字典
            notes: 正文备注内容

        Returns:
            str: 完整的 Markdown 文件内容
        """
        # 将 frontmatter 转换为 YAML
        yaml_content = yaml.dump(frontmatter, allow_unicode=True, default_flow_style=False)

        # 组合成完整的 Markdown 内容
        content = f"---\n{yaml_content}---\n\n{notes}"

        return content

    def _parse_markdown_content(self, content: str) -> tuple[Optional[dict], str]:
        """
        解析 Markdown 文件内容

        从 Markdown 文件内容中提取 YAML frontmatter 和正文内容。

        Args:
            content: Markdown 文件的完整内容

        Returns:
            tuple[Optional[dict], str]: frontmatter 字典和正文内容，如果解析失败则返回 (None, "")
        """
        # 使用正则表达式匹配 frontmatter
        pattern = r"^---\s*\n(.*?)\n---\s*\n?(.*)$"
        match = re.match(pattern, content, re.DOTALL)

        if not match:
            return None, ""

        try:
            # 解析 YAML frontmatter
            frontmatter = yaml.safe_load(match.group(1))
            notes = match.group(2).strip()

            return frontmatter, notes
        except yaml.YAMLError:
            return None, ""
