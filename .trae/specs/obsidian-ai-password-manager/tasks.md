# 任务清单

## 第一阶段：项目基础设置

- [x] 任务 1.1: 初始化 Python 项目结构
  - 使用 uv 创建项目
  - 配置 pyproject.toml 依赖

- [x] 任务 1.2: 创建基础目录结构
  - `key_manager/` 核心模块
  - `key_manager/models/` 数据模型
  - `key_manager/storage/` 存储层
  - `key_manager/ai/` AI 接口
  - `key_manager/cli/` 命令行界面

## 第二阶段：数据模型实现

- [x] 任务 2.1: 实现 PasswordEntry 数据模型
  - 定义字段：id, title, username, password, links, category, tags, notes, created_at, updated_at
  - 实现序列化/反序列化方法

- [x] 任务 2.2: 实现 Link 数据模型
  - 定义链接类型枚举
  - URL 和描述字段

## 第三阶段：加密模块

- [x] 任务 3.1: 实现 AES-256 加密模块
  - 使用 cryptography 库的 Fernet
  - 实现 encrypt/decrypt 方法
  - 主密码派生密钥

## 第四阶段：Obsidian 存储适配器

- [x] 任务 4.1: 实现 ObsidianStorage 类
  - Vault 路径配置
  - 创建/读取/更新/删除 markdown 文件
  - YAML frontmatter 解析
  - 加密内容块处理

- [x] 任务 4.2: 实现密码条目 CRUD 操作
  - add_entry, get_entry, update_entry, delete_entry
  - 列表查询和搜索功能

## 第五阶段：AI 接口实现

- [x] 任务 5.1: 实现 AI 接口基类
  - 定义 AI 交互协议
  - 意图识别框架

- [x] 任务 5.2: 实现自然语言处理功能
  - 解析添加密码意图
  - 解析查询意图
  - 自动分类建议

## 第六阶段：CLI 界面实现

- [x] 任务 6.1: 实现基础 CLI 命令
  - `kp add` - 添加密码
  - `kp list` - 列出密码
  - `kp search` - 搜索密码
  - `kp update` - 更新密码
  - `kp delete` - 删除密码

- [x] 任务 6.2: 实现 AI 对话模式
  - `kp chat` - 启动对话
  - 自然语言交互
  - 敏感信息掩码显示

## 第七阶段：主密码和安全

- [x] 任务 7.1: 实现主密码验证
  - 首次设置主密码
  - 启动时验证

- [x] 任务 7.2: 实现会话超时
  - 空闲超时自动锁定
  - 内存敏感信息清除

## 任务依赖关系

```
任务 2.1, 2.2 依赖 任务 1.1, 1.2
任务 3.1 依赖 任务 1.1
任务 4.1, 4.2 依赖 任务 2.1, 2.2 和 3.1
任务 5.1, 5.2 依赖 任务 2.1, 2.2
任务 6.1 依赖 任务 4.2
任务 6.2 依赖 任务 5.1, 5.2
任务 7.1, 7.2 依赖 任务 3.1
```

## 验证方式

- 单元测试覆盖核心功能
- CLI 功能手动验证
- 加密数据可正确存储和读取
- AI 意图解析正确识别