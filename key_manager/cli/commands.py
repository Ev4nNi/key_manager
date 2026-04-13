# -*- coding: utf-8 -*-
"""
CLI 命令模块

使用 click 库实现密码管理器的命令行界面，提供添加、列出、搜索、更新、删除和查看密码等功能。
"""

import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, List

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich import print as rprint

from ..core.encryption import Encryptor
from ..core.config import get_config
from ..models.password_entry import PasswordEntry
from ..models.link import Link, LinkType
from ..storage.obsidian_storage import ObsidianStorage
from ..ai.nlp_processor import NLPProcessor


# 创建 Rich Console 实例
console = Console()


class CLIContext:
    """
    CLI 上下文类

    存储命令行工具的共享状态，包括加密器、存储器和 AI 处理器实例。
    """

    def __init__(self, vault_path: str, master_password: str):
        """
        初始化 CLI 上下文

        Args:
            vault_path: Obsidian vault 路径
            master_password: 主密码
        """
        # 初始化加密器
        self.encryptor = Encryptor(master_password)

        # 初始化存储器
        self.storage = ObsidianStorage(vault_path, self.encryptor)

        # 初始化 AI 处理器
        self.ai_processor = NLPProcessor()


@click.group()
@click.option('--vault', '-v', envvar='KP_VAULT_PATH', required=True,
              help='Obsidian vault 路径')
@click.option('--password', '-p', envvar='KP_MASTER_PASSWORD', required=True,
              help='主密码')
@click.pass_context
def cli(ctx: click.Context, vault: str, password: str):
    """
    密码管理器 CLI 工具

    提供密码的添加、查看、搜索、更新和删除功能。
    """
    # 初始化上下文
    ctx.obj = CLIContext(vault, password)


@cli.command('add')
@click.option('--title', '-t', help='条目标题')
@click.option('--username', '-u', help='用户名')
@click.option('--password', '-p', help='密码')
@click.option('--url', help='链接 URL')
@click.option('--category', '-c', help='分类')
@click.option('--tags', help='标签（逗号分隔）')
@click.pass_obj
def add_entry(ctx: CLIContext, title: Optional[str], username: Optional[str],
              password: Optional[str], url: Optional[str],
              category: Optional[str], tags: Optional[str]):
    """
    添加新的密码条目

    支持通过命令行选项或交互式输入提供信息。
    使用 AI 自动建议分类和标签。
    """
    console.print(Panel.fit("[bold cyan]添加新密码条目[/bold cyan]"))

    # 交互式输入缺失字段
    if not title:
        title = Prompt.ask("[yellow]请输入标题[/yellow]")

    if not username:
        username = Prompt.ask("[yellow]请输入用户名[/yellow] (可选)", default="")

    if not password:
        password = Prompt.ask("[yellow]请输入密码[/yellow]", password=True)

    if not url:
        url = Prompt.ask("[yellow]请输入链接 URL[/yellow] (可选)", default="")

    # 使用 AI 建议分类
    if not category:
        suggested_category = ctx.ai_processor.suggest_category(title, url)
        if suggested_category:
            category = suggested_category
        else:
            category = "default"

    # 使用 AI 建议标签
    if not tags:
        suggested_tags = ctx.ai_processor.suggest_tags(title, url)
        if suggested_tags:
            tags = ",".join(suggested_tags)
        else:
            tags = ""

    # 处理标签列表
    tag_list = [tag.strip() for tag in tags.split(',') if tag.strip()] if tags else []

    # 处理链接
    links = []
    if url:
        links.append(Link(type=LinkType.website, url=url))

    # 创建密码条目
    entry = PasswordEntry(
        id=PasswordEntry.generate_id(),
        title=title,
        username=username if username else None,
        password=password,
        links=links,
        category=category,
        tags=tag_list,
        notes="",
        created_at=datetime.now(),
        updated_at=datetime.now()
    )

    # 保存条目
    try:
        entry_id = ctx.storage.add_entry(entry)
        console.print(f"\n[bold green]✓ 密码条目添加成功！[/bold green]")
        console.print(f"[dim]ID: {entry_id}[/dim]")
    except Exception as e:
        console.print(f"\n[bold red]✗ 添加失败: {str(e)}[/bold red]")
        sys.exit(1)


@cli.command('list')
@click.option('--category', '-c', help='按分类筛选')
@click.option('--tag', '-t', help='按标签筛选')
@click.pass_obj
def list_entries(ctx: CLIContext, category: Optional[str], tag: Optional[str]):
    """
    列出所有密码条目

    支持按分类和标签筛选。密码字段显示为 ****。
    """
    # 获取所有条目
    entries = ctx.storage.list_entries()

    # 按分类筛选
    if category:
        entries = [e for e in entries if e.category == category]

    # 按标签筛选
    if tag:
        entries = [e for e in entries if tag in e.tags]

    # 检查是否有条目
    if not entries:
        console.print("[yellow]没有找到密码条目[/yellow]")
        return

    # 创建表格
    table = Table(title=f"密码条目列表 (共 {len(entries)} 条)")

    # 添加列
    table.add_column("ID", style="cyan", no_wrap=True, width=36)
    table.add_column("标题", style="green")
    table.add_column("用户名", style="blue")
    table.add_column("分类", style="magenta")
    table.add_column("标签", style="yellow")
    table.add_column("密码", style="red")

    # 添加行
    for entry in entries:
        # 密码显示为 ****
        masked_password = "****"

        # 标签显示为逗号分隔
        tags_str = ", ".join(entry.tags) if entry.tags else "-"

        table.add_row(
            entry.id,
            entry.title,
            entry.username or "-",
            entry.category,
            tags_str,
            masked_password
        )

    # 显示表格
    console.print(table)


@cli.command('search')
@click.argument('query')
@click.pass_obj
def search_entries(ctx: CLIContext, query: str):
    """
    搜索密码条目

    按标题和标签搜索匹配的条目。
    """
    # 搜索条目
    entries = ctx.storage.search_entries(query)

    # 检查是否有结果
    if not entries:
        console.print(f"[yellow]没有找到匹配 '{query}' 的条目[/yellow]")
        return

    # 创建表格
    table = Table(title=f"搜索结果: '{query}' (共 {len(entries)} 条)")

    # 添加列
    table.add_column("ID", style="cyan", no_wrap=True, width=36)
    table.add_column("标题", style="green")
    table.add_column("用户名", style="blue")
    table.add_column("分类", style="magenta")
    table.add_column("标签", style="yellow")

    # 添加行
    for entry in entries:
        tags_str = ", ".join(entry.tags) if entry.tags else "-"

        table.add_row(
            entry.id,
            entry.title,
            entry.username or "-",
            entry.category,
            tags_str
        )

    # 显示表格
    console.print(table)


@cli.command('update')
@click.argument('entry_id')
@click.option('--title', '-t', help='新标题')
@click.option('--username', '-u', help='新用户名')
@click.option('--password', '-p', help='新密码')
@click.option('--url', help='新链接 URL')
@click.option('--category', '-c', help='新分类')
@click.option('--tags', help='新标签（逗号分隔）')
@click.pass_obj
def update_entry(ctx: CLIContext, entry_id: str, title: Optional[str],
                 username: Optional[str], password: Optional[str],
                 url: Optional[str], category: Optional[str],
                 tags: Optional[str]):
    """
    更新密码条目

    只更新提供的字段，其他字段保持不变。
    """
    # 获取现有条目
    entry = ctx.storage.get_entry(entry_id)

    if not entry:
        console.print(f"[bold red]✗ 条目不存在: {entry_id}[/bold red]")
        sys.exit(1)

    console.print(Panel.fit(f"[bold cyan]更新密码条目: {entry.title}[/bold cyan]"))

    # 更新字段（只更新提供的字段）
    if title:
        entry.title = title

    if username is not None:
        entry.username = username if username else None

    if password:
        entry.password = password

    if url is not None:
        if url:
            entry.links = [Link(type=LinkType.website, url=url)]
        else:
            entry.links = []

    if category:
        entry.category = category

    if tags is not None:
        entry.tags = [tag.strip() for tag in tags.split(',') if tag.strip()]

    # 更新时间戳
    entry.update_timestamp()

    # 保存更新
    try:
        success = ctx.storage.update_entry(entry)
        if success:
            console.print(f"\n[bold green]✓ 密码条目更新成功！[/bold green]")
        else:
            console.print(f"\n[bold red]✗ 更新失败[/bold red]")
            sys.exit(1)
    except Exception as e:
        console.print(f"\n[bold red]✗ 更新失败: {str(e)}[/bold red]")
        sys.exit(1)


@cli.command('delete')
@click.argument('entry_id')
@click.option('--force', '-f', is_flag=True, help='强制删除，不询问确认')
@click.pass_obj
def delete_entry(ctx: CLIContext, entry_id: str, force: bool):
    """
    删除密码条目

    默认需要确认后才能删除，使用 --force 跳过确认。
    """
    # 获取条目信息
    entry = ctx.storage.get_entry(entry_id)

    if not entry:
        console.print(f"[bold red]✗ 条目不存在: {entry_id}[/bold red]")
        sys.exit(1)

    # 确认删除
    if not force:
        console.print(f"\n[yellow]即将删除条目:[/yellow]")
        console.print(f"  标题: [bold]{entry.title}[/bold]")
        console.print(f"  用户名: {entry.username or '-'}")
        console.print(f"  分类: {entry.category}")

        confirmed = Confirm.ask("\n[red]确认删除?[/red]", default=False)
        if not confirmed:
            console.print("[yellow]已取消删除[/yellow]")
            return

    # 执行删除
    try:
        success = ctx.storage.delete_entry(entry_id)
        if success:
            console.print(f"\n[bold green]✓ 密码条目已删除[/bold green]")
        else:
            console.print(f"\n[bold red]✗ 删除失败[/bold red]")
            sys.exit(1)
    except Exception as e:
        console.print(f"\n[bold red]✗ 删除失败: {str(e)}[/bold red]")
        sys.exit(1)


@cli.command('show')
@click.argument('entry_id')
@click.option('--copy', '-c', is_flag=True, help='复制密码到剪贴板')
@click.pass_obj
def show_entry(ctx: CLIContext, entry_id: str, copy: bool):
    """
    显示密码条目详情

    显示完整的条目信息，包括解密后的密码。
    使用 --copy 选项可以将密码复制到剪贴板。
    """
    # 获取条目
    entry = ctx.storage.get_entry(entry_id)

    if not entry:
        console.print(f"[bold red]✗ 条目不存在: {entry_id}[/bold red]")
        sys.exit(1)

    # 显示条目详情
    console.print(Panel.fit(f"[bold cyan]密码条目详情[/bold cyan]"))

    # 创建详情表格
    table = Table(show_header=False, box=None)
    table.add_column("字段", style="yellow")
    table.add_column("值", style="white")

    table.add_row("ID", entry.id)
    table.add_row("标题", f"[bold]{entry.title}[/bold]")
    table.add_row("用户名", entry.username or "-")
    table.add_row("密码", f"[bold red]{entry.password}[/bold red]")
    table.add_row("分类", entry.category)
    table.add_row("标签", ", ".join(entry.tags) if entry.tags else "-")

    # 显示链接
    if entry.links:
        links_str = "\n".join([f"  • {link.url}" for link in entry.links])
        table.add_row("链接", links_str)
    else:
        table.add_row("链接", "-")

    table.add_row("创建时间", entry.created_at.strftime("%Y-%m-%d %H:%M:%S"))
    table.add_row("更新时间", entry.updated_at.strftime("%Y-%m-%d %H:%M:%S"))

    if entry.notes:
        table.add_row("备注", entry.notes)

    console.print(table)

    # 复制密码到剪贴板
    if copy:
        try:
            import pyperclip
            pyperclip.copy(entry.password)
            console.print("\n[green]✓ 密码已复制到剪贴板[/green]")
        except ImportError:
            console.print("\n[yellow]⚠ 未安装 pyperclip 库，无法复制到剪贴板[/yellow]")
            console.print("[dim]提示: 运行 'pip install pyperclip' 安装[/dim]")
        except Exception as e:
            console.print(f"\n[red]✗ 复制失败: {str(e)}[/red]")


@cli.command('chat')
@click.pass_obj
def chat_mode(ctx: CLIContext):
    """
    启动 AI 对话模式

    进入交互式对话界面，使用自然语言管理密码条目。
    支持添加、搜索、更新、删除和整理分类等操作。
    """
    from .chat import start_chat

    # 启动对话模式，传递 storage 和 AI 处理器
    start_chat(storage=ctx.storage, nlp_processor=ctx.ai_processor)


@cli.command('import')
@click.argument('csv_file', type=click.Path(exists=True))
@click.option('--browser', '-b', type=click.Choice(['chrome', 'firefox', 'edge', 'auto']),
              default='auto', help='浏览器类型 (chrome/firefox/edge/auto)')
@click.option('--skip-duplicates', is_flag=True, default=True,
              help='跳过重复条目（按标题和用户名判断）')
@click.option('--ai/--no-ai', default=True, help='使用 AI 智能分类（需要配置 AI_API_KEY）')
@click.pass_obj
def import_passwords(ctx: CLIContext, csv_file: str, browser: str, skip_duplicates: bool, ai: bool):
    """
    从浏览器导出的 CSV 文件导入密码

    支持 Chrome、Firefox、Edge 浏览器导出的 CSV 格式。
    自动识别浏览器类型并解析字段。

    \b
    Chrome CSV 格式: name, url, username, password
    Firefox CSV 格式: url, username, password
    Edge CSV 格式: name, url, username, password

    \b
    示例:
        kp import passwords.csv
        kp import passwords.csv --browser chrome
        kp import passwords.csv --browser firefox --skip-duplicates
        kp import passwords.csv --no-ai  # 禁用 AI，使用规则分类
    """
    import csv
    from pathlib import Path
    from key_manager.ai.ai_classifier import get_ai_classifier

    # 从配置文件读取 AI 配置
    config = get_config()
    ai_config = config.get_ai_config()
    ai_classifier = get_ai_classifier(ai_config)

    console.print(Panel.fit("[bold cyan]导入浏览器密码[/bold cyan]"))
    console.print(f"[dim]文件: {csv_file}[/dim]")
    console.print(f"[dim]浏览器类型: {browser}[/dim]")
    console.print(f"[dim]AI 分类: {'启用' if ai and ai_classifier.is_configured() else '禁用'}[/dim]")

    # 读取 CSV 文件
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            # 尝试检测编码
            content = f.read()
    except UnicodeDecodeError:
        # 尝试其他编码
        try:
            with open(csv_file, 'r', encoding='utf-8-sig') as f:
                content = f.read()
        except UnicodeDecodeError:
            with open(csv_file, 'r', encoding='gbk') as f:
                content = f.read()

    # 解析 CSV
    lines = content.strip().split('\n')
    if not lines:
        console.print("[red]错误: CSV 文件为空[/red]")
        return

    # 检测浏览器类型
    header = lines[0].lower()
    if browser == 'auto':
        if 'name' in header and 'url' in header:
            browser = 'chrome'
        elif 'url' in header and 'username' in header:
            browser = 'firefox'
        else:
            browser = 'chrome'  # 默认使用 Chrome 格式
        console.print(f"[dim]自动检测浏览器类型: {browser}[/dim]")

    # 解析字段索引
    reader = csv.DictReader(lines)
    fieldnames = [f.lower().strip() for f in reader.fieldnames or []]

    # 确定字段映射
    if browser == 'firefox':
        name_field = None
        url_field = 'url' if 'url' in fieldnames else None
    else:  # chrome, edge
        name_field = 'name' if 'name' in fieldnames else None
        url_field = 'url' if 'url' in fieldnames else None

    username_field = 'username' if 'username' in fieldnames else None
    password_field = 'password' if 'password' in fieldnames else None

    # 获取现有条目用于去重
    existing_entries = ctx.storage.list_entries()
    existing_keys = set()
    if skip_duplicates:
        for entry in existing_entries:
            key = f"{entry.title}|{entry.username or ''}"
            existing_keys.add(key.lower())

    # 导入密码
    imported_count = 0
    skipped_count = 0
    error_count = 0

    for row in csv.DictReader(lines):
        try:
            # 提取字段
            if browser == 'firefox':
                title = row.get(url_field, '') if url_field else ''
                if title and '://' in title:
                    # 从 URL 提取域名作为标题
                    title = title.split('://')[-1].split('/')[0]
            else:
                title = row.get(name_field, '') if name_field else ''

            url = row.get(url_field, '') if url_field else ''
            username = row.get(username_field, '') if username_field else ''
            password = row.get(password_field, '') if password_field else ''

            # 跳过空行
            if not password:
                continue

            # 清理标题
            title = title.strip()
            if not title:
                if url:
                    title = url.split('://')[-1].split('/')[0] if '://' in url else url
                else:
                    title = '未命名条目'

            # 检查重复
            if skip_duplicates:
                key = f"{title}|{username}".lower()
                if key in existing_keys:
                    skipped_count += 1
                    continue

            # 使用 AI 或规则建议分类和标签
            if ai and ai_classifier.is_configured():
                category, tags = ai_classifier.classify(title, url, username)
            else:
                category = ctx.ai_processor.suggest_category(title, url)
                tags = ctx.ai_processor.suggest_tags(title, url)

            # 创建链接
            links = []
            if url:
                links.append(Link(type=LinkType.website, url=url))

            # 创建密码条目
            entry = PasswordEntry(
                id=PasswordEntry.generate_id(),
                title=title,
                username=username if username else None,
                password=password,
                links=links,
                category=category,
                tags=tags,
                notes="",
                created_at=datetime.now(),
                updated_at=datetime.now()
            )

            # 保存条目
            ctx.storage.add_entry(entry)
            imported_count += 1

            # 添加到已存在集合
            if skip_duplicates:
                existing_keys.add(f"{title}|{username}".lower())

        except Exception as e:
            error_count += 1
            console.print(f"[dim red]跳过错误行: {str(e)}[/dim red]")

    # 显示结果
    console.print(f"\n[bold green]导入完成！[/bold green]")
    console.print(f"  [green]成功导入: {imported_count} 条[/green]")
    if skipped_count > 0:
        console.print(f"  [yellow]跳过重复: {skipped_count} 条[/yellow]")
    if error_count > 0:
        console.print(f"  [red]导入失败: {error_count} 条[/red]")


@cli.command('sync')
@click.option('--skip-duplicates', is_flag=True, default=True,
              help='跳过重复条目')
@click.pass_obj
def sync_browser(ctx: CLIContext, skip_duplicates: bool):
    """
    同步浏览器密码

    从浏览器导出的 CSV 文件导入密码。
    浏览器密码需要先手动导出为 CSV 格式。

    \b
    步骤:
    1. 在浏览器中导出密码为 CSV 文件
    2. 使用 kp import 命令导入 CSV

    \b
    示例:
        kp sync  # 显示导出说明
        kp import passwords.csv  # 实际导入 CSV
    """
    console.print(Panel.fit("[bold cyan]浏览器密码同步[/bold cyan]"))

    console.print("""
[yellow]自动同步浏览器密码功能已移除。[/yellow]

[green]请按以下步骤手动同步:[/green]

[bold]Chrome / Edge:[/bold]
1. 打开浏览器，访问:
   - Chrome: chrome://settings/passwords
   - Edge: edge://settings/passwords
2. 点击 [bold]"导出密码"[/bold]
3. 保存为 CSV 文件（如 passwords.csv）
4. 运行命令导入:
   [green]kp import passwords.csv[/green]

[bold]Firefox:[/bold]
1. 打开 Firefox，访问: about:preferences#privacy
2. 滚动到"登录名和密码"
3. 点击"已保存的登录名" → 导入/导出
4. 导出为 CSV 文件
5. 运行命令导入:
   [green]kp import passwords.csv[/green]
""")


@cli.command('init')
@click.option('--ai', is_flag=True, default=False, help='创建 AI 配置文件')
@click.pass_obj
def init_config(ctx: CLIContext, ai: bool):
    """
    初始化配置文件

    在 vault 目录创建 config.json 配置文件。

    \b
    示例:
        kp init --ai   # 创建包含 AI 配置的文件
    """
    from ..core.config import Config, get_config

    console.print(Panel.fit("[bold cyan]初始化配置文件[/bold cyan]"))

    # 获取 vault 路径
    vault_path = os.environ.get("KP_VAULT_PATH", "")
    if not vault_path:
        console.print("[red]错误: 未设置 KP_VAULT_PATH 环境变量[/red]")
        return

    config_path = Path(vault_path) / "config.json"

    if config_path.exists():
        console.print(f"[yellow]配置文件已存在: {config_path}[/yellow]")
        console.print("[dim]请手动编辑配置文件[/dim]")
        return

    # 创建配置
    if ai:
        config_content = Config.get_default_config()
        with open(config_path, 'w', encoding='utf-8') as f:
            f.write(config_content)
        console.print(f"[green]✓[/green] AI 配置文件已创建: {config_path}")
        console.print("[yellow]请编辑文件，填入您的 API Key[/yellow]")
    else:
        console.print(f"[dim]配置文件路径: {config_path}[/dim]")
        console.print("[dim]使用 --ai 参数创建 AI 配置模板[/dim]")


@cli.command('index')
@click.option('--folder', '-f', default='索引', help='索引文件夹名称')
@click.pass_obj
def generate_index(ctx: CLIContext, folder: str):
    """
    生成 Obsidian 网站索引页面

    在 vault 根目录创建一个索引文件夹，包含所有密码条目的链接，
    方便在 Obsidian 中浏览和管理密码。

    \b
    示例:
        kp index           # 生成默认索引
        kp index -f "密码索引"  # 使用自定义文件夹名
    """
    from pathlib import Path

    console.print(Panel.fit("[bold cyan]生成密码索引[/bold cyan]"))

    # 获取所有条目
    entries = ctx.storage.list_entries()
    if not entries:
        console.print("[yellow]没有找到密码条目[/yellow]")
        return

    # 创建索引文件夹
    vault_path = Path(ctx.storage.vault_path)
    index_folder = vault_path / folder
    index_folder.mkdir(exist_ok=True)

    # 按分类整理条目
    categories = {}
    for entry in entries:
        cat = entry.category or "未分类"
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(entry)

    # 生成索引主页
    index_content = f"""---
tags: [kp-index, kp-passwords]
created: {datetime.now().strftime('%Y-%m-%d')}
---

# 密码索引

> 共 {len(entries)} 个密码条目

## 分类

"""
    for cat, cat_entries in sorted(categories.items()):
        index_content += f"- [[{cat}|{cat}]] ({len(cat_entries)}个)\n"

    index_content += "\n---\n\n"

    # 生成每个分类的页面
    for cat, cat_entries in sorted(categories.items()):
        cat_filename = cat.replace(" ", "-").replace("/", "-")
        cat_file = index_folder / f"{cat_filename}.md"

        cat_content = f"""---
tags: [kp-index, kp-category, kp-passwords]
category: {cat}
created: {datetime.now().strftime('%Y-%m-%d')}
updated: {datetime.now().strftime('%Y-%m-%d')}
---

# {cat}

> 共 {len(cat_entries)} 个密码条目

## 网站列表

"""
        for entry in sorted(cat_entries, key=lambda x: x.title.lower()):
            # 提取域名作为显示名
            domain = entry.title
            if entry.links:
                for link in entry.links:
                    if link.url and '://' in link.url:
                        domain = link.url.split('://')[1].split('/')[0]
                        break

            # 使用 UUID 作为链接（密码文件用 UUID 命名）
            # [[password_entries/UUID|显示名]]
            cat_content += f"- [[password_entries/{entry.id}|{domain}]]"
            if entry.username:
                cat_content += f" - {entry.username}"
            cat_content += "\n"

        # 添加返回索引的链接
        cat_content += f"\n---\n\n[[../索引.md|返回索引]]\n"

        with open(cat_file, 'w', encoding='utf-8') as f:
            f.write(cat_content)

        console.print(f"  [green]✓[/green] {cat}: {len(cat_entries)} 条")

    # 写入索引主页（在 vault 根目录）
    index_file = vault_path / "索引.md"
    with open(index_file, 'w', encoding='utf-8') as f:
        f.write(index_content)

    console.print(f"\n[bold green]索引生成完成！[/bold green]")
    console.print(f"[dim]主索引: {index_file}[/dim]")
    console.print(f"[dim]分类页面: {index_folder}[/dim]")
    console.print(f"[dim]共 {len(entries)} 个条目，{len(categories)} 个分类[/dim]")


def main():
    """CLI 主入口函数"""
    try:
        cli()
    except Exception as e:
        console.print(f"[bold red]错误: {str(e)}[/bold red]")
        sys.exit(1)


if __name__ == '__main__':
    main()
