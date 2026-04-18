# ⚡️ Crypto Alpha Monitor (Smart Money Sniffer) 🐕💎

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/release/python-3100/)
[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://streamlit.io/)
[![Web3.py](https://img.shields.io/badge/web3.py-6.0+-orange.svg)](https://web3py.readthedocs.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> "Real-time on-chain intelligence for the next generation of Alpha hunters." 🕵️‍♂️📈

**Crypto Alpha Monitor** 是一款基于 Python 开发的全栈链上监控系统，专为捕捉以太坊（Ethereum）上的“聪明钱”与“金狗”而生。它能够毫秒级响应全网交易，通过内置的 Alpha 评分算法识别高价值信号。

---

## 🏗 系统架构 (Architecture)

下面的流程图展示了系统从链上数据捕获到前端可视化的完整生命周期：

```mermaid
graph TD
    A["📡 Alchemy WebSocket"] -->|New Block| B["⚙️ Block Handler"]
    B -->|Filter DEX Transactions| C["🔍 DEX Decoder"]
    C -->|Extract Swaps| D["🧠 Alpha Scorer"]
    D -->|Persistent Task| E["💾 DBManager (Async Queue)"]
    E -->|Write| F[("🗄️ alpha_trades.db (WAL Mode)")]
    D -->|Instant Alert| G["🔔 Telegram Bot"]
    F -->|Query| H["📊 Streamlit Dashboard"]
    
    subgraph "Hunter Discovery Loop"
        I["⏳ Delayed Check (1h)"] -->|Price Probe| J["📈 DexScreener API"]
        J -->|"> 50% Profit"| K["🏆 Smart Money List"]
        K -->|Auto Update| E
    end
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#0088cc,stroke:#fff,stroke-width:2px,color:#fff
    style H fill:#ff4b4b,stroke:#fff,stroke-width:2px,color:#fff
```

---

## 🌟 核心特性 (Key Features)

*   **🕵️ 实时全网扫描**：利用 `asyncio` 与 `websockets` 直连 Alchemy 节点，实现对以太坊全网交易的高并发监听。
*   **🧠 自动化猎手发现**：系统会自动追踪新买入地址。若代币在 1 小时内涨幅超过 **50%**，该地址将自动升级为“聪明钱”并推送到监控名单。
*   **📊 科技感看板**：基于 **Streamlit** 打造的现代化 UI，支持实时数据流刷新、高分交易高亮显示以及金狗项目（市值 < $5M）自动标记。
*   **📱 极速告警推送**：集成 Telegram Bot，当捕获到猎手行动或发现高分 Alpha 信号时，数秒内即可送达您的手机。
*   **⚡ 路由深度解析**：支持 Uniswap (V2/V3/Universal), SushiSwap, 1inch 以及多种 Bot 路由（BananaGun, Maestro 等）。

---

## 🔬 深度技术解析 (Deep Dive)

### 1. 异步核心引擎 (Async Engine)
系统采用生产者-消费者模型，`fetch_and_process_block` 函数在检测到新区块后，会并发调度多个 `process_transaction` 协程，确保即使在网络繁忙、单区块交易量巨大的情况下，也不会产生积压。

### 2. 复原性持久化方案 (Resilient Persistence)
使用 `DBManager` 类封装了 SQLite 的所有写操作。通过**独立线程处理队列**（Serial Execution Queue）并开启 **WAL (Write-Ahead Logging) 模式**，彻底解决了 SQLite 在高并发读写环境下的数据库锁定问题。

### 3. Alpha 评分系统
系统根据以下维度对交易进行动态评分：
*   **交易金额 (40%)**：判断资金实力。
*   **进场时机 (30%)**：判断是否处于项目极早期。
*   **历史信誉 (30%)**：是否来自已验证的“聪明钱”名单。

### 4. 断点恢复机制
系统在启动时会通过 `restore_pending_tasks` 自动从数据库中恢复未完成的利润检查任务。即使程序意外宕机，也不会错过对历史“潜在大牛”的验证。

---

## 🛠 快速上手 (Quickstart)

### 1. 环境准备
```bash
# 克隆并进入项目
cd crypto_alpha

# 创建并激活 Conda 环境
conda env create -f environment.yml
conda activate crypto_alpha
```

### 2. 配置密钥 (.env)
在根目录创建 `.env` 文件，填入您的 API 信息：
```ini
ALCHEMY_HTTP_URL="https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY"
ALCHEMY_WSS_URL="wss://eth-mainnet.g.alchemy.com/v2/YOUR_KEY"
TELEGRAM_BOT_TOKEN="YOUR_BOT_TOKEN"
TELEGRAM_CHAT_ID="YOUR_CHAT_ID"
```

### 3. 运行系统
建议使用三个独立的终端窗口分别运行：

> [!TIP]
> **步骤 A：自检**
> ```bash
> python check_balance.py    # 检查节点连接
> python send_test_alert.py  # 检查机器人告警
> ```

> [!IMPORTANT]
> **步骤 B：启动监控引擎**
> ```bash
> python monitor_async.py
> ```

> [!NOTE]
> **步骤 C：启动可视化面板**
> ```bash
> streamlit run dashboard.py
> ```

---

## 📂 项目结构 (Structure)

*   `monitor_async.py` - **核心引擎**：负责数据流捕获、逻辑得分与任务调度。
*   `dashboard.py` - **仪表盘**：Streamlit 驱动的前端交互界面。
*   `alpha_trades.db` - **存储中心**：记录历史交易、猎手名单及待处理任务。
*   `add_test_data.py` - **调试工具**：一键注入测试数据用于 UI 验证。

---

## ⚠️ 免责声明 (Disclaimer)

本项目仅供学习与研究使用，不构成任何投资建议。加密货币市场具有极高风险，请务必审慎操作。📉💸

---

**Happy Hunting! ⚡️💰**
Created by **Antigravity** 🛸
