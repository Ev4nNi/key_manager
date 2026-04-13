# -*- coding: utf-8 -*-
"""
AI 对话模式模块

提供交互式对话界面，使用自然语言处理解析用户意图并执行相应操作。
"""

from datetime import datetime
from typing import Optional, List

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt
from rich import print as rprint

from ..ai.nlp_processor import NLPProcessor
from ..ai.base import IntentType
from ..models.password_entry import PasswordEntry
from ..models.link import Link, LinkType
from ..storage.obsidian_storage import ObsidianStorage
from ..core.encryption import Encryptor


class ChatSession:
    """
    对话会话类

    管理交互式对话会话，处理用户输入并执行相应操作。
    """

    def __init__(self, storage: ObsidianStorage, nlp_processor: NLPProcessor):
        """
        初始化对话会话

        Args:
            storage: Obsidian 存储实例
            nlp_processor: NLP 处理器实例
        """
        self.storage = storage
        self.nlp_processor = nlp_processor
        self.console = Console()
        self.running = True

    def start(self) -> None:
        """
        启动交互式对话会话

        显示欢迎信息并进入主循环，等待用户输入。
        """
        # 显示欢迎信息
        self._show_welcome()

        # 主循环
        while self.running:
            try:
                # 获取用户输入
                user_input = Prompt.ask("\n[bold cyan]请输入指令[/bold cyan]")

                # 检查退出命令
                if user_input.lower() in ["exit", "quit", "退出", "q"]:
                    self._show_goodbye()
                    self.running = False
                    continue

                # 解析用户意图
                intent = self.nlp_processor.parse_intent(user_input)

                # 显示解析结果
                self._show_intent_info(intent)

                # 执行相应操作
                self._execute_intent(intent, user_input)

            except KeyboardInterrupt:
                # 处理 Ctrl+C
                self.console.print("\n[yellow]检测到中断信号，输入 'exit' 或 'quit' 退出[/yellow]")
            except Exception as e:
                self.console.print(f"[red]发生错误: {str(e)}[/red]")

    def _show_welcome(self) -> None:
        """
        显示欢迎信息
        """
        welcome_text = """
[bold cyan]欢迎使用密码管理器 AI 对话模式[/bold cyan]

[green]支持的指令示例：[/green]
  • 添加 GitHub 密码是 abc123
  • 搜索 GitHub
  • 列出所有密码
  • 更新 GitHub 密码是 newpass
  • 删除 GitHub
  • 整理分类
  • exit/quit 退出

[dim]提示: 使用自然语言描述您的需求即可[/dim]
        """
        self.console.print(Panel(welcome_text, border_style="cyan"))

    def _show_goodbye(self) -> None:
        """
        显示退出信息
        """
        self.console.print("\n[bold green]感谢使用，再见！[/bold green]\n")

    def _show_intent_info(self, intent) -> None:
        """
        显示解析的意图信息

        Args:
            intent: 解析出的意图对象
        """
        # 创建意图信息表格
        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("属性", style="cyan")
        table.add_column("值", style="white")

        table.add_row("意图类型", intent.intent_type.value)
        table.add_row("置信度", f"{intent.confidence:.2f}")

        if intent.title:
            table.add_row("标题", intent.title)
        if intent.username:
            table.add_row("用户名", intent.username)
        if intent.password:
            table.add_row("密码", self._mask_password(intent.password))
        if intent.url:
            table.add_row("链接", intent.url)
        if intent.query:
            table.add_row("查询", intent.query)

        self.console.print(table)

    def _mask_password(self, password: str) -> str:
        """
        掩码显示密码

        Args:
            password: 原始密码

        Returns:
            str: 掩码后的密码字符串
        """
        if not password:
            return ""
        return "*" * len(password)

    def _execute_intent(self, intent, original_input: str) -> None:
        """
        根据意图执行相应操作

        Args:
            intent: 解析出的意图对象
            original_input: 用户原始输入
        """
        # 检查是否为整理分类的特殊指令
        if self._is_organize_command(original_input):
            self._handle_organize_passwords()
            return

        # 根据意图类型执行操作
        if intent.intent_type == IntentType.ADD:
            self._handle_add_password(intent)
        elif intent.intent_type == IntentType.SEARCH:
            self._handle_search_password(intent, original_input)
        elif intent.intent_type == IntentType.UPDATE:
            self._handle_update_password(intent)
        elif intent.intent_type == IntentType.DELETE:
            self._handle_delete_password(intent)
        else:
            self.console.print("[yellow]无法识别您的意图，请重新描述[/yellow]")

    def _is_organize_command(self, text: str) -> bool:
        """
        检查是否为整理分类命令

        Args:
            text: 用户输入文本

        Returns:
            bool: 是否为整理分类命令
        """
        organize_keywords = ["整理", "分类", "组织", "归类"]
        return any(keyword in text for keyword in organize_keywords)

    def _handle_add_password(self, intent) -> None:
        """
        处理添加密码意图

        Args:
            intent: 解析出的意图对象
        """
        # 检查必要字段
        if not intent.title:
            self.console.print("[red]错误: 缺少标题信息[/red]")
            return

        if not intent.password:
            self.console.print("[red]错误: 缺少密码信息[/red]")
            return

        try:
            # 创建密码条目
            entry = PasswordEntry(
                id=PasswordEntry.generate_id(),
                title=intent.title,
                username=intent.username,
                password=intent.password,
                links=[Link(type=LinkType.website, url=intent.url)] if intent.url else [],
                category=self.nlp_processor.suggest_category(intent.title, intent.notes),
                tags=self.nlp_processor.suggest_tags(intent.title, intent.notes),
                notes=intent.notes or "",
                created_at=datetime.now(),
                updated_at=datetime.now()
            )

            # 保存条目
            entry_id = self.storage.add_entry(entry)

            self.console.print(f"[green]✓ 成功创建条目: {intent.title}[/green]")
            self.console.print(f"[dim]  ID: {entry_id}[/dim]")
            self.console.print(f"[dim]  分类: {entry.category}[/dim]")
            self.console.print(f"[dim]  标签: {', '.join(entry.tags) if entry.tags else '无'}[/dim]")

        except Exception as e:
            self.console.print(f"[red]创建条目失败: {str(e)}[/red]")

    def _handle_search_password(self, intent, original_input: str) -> None:
        """
        处理搜索密码意图

        Args:
            intent: 解析出的意图对象
            original_input: 用户原始输入
        """
        # 检查是否为列出所有密码
        list_keywords = ["所有", "全部", "列出"]
        if any(keyword in original_input for keyword in list_keywords) and not intent.query:
            self._handle_list_passwords()
            return

        # 搜索条目
        if not intent.query:
            self.console.print("[yellow]请提供搜索关键词[/yellow]")
            return

        try:
            entries = self.storage.search_entries(intent.query)

            if not entries:
                self.console.print(f"[yellow]未找到匹配 '{intent.query}' 的条目[/yellow]")
                return

            # 显示搜索结果
            self._display_entries(entries, f"搜索结果: {intent.query}")

        except Exception as e:
            self.console.print(f"[red]搜索失败: {str(e)}[/red]")

    def _handle_list_passwords(self) -> None:
        """
        处理列出所有密码意图
        """
        try:
            entries = self.storage.list_entries()

            if not entries:
                self.console.print("[yellow]暂无密码条目[/yellow]")
                return

            # 显示所有条目
            self._display_entries(entries, "所有密码条目")

        except Exception as e:
            self.console.print(f"[red]获取条目列表失败: {str(e)}[/red]")

    def _handle_update_password(self, intent) -> None:
        """
        处理更新密码意图

        Args:
            intent: 解析出的意图对象
        """
        if not intent.query:
            self.console.print("[red]错误: 缺少要更新的条目标识[/red]")
            return

        try:
            # 搜索要更新的条目
            entries = self.storage.search_entries(intent.query)

            if not entries:
                self.console.print(f"[yellow]未找到匹配 '{intent.query}' 的条目[/yellow]")
                return

            if len(entries) > 1:
                self.console.print("[yellow]找到多个匹配条目，请提供更具体的标识[/yellow]")
                self._display_entries(entries, "匹配的条目")
                return

            # 获取要更新的条目
            entry = entries[0]

            # 更新字段
            updated_fields = []
            if intent.password:
                entry.password = intent.password
                updated_fields.append("密码")
            if intent.username:
                entry.username = intent.username
                updated_fields.append("用户名")

            # 如果没有提供更新内容，提示用户
            if not updated_fields:
                self.console.print("[yellow]未提供要更新的内容[/yellow]")
                return

            # 保存更新
            self.storage.update_entry(entry)

            self.console.print(f"[green]✓ 成功更新条目: {entry.title}[/green]")
            self.console.print(f"[dim]  更新字段: {', '.join(updated_fields)}[/dim]")

        except Exception as e:
            self.console.print(f"[red]更新条目失败: {str(e)}[/red]")

    def _handle_delete_password(self, intent) -> None:
        """
        处理删除密码意图

        Args:
            intent: 解析出的意图对象
        """
        if not intent.query:
            self.console.print("[red]错误: 缺少要删除的条目标识[/red]")
            return

        try:
            # 搜索要删除的条目
            entries = self.storage.search_entries(intent.query)

            if not entries:
                self.console.print(f"[yellow]未找到匹配 '{intent.query}' 的条目[/yellow]")
                return

            if len(entries) > 1:
                self.console.print("[yellow]找到多个匹配条目，请提供更具体的标识[/yellow]")
                self._display_entries(entries, "匹配的条目")
                return

            # 确认删除
            entry = entries[0]
            self.console.print(f"\n[yellow]即将删除条目: {entry.title}[/yellow]")

            confirm = Prompt.ask("确认删除？", choices=["y", "n"], default="n")

            if confirm.lower() == "y":
                self.storage.delete_entry(entry.id)
                self.console.print(f"[green]✓ 成功删除条目: {entry.title}[/green]")
            else:
                self.console.print("[dim]已取消删除[/dim]")

        except Exception as e:
            self.console.print(f"[red]删除条目失败: {str(e)}[/red]")

    def _handle_organize_passwords(self) -> None:
        """
        处理整理分类意图

        自动为所有条目重新分类和添加标签。
        """
        try:
            entries = self.storage.list_entries()

            if not entries:
                self.console.print("[yellow]暂无密码条目[/yellow]")
                return

            self.console.print(f"[cyan]正在整理 {len(entries)} 个条目...[/cyan]")

            updated_count = 0
            for entry in entries:
                # 重新建议分类和标签
                new_category = self.nlp_processor.suggest_category(entry.title, entry.notes)
                new_tags = self.nlp_processor.suggest_tags(entry.title, entry.notes)

                # 检查是否有变化
                if new_category != entry.category or set(new_tags) != set(entry.tags):
                    entry.category = new_category
                    entry.tags = new_tags
                    self.storage.update_entry(entry)
                    updated_count += 1
                    self.console.print(f"[dim]  更新: {entry.title} -> {new_category}[/dim]")

            self.console.print(f"\n[green]✓ 整理完成，更新了 {updated_count} 个条目[/green]")

        except Exception as e:
            self.console.print(f"[red]整理分类失败: {str(e)}[/red]")

    def _display_entries(self, entries: List[PasswordEntry], title: str) -> None:
        """
        显示密码条目列表

        Args:
            entries: 密码条目列表
            title: 表格标题
        """
        # 创建表格
        table = Table(title=title, show_lines=True)

        # 添加列
        table.add_column("序号", style="cyan", width=6)
        table.add_column("标题", style="green", width=20)
        table.add_column("用户名", style="yellow", width=15)
        table.add_column("密码", style="red", width=10)
        table.add_column("分类", style="blue", width=10)
        table.add_column("标签", style="magenta", width=20)

        # 添加行
        for idx, entry in enumerate(entries, 1):
            # 掩码密码
            masked_password = self._mask_password(entry.password)

            # 格式化标签
            tags_str = ", ".join(entry.tags[:3]) if entry.tags else "-"
            if len(entry.tags) > 3:
                tags_str += "..."

            table.add_row(
                str(idx),
                entry.title,
                entry.username or "-",
                masked_password,
                entry.category,
                tags_str
            )

        self.console.print(table)

        # 显示条目数量
        self.console.print(f"[dim]共 {len(entries)} 个条目[/dim]")


def start_chat(vault_path: str = None, master_password: str = None, 
               storage: ObsidianStorage = None, nlp_processor: NLPProcessor = None) -> None:
    """
    启动 AI 对话模式

    Args:
        vault_path: Obsidian vault 路径（可选，如果提供 storage 则忽略）
        master_password: 主密码（可选，如果提供 storage 则忽略）
        storage: Obsidian 存储实例（可选，如果不提供则需要 vault_path 和 master_password）
        nlp_processor: NLP 处理器实例（可选，如果不提供则创建新实例）
    """
    try:
        # 如果没有提供 storage，则创建新的实例
        if storage is None:
            if not vault_path or not master_password:
                raise ValueError("必须提供 storage 实例或 vault_path 和 master_password")
            encryptor = Encryptor(master_password)
            storage = ObsidianStorage(vault_path, encryptor)

        # 如果没有提供 nlp_processor，则创建新的实例
        if nlp_processor is None:
            nlp_processor = NLPProcessor()

        # 创建并启动对话会话
        session = ChatSession(storage, nlp_processor)
        session.start()

    except Exception as e:
        console = Console()
        console.print(f"[red]启动对话模式失败: {str(e)}[/red]")
