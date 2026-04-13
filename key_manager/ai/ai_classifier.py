# -*- coding: utf-8 -*-
"""
AI 智能分类模块

支持配置外部 AI API（如 Claude、OpenAI 等）进行智能分类和标签建议。
"""

import os
import json
import httpx
from typing import Dict, List, Optional, Tuple
from enum import Enum


class AIProvider(str, Enum):
    """AI 提供商枚举"""
    CLAUDE = "claude"
    OPENAI = "openai"
    OLLAMA = "ollama"  # 本地 AI
    NONE = "none"  # 仅使用规则匹配


class AIClassifier:
    """
    AI 智能分类器

    使用外部 AI API 对密码条目进行智能分类和标签建议。
    支持 Claude、OpenAI、Ollama 等提供商。
    """

    # 默认分类列表
    DEFAULT_CATEGORIES = [
        "金融", "开发", "邮箱", "社交", "购物", "工作", "娱乐", "教育", "医疗", "生活", "default"
    ]

    # 分类关键词映射（备用）
    CATEGORY_KEYWORDS = {
        "金融": ["银行", "支付宝", "微信支付", "证券", "基金", "保险", "贷款", "信用卡", "paypal", "stripe"],
        "开发": ["github", "gitlab", "git", "docker", "aws", "azure", "服务器", "api", "数据库", "mysql", "postgresql", "mongodb", "redis", "nginx", "apache", "linux", "server"],
        "邮箱": ["gmail", "outlook", "邮箱", "邮件", "thunderbird", "mail"],
        "社交": ["微信", "qq", "微博", "抖音", "twitter", "facebook", "instagram", "telegram", "whatsapp", "discord", "slack"],
        "购物": ["淘宝", "京东", "拼多多", "天猫", "亚马逊", "ebay", "aliexpress", "shopify", "amazon"],
        "工作": ["oa", "erp", "crm", "钉钉", "飞书", "企业微信", "slack", "notion", "asana", "jira", "confluence"],
        "娱乐": ["netflix", "youtube", "spotify", "游戏", "steam", "epic", "twitch", "爱奇艺", "优酷", "腾讯视频"],
        "教育": ["coursera", "udemy", "edx", "学而思", "猿辅导", "作业帮", "课件", "edu"],
        "医疗": ["医院", "挂号", "健康", "丁香", "好大夫"],
        "生活": ["水电", "燃气", "物业", "快递", "外卖", "美团", "饿了么", "租房", "airbnb"],
    }

    def __init__(self, config: Optional[Dict] = None):
        """初始化 AI 分类器"""
        self._config = config or {}
        self.provider = self._detect_provider()
        self.client = None
        if self.provider != AIProvider.NONE:
            self.client = httpx.Client(timeout=60.0)

    def _detect_provider(self) -> AIProvider:
        """检测配置的 AI 提供商"""
        provider = self._config.get("provider", "none")

        if provider == "claude" and self._config.get("claude", {}).get("api_key"):
            return AIProvider.CLAUDE
        elif provider == "openai" and self._config.get("openai", {}).get("api_key"):
            return AIProvider.OPENAI
        elif provider == "ollama" and self._config.get("ollama", {}).get("base_url"):
            return AIProvider.OLLAMA

        # 检查是否有任何 provider 配置
        if self._config.get("claude", {}).get("api_key"):
            return AIProvider.CLAUDE
        if self._config.get("openai", {}).get("api_key"):
            return AIProvider.OPENAI
        if self._config.get("ollama", {}).get("base_url"):
            return AIProvider.OLLAMA

        return AIProvider.NONE

    def is_configured(self) -> bool:
        """检查是否配置了 AI"""
        return self.provider != AIProvider.NONE

    def get_provider_name(self) -> str:
        """获取提供商名称"""
        names = {
            AIProvider.CLAUDE: "Claude",
            AIProvider.OPENAI: "OpenAI",
            AIProvider.OLLAMA: "Ollama (本地)",
            AIProvider.NONE: "规则匹配"
        }
        return names.get(self.provider, "未知")

    def classify(self, title: str, url: str, username: str = "") -> Tuple[str, List[str]]:
        """
        对条目进行智能分类和标签建议

        Args:
            title: 条目标题
            url: 网站 URL
            username: 用户名（可选）

        Returns:
            Tuple[str, List[str]]: (分类, 标签列表)
        """
        # 如果没配置 AI，使用规则匹配
        if not self.is_configured():
            return self._rule_based_classify(title, url, username)

        try:
            if self.provider == AIProvider.CLAUDE:
                return self._classify_with_claude(title, url, username)
            elif self.provider == AIProvider.OPENAI:
                return self._classify_with_openai(title, url, username)
            elif self.provider == AIProvider.OLLAMA:
                return self._classify_with_ollama(title, url, username)
        except Exception as e:
            print(f"AI 分类失败，使用规则匹配: {e}")

        return self._rule_based_classify(title, url, username)

    def _rule_based_classify(self, title: str, url: str, username: str = "") -> Tuple[str, List[str]]:
        """基于规则的分类"""
        title_lower = title.lower()
        url_lower = url.lower()
        combined = f"{title_lower} {url_lower}"

        matched_categories = []

        for category, keywords in self.CATEGORY_KEYWORDS.items():
            for keyword in keywords:
                if keyword.lower() in combined:
                    matched_categories.append(category)
                    break

        # 返回匹配的分类，如果没有匹配返回 default
        category = matched_categories[0] if matched_categories else "default"

        # 生成标签
        tags = []
        if title:
            words = title.split()
            for word in words:
                word_clean = ''.join(c for c in word if c.isalnum())
                if len(word_clean) >= 2 and word_clean.lower() not in ['密码', '账号', '账户', '登录']:
                    tags.append(word_clean)

        # 从 URL 提取域名作为标签
        if '://' in url:
            domain = url.split('://')[1].split('/')[0]
            domain_name = domain.split('.')[0] if '.' in domain else domain
            if domain_name.lower() not in ['www', 'http', 'https']:
                tags.append(domain_name)

        return category, tags[:5]

    def _get_claude_config(self) -> Dict:
        """获取 Claude 配置"""
        return self._config.get("claude", {
            "api_key": "",
            "base_url": "https://api.anthropic.com/v1",
            "model": "claude-sonnet-4-20250514"
        })

    def _get_openai_config(self) -> Dict:
        """获取 OpenAI 配置"""
        return self._config.get("openai", {
            "api_key": "",
            "base_url": "https://api.openai.com/v1",
            "model": "gpt-4"
        })

    def _get_ollama_config(self) -> Dict:
        """获取 Ollama 配置"""
        return self._config.get("ollama", {
            "base_url": "http://localhost:11434",
            "model": "llama3"
        })

    def _classify_with_claude(self, title: str, url: str, username: str) -> Tuple[str, List[str]]:
        """使用 Claude API 分类"""
        config = self._get_claude_config()
        api_key = config.get("api_key", "")
        base_url = config.get("base_url", "https://api.anthropic.com/v1")
        model = config.get("model", "claude-sonnet-4-20250514")

        categories_str = ", ".join(self.DEFAULT_CATEGORIES[:-1])

        prompt = f"""你是一个密码分类助手。请分析以下网站信息，给出分类和标签。

网站标题: {title}
网站URL: {url}
用户名: {username}

可用分类: {categories_str}

请返回 JSON 格式：
{{"category": "分类名", "tags": ["标签1", "标签2", "标签3"]}}

规则：
- 分类必须是可用分类之一
- 标签应该是 2-4 个有意义的关键词
- 只返回 JSON，不要其他内容"""

        response = self.client.post(
            f"{base_url}/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json"
            },
            json={
                "model": model,
                "max_tokens": 200,
                "messages": [{"role": "user", "content": prompt}]
            }
        )

        if response.status_code != 200:
            raise Exception(f"Claude API 错误: {response.status_code}")

        result = response.json()
        content = result.get("content", [{}])[0].get("text", "{}")

        # 解析 JSON
        data = json.loads(content)
        return data.get("category", "default"), data.get("tags", [])

    def _classify_with_openai(self, title: str, url: str, username: str) -> Tuple[str, List[str]]:
        """使用 OpenAI API 分类"""
        config = self._get_openai_config()
        api_key = config.get("api_key", "")
        base_url = config.get("base_url", "https://api.openai.com/v1")
        model = config.get("model", "gpt-4")

        categories_str = ", ".join(self.DEFAULT_CATEGORIES[:-1])

        prompt = f"""你是一个密码分类助手。请分析以下网站信息，给出分类和标签。

网站标题: {title}
网站URL: {url}
用户名: {username}

可用分类: {categories_str}

请返回 JSON 格式：
{{"category": "分类名", "tags": ["标签1", "标签2", "标签3"]}}

规则：
- 分类必须是可用分类之一
- 标签应该是 2-4 个有意义的关键词
- 只返回 JSON，不要其他内容"""

        response = self.client.post(
            f"{base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "content-type": "application/json"
            },
            json={
                "model": model,
                "max_tokens": 200,
                "messages": [{"role": "user", "content": prompt}]
            }
        )

        if response.status_code != 200:
            raise Exception(f"OpenAI API 错误: {response.status_code}")

        result = response.json()
        content = result.get("choices", [{}])[0].get("message", {}).get("content", "{}")

        # 解析 JSON
        data = json.loads(content)
        return data.get("category", "default"), data.get("tags", [])

    def _classify_with_ollama(self, title: str, url: str, username: str) -> Tuple[str, List[str]]:
        """使用 Ollama 本地 AI 分类"""
        config = self._get_ollama_config()
        base_url = config.get("base_url", "http://localhost:11434")
        model = config.get("model", "llama3")

        categories_str = ", ".join(self.DEFAULT_CATEGORIES[:-1])

        prompt = f"""你是一个密码分类助手。请分析以下网站信息，给出分类和标签。

网站标题: {title}
网站URL: {url}
用户名: {username}

可用分类: {categories_str}

请返回 JSON 格式：
{{"category": "分类名", "tags": ["标签1", "标签2", "标签3"]}}

规则：
- 分类必须是可用分类之一
- 标签应该是 2-4 个有意义的关键词
- 只返回 JSON，不要其他内容"""

        response = self.client.post(
            f"{base_url}/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "stream": False
            }
        )

        if response.status_code != 200:
            raise Exception(f"Ollama API 错误: {response.status_code}")

        result = response.json()
        content = result.get("response", "{}")

        # 解析 JSON
        data = json.loads(content)
        return data.get("category", "default"), data.get("tags", [])


def get_ai_classifier(config: Optional[Dict] = None) -> AIClassifier:
    """获取 AI 分类器实例"""
    return AIClassifier(config)
