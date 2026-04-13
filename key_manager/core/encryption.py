"""
AES-256 加密模块
使用 cryptography 库的 Fernet 实现加密功能
"""

import base64
import secrets
import os
import json
from pathlib import Path
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class EncryptionError(Exception):
    """加密相关错误的基类"""
    pass


class DecryptionError(Exception):
    """解密相关错误的基类"""
    pass


class Encryptor:
    """
    AES-256 加密器类
    使用 Fernet（基于 AES-256）进行加密和解密
    """

    _SALT_FILE = ".key_salt"

    def __init__(self, master_password: str, vault_path: str = None):
        """
        初始化加密器

        Args:
            master_password: 主密码，用于派生加密密钥
            vault_path: vault 路径，用于存储盐值

        Raises:
            ValueError: 主密码为空时抛出
        """
        if not master_password:
            raise ValueError("主密码不能为空")

        self._vault_path = vault_path or os.environ.get("KP_VAULT_PATH", "")
        self._salt = self._load_or_create_salt()
        self._key = self._derive_key(master_password)
        self._fernet = Fernet(self._key)

    def _get_salt_path(self) -> Path:
        """获取盐值文件路径"""
        if self._vault_path:
            return Path(self._vault_path) / self._SALT_FILE
        return Path.home() / ".key_manager" / self._SALT_FILE

    def _load_or_create_salt(self) -> bytes:
        """加载或创建随机盐值"""
        salt_path = self._get_salt_path()

        if salt_path.exists():
            try:
                with open(salt_path, 'rb') as f:
                    return f.read()
            except Exception:
                pass

        salt_dir = salt_path.parent
        salt_dir.mkdir(parents=True, exist_ok=True)

        salt = secrets.token_bytes(16)
        with open(salt_path, 'wb') as f:
            f.write(salt)

        return salt

    def _derive_key(self, password: str) -> bytes:
        """
        使用 PBKDF2HMAC 从密码派生密钥

        Args:
            password: 原始密码字符串

        Returns:
            派生出的密钥（经过 base64 URL 安全编码）
        """
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=self._salt,
            iterations=100000,
        )

        key = kdf.derive(password.encode('utf-8'))

        return base64.urlsafe_b64encode(key)
    
    def encrypt(self, plaintext: str) -> str:
        """
        加密字符串
        
        Args:
            plaintext: 要加密的明文字符串
            
        Returns:
            base64 编码的密文字符串
            
        Raises:
            ValueError: 明文为 None 时抛出
            EncryptionError: 加密失败时抛出
        """
        if plaintext is None:
            raise ValueError("明文不能为 None")
        
        try:
            # 将字符串编码为字节
            plaintext_bytes = plaintext.encode('utf-8')
            
            # 使用 Fernet 加密
            ciphertext_bytes = self._fernet.encrypt(plaintext_bytes)
            
            # 返回 base64 编码的密文
            return ciphertext_bytes.decode('utf-8')
        
        except Exception as e:
            raise EncryptionError(f"加密失败: {str(e)}") from e
    
    def decrypt(self, ciphertext: str) -> str:
        """
        解密字符串
        
        Args:
            ciphertext: base64 编码的密文字符串
            
        Returns:
            解密后的明文字符串
            
        Raises:
            ValueError: 密文为 None 时抛出
            DecryptionError: 解密失败时抛出（例如密钥不匹配或密文被篡改）
        """
        if ciphertext is None:
            raise ValueError("密文不能为 None")
        
        try:
            # 将密文字符串转换为字节
            ciphertext_bytes = ciphertext.encode('utf-8')
            
            # 使用 Fernet 解密
            plaintext_bytes = self._fernet.decrypt(ciphertext_bytes)
            
            # 返回解码后的明文字符串
            return plaintext_bytes.decode('utf-8')
        
        except InvalidToken as e:
            raise DecryptionError("解密失败: 密钥不匹配或密文已被篡改") from e
        except Exception as e:
            raise DecryptionError(f"解密失败: {str(e)}") from e
