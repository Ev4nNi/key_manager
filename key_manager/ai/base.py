# -*- coding: utf-8 -*-
"""
AI 接口基类

定义 AI 交互协议和意图识别框架，为自然语言处理提供基础接口。
"""

from abc import ABC, abstractmethod
from enum import Enum
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field


class IntentType(str, Enum):
    """
    意图类型枚举

    定义用户输入可能表达的意图类型。

    Attributes:
        ADD: 添加密码条目
        SEARCH: 搜索密码条目
        UPDATE: 更新密码条目
        DELETE: 删除密码条目
        UNKNOWN: 未知意图
    """
    ADD = "add"
    SEARCH = "search"
    UPDATE = "update"
    DELETE = "delete"
    UNKNOWN = "unknown"


@dataclass
class Intent:
    """
    意图数据类

    表示从用户输入中解析出的意图信息。

    Attributes:
        intent_type: 意图类型
        title: 条目标题
        username: 用户名
        password: 密码
        url: 链接 URL
        query: 查询关键词
        category: 分类
        tags: 标签列表
        notes: 备注信息
        confidence: 意图识别的置信度（0-1）
    """
    intent_type: IntentType = IntentType.UNKNOWN
    title: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    url: Optional[str] = None
    query: Optional[str] = None
    category: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    notes: Optional[str] = None
    confidence: float = 0.0


class AIInterface(ABC):
    """
    AI 接口抽象基类

    定义 AI 增强功能的标准接口，包括意图解析、分类建议、标签建议等。

    所有 AI 实现类都应继承此基类并实现其抽象方法。
    """

    @abstractmethod
    def parse_intent(self, text: str) -> Intent:
        """
        解析用户输入的意图

        从自然语言文本中识别用户意图，并提取相关实体信息。

        Args:
            text: 用户输入的自然语言文本

        Returns:
            Intent: 解析出的意图对象，包含意图类型和提取的实体

        Example:
            >>> ai = SomeAIImplementation()
            >>> intent = ai.parse_intent("保存 GitHub 密码是 abc123")
            >>> intent.intent_type
            <IntentType.ADD: 'add'>
            >>> intent.title
            'GitHub'
        """
        pass

    @abstractmethod
    def suggest_category(self, title: str, notes: Optional[str] = None) -> str:
        """
        根据标题和备注建议分类

        分析条目的标题和备注信息，自动推荐合适的分类。

        Args:
            title: 条目标题
            notes: 备注信息（可选）

        Returns:
            str: 建议的分类名称

        Example:
            >>> ai = SomeAIImplementation()
            >>> ai.suggest_category("中国银行网银")
            '金融'
        """
        pass

    @abstractmethod
    def suggest_tags(self, title: str, notes: Optional[str] = None) -> List[str]:
        """
        从标题和备注中提取标签

        分析文本内容，提取有意义的标签关键词。

        Args:
            title: 条目标题
            notes: 备注信息（可选）

        Returns:
            List[str]: 提取的标签列表

        Example:
            >>> ai = SomeAIImplementation()
            >>> ai.suggest_tags("GitHub 开发账号", "用于项目开发")
            ['GitHub', '开发', '项目']
        """
        pass
