"""
主密码验证模块
使用 bcrypt 算法存储和验证主密码
"""

import bcrypt
import os
from pathlib import Path
from typing import Optional


class MasterKeyManager:
    """
    主密码管理器类
    负责主密码的设置、验证和存储
    """

    MASTER_KEY_FILE = "master.key"
    SALT_FILE = ".key_salt"

    def __init__(self, config_dir: str):
        """
        初始化主密码管理器

        Args:
            config_dir: 配置目录路径
        """
        self.config_dir = Path(config_dir)
        self.master_key_path = self.config_dir / self.MASTER_KEY_FILE
        self.salt_path = self.config_dir / self.SALT_FILE

        self.config_dir.mkdir(parents=True, exist_ok=True)

    def is_first_time(self) -> bool:
        """
        检查是否首次使用

        Returns:
            bool: 如果主密码文件不存在，返回 True（首次使用）；否则返回 False
        """
        return not self.master_key_path.exists()

    def _load_or_create_salt(self) -> bytes:
        """加载或创建 bcrypt 盐值"""
        if self.salt_path.exists():
            try:
                with open(self.salt_path, 'rb') as f:
                    return f.read()
            except Exception:
                pass

        salt = bcrypt.gensalt()
        with open(self.salt_path, 'wb') as f:
            f.write(salt)

        return salt

    def setup_master_password(self, password: str) -> None:
        """
        设置主密码

        Args:
            password: 要设置的主密码

        Raises:
            ValueError: 密码为空或密码文件已存在时抛出
        """
        if not password:
            raise ValueError("主密码不能为空")

        if not self.is_first_time():
            raise ValueError("主密码已存在，无法重复设置")

        salt = self._load_or_create_salt()
        password_hash = self._hash_password(password, salt)

        try:
            with open(self.master_key_path, 'w', encoding='utf-8') as f:
                f.write(password_hash)
        except Exception as e:
            raise IOError(f"保存主密码失败: {str(e)}") from e

    def verify_master_password(self, password: str) -> bool:
        """
        验证主密码

        Args:
            password: 要验证的密码

        Returns:
            bool: 如果密码正确返回 True，否则返回 False

        Raises:
            ValueError: 密码为空时抛出
            FileNotFoundError: 主密码文件不存在时抛出
        """
        if not password:
            raise ValueError("密码不能为空")

        if self.is_first_time():
            raise FileNotFoundError("主密码文件不存在，请先设置主密码")

        stored_hash = self.get_password_hash()
        salt = self._load_or_create_salt()
        input_hash = self._hash_password(password, salt)

        return self._constant_time_compare(stored_hash, input_hash)

    def get_password_hash(self) -> str:
        """
        获取存储的密码哈希

        Returns:
            str: 存储的密码哈希值

        Raises:
            FileNotFoundError: 主密码文件不存在时抛出
        """
        if self.is_first_time():
            raise FileNotFoundError("主密码文件不存在")

        try:
            with open(self.master_key_path, 'r', encoding='utf-8') as f:
                return f.read().strip()
        except Exception as e:
            raise IOError(f"读取主密码失败: {str(e)}") from e

    def _hash_password(self, password: str, salt: bytes) -> str:
        """
        使用 bcrypt 算法对密码进行哈希

        Args:
            password: 要哈希的密码
            salt: bcrypt 盐值

        Returns:
            str: 密码的 bcrypt 哈希值（ASCII 字符串）
        """
        password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)
        return password_hash.decode('utf-8')

    @staticmethod
    def _constant_time_compare(a: str, b: str) -> bool:
        """
        恒定时间比较函数，防止时序攻击

        Args:
            a: 第一个字符串
            b: 第二个字符串

        Returns:
            bool: 如果两个字符串相等返回 True，否则返回 False
        """
        if len(a) != len(b):
            return False

        result = 0
        for x, y in zip(a, b):
            result |= ord(x) ^ ord(y)

        return result == 0
