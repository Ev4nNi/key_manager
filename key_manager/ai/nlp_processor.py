# -*- coding: utf-8 -*-
"""
自然语言处理器

基于规则和关键词匹配的自然语言处理实现，用于解析用户意图并提供智能建议。
不依赖外部 AI API，完全本地化处理。
"""

import re
from typing import Optional, List

from .base import AIInterface, Intent, IntentType


class NLPProcessor(AIInterface):
    """
    自然语言处理器

    使用正则表达式和关键词匹配实现自然语言处理功能。
    支持意图识别、实体提取、分类建议和标签提取。

    不依赖外部 AI API，所有处理均在本地完成。
    """

    def __init__(self):
        """初始化 NLP 处理器，定义关键词和规则"""
        # 添加意图关键词
        self._add_keywords = ["保存", "添加", "存储", "密码是", "记录", "新增"]

        # 搜索意图关键词
        self._search_keywords = ["找", "搜索", "查询", "列出", "所有", "查找", "显示", "查看"]

        # 更新意图关键词
        self._update_keywords = ["更新", "修改", "改", "编辑", "变更"]

        # 删除意图关键词
        self._delete_keywords = ["删除", "移除", "去掉", "清除"]

        # 分类关键词映射
        self._category_keywords = {
            "金融": ["银行", "支付宝", "微信支付", "微信", "财付通", "证券", "基金", "理财", "贷款", "信用卡", "网银", "支付"],
            "开发": ["GitHub", "GitLab", "Bitbucket", "Git", "代码", "开发", "编程", "API", "服务器", "数据库", "SSH", "VPN"],
            "邮箱": ["Gmail", "Outlook", "邮箱", "邮件", "Email", "QQ邮箱", "163邮箱", "126邮箱", "企业邮箱"],
            "社交": ["微信", "QQ", "微博", "抖音", "快手", "小红书", "知乎", "豆瓣", "Facebook", "Twitter", "Instagram"],
            "购物": ["淘宝", "天猫", "京东", "拼多多", "亚马逊", "购物", "电商", "商城"],
            "娱乐": ["游戏", "视频", "音乐", "电影", "电视", "Netflix", "Spotify", "Steam"],
            "工作": ["OA", "ERP", "CRM", "办公", "企业", "公司", "工作", "钉钉", "飞书", "企业微信"],
            "学习": ["课程", "学习", "教育", "培训", "学校", "大学", "考试", "MOOC", "Coursera", "Udemy"],
        }

        # 正则表达式模式
        # 匹配 "密码是 xxx" 格式
        self._password_pattern = re.compile(r"密码[是为：:\s]+([^\s，。！？,]+)")

        # 匹配 "用户名是 xxx" 或 "账号是 xxx" 格式
        self._username_pattern = re.compile(r"(?:用户名|账号|账户|邮箱)[是为：:\s]+([^\s，。！？,]+)")

        # 匹配 URL 格式
        self._url_pattern = re.compile(r"(?:链接|网址|地址|URL)[是为：:\s]+([^\s，。！？,]+)")

        # 匹配标题格式（通常在句首或关键词后）
        self._title_pattern = re.compile(r"(?:保存|添加|存储|记录|新增)[\s]+([^\s，。！？,的]+)")

    def parse_intent(self, text: str) -> Intent:
        """
        解析用户输入的意图

        使用关键词匹配和正则表达式识别用户意图，并提取相关实体信息。

        Args:
            text: 用户输入的自然语言文本

        Returns:
            Intent: 解析出的意图对象，包含意图类型和提取的实体

        Example:
            >>> processor = NLPProcessor()
            >>> intent = processor.parse_intent("保存 GitHub 密码是 abc123")
            >>> intent.intent_type
            <IntentType.ADD: 'add'>
            >>> intent.title
            'GitHub'
            >>> intent.password
            'abc123'
        """
        # 初始化意图对象
        intent = Intent()
        text_lower = text.lower()

        # 识别意图类型
        intent.intent_type = self._detect_intent_type(text_lower)

        # 根据意图类型提取实体
        if intent.intent_type == IntentType.ADD:
            intent = self._extract_add_entities(text, intent)
        elif intent.intent_type == IntentType.SEARCH:
            intent = self._extract_search_entities(text, intent)
        elif intent.intent_type == IntentType.UPDATE:
            intent = self._extract_update_entities(text, intent)
        elif intent.intent_type == IntentType.DELETE:
            intent = self._extract_delete_entities(text, intent)

        # 计算置信度
        intent.confidence = self._calculate_confidence(intent)

        return intent

    def suggest_category(self, title: str, notes: Optional[str] = None) -> str:
        """
        根据标题和备注建议分类

        分析条目的标题和备注信息，通过关键词匹配自动推荐合适的分类。

        Args:
            title: 条目标题
            notes: 备注信息（可选）

        Returns:
            str: 建议的分类名称，如果无法匹配则返回 "default"

        Example:
            >>> processor = NLPProcessor()
            >>> processor.suggest_category("中国银行网银")
            '金融'
            >>> processor.suggest_category("GitHub 开发账号")
            '开发'
        """
        # 合并标题和备注文本
        combined_text = title
        if notes:
            combined_text += " " + notes

        # 遍历分类关键词，查找匹配
        for category, keywords in self._category_keywords.items():
            for keyword in keywords:
                if keyword.lower() in combined_text.lower():
                    return category

        # 默认分类
        return "default"

    def suggest_tags(self, title: str, notes: Optional[str] = None) -> List[str]:
        """
        从标题和备注中提取标签

        分析文本内容，提取有意义的标签关键词。
        使用停用词过滤和关键词提取算法。

        Args:
            title: 条目标题
            notes: 备注信息（可选）

        Returns:
            List[str]: 提取的标签列表

        Example:
            >>> processor = NLPProcessor()
            >>> processor.suggest_tags("GitHub 开发账号", "用于项目开发")
            ['GitHub', '开发', '账号', '项目']
        """
        tags = set()

        # 合并标题和备注文本
        combined_text = title
        if notes:
            combined_text += " " + notes

        # 中文停用词列表
        stop_words = {
            "的", "是", "在", "有", "和", "了", "不", "这", "我", "你", "他", "她", "它",
            "们", "个", "也", "就", "都", "而", "及", "与", "或", "但", "如", "要", "会",
            "能", "可", "对", "为", "以", "于", "上", "下", "中", "来", "去", "到", "说",
            "用", "把", "被", "让", "给", "从", "向", "往", "着", "过", "时", "所", "等",
            "用于", "用于", "主要", "一般", "可以", "需要", "包括", "以及", "或者", "但是",
        }

        # 提取英文单词（连续字母组合）
        english_words = re.findall(r'[A-Za-z]+', combined_text)
        for word in english_words:
            if len(word) > 1:  # 过滤单字母
                tags.add(word)

        # 提取中文关键词（2-4字的词组）
        # 使用简单的分词策略：提取有意义的词组
        chinese_pattern = re.compile(r'[\u4e00-\u9fa5]{2,4}')
        chinese_words = chinese_pattern.findall(combined_text)

        for word in chinese_words:
            # 过滤停用词和常见无意义词
            if word not in stop_words and not any(sw in word for sw in ["用于", "主要", "一般"]):
                tags.add(word)

        # 转换为列表并排序（按长度和字母顺序）
        tag_list = list(tags)
        tag_list.sort(key=lambda x: (len(x), x.lower()))

        return tag_list[:10]  # 最多返回 10 个标签

    def _detect_intent_type(self, text: str) -> IntentType:
        """
        检测意图类型

        通过关键词匹配识别用户输入的意图类型。

        Args:
            text: 用户输入文本（已转换为小写）

        Returns:
            IntentType: 识别出的意图类型
        """
        # 检查添加意图
        for keyword in self._add_keywords:
            if keyword in text:
                return IntentType.ADD

        # 检查搜索意图
        for keyword in self._search_keywords:
            if keyword in text:
                return IntentType.SEARCH

        # 检查更新意图
        for keyword in self._update_keywords:
            if keyword in text:
                return IntentType.UPDATE

        # 检查删除意图
        for keyword in self._delete_keywords:
            if keyword in text:
                return IntentType.DELETE

        # 未知意图
        return IntentType.UNKNOWN

    def _extract_add_entities(self, text: str, intent: Intent) -> Intent:
        """
        提取添加意图的实体信息

        从文本中提取标题、用户名、密码、链接等信息。

        Args:
            text: 用户输入文本
            intent: 意图对象

        Returns:
            Intent: 更新后的意图对象
        """
        # 提取密码
        password_match = self._password_pattern.search(text)
        if password_match:
            intent.password = password_match.group(1)

        # 提取用户名
        username_match = self._username_pattern.search(text)
        if username_match:
            intent.username = username_match.group(1)

        # 提取链接
        url_match = self._url_pattern.search(text)
        if url_match:
            intent.url = url_match.group(1)

        # 提取标题
        # 尝试多种模式提取标题
        title_match = self._title_pattern.search(text)
        if title_match:
            intent.title = title_match.group(1)
        else:
            # 如果没有明确模式，尝试提取第一个有意义的词组
            # 移除常见关键词后提取
            cleaned_text = text
            for keyword in self._add_keywords:
                cleaned_text = cleaned_text.replace(keyword, "")

            # 提取可能的标题（通常是第一个词组）
            words = re.findall(r'[\u4e00-\u9fa5A-Za-z0-9]+', cleaned_text)
            if words:
                # 排除已提取的字段值
                exclude_words = {intent.password, intent.username, intent.url}
                for word in words:
                    if word not in exclude_words and len(word) > 1:
                        intent.title = word
                        break

        return intent

    def _extract_search_entities(self, text: str, intent: Intent) -> Intent:
        """
        提取搜索意图的实体信息

        从文本中提取查询关键词。

        Args:
            text: 用户输入文本
            intent: 意图对象

        Returns:
            Intent: 更新后的意图对象
        """
        # 移除搜索关键词
        cleaned_text = text
        for keyword in self._search_keywords:
            cleaned_text = cleaned_text.replace(keyword, "")

        # 移除常见停用词
        stop_words = ["所有", "的", "相关", "关于", "一下", "帮我", "请"]
        for sw in stop_words:
            cleaned_text = cleaned_text.replace(sw, "")

        # 提取查询词
        words = re.findall(r'[\u4e00-\u9fa5A-Za-z0-9]+', cleaned_text)
        if words:
            intent.query = " ".join(words[:3])  # 最多取前 3 个词

        return intent

    def _extract_update_entities(self, text: str, intent: Intent) -> Intent:
        """
        提取更新意图的实体信息

        从文本中提取要更新的条目标识和更新内容。

        Args:
            text: 用户输入文本
            intent: 意图对象

        Returns:
            Intent: 更新后的意图对象
        """
        # 提取密码
        password_match = self._password_pattern.search(text)
        if password_match:
            intent.password = password_match.group(1)

        # 提取用户名
        username_match = self._username_pattern.search(text)
        if username_match:
            intent.username = username_match.group(1)

        # 提取标题（作为查询条件）
        cleaned_text = text
        for keyword in self._update_keywords:
            cleaned_text = cleaned_text.replace(keyword, "")

        words = re.findall(r'[\u4e00-\u9fa5A-Za-z0-9]+', cleaned_text)
        if words:
            intent.query = " ".join(words[:2])

        return intent

    def _extract_delete_entities(self, text: str, intent: Intent) -> Intent:
        """
        提取删除意图的实体信息

        从文本中提取要删除的条目标识。

        Args:
            text: 用户输入文本
            intent: 意图对象

        Returns:
            Intent: 更新后的意图对象
        """
        # 移除删除关键词
        cleaned_text = text
        for keyword in self._delete_keywords:
            cleaned_text = cleaned_text.replace(keyword, "")

        # 提取查询词
        words = re.findall(r'[\u4e00-\u9fa5A-Za-z0-9]+', cleaned_text)
        if words:
            intent.query = " ".join(words[:2])

        return intent

    def _calculate_confidence(self, intent: Intent) -> float:
        """
        计算意图识别的置信度

        根据提取的实体数量和质量计算置信度。

        Args:
            intent: 意图对象

        Returns:
            float: 置信度值（0-1）
        """
        if intent.intent_type == IntentType.UNKNOWN:
            return 0.0

        confidence = 0.5  # 基础置信度

        # 根据提取的实体数量增加置信度
        if intent.title:
            confidence += 0.15
        if intent.password:
            confidence += 0.15
        if intent.username:
            confidence += 0.1
        if intent.url:
            confidence += 0.1
        if intent.query:
            confidence += 0.1

        # 确保置信度不超过 1.0
        return min(confidence, 1.0)
