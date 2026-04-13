# -*- coding: utf-8 -*-
"""
数据模型单元测试
"""

import pytest
from datetime import datetime
from key_manager.models import PasswordEntry, Link, LinkType


class TestLink:
    """Link 模型测试类"""
    
    def test_link_creation(self):
        """测试创建链接"""
        link = Link(
            type=LinkType.website,
            url="https://example.com",
            description="示例网站"
        )
        
        assert link.type == LinkType.website
        assert link.url == "https://example.com"
        assert link.description == "示例网站"
    
    def test_link_to_dict(self):
        """测试链接序列化"""
        link = Link(
            type=LinkType.database,
            url="localhost:3306",
            description="MySQL 数据库"
        )
        
        data = link.to_dict()
        
        assert data["type"] == "database"
        assert data["url"] == "localhost:3306"
        assert data["description"] == "MySQL 数据库"
    
    def test_link_from_dict(self):
        """测试链接反序列化"""
        data = {
            "type": "application",
            "url": "app://myapp",
            "description": "应用程序"
        }
        
        link = Link.from_dict(data)
        
        assert link.type == LinkType.application
        assert link.url == "app://myapp"
        assert link.description == "应用程序"
    
    def test_link_without_description(self):
        """测试无描述的链接"""
        link = Link(type=LinkType.website, url="https://example.com")
        
        assert link.description is None
    
    def test_link_type_enum(self):
        """测试链接类型枚举"""
        assert LinkType.website.value == "website"
        assert LinkType.database.value == "database"
        assert LinkType.application.value == "application"
        assert LinkType.other.value == "other"


class TestPasswordEntry:
    """PasswordEntry 模型测试类"""
    
    def test_entry_creation(self):
        """测试创建密码条目"""
        entry = PasswordEntry(
            id="test-id-123",
            title="GitHub",
            username="developer@example.com",
            password="encrypted_password",
            category="开发",
            tags=["git", "code"],
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        assert entry.id == "test-id-123"
        assert entry.title == "GitHub"
        assert entry.username == "developer@example.com"
        assert entry.password == "encrypted_password"
        assert entry.category == "开发"
        assert entry.tags == ["git", "code"]
    
    def test_entry_to_dict(self):
        """测试条目序列化"""
        now = datetime.now()
        entry = PasswordEntry(
            id="test-id",
            title="Test",
            username="user",
            password="pass",
            category="default",
            tags=["tag1"],
            notes="测试备注",
            created_at=now,
            updated_at=now
        )
        
        data = entry.to_dict()
        
        assert data["id"] == "test-id"
        assert data["title"] == "Test"
        assert data["username"] == "user"
        assert data["password"] == "pass"
        assert data["category"] == "default"
        assert data["tags"] == ["tag1"]
        assert data["notes"] == "测试备注"
        assert "created_at" in data
        assert "updated_at" in data
    
    def test_entry_from_dict(self):
        """测试条目反序列化"""
        data = {
            "id": "test-id",
            "title": "Test Entry",
            "username": "testuser",
            "password": "testpass",
            "links": [],
            "category": "work",
            "tags": ["important"],
            "notes": "Test notes",
            "created_at": "2024-01-01T10:00:00",
            "updated_at": "2024-01-01T11:00:00"
        }
        
        entry = PasswordEntry.from_dict(data)
        
        assert entry.id == "test-id"
        assert entry.title == "Test Entry"
        assert entry.username == "testuser"
        assert entry.password == "testpass"
        assert entry.category == "work"
        assert entry.tags == ["important"]
    
    def test_entry_generate_id(self):
        """测试生成 UUID"""
        id1 = PasswordEntry.generate_id()
        id2 = PasswordEntry.generate_id()
        
        assert id1 != id2
        assert len(id1) == 36  # UUID 格式
        assert "-" in id1
    
    def test_entry_update_timestamp(self):
        """测试更新时间戳"""
        entry = PasswordEntry(
            id="test-id",
            title="Test",
            password="pass",
            created_at=datetime(2024, 1, 1, 10, 0, 0),
            updated_at=datetime(2024, 1, 1, 10, 0, 0)
        )
        
        old_updated = entry.updated_at
        entry.update_timestamp()
        
        assert entry.updated_at > old_updated
    
    def test_entry_with_links(self):
        """测试带链接的条目"""
        links = [
            Link(type=LinkType.website, url="https://example.com"),
            Link(type=LinkType.database, url="localhost:5432")
        ]
        
        entry = PasswordEntry(
            id="test-id",
            title="Test",
            password="pass",
            links=links,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        assert len(entry.links) == 2
        assert entry.links[0].type == LinkType.website
        assert entry.links[1].type == LinkType.database
    
    def test_entry_default_values(self):
        """测试默认值"""
        entry = PasswordEntry(
            id="test-id",
            title="Test",
            password="pass",
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        assert entry.username is None
        assert entry.links == []
        assert entry.category == "default"
        assert entry.tags == []
        assert entry.notes == ""
    
    def test_entry_with_links_serialization(self):
        """测试带链接的条目序列化"""
        links = [
            Link(type=LinkType.website, url="https://github.com", description="GitHub")
        ]
        
        entry = PasswordEntry(
            id="test-id",
            title="GitHub",
            username="dev",
            password="pass",
            links=links,
            category="开发",
            tags=["git"],
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        data = entry.to_dict()
        
        assert len(data["links"]) == 1
        assert data["links"][0]["type"] == "website"
        assert data["links"][0]["url"] == "https://github.com"
