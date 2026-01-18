import sqlite3
import json
import time
import os

DB_FILE = 'alpha_trades.db'

# 1. 如果存在旧数据库，先删除 (确保结构是最新的)
if os.path.exists(DB_FILE):
    os.remove(DB_FILE)
    print(f"🗑 已删除旧数据库: {DB_FILE}")

# --- 模拟数据 ---
test_trades = [
    {
        'tx_hash': '0x_fake_high_score_' + str(time.time()),
        'timestamp': int(time.time()) - 100, # 100秒前
        'wallet_address': '0x0d37bf9ef9254f73e75dcf2da5837e22d9f3553', # 随便写的
        'dex_platform': 'Uniswap V3',
        'assets_sent': ['5.5 WETH'],
        'assets_received': ['9876.5 DEMO'],
        'market_data': {'symbol': 'DEMO', 'fdv': 4000000, 'url': 'https://dexscreener.com/'}, # 低市值金狗
        'score': 85 # 高分
    },
    {
        'tx_hash': '0x_fake_low_score_' + str(time.time()),
        'timestamp': int(time.time()) - 3600, # 1小时前
        'wallet_address': '0x57079100EDb2E4F5a1C914667454e2B8b365E354',
        'dex_platform': 'SushiSwap',
        'assets_sent': ['0.1 WETH'],
        'assets_received': ['1000 TRASH'],
        'market_data': {'symbol': 'TRASH', 'fdv': 90000000, 'url': 'https://dexscreener.com/'},
        'score': 25 # 低分
    }
]

def init_db_and_inject():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA journal_mode=WAL;")
    cursor = conn.cursor()
    
    # 1. 创建交易表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tx_hash TEXT NOT NULL UNIQUE,
            timestamp INTEGER NOT NULL,
            wallet_address TEXT NOT NULL,
            dex_platform TEXT NOT NULL,
            assets_sent TEXT NOT NULL,
            assets_received TEXT NOT NULL,
            market_data TEXT,
            score REAL
        )
    ''')

    # 2. 创建挂起任务表 (这是新功能必须的表)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pending_checks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            wallet_address TEXT NOT NULL,
            token_address TEXT NOT NULL,
            entry_price_usd REAL NOT NULL,
            token_symbol TEXT,
            check_timestamp INTEGER NOT NULL,
            created_at INTEGER DEFAULT (strftime('%s', 'now'))
        )
    ''')
    
    print("✅ 数据库表结构已创建")

    # 3. 注入测试数据
    print("💉 正在注入模拟测试数据...")
    for trade in test_trades:
        cursor.execute('''
            INSERT OR IGNORE INTO trades (tx_hash, timestamp, wallet_address, dex_platform, assets_sent, assets_received, market_data, score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            trade['tx_hash'],
            trade['timestamp'],
            trade['wallet_address'],
            trade['dex_platform'],
            json.dumps(trade['assets_sent']),
            json.dumps(trade['assets_received']),
            json.dumps(trade['market_data']),
            trade['score']
        ))
    
    conn.commit()
    conn.close()
    print(f"✅ 成功注入 {len(test_trades)} 条数据。现在运行 dashboard.py 可以看到效果了！")

if __name__ == "__main__":
    init_db_and_inject()