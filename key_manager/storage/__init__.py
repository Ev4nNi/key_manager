# -*- coding: utf-8 -*-
"""
Storage 模块

提供密钥数据的持久化存储功能，包括本地存储、加密存储等实现。
"""

from .obsidian_storage import ObsidianStorage

__all__ = ["ObsidianStorage"]
