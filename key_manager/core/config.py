# -*- coding: utf-8 -*-
"""
配置文件模块

支持从 config.json 文件读取配置。
"""

import os
import json
from pathlib import Path
from typing import Dict, Optional


class Config:
    """
    配置管理类

    从 config.json 文件读取配置，包括 AI API 配置和主密码等。
    """

    def __init__(self, config_path: Optional[str] = None):
        """
        初始化配置

        Args:
            config_path: 配置文件路径，默认使用 vault 目录下的 config.json
        """
        if config_path:
            self.config_path = Path(config_path)
        else:
            # 默认使用 vault 目录下的 config.json
            vault_path = os.environ.get("KP_VAULT_PATH", "")
            if vault_path:
                self.config_path = Path(vault_path) / "config.json"
            else:
                # 如果没有配置 vault，使用项目目录
                self.config_path = Path(__file__).parent.parent.parent / "config.json"

        self._config: Dict = {}
        self._load_config()

    def _load_config(self) -> None:
        """加载配置文件"""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self._config = json.load(f)
            except Exception:
                self._config = {}
        else:
            self._config = {}

    def reload(self) -> None:
        """重新加载配置"""
        self._load_config()

    def get(self, key: str, default: any = None) -> any:
        """
        获取配置值

        Args:
            key: 配置键，支持点号分隔的嵌套键，如 "ai.claude.api_key"
            default: 默认值

        Returns:
            配置值，如果不存在返回默认值
        """
        keys = key.split('.')
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def set(self, key: str, value: any) -> None:
        """
        设置配置值

        Args:
            key: 配置键，支持点号分隔的嵌套键
            value: 配置值
        """
        keys = key.split('.')
        config = self._config

        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]

        config[keys[-1]] = value

    def save(self) -> None:
        """保存配置到文件"""
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存配置失败: {e}")

    def get_ai_config(self) -> Dict:
        """获取 AI 配置"""
        return {
            "provider": self.get("ai.provider", "none"),
            "claude": {
                "api_key": self.get("ai.claude.api_key", ""),
                "base_url": self.get("ai.claude.base_url", "https://api.anthropic.com/v1"),
                "model": self.get("ai.claude.model", "claude-sonnet-4-20250514"),
            },
            "openai": {
                "api_key": self.get("ai.openai.api_key", ""),
                "base_url": self.get("ai.openai.base_url", "https://api.openai.com/v1"),
                "model": self.get("ai.openai.model", "gpt-4"),
            },
            "ollama": {
                "base_url": self.get("ai.ollama.base_url", "http://localhost:11434"),
                "model": self.get("ai.ollama.model", "llama3"),
            }
        }

    @staticmethod
    def get_default_config() -> str:
        """获取默认配置模板"""
        return """{
  "ai": {
    "provider": "claude",
    "claude": {
      "api_key": "your-claude-api-key",
      "base_url": "https://api.anthropic.com/v1",
      "model": "claude-sonnet-4-20250514"
    },
    "openai": {
      "api_key": "your-openai-api-key",
      "base_url": "https://api.openai.com/v1",
      "model": "gpt-4"
    },
    "ollama": {
      "base_url": "http://localhost:11434",
      "model": "llama3"
    }
  }
}"""


# 全局配置实例
_config: Optional[Config] = None


def get_config(config_path: Optional[str] = None) -> Config:
    """获取配置实例"""
    global _config
    if _config is None or config_path is not None:
        _config = Config(config_path)
    return _config
