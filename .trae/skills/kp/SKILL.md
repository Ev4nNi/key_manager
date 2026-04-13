---
name: "kp"
description: "Secure password manager with Obsidian storage and AI natural language interface. Invoke when user needs to manage passwords, credentials, or secrets."
---

# Key Manager (kp) - 密码管理 Skill

基于 Obsidian 的本地密码管理系统，支持 AI 自然语言交互和浏览器密码同步。

## 快速开始

```powershell
# 1. 设置环境变量（首次使用）
$env:KP_VAULT_PATH = "D:\你的Obsidian库路径"
$env:KP_MASTER_PASSWORD = "你的主密码"

# 2. 添加密码
uv run kp add

# 3. 搜索密码
uv run kp search "关键词"

# 4. 从浏览器同步
uv run kp sync

# 5. AI 对话模式
uv run kp chat
```

## 命令速查表

| 命令 | 说明 | 示例 |
|------|------|------|
| `kp add` | 添加密码 | `uv run kp add -t "GitHub" -u "user@mail.com"` |
| `kp list` | 列出密码 | `uv run kp list -c "金融"` |
| `kp search <query>` | 搜索密码 | `uv run kp search "银行"` |
| `kp show <id>` | 查看详情 | `uv run kp show <id> --copy` |
| `kp update <id>` | 更新密码 | `uv run kp update <id> -p "新密码"` |
| `kp delete <id>` | 删除密码 | `uv run kp delete <id>` |
| `kp sync` | 浏览器同步 | `uv run kp sync --browser chrome` |
| `kp import <csv>` | CSV导入 | `uv run kp import passwords.csv` |
| `kp chat` | AI对话 | `uv run kp chat` |

## 浏览器密码同步

### 直接同步（推荐）

从浏览器直接读取密码并同步：

```powershell
# 自动检测浏览器并同步
uv run kp sync

# 指定浏览器
uv run kp sync --browser chrome
uv run kp sync --browser edge

# 预览模式（不实际导入）
uv run kp sync --dry-run

# 同步所有 Chrome 配置文件
uv run kp sync --browser chrome-profiles
```

### 支持的浏览器

| 浏览器 | 标识符 | 说明 |
|--------|--------|------|
| Chrome | `chrome` | 默认配置文件 |
| Chrome 多配置 | `chrome-profiles` | 所有配置文件 |
| Edge | `edge` | 默认配置文件 |

### 注意事项

- ⚠️ **需要关闭浏览器**：同步前请关闭浏览器
- 🔒 **Windows 专用**：使用 DPAPI 解密
- 📦 **需要 pywin32**：自动安装

### CSV 导入

从浏览器导出的 CSV 文件导入：

```powershell
# 导入 Chrome/Edge 导出的 CSV
uv run kp import passwords.csv

# 指定浏览器类型
uv run kp import passwords.csv --browser chrome
```

### 定期自动同步

使用 Windows 任务计划程序实现定期同步：

```powershell
# 创建定时任务脚本 sync_task.ps1
$env:KP_VAULT_PATH = "D:\document\demo"
$env:KP_MASTER_PASSWORD = "你的主密码"
cd D:\programProject\workproject\key_manager
uv run kp sync --browser chrome

# 添加到任务计划程序（每天 12:00 执行）
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-File D:\path\to\sync_task.ps1"
$trigger = New-ScheduledTaskTrigger -Daily -At 12pm
Register-ScheduledTask -Action $action -Trigger $trigger -TaskName "KPSync" -Description "密码管理器定时同步"
```

## AI 对话模式

启动 AI 对话后，使用自然语言操作：

### 添加密码
```
保存 GitHub 密码是 abc123，用户名是 developer
添加一个银行账户，用户名张三，密码xyz789
记录一下公司VPN，密码是vpn2024
```

### 搜索密码
```
查找所有银行相关的密码
搜索 GitHub
找一下邮箱的密码
列出所有金融类密码
```

### 管理操作
```
列出所有密码
帮我整理密码分类
更新 GitHub 的密码为 newpass
删除测试账号
```

## 常用场景

### 场景一：快速添加密码
```powershell
# 方式一：交互式（推荐新手）
uv run kp add

# 方式二：命令行参数
uv run kp add -t "GitHub" -u "dev@example.com" -p "secret123" --url "https://github.com"

# 方式三：AI 对话
uv run kp chat
> 保存 GitHub 密码 abc123，用户名 developer
```

### 场景二：查找并复制密码
```powershell
# 1. 搜索
uv run kp search "github"

# 2. 查看并复制到剪贴板
uv run kp show <显示的ID> --copy
```

### 场景三：从浏览器迁移
```powershell
# 1. 预览将要导入的密码
uv run kp sync --dry-run

# 2. 确认后实际导入
uv run kp sync

# 3. 查看导入结果
uv run kp list
```

## AI 功能说明

系统使用**本地规则匹配**，无需外部 API：

| 功能 | 说明 |
|------|------|
| 意图识别 | 自动识别添加/搜索/更新/删除意图 |
| 分类建议 | 根据标题关键词自动建议分类 |
| 标签提取 | 从内容中提取关键词作为标签 |
| 多语言支持 | 支持中文和英文指令 |

### 分类关键词映射

| 分类 | 触发关键词 |
|------|-----------|
| 金融 | 银行、支付宝、微信支付、证券、基金 |
| 开发 | GitHub、GitLab、服务器、数据库、API |
| 邮箱 | Gmail、Outlook、邮箱、邮件 |
| 社交 | 微信、QQ、微博、抖音 |
| 购物 | 淘宝、京东、拼多多、天猫 |
| 工作 | OA、ERP、钉钉、飞书 |

## 安全特性

- **AES-256 加密**: 使用 Fernet 对称加密
- **主密码保护**: 所有操作需要主密码
- **本地存储**: 数据完全本地化，不上传云端
- **会话超时**: 长时间不操作自动锁定

## 存储格式

密码以 Markdown 文件存储在 Obsidian vault 中：

```markdown
---
id: 550e8400-e29b-41d4-a716-446655440000
title: GitHub
username: dev@example.com
password: gAAAAABl...（加密内容）
category: 开发
tags: [git, code, work]
created_at: 2024-01-01T10:00:00
updated_at: 2024-01-01T10:00:00
links:
  - type: website
    url: https://github.com
---

开发账号，用于个人项目
```

## 常见问题

### Q: 忘记主密码怎么办？
A: 主密码无法找回，请务必牢记。建议使用密码提示或安全存储。

### Q: 如何更换 Obsidian vault？
A: 修改 `KP_VAULT_PATH` 环境变量，或使用 `-v` 参数指定新路径。

### Q: 密码文件可以在 Obsidian 中直接查看吗？
A: 可以查看文件，但密码字段是加密的，需要通过 `kp show` 命令解密查看。

### Q: 支持多台设备同步吗？
A: 通过 Obsidian Sync 或其他同步工具同步 vault 目录即可。

### Q: 同步时提示浏览器正在运行？
A: 请先关闭浏览器，然后再执行同步命令。

## 环境变量

| 变量名 | 说明 | 示例 |
|--------|------|------|
| `KP_VAULT_PATH` | Vault 路径 | `D:\Obsidian\MyVault` |
| `KP_MASTER_PASSWORD` | 主密码 | `your-secret-password` |

## 项目位置

- **项目路径**: `d:\programProject\workproject\key_manager`
- **Skill 文件**: `.trae/skills/kp/SKILL.md`
