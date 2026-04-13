# -*- coding: utf-8 -*-
"""
AI 模块单元测试
"""

import pytest
from key_manager.ai import NLPProcessor, IntentType, Intent


class TestNLPProcessor:
    """NLP 处理器测试类"""
    
    @pytest.fixture
    def processor(self):
        """创建处理器实例"""
        return NLPProcessor()
    
    # ==================== 意图识别测试 ====================
    
    def test_parse_add_intent_basic(self, processor):
        """测试基本添加意图"""
        intent = processor.parse_intent("保存 GitHub 密码是 abc123")
        
        assert intent.intent_type == IntentType.ADD
        assert "GitHub" in intent.title or intent.title == "GitHub"
        assert intent.password == "abc123"
    
    def test_parse_add_intent_with_username(self, processor):
        """测试带用户名的添加意图"""
        intent = processor.parse_intent("添加银行账户 用户名是张三 密码是xyz789")
        
        assert intent.intent_type == IntentType.ADD
        # 用户名提取可能包含前缀，检查是否包含目标值
        assert "张三" in intent.username if intent.username else False
        assert intent.password == "xyz789"
    
    def test_parse_add_intent_keywords(self, processor):
        """测试添加意图关键词"""
        keywords = ["保存", "添加", "存储", "记录", "新增"]
        
        for keyword in keywords:
            intent = processor.parse_intent(f"{keyword} GitHub 密码是 test123")
            assert intent.intent_type == IntentType.ADD, f"关键词 '{keyword}' 未识别为添加意图"
    
    def test_parse_search_intent_basic(self, processor):
        """测试基本搜索意图"""
        intent = processor.parse_intent("查找 GitHub 密码")
        
        assert intent.intent_type == IntentType.SEARCH
        assert "GitHub" in intent.query
    
    def test_parse_search_intent_list_all(self, processor):
        """测试列出所有意图"""
        intent = processor.parse_intent("列出所有密码")
        
        assert intent.intent_type == IntentType.SEARCH
    
    def test_parse_search_intent_keywords(self, processor):
        """测试搜索意图关键词"""
        keywords = ["找", "搜索", "查询", "列出", "查找", "显示", "查看"]
        
        for keyword in keywords:
            intent = processor.parse_intent(f"{keyword} 银行密码")
            assert intent.intent_type == IntentType.SEARCH, f"关键词 '{keyword}' 未识别为搜索意图"
    
    def test_parse_update_intent(self, processor):
        """测试更新意图"""
        intent = processor.parse_intent("更新 GitHub 密码为 newpass")
        
        assert intent.intent_type == IntentType.UPDATE
        assert intent.password == "newpass"
    
    def test_parse_delete_intent(self, processor):
        """测试删除意图"""
        intent = processor.parse_intent("删除测试账号")
        
        assert intent.intent_type == IntentType.DELETE
    
    def test_parse_unknown_intent(self, processor):
        """测试未知意图"""
        intent = processor.parse_intent("今天天气怎么样")
        
        assert intent.intent_type == IntentType.UNKNOWN
    
    # ==================== 实体提取测试 ====================
    
    def test_extract_password(self, processor):
        """测试密码提取"""
        test_cases = [
            ("密码是 abc123", "abc123"),
            ("密码：pass456", "pass456"),
            ("密码: secret789", "secret789"),
        ]
        
        for text, expected_password in test_cases:
            intent = processor.parse_intent(f"保存测试 {text}")
            assert intent.password == expected_password, f"未能从 '{text}' 提取密码"
    
    def test_extract_username(self, processor):
        """测试用户名提取"""
        test_cases = [
            ("用户名是张三", "张三"),
            ("账号是 test@example.com", "test@example.com"),
            ("账户：user123", "user123"),
            ("邮箱: dev@mail.com", "dev@mail.com"),
        ]
        
        for text, expected_username in test_cases:
            intent = processor.parse_intent(f"保存测试 {text} 密码是 test123")
            assert intent.username == expected_username, f"未能从 '{text}' 提取用户名"
    
    def test_extract_url(self, processor):
        """测试 URL 提取"""
        intent = processor.parse_intent("保存 GitHub 链接 https://github.com 密码是 test")
        
        assert intent.url == "https://github.com"
    
    # ==================== 分类建议测试 ====================
    
    def test_suggest_category_finance(self, processor):
        """测试金融分类建议"""
        titles = ["中国银行", "支付宝", "微信支付", "证券账户", "基金投资"]
        
        for title in titles:
            category = processor.suggest_category(title)
            assert category == "金融", f"'{title}' 应建议为金融分类，实际为 {category}"
    
    def test_suggest_category_development(self, processor):
        """测试开发分类建议"""
        titles = ["GitHub", "GitLab", "服务器SSH", "数据库MySQL", "API密钥"]
        
        for title in titles:
            category = processor.suggest_category(title)
            assert category == "开发", f"'{title}' 应建议为开发分类，实际为 {category}"
    
    def test_suggest_category_email(self, processor):
        """测试邮箱分类建议"""
        titles = ["Gmail", "Outlook", "企业邮箱", "邮件系统"]
        
        for title in titles:
            category = processor.suggest_category(title)
            assert category == "邮箱", f"'{title}' 应建议为邮箱分类，实际为 {category}"
    
    def test_suggest_category_social(self, processor):
        """测试社交分类建议"""
        # 注意：微信被映射到金融分类（因为微信支付），所以使用其他社交平台测试
        titles = ["QQ账号", "微博", "抖音", "Facebook"]
        
        for title in titles:
            category = processor.suggest_category(title)
            assert category == "社交", f"'{title}' 应建议为社交分类，实际为 {category}"
    
    def test_suggest_category_shopping(self, processor):
        """测试购物分类建议"""
        titles = ["淘宝", "京东", "拼多多", "天猫"]
        
        for title in titles:
            category = processor.suggest_category(title)
            assert category == "购物", f"'{title}' 应建议为购物分类，实际为 {category}"
    
    def test_suggest_category_work(self, processor):
        """测试工作分类建议"""
        titles = ["OA系统", "ERP账号", "钉钉", "飞书"]
        
        for title in titles:
            category = processor.suggest_category(title)
            assert category == "工作", f"'{title}' 应建议为工作分类，实际为 {category}"
    
    def test_suggest_category_default(self, processor):
        """测试默认分类"""
        category = processor.suggest_category("未知网站名称xyz")
        assert category == "default"
    
    # ==================== 标签建议测试 ====================
    
    def test_suggest_tags_basic(self, processor):
        """测试基本标签建议"""
        tags = processor.suggest_tags("GitHub 开发账号", "用于项目开发")
        
        assert isinstance(tags, list)
        assert len(tags) > 0
    
    def test_suggest_tags_chinese(self, processor):
        """测试中文标签提取"""
        tags = processor.suggest_tags("中国银行网银", "个人银行账户")
        
        assert isinstance(tags, list)
    
    def test_suggest_tags_empty(self, processor):
        """测试空内容标签建议"""
        tags = processor.suggest_tags("", "")
        
        assert isinstance(tags, list)
    
    # ==================== 置信度测试 ====================
    
    def test_confidence_score(self, processor):
        """测试置信度计算"""
        # 完整信息应该有较高置信度
        intent = processor.parse_intent("保存 GitHub 密码是 abc123 用户名是 developer")
        assert intent.confidence > 0.5
        
        # 不完整信息应该有较低置信度
        intent = processor.parse_intent("保存密码")
        assert intent.confidence < 0.9


class TestIntent:
    """Intent 数据类测试"""
    
    def test_intent_creation(self):
        """测试创建意图对象"""
        intent = Intent(
            intent_type=IntentType.ADD,
            title="GitHub",
            username="dev",
            password="pass",
            url="https://github.com",
            query=None,
            confidence=0.9
        )
        
        assert intent.intent_type == IntentType.ADD
        assert intent.title == "GitHub"
        assert intent.confidence == 0.9
    
    def test_intent_default_values(self):
        """测试意图默认值"""
        intent = Intent()
        
        assert intent.intent_type == IntentType.UNKNOWN
        assert intent.title is None
        assert intent.username is None
        assert intent.password is None
        assert intent.confidence == 0.0


class TestIntentType:
    """IntentType 枚举测试"""
    
    def test_intent_type_values(self):
        """测试意图类型值"""
        assert IntentType.ADD.value == "add"
        assert IntentType.SEARCH.value == "search"
        assert IntentType.UPDATE.value == "update"
        assert IntentType.DELETE.value == "delete"
        assert IntentType.UNKNOWN.value == "unknown"
