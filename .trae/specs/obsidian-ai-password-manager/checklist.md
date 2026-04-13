# 验证清单

## 项目基础设置

- [x] uv 项目正确初始化，pyproject.toml 包含所有依赖
- [x] 目录结构符合规范：`key_manager/`, `models/`, `storage/`, `ai/`, `cli/`

## 数据模型

- [x] PasswordEntry 模型字段完整（id, title, username, password, links, category, tags, notes, created_at, updated_at）
- [x] PasswordEntry 支持序列化（to_dict）和反序列化（from_dict）
- [x] Link 模型支持类型枚举和描述
- [x] Link 支持序列化

## 加密模块

- [x] AES-256 加密实现可用
- [x] encrypt 方法正确加密字符串
- [x] decrypt 方法正确解密字符串
- [x] 主密码正确派生密钥

## Obsidian 存储

- [x] ObsidianStorage 可以创建 Vault 路径
- [x] add_entry 正确保存加密的 markdown 文件
- [x] get_entry 正确读取和解密文件
- [x] update_entry 正确更新文件
- [x] delete_entry 正确删除文件
- [x] YAML frontmatter 正确解析
- [x] 搜索功能按标题和标签查询

## AI 接口

- [x] AI 接口基类定义正确
- [x] 自然语言添加密码意图正确解析
- [x] 自然语言查询意图正确解析
- [x] 分类建议功能可用

## CLI 命令

- [x] `kp add` 命令正确添加密码
- [x] `kp list` 命令正确列出密码
- [x] `kp search` 命令正确搜索密码
- [x] `kp update` 命令正确更新密码
- [x] `kp delete` 命令正确删除密码
- [x] `kp chat` 命令启动对话模式

## 安全特性

- [x] 主密码首次设置可用
- [x] 主密码验证功能正常
- [x] 会话超时自动锁定
- [x] 敏感信息不暴露在对话中
