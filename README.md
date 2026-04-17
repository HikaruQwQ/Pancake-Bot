# Pancake-Bot Discord 机器人

> 别逗你彩叶姐笑了。

## 功能

- **用户管理**：支持 `/ban` 和 `/kick` 指令
- **抽奖系统**：支持 `/roll` 指令创建抽奖，自动在指定时间开奖并通知获奖者

## 安装步骤

### 1. 克隆或下载项目

```bash
cd e:\Code\Pancake-Bot
```

### 2. 创建虚拟环境（推荐）

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

## Discord 配置

### 步骤 1：创建 Discord 应用

1. 访问 [Discord Developer Portal](https://discord.com/developers/applications)
2. 点击 "New Application"，输入应用名称（如 "Pancake-Bot"）
3. 在左侧菜单选择 "Bot"，点击 "Add Bot"
4. 在 TOKEN 部分点击 "Copy"，复制你的 Bot Token

### 步骤 2：配置 Bot 权限

在 "OAuth2" → "URL Generator" 中：

1. **Scopes** 选择：
   - `bot`

2. **Permissions** 选择：
   - 用户权限：
     - Kick Members
     - Ban Members
   - 消息权限：
     - Send Messages
     - Send Messages in Threads
     - Embed Links
     - Read Message History
   - 交互权限：
     - Use Application Commands

3. 复制生成的 URL，在浏览器中打开，选择你的服务器邀请 Bot

### 步骤 3：启用必要的 Intents

在 Discord Developer Portal 中：

1. 进入你的应用 → "Bot" 页面
2. 向下滚动到 "GATEWAY INTENTS"，启用以下权限：
   - ✅ **MESSAGE CONTENT INTENT** （建议启用）

## 环境配置

### 1. 创建 `.env` 文件

在项目根目录创建 `.env` 文件（可复制 `.env.example`）：

```bash
cp .env.example .env
```

### 2. 配置环境变量

编辑 `.env` 文件，填入以下信息：

```env
# Discord Bot Token（从 Developer Portal 复制）
BOT_TOKEN=your_bot_token_here

# 数据库路径（可选，默认为 data/bot.db）
DATABASE_PATH=data/bot.db
```

## 启动机器人

### 方式 1：直接运行

```bash
python bot.py
```

### 方式 2：使用 VS Code 任务

在 VS Code 中按 `Ctrl+Shift+B` 会列出可用的构建任务。

### 方式 3：后台运行（仅 Windows）

使用 PowerShell：

```powershell
Start-Process python -ArgumentList "bot.py" -NoNewWindow
```

## 常见问题

### Q: 抽奖定时任务失效？

A: 机器人每分钟检查一次抽奖。确保：

- Bot 持续在线
- 数据库正常工作
- `end_timestamp` 设置为有效的 UNIX 时间戳

### Q: 如何重置数据库？

A: 删除 `data/bot.db` 文件，重新启动机器人会自动重建数据库。

## 文件结构

```text
Pancake-Bot/
├── bot.py              # 机器人主程序入口
├── config.py           # 配置管理
├── requirements.txt    # 依赖列表
├── .env.example        # 环境变量示例
├── .env                # 环境变量配置（使用者创建）
├── database/
│   ├── __init__.py
│   └── db.py           # SQLite 操作模块
├── cogs/
│   ├── __init__.py
│   ├── moderation.py   # 管理员指令模块
│   └── giveaways.py    # 抽奖系统模块
└── data/
    └── bot.db          # SQLite 数据库（自动创建）
```
