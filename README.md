# Key Manager (kp)

基于 Obsidian 与 AI 的密码管理系统，支持自然语言交互和 CSV 导入。

## 功能特点

- 🔐 **安全存储** - AES-256 加密，所有密码本地加密存储
- 🤖 **AI 智能** - 自然语言添加、搜索、管理密码
- 📁 **CSV 导入** - 从浏览器导出的 CSV 文件导入密码
- 🌐 **Obsidian 存储** - 使用 Obsidian Vault 作为存储后端
- 💬 **CLI + AI 对话** - 支持命令行和自然语言交互

## 快速开始

### 1. 设置环境变量

```powershell
# 设置 vault 路径（Obsidian 库路径）
[Environment]::SetEnvironmentVariable("KP_VAULT_PATH", "D:\document\demo", "User")

# 设置主密码
[Environment]::SetEnvironmentVariable("KP_MASTER_PASSWORD", "你的主密码", "User")
```

### 2. 基本使用

```powershell
# 添加密码
uv run kp add -t "GitHub" -u "dev@mail.com" -p "password123" --url "https://github.com"

# 列出所有密码
uv run kp list

# 搜索密码
uv run kp search "GitHub"

# 查看密码详情
uv run kp show <ID>

# 更新密码
uv run kp update <ID> -p "newpassword"

# 删除密码
uv run kp delete <ID>
```

### 3. AI 对话模式

```powershell
uv run kp chat

# 然后输入自然语言命令：
# > 保存 GitHub 密码是 abc123，用户名是 developer
# > 查找所有银行相关的密码
# > 列出所有密码
# > 帮我整理密码分类
```

### 4. 从浏览器导入密码

```powershell
# 1. 在浏览器中导出密码为 CSV 文件
# 2. 导入 CSV
uv run kp import passwords.csv
```

### 5. 浏览器密码导出步骤

**Chrome / Edge:**
1. 打开浏览器，访问:
   - Chrome: chrome://settings/passwords
   - Edge: edge://settings/passwords
2. 点击 "导出密码"
3. 保存为 CSV 文件

**Firefox:**
1. 打开 Firefox，访问: about:preferences#privacy
2. 滚动到"登录名和密码"
3. 点击"已保存的登录名" → 导入/导出
4. 导出为 CSV 文件

## 命令速查

| 命令 | 说明 |
|------|------|
| `kp add` | 添加密码 |
| `kp list` | 列出所有密码 |
| `kp search <query>` | 搜索密码 |
| `kp show <id>` | 查看密码详情 |
| `kp update <id>` | 更新密码 |
| `kp delete <id>` | 删除密码 |
| `kp sync` | 显示浏览器导出说明 |
| `kp import <file>` | 导入 CSV |
| `kp chat` | AI 对话模式 |

## 项目结构

```
key_manager/
├── key_manager/
│   ├── models/           # 数据模型
│   ├── core/             # 核心功能
│   ├── storage/          # 存储层
│   ├── ai/               # AI 接口
│   └── cli/              # 命令行界面
├── tests/                # 单元测试
└── vault/                # 本地测试 vault
```

## AI 分类建议

系统会根据标题自动建议分类：

| 分类 | 触发关键词 |
|------|-----------|
| 金融 | 银行、支付宝、微信支付、证券、基金 |
| 开发 | GitHub、GitLab、服务器、数据库、API |
| 邮箱 | Gmail、Outlook、邮箱、邮件 |
| 社交 | QQ、微博、抖音、Facebook |
| 购物 | 淘宝、京东、拼多多 |
| 工作 | OA、ERP、钉钉、飞书 |

## 存储格式

密码以 Markdown 文件存储在 Obsidian vault 中：

```markdown
---
id: 550e8400-e29b-41d4-a716-446655440000
title: GitHub
username: dev@example.com
password: gAAAAABl...（加密内容）
category: 开发
tags: [git, code]
created_at: 2024-01-01T10:00:00
updated_at: 2024-01-01T10:00:00
links:
  - type: website
    url: https://github.com
---

开发账号备注
```

## 安全特性

- **AES-256 加密** - 使用 Fernet 对称加密
- **主密码保护** - 所有操作需要主密码
- **本地存储** - 数据完全本地化，不上传云端
- **会话超时** - 长时间不操作自动锁定

## 开发

```powershell
# 安装开发依赖
uv sync --extra dev

# 运行测试
uv run pytest tests/ -v

# 运行测试覆盖率
uv run pytest tests/ --cov=key_manager --cov-report=html
```

## 环境变量

| 变量名 | 说明 | 示例 |
|--------|------|------|
| `KP_VAULT_PATH` | Vault 路径 | `D:\Obsidian\MyVault` |
| `KP_MASTER_PASSWORD` | 主密码 | `your-secret-password` |

## AI 智能分类（可选）

系统支持使用 AI API 进行智能分类和标签建议。如果未配置，将使用规则匹配。

### 配置 AI API

```powershell
# Claude API
[Environment]::SetEnvironmentVariable("CLAUDE_API_KEY", "sk-ant-...", "User")
[Environment]::SetEnvironmentVariable("CLAUDE_BASE_URL", "https://api.anthropic.com/v1", "User")
[Environment]::SetEnvironmentVariable("CLAUDE_MODEL", "claude-sonnet-4-20250514", "User")

# OpenAI API
[Environment]::SetEnvironmentVariable("OPENAI_API_KEY", "sk-...", "User")
[Environment]::SetEnvironmentVariable("OPENAI_BASE_URL", "https://api.openai.com/v1", "User")
[Environment]::SetEnvironmentVariable("OPENAI_MODEL", "gpt-4", "User")

# Ollama (本地 AI)
[Environment]::SetEnvironmentVariable("OLLAMA_BASE_URL", "http://localhost:11434", "User")
[Environment]::SetEnvironmentVariable("OLLAMA_MODEL", "llama3", "User")
```

### 使用 AI 分类

导入密码时自动使用 AI 分类：

```powershell
uv run kp import passwords.csv
```

禁用 AI，使用规则分类：

```powershell
uv run kp import passwords.csv --no-ai
```

## 常见问题

### Q: 忘记主密码怎么办？
A: 主密码无法找回，请务必牢记。

### Q: 密码文件可以在 Obsidian 中查看吗？
A: 可以查看文件，但密码字段是加密的。

## License

MIT
