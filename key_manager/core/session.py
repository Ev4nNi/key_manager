"""
会话管理模块
实现会话超时功能，确保敏感操作在超时后需要重新验证主密码
"""

import time
from typing import Optional


class SessionManager:
    """会话管理器类，负责管理用户会话的生命周期和超时控制"""
    
    def __init__(self, timeout_minutes: int = 30):
        """
        初始化会话管理器
        
        Args:
            timeout_minutes: 会话超时时间（分钟），默认为30分钟
        """
        self.timeout_minutes = timeout_minutes
        self.timeout_seconds = timeout_minutes * 60  # 转换为秒
        self.session_start_time: Optional[float] = None  # 会话开始时间戳
        self.is_active: bool = False  # 会话是否活跃
    
    def start_session(self) -> None:
        """
        开始会话
        记录会话开始时间，并将会话标记为活跃状态
        """
        self.session_start_time = time.time()
        self.is_active = True
    
    def is_session_valid(self) -> bool:
        """
        检查会话是否有效
        
        Returns:
            bool: 如果会话有效返回True，否则返回False
        """
        # 如果会话未启动或未激活，则无效
        if not self.is_active or self.session_start_time is None:
            return False
        
        # 计算会话已经持续的时间
        elapsed_time = time.time() - self.session_start_time
        
        # 检查是否超过超时时间
        if elapsed_time >= self.timeout_seconds:
            # 会话已超时，自动结束会话
            self.end_session()
            return False
        
        return True
    
    def end_session(self) -> None:
        """
        结束会话
        清除会话状态，需要重新验证主密码才能开始新会话
        """
        self.session_start_time = None
        self.is_active = False
    
    def refresh_session(self) -> None:
        """
        刷新会话时间
        更新会话开始时间为当前时间，延长会话有效期
        注意：只有当会话处于活跃状态时才能刷新
        """
        if self.is_active:
            self.session_start_time = time.time()
    
    def get_remaining_time(self) -> int:
        """
        获取会话剩余时间（秒）
        
        Returns:
            int: 剩余时间（秒），如果会话无效返回0
        """
        # 如果会话未启动或未激活，返回0
        if not self.is_active or self.session_start_time is None:
            return 0
        
        # 计算已经过去的时间
        elapsed_time = time.time() - self.session_start_time
        
        # 计算剩余时间
        remaining_time = self.timeout_seconds - elapsed_time
        
        # 如果剩余时间为负数，返回0
        return max(0, int(remaining_time))
    
    def set_timeout(self, timeout_minutes: int) -> None:
        """
        设置会话超时时间
        
        Args:
            timeout_minutes: 新的超时时间（分钟）
        """
        self.timeout_minutes = timeout_minutes
        self.timeout_seconds = timeout_minutes * 60
    
    def get_timeout_minutes(self) -> int:
        """
        获取当前设置的超时时间（分钟）
        
        Returns:
            int: 超时时间（分钟）
        """
        return self.timeout_minutes
