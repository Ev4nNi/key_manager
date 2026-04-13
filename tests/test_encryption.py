# -*- coding: utf-8 -*-
"""
加密模块单元测试
"""

import pytest
from key_manager.core.encryption import Encryptor, EncryptionError, DecryptionError


class TestEncryptor:
    """加密器测试类"""
    
    def test_encrypt_decrypt_success(self):
        """测试加密解密成功"""
        encryptor = Encryptor("test_master_password")
        plaintext = "my_secret_password"
        
        # 加密
        ciphertext = encryptor.encrypt(plaintext)
        assert ciphertext != plaintext
        assert len(ciphertext) > 0
        
        # 解密
        decrypted = encryptor.decrypt(ciphertext)
        assert decrypted == plaintext
    
    def test_encrypt_different_results(self):
        """测试相同明文加密结果不同（Fernet 包含时间戳）"""
        encryptor = Encryptor("test_master_password")
        plaintext = "same_password"
        
        ciphertext1 = encryptor.encrypt(plaintext)
        ciphertext2 = encryptor.encrypt(plaintext)
        
        # Fernet 每次加密结果不同（包含时间戳）
        assert ciphertext1 != ciphertext2
    
    def test_decrypt_with_wrong_key(self):
        """测试使用错误密钥解密失败"""
        encryptor1 = Encryptor("password1")
        encryptor2 = Encryptor("password2")
        
        plaintext = "secret_data"
        ciphertext = encryptor1.encrypt(plaintext)
        
        # 使用不同密钥解密应该失败
        with pytest.raises(DecryptionError):
            encryptor2.decrypt(ciphertext)
    
    def test_encrypt_empty_string(self):
        """测试加密空字符串"""
        encryptor = Encryptor("test_password")
        ciphertext = encryptor.encrypt("")
        decrypted = encryptor.decrypt(ciphertext)
        assert decrypted == ""
    
    def test_encrypt_chinese_text(self):
        """测试加密中文"""
        encryptor = Encryptor("test_password")
        plaintext = "中文密码测试123"
        
        ciphertext = encryptor.encrypt(plaintext)
        decrypted = encryptor.decrypt(ciphertext)
        
        assert decrypted == plaintext
    
    def test_encrypt_special_characters(self):
        """测试加密特殊字符"""
        encryptor = Encryptor("test_password")
        plaintext = "!@#$%^&*()_+-=[]{}|;':\",./<>?"
        
        ciphertext = encryptor.encrypt(plaintext)
        decrypted = encryptor.decrypt(ciphertext)
        
        assert decrypted == plaintext
    
    def test_init_with_empty_password(self):
        """测试空密码初始化"""
        with pytest.raises(ValueError):
            Encryptor("")
    
    def test_encrypt_none(self):
        """测试加密 None"""
        encryptor = Encryptor("test_password")
        with pytest.raises(ValueError):
            encryptor.encrypt(None)
    
    def test_decrypt_none(self):
        """测试解密 None"""
        encryptor = Encryptor("test_password")
        with pytest.raises(ValueError):
            encryptor.decrypt(None)
    
    def test_decrypt_invalid_ciphertext(self):
        """测试解密无效密文"""
        encryptor = Encryptor("test_password")
        with pytest.raises(DecryptionError):
            encryptor.decrypt("invalid_ciphertext")
    
    def test_long_password(self):
        """测试长密码"""
        encryptor = Encryptor("test_password")
        long_password = "a" * 1000
        
        ciphertext = encryptor.encrypt(long_password)
        decrypted = encryptor.decrypt(ciphertext)
        
        assert decrypted == long_password
