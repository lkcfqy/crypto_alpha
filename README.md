# ⚡️ Crypto Alpha Monitor (Smart Money Sniffer) 🐕💎

**Crypto Alpha Monitor** is a full-stack on-chain monitoring system based on Python, specially designed for discovering "Smart Money" and "Alpha Gems" on the Ethereum blockchain! 🌐💎

It utilizes Alchemy WebSockets to monitor block transactions in real-time, automatically tracks the buying and selling behaviors of high-win-rate addresses, calculates Alpha scores via algorithms, and provides a real-time Streamlit dashboard alongside Telegram alert push notifications! 📈🤖

## 🚀 Core Features ✨

* **🕵️ Real-time On-Chain Monitoring**: Listens to the entire Ethereum network's transactions with millisecond precision using `asyncio` + `websockets`! ⏱️
* **🧠 Auto Smart Money Discovery**: Automatically tracks and records addresses with a yield exceeding **50%**, marking them as "Smart Money" and adding them to a persistent monitoring list. 🏆
* **📊 Visual Dashboard**: A modern UI based on **Streamlit**, supporting real-time refresh, K-line chart jumps, and highlighting high-score transactions! 🌈
* **📱 Instant Alerts**: Integrated with a Telegram Bot, pushing notifications in seconds when high-score transactions or new hunters are discovered! 🔔
* **⚡ High-Performance Architecture**: Supports multi-channel DEX routing parsing (Uniswap V2/V3, SushiSwap, 1inch, BananaGun Bot, Maestro Bot, etc.). 🛣️
* **💾 Data Persistence**: Uses SQLite (`WAL` mode) to store transaction history and pending detection tasks, supporting breakpoint recovery. 🗄️

## 🛠 Tech Stack 💻

* **Language**: Python 3.10 🐍
* **Web Framework**: Streamlit 👑
* **Blockchain Interaction**: Web3.py, Alchemy API 🔗
* **Asynchronous Processing**: Asyncio, Aiohttp, Websockets 🚄
* **Database**: SQLite3 🗃️
* **Environment Management**: Conda 🌿

## 📂 Project Structure 🗺️

```text
crypto_alpha/
├── dashboard.py           # Streamlit frontend dashboard main program 🖥️
├── monitor_async.py       # Backend core monitoring logic (Async + WebSocket) ⚙️
├── add_test_data.py       # Database initialization & test data injection script 💉
├── check_balance.py       # Environment check script (Tests Alchemy connection) 🔍
├── send_test_alert.py     # Alert testing script (Tests Telegram config) 📩
├── environment.yml        # Conda environment dependencies 📦
├── .gitignore             # Git ignore configuration 🙈
├── run.txt                # Common run commands memo 📝
└── addresses.txt          # (Auto-generated) Smart Money address monitoring list 📜

```

**

## ⚙️ Installation & Configuration 🔧

### 1. Clone Project & Configure Environment 🌱

Make sure you have [Anaconda](https://www.anaconda.com/) or Miniconda installed.

```bash
# Enter the project directory
cd crypto_alpha

# Create Conda environment
conda env create -f environment.yml

# Activate the environment
conda activate crypto_alpha

```

**

### 2. Configure Environment Variables (.env) 🔐

Create a `.env` file in the root directory and fill in the following configurations:

```ini
# Alchemy Node Config (Paid or private nodes recommended for speed)
ALCHEMY_HTTP_URL="[https://eth-mainnet.g.alchemy.com/v2/YOUR_API_KEY](https://eth-mainnet.g.alchemy.com/v2/YOUR_API_KEY)"
ALCHEMY_WSS_URL="wss://[eth-mainnet.g.alchemy.com/v2/YOUR_API_KEY](https://eth-mainnet.g.alchemy.com/v2/YOUR_API_KEY)"

# Telegram Alert Config
TELEGRAM_BOT_TOKEN="YOUR_TG_BOT_TOKEN"
TELEGRAM_CHAT_ID="YOUR_CHAT_ID"

```

**

> **💡 Pro Tips**:
> * **Alchemy URL**: Register at [Alchemy](https://www.alchemy.com/) to get it.
> * **Telegram**: Search for `@BotFather` on TG to create a bot and get the Token; search for `userinfobot` to get your Chat ID.
> 
> 

## 🏃‍♂️ Quick Start 🏁

### Step 1: Environment Self-Check ✅

Run the following scripts to ensure API connections are normal:

```bash
# Check Ethereum node connection
python check_balance.py

# Send a test message to your Telegram
python send_test_alert.py

```

**

### Step 2: Initialize Database 🗄️

Run this before the first execution, or when you need to reset the data. **Note: This will clear existing historical data!** ⚠️

```bash
python add_test_data.py

```

**

### Step 3: Start Backend Monitoring 👁️

This is the core of the system, responsible for listening to on-chain data. It's recommended to run this in a separate terminal window.

```bash
python monitor_async.py

```

*If you see "🟢 WebSocket connected, scanning entire network...", it means it started successfully!* 🎉

### Step 4: Start Frontend Dashboard 🚀

Open a new terminal window and launch the visual interface:

```bash
streamlit run dashboard.py

```

Your browser will automatically open `http://localhost:8501`. 🌐

## 💡 Usage Guide 📖

1. **Monitoring Logic**: The backend script automatically scans transactions on major DEXs. If it finds someone making high profits from trades (default threshold is 50%), that address will be automatically recorded into `addresses.txt` and the database, becoming a key monitoring target! 🎯
2. **Dashboard Interaction**:
* Click the **📈** icon in the table to jump to DexScreener and view the K-line charts. 📊
* **High-score trades** are highlighted with an orange-red background. 🔥
* **Potential Ethereum Gems** (Market Cap < $5M) are displayed with a mint green background. 💎
* The sidebar allows you to control the refresh frequency. 🎛️



## ⚠️ Disclaimer 🛑

This project is for learning and research purposes only and does not constitute any investment advice. The cryptocurrency market is highly risky, please bear the related risks yourself. 📉💸

---

**Happy Hunting! ⚡️💰**
