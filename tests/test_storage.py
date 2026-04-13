# -*- coding: utf-8 -*-
"""
存储模块单元测试
"""

import pytest
import os
import tempfile
import shutil
from datetime import datetime
from pathlib import Path

from key_manager.core.encryption import Encryptor
from key_manager.storage.obsidian_storage import ObsidianStorage
from key_manager.models import PasswordEntry, Link, LinkType


class TestObsidianStorage:
    """Obsidian 存储测试类"""
    
    @pytest.fixture
    def temp_vault(self):
        """创建临时 vault 目录"""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir, ignore_errors=True)
    
    @pytest.fixture
    def encryptor(self):
        """创建加密器"""
        return Encryptor("test_master_password")
    
    @pytest.fixture
    def storage(self, temp_vault, encryptor):
        """创建存储实例"""
        return ObsidianStorage(temp_vault, encryptor)
    
    @pytest.fixture
    def sample_entry(self):
        """创建示例条目"""
        return PasswordEntry(
            id=PasswordEntry.generate_id(),
            title="GitHub",
            username="developer@example.com",
            password="secret123",
            links=[Link(type=LinkType.website, url="https://github.com")],
            category="开发",
            tags=["git", "code"],
            notes="开发账号",
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
    
    def test_storage_initialization(self, temp_vault, encryptor):
        """测试存储初始化"""
        storage = ObsidianStorage(temp_vault, encryptor)
        
        assert storage.vault_path == Path(temp_vault)
        assert storage.encryptor == encryptor
        assert storage.entries_dir.exists()
    
    def test_storage_creates_entries_dir(self, storage):
        """测试自动创建条目目录"""
        assert storage.entries_dir.exists()
        assert storage.entries_dir.name == "password_entries"
    
    def test_add_entry(self, storage, sample_entry):
        """测试添加条目"""
        entry_id = storage.add_entry(sample_entry)
        
        assert entry_id == sample_entry.id
        # 验证文件存在
        entry_file = storage.entries_dir / f"{sample_entry.id}.md"
        assert entry_file.exists()
    
    def test_get_entry(self, storage, sample_entry):
        """测试获取条目"""
        storage.add_entry(sample_entry)
        
        retrieved = storage.get_entry(sample_entry.id)
        
        assert retrieved is not None
        assert retrieved.title == sample_entry.title
        assert retrieved.username == sample_entry.username
        assert retrieved.password == sample_entry.password  # 解密后
        assert retrieved.category == sample_entry.category
    
    def test_get_nonexistent_entry(self, storage):
        """测试获取不存在的条目"""
        entry = storage.get_entry("nonexistent-id")
        assert entry is None
    
    def test_update_entry(self, storage, sample_entry):
        """测试更新条目"""
        storage.add_entry(sample_entry)
        
        # 修改条目
        sample_entry.title = "GitHub Updated"
        sample_entry.password = "newpassword"
        
        result = storage.update_entry(sample_entry)
        assert result is True
        
        # 验证更新
        retrieved = storage.get_entry(sample_entry.id)
        assert retrieved.title == "GitHub Updated"
        assert retrieved.password == "newpassword"
    
    def test_delete_entry(self, storage, sample_entry):
        """测试删除条目"""
        storage.add_entry(sample_entry)
        
        # 验证文件存在
        entry_file = storage.entries_dir / f"{sample_entry.id}.md"
        assert entry_file.exists()
        
        result = storage.delete_entry(sample_entry.id)
        assert result is True
        assert not entry_file.exists()
    
    def test_list_entries(self, storage):
        """测试列出条目"""
        entries = [
            PasswordEntry(
                id=PasswordEntry.generate_id(),
                title=f"Entry {i}",
                password=f"pass{i}",
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            for i in range(3)
        ]
        
        for entry in entries:
            storage.add_entry(entry)
        
        listed = storage.list_entries()
        assert len(listed) == 3
    
    def test_search_entries(self, storage):
        """测试搜索条目"""
        entries = [
            PasswordEntry(
                id=PasswordEntry.generate_id(),
                title="GitHub",
                password="pass1",
                tags=["git", "code"],
                created_at=datetime.now(),
                updated_at=datetime.now()
            ),
            PasswordEntry(
                id=PasswordEntry.generate_id(),
                title="Gmail",
                password="pass2",
                tags=["email", "google"],
                created_at=datetime.now(),
                updated_at=datetime.now()
            ),
            PasswordEntry(
                id=PasswordEntry.generate_id(),
                title="GitLab",
                password="pass3",
                tags=["git", "dev"],
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
        ]
        
        for entry in entries:
            storage.add_entry(entry)
        
        # 搜索 git
        results = storage.search_entries("git")
        assert len(results) == 2
        
        # 搜索 gmail
        results = storage.search_entries("gmail")
        assert len(results) == 1
    
    def test_password_encryption(self, storage, sample_entry):
        """测试密码加密存储"""
        storage.add_entry(sample_entry)
        
        # 读取原始文件
        entry_file = storage.entries_dir / f"{sample_entry.id}.md"
        with open(entry_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 密码应该不是明文
        assert "secret123" not in content
    
    def test_entry_with_links(self, storage):
        """测试带链接的条目存储"""
        entry = PasswordEntry(
            id=PasswordEntry.generate_id(),
            title="Test Site",
            password="pass",
            links=[
                Link(type=LinkType.website, url="https://example.com"),
                Link(type=LinkType.database, url="localhost:3306", description="MySQL")
            ],
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        storage.add_entry(entry)
        retrieved = storage.get_entry(entry.id)
        
        assert len(retrieved.links) == 2
        assert retrieved.links[0].url == "https://example.com"
        assert retrieved.links[1].url == "localhost:3306"
    
    def test_invalid_vault_path(self, encryptor):
        """测试无效 vault 路径"""
        with pytest.raises(ValueError):
            ObsidianStorage("/nonexistent/path/12345", encryptor)
    
    def test_file_vault_path(self, encryptor):
        """测试文件作为 vault 路径"""
        # 创建临时文件
        with tempfile.NamedTemporaryFile(delete=False) as f:
            temp_file = f.name
        
        try:
            with pytest.raises(ValueError):
                ObsidianStorage(temp_file, encryptor)
        finally:
            os.unlink(temp_file)
