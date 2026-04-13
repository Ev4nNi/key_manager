# -*- coding: utf-8 -*-
"""
浏览器密码读取模块

支持从 Chrome、Edge、Firefox 等浏览器读取保存的密码。
仅支持 Windows 平台。
"""

import os
import sqlite3
import shutil
import tempfile
import json
import base64
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from datetime import datetime


class BrowserPasswordReader:
    """
    浏览器密码读取器
    
    从本地浏览器数据库读取保存的密码。
    支持 Chrome、Edge、Firefox 等主流浏览器。
    """
    
    # 浏览器配置
    BROWSER_CONFIG = {
        'chrome': {
            'name': 'Google Chrome',
            'data_path': r'%LOCALAPPDATA%\Google\Chrome\User Data\Default\Login Data',
            'key_path': r'%LOCALAPPDATA%\Google\Chrome\User Data\Local State',
        },
        'chrome-profiles': {
            'name': 'Google Chrome (多配置文件)',
            'data_path': r'%LOCALAPPDATA%\Google\Chrome\User Data',
            'key_path': r'%LOCALAPPDATA%\Google\Chrome\User Data\Local State',
        },
        'edge': {
            'name': 'Microsoft Edge',
            'data_path': r'%LOCALAPPDATA%\Microsoft\Edge\User Data\Default\Login Data',
            'key_path': r'%LOCALAPPDATA%\Microsoft\Edge\User Data\Local State',
        },
        'firefox': {
            'name': 'Mozilla Firefox',
            'data_path': r'%APPDATA%\Mozilla\Firefox\Profiles',
            'key_path': None,
        },
    }
    
    def __init__(self):
        """初始化浏览器密码读取器"""
        self._import_win32crypto()
    
    def _import_win32crypto(self):
        """导入 Windows 加密模块"""
        try:
            import win32crypt
            self._win32crypt = win32crypt
        except ImportError:
            self._win32crypt = None
    
    def get_available_browsers(self) -> List[str]:
        """
        获取可用的浏览器列表
        
        Returns:
            List[str]: 浏览器标识符列表
        """
        available = []
        for browser_id in self.BROWSER_CONFIG:
            if self._check_browser_exists(browser_id):
                available.append(browser_id)
        return available
    
    def _check_browser_exists(self, browser_id: str) -> bool:
        """
        检查浏览器是否存在
        
        Args:
            browser_id: 浏览器标识符
            
        Returns:
            bool: 浏览器是否存在
        """
        config = self.BROWSER_CONFIG.get(browser_id)
        if not config:
            return False
        
        data_path = self._expand_path(config['data_path'])
        return Path(data_path).exists()
    
    def _expand_path(self, path: str) -> str:
        """
        展开环境变量路径
        
        Args:
            path: 包含环境变量的路径
            
        Returns:
            str: 展开后的路径
        """
        return os.path.expandvars(path)
    
    def read_passwords(self, browser_id: str = 'chrome') -> List[Dict]:
        """
        读取浏览器密码
        
        Args:
            browser_id: 浏览器标识符 (chrome/edge/firefox)
            
        Returns:
            List[Dict]: 密码列表，每项包含 url, username, password
            
        Raises:
            ValueError: 浏览器不支持或不存在
            RuntimeError: 读取失败
        """
        if browser_id not in self.BROWSER_CONFIG:
            raise ValueError(f"不支持的浏览器: {browser_id}")
        
        if browser_id == 'firefox':
            return self._read_firefox_passwords()
        elif browser_id == 'chrome-profiles':
            return self._read_chrome_all_profiles()
        else:
            return self._read_chromium_passwords(browser_id)
    
    def _read_chromium_passwords(self, browser_id: str) -> List[Dict]:
        """
        读取 Chromium 内核浏览器密码 (Chrome/Edge)
        
        Args:
            browser_id: 浏览器标识符
            
        Returns:
            List[Dict]: 密码列表
        """
        config = self.BROWSER_CONFIG[browser_id]
        data_path = self._expand_path(config['data_path'])
        
        if not Path(data_path).exists():
            raise ValueError(f"浏览器数据文件不存在: {data_path}")
        
        # 复制数据库到临时目录（避免锁定问题）
        temp_dir = tempfile.mkdtemp()
        temp_db = Path(temp_dir) / 'Login Data'
        
        try:
            shutil.copy2(data_path, temp_db)
            
            # 读取数据库
            passwords = []
            conn = sqlite3.connect(str(temp_db))
            cursor = conn.cursor()
            
            try:
                cursor.execute("SELECT origin_url, username_value, password_value FROM logins")
                
                for url, username, encrypted_password in cursor.fetchall():
                    if not url or not encrypted_password:
                        continue
                    
                    # 解密密码
                    try:
                        password = self._decrypt_password(encrypted_password)
                    except Exception:
                        password = "[解密失败]"
                    
                    passwords.append({
                        'url': url,
                        'username': username or '',
                        'password': password,
                    })
            
            finally:
                conn.close()
            
            return passwords
        
        finally:
            # 清理临时文件
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    def _read_chrome_all_profiles(self) -> List[Dict]:
        """
        读取 Chrome 所有配置文件的密码
        
        Returns:
            List[Dict]: 密码列表
        """
        base_path = self._expand_path(self.BROWSER_CONFIG['chrome-profiles']['data_path'])
        passwords = []
        
        # 查找所有配置文件目录
        for item in Path(base_path).iterdir():
            if item.is_dir() and (item.name.startswith('Profile') or item.name == 'Default'):
                login_data = item / 'Login Data'
                if login_data.exists():
                    try:
                        # 复制并读取
                        temp_dir = tempfile.mkdtemp()
                        temp_db = Path(temp_dir) / 'Login Data'
                        
                        try:
                            shutil.copy2(login_data, temp_db)
                            
                            conn = sqlite3.connect(str(temp_db))
                            cursor = conn.cursor()
                            
                            try:
                                cursor.execute("SELECT origin_url, username_value, password_value FROM logins")
                                
                                for url, username, encrypted_password in cursor.fetchall():
                                    if not url or not encrypted_password:
                                        continue
                                    
                                    try:
                                        password = self._decrypt_password(encrypted_password)
                                    except Exception:
                                        password = "[解密失败]"
                                    
                                    passwords.append({
                                        'url': url,
                                        'username': username or '',
                                        'password': password,
                                    })
                            
                            finally:
                                conn.close()
                        
                        finally:
                            shutil.rmtree(temp_dir, ignore_errors=True)
                    
                    except Exception:
                        continue
        
        return passwords
    
    def _read_firefox_passwords(self) -> List[Dict]:
        """
        读取 Firefox 密码
        
        注意: Firefox 使用不同的加密方式，需要主密码
        此实现仅返回空列表，需要进一步开发
        
        Returns:
            List[Dict]: 密码列表
        """
        # Firefox 使用 NSS 加密，需要额外处理
        # 这里返回提示信息
        return []
    
    def _decrypt_password(self, encrypted_password: bytes, browser_id: str = 'chrome') -> str:
        """
        使用 DPAPI 解密密码

        Args:
            encrypted_password: 加密的密码字节
            browser_id: 浏览器标识符

        Returns:
            str: 解密后的密码

        Raises:
            RuntimeError: 解密失败
        """
        if self._win32crypt is None:
            raise RuntimeError("未安装 pywin32，无法解密密码")

        try:
            # Chrome 67+ 使用 AES-256 加密，需要从 Local State 读取密钥
            # 但简单起见，我们先尝试直接 DPAPI 解密
            # 如果失败，尝试使用 DPAPI 解密 base64 编码的密钥

            # 尝试直接解密
            try:
                decrypted = self._win32crypt.CryptUnprotectData(
                    encrypted_password,
                    None,
                    None,
                    None,
                    0
                )
                return decrypted[1].decode('utf-8')
            except Exception:
                pass

            # Chrome 67+ 的密码可能是双重加密的
            # 先尝试用 DPAPI 解密整个数据
            decrypted = self._win32crypt.CryptUnprotectData(
                encrypted_password,
                None,
                None,
                None,
                0
            )
            return decrypted[1].decode('utf-8')

        except Exception as e:
            raise RuntimeError(f"解密密码失败: {str(e)}")

    def _get_chrome_key(self, browser_id: str = 'chrome') -> Optional[bytes]:
        """
        从 Local State 文件获取 Chrome 加密密钥

        Args:
            browser_id: 浏览器标识符

        Returns:
            Optional[bytes]: 解密后的密钥，如果失败返回 None
        """
        config = self.BROWSER_CONFIG.get(browser_id)
        if not config or not config.get('key_path'):
            return None

        key_path = self._expand_path(config['key_path'])
        if not Path(key_path).exists():
            return None

        try:
            with open(key_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 获取加密的密钥
            encrypted_key_b64 = data.get('os_crypt', {}).get('encrypted_key', '')
            if not encrypted_key_b64:
                return None

            # 解密密钥（使用 DPAPI）
            encrypted_key = base64.b64decode(encrypted_key_b64)
            # 去掉 "DPAPI" 前缀（如果存在）
            if encrypted_key.startswith(b'DPAPI'):
                encrypted_key = encrypted_key[5:]

            decrypted_key = self._win32crypt.CryptUnprotectData(
                encrypted_key,
                None,
                None,
                None,
                0
            )
            return decrypted_key[1]

        except Exception:
            return None


def get_browser_passwords(browser: str = 'chrome') -> Tuple[List[Dict], str]:
    """
    获取浏览器密码的便捷函数
    
    Args:
        browser: 浏览器类型
        
    Returns:
        Tuple[List[Dict], str]: (密码列表, 状态消息)
    """
    reader = BrowserPasswordReader()
    
    # 检查浏览器是否可用
    available = reader.get_available_browsers()
    if not available:
        return [], "未检测到支持的浏览器"
    
    if browser not in available:
        return [], f"浏览器 {browser} 不可用。可用浏览器: {', '.join(available)}"
    
    try:
        passwords = reader.read_passwords(browser)
        return passwords, f"成功读取 {len(passwords)} 条密码"
    except Exception as e:
        return [], f"读取失败: {str(e)}"
