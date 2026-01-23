# ⚡️ Crypto Alpha Monitor (Smart Money 嗅探终端)

**Crypto Alpha Monitor** 是一个基于 Python 的全栈链上监控系统，专为以太坊（Ethereum）链上的 "聪明钱"（Smart Money）和 "金狗"（Alpha Gems）发现而设计。

它利用 Alchemy WebSocket 实时监控区块交易，自动追踪高胜率地址的买卖行为，通过算法计算 Alpha 分数，并提供实时的 Streamlit 仪表盘和 Telegram 报警推送。

## 🚀 核心功能

* **🕵️ 实时链上监控**: 使用 `asyncio` + `websockets` 毫秒级监听以太坊全网交易。
* **🧠 聪明钱自动发现**: 自动追踪并记录收益率超过 **50%** 的地址，将其标记为 "Smart Money" 并加入持久化监控名单。
* **📊 可视化仪表盘**: 基于 **Streamlit** 的现代化 UI，支持实时刷新、K线跳转、高分交易高亮显示。
* **📱 即时报警**: 集成 Telegram Bot，发现高分交易或新猎手时秒级推送。
* **⚡ 高性能架构**: 支持多路 DEX 路由解析（Uniswap V2/V3, SushiSwap, 1inch, BananaGun Bot, Maestro Bot 等）。
* **💾 数据持久化**: 使用 SQLite (`WAL` 模式) 存储交易历史与待检测任务，支持断点恢复。

## 🛠 技术栈

* **语言**: Python 3.10
* **Web 框架**: Streamlit
* **区块链交互**: Web3.py, Alchemy API
* **异步处理**: Asyncio, Aiohttp, Websockets
* **数据库**: SQLite3
* **环境管理**: Conda

## 📂 项目结构

```text
crypto_alpha/
├── dashboard.py           # Streamlit 前端仪表盘主程序
├── monitor_async.py       # 后端核心监控逻辑 (异步 + WebSocket)
├── add_test_data.py       # 数据库初始化与测试数据注入脚本
├── check_balance.py       # 环境检查脚本 (测试 Alchemy 连接)
├── send_test_alert.py     # 报警测试脚本 (测试 Telegram 配置)
├── environment.yml        # Conda 环境依赖文件
├── .gitignore             # Git 忽略配置
├── run.txt                # 常用运行命令备忘
└── addresses.txt          # (自动生成) 聪明钱地址监控名单

```

## ⚙️ 安装与配置

### 1. 克隆项目与环境配置

确保已安装 [Anaconda](https://www.anaconda.com/) 或 Miniconda。

```bash
# 进入项目目录
cd crypto_alpha

# 创建 Conda 环境
conda env create -f environment.yml

# 激活环境
conda activate crypto_alpha

```

### 2. 配置环境变量 (.env)

在项目根目录下创建一个 `.env` 文件，并填入以下配置：

```ini
# Alchemy 节点配置 (推荐使用付费节点或私有节点以保证速度)
ALCHEMY_HTTP_URL="https://eth-mainnet.g.alchemy.com/v2/你的API_KEY"
ALCHEMY_WSS_URL="wss://eth-mainnet.g.alchemy.com/v2/你的API_KEY"

# Telegram 报警配置
TELEGRAM_BOT_TOKEN="你的_TG_BOT_TOKEN"
TELEGRAM_CHAT_ID="你的_CHAT_ID"

```

> **获取方式提示**:
> * **Alchemy URL**: 注册 [Alchemy](https://www.alchemy.com/) 获取。
> * **Telegram**: 在 TG 搜索 `@BotFather` 创建机器人获取 Token；搜索 `userinfobot` 获取你的 Chat ID。
> 
> 

## 🏃‍♂️ 快速启动

### 第一步：环境自检

运行以下脚本，确保 API 连接正常：

```bash
# 检查以太坊节点连接
python check_balance.py

# 发送一条测试消息到你的 Telegram
python send_test_alert.py

```

### 第二步：初始化数据库

初次运行前，或需要重置数据时运行。**注意：这会清空现有的历史数据！**

```bash
python add_test_data.py

```

### 第三步：启动后端监控

这是系统的核心，负责监听链上数据。建议在单独的终端窗口运行。

```bash
python monitor_async.py

```

*看到 "🟢 WebSocket 已连接，全网扫描中..." 即表示启动成功。*

### 第四步：启动前端仪表盘

打开新的终端窗口，启动可视化界面：

```bash
streamlit run dashboard.py

```

浏览器将自动打开 `http://localhost:8501`。

## 💡 使用说明

1. **监控逻辑**: 后端脚本会自动扫描主要 DEX 的交易。如果发现有人通过交易获得了高额利润（系统默认阈值为 50%），该地址会被自动记录到 `addresses.txt` 和数据库中，成为重点监控对象。
2. **仪表盘交互**:
* 点击表格中的 **📈** 图标可跳转到 DexScreener 查看 K 线。
* **高分交易**显示为橙红色背景。
* **潜以太金狗**（市值 < $5M）显示为薄荷绿背景。
* 侧边栏可控制刷新频率。



## ⚠️ 免责声明

本项目仅供学习与研究使用，不构成任何投资建议。加密货币市场风险巨大，请自行承担相关风险。

---

**Happy Hunting! ⚡️**
