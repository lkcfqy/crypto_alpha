import asyncio
import aiohttp
import websockets
import json
import sqlite3
import os
import time
import queue
import threading
from web3 import Web3
from dotenv import load_dotenv

# 1. 加载配置
load_dotenv()
ALCHEMY_HTTP_URL = os.getenv("ALCHEMY_HTTP_URL")
ALCHEMY_WSS_URL = os.getenv("ALCHEMY_WSS_URL")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
DB_FILE = 'alpha_trades.db'
ADDRESS_FILE = 'addresses.txt'

if not all([ALCHEMY_HTTP_URL, ALCHEMY_WSS_URL]):
    print("❌ 错误：请检查 .env 配置")
    exit(1)

# 2. 常量定义
DEX_ROUTERS = {
    "0x7a250d5630b4cf539739df2c5dacb4c659f2488d": "Uniswap V2",
    "0x68b3465833fb72a70ecdf485e0e4c7bd8665fc45": "Uniswap V3",
    "0xe592427a0aece92de3edee1f18e0157c05861564": "Uniswap V3",
    "0x3fc91a3afd70395cd496c647d5a6cc9d4b2b7fad": "Uniswap Universal",
    "0xd9e1ce17f2641f24ae83637ab66a2cca9c378b9f": "SushiSwap",
    "0x1111111254fb6c44bac0bed2854e76f90643097d": "1inch v5",
    "0xdb5889e35e379ef0498aae126fc2cce1fba2b9a2": "BananaGun Bot",
    "0x80c67432656d59144ceff962e8faf8926599bcf8": "Maestro Bot"
}
BASE_TOKENS = ['ETH', 'WETH', 'USDT', 'USDC', 'DAI', 'WBTC']
WETH_USD_PRICE = 3000 

# 性能追踪参数
PERFORMANCE_CHECK_DELAY = 3600  # 1小时
PROFIT_THRESHOLD = 0.50         # 50% 涨幅

# 3. 内存缓存
token_cache = {} 
CACHE_TTL = 60   
DYNAMIC_MONITORED_ADDRESSES = set()

# 4. 打分权重
WEIGHTS = {'value': 0.4, 'timing': 0.3, 'reputation': 0.3}
MAX_SCORE = 100

# ===========================
# <--- 新增：数据库管理器 (解决并发锁问题) --->
# ===========================
class DBManager:
    def __init__(self, db_path):
        self.db_path = db_path
        self.queue = queue.Queue()
        self.running = True
        # 启动独立线程处理写入
        self.thread = threading.Thread(target=self._worker, daemon=True)
        self.thread.start()

    def _worker(self):
        """后台消费者线程，串行处理数据库操作"""
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.execute("PRAGMA journal_mode=WAL;")
        while self.running:
            try:
                task = self.queue.get()
                if task is None: break # 退出信号
                
                sql, params = task
                conn.execute(sql, params)
                conn.commit()
                self.queue.task_done()
            except Exception as e:
                print(f"⚠️ DB写入错误: {e}")

    def execute_async(self, sql, params=()):
        """将写操作放入队列"""
        self.queue.put((sql, params))

    def fetch_pending_checks(self):
        """同步读取挂起的任务 (仅在启动时调用)"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT id, wallet_address, token_address, entry_price_usd, token_symbol, check_timestamp FROM pending_checks")
            rows = cursor.fetchall()
            conn.close()
            return rows
        except Exception as e:
            print(f"读取挂起任务失败: {e}")
            return []

db_manager = DBManager(DB_FILE)

# ===========================
# 工具函数
# ===========================

def load_initial_addresses():
    if os.path.exists(ADDRESS_FILE):
         with open(ADDRESS_FILE, 'r') as f:
            return set(line.strip().lower() for line in f if line.strip())
    return set()

def persist_smart_money_address(address):
    addr_lower = address.lower()
    global DYNAMIC_MONITORED_ADDRESSES
    
    if addr_lower not in DYNAMIC_MONITORED_ADDRESSES:
        DYNAMIC_MONITORED_ADDRESSES.add(addr_lower)
        with open(ADDRESS_FILE, 'a') as f:
            f.write(f"{addr_lower}\n")
        print(f"  🎯 [NEW HUNTER] 地址已永久保存: {address}")
        return True
    return False

async def async_post_request(session, url, payload):
    try:
        async with session.post(url, json=payload, timeout=10) as response:
            if response.status == 200: return await response.json()
    except: pass
    return None

async def async_get_request(session, url):
    try:
        async with session.get(url, timeout=5) as response:
            if response.status == 200: return await response.json()
    except: pass 
    return None

async def send_telegram_alert(session, message):
    if not TELEGRAM_BOT_TOKEN: return
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {'chat_id': TELEGRAM_CHAT_ID, 'text': message, 'parse_mode': 'Markdown', 'disable_web_page_preview': True}
    await async_post_request(session, url, payload)

# ===========================
# <--- 升级：任务恢复与持久化 --->
# ===========================

async def start_tracking_task(session, wallet, token, entry_price, symbol):
    """
    入口函数：先存数据库，再启动追踪
    """
    check_time = int(time.time()) + PERFORMANCE_CHECK_DELAY
    
    # 1. 持久化到数据库
    sql = '''
        INSERT INTO pending_checks (wallet_address, token_address, entry_price_usd, token_symbol, check_timestamp)
        VALUES (?, ?, ?, ?, ?)
    '''
    db_manager.execute_async(sql, (wallet, token, entry_price, symbol, check_time))
    
    # 2. 启动内存追踪
    print(f"  ⏳ 新增追踪: {wallet[:6]} -> {symbol} (等待 {PERFORMANCE_CHECK_DELAY}s)")
    asyncio.create_task(perform_delayed_check(session, wallet, token, entry_price, symbol, check_time))

async def restore_pending_tasks(session):
    """
    系统启动时调用：从数据库恢复未完成的任务
    """
    rows = db_manager.fetch_pending_checks()
    print(f"🔄 正在恢复 {len(rows)} 个挂起的追踪任务...")
    
    current_time = int(time.time())
    
    for row in rows:
        task_id, wallet, token, entry, symbol, check_ts = row
        
        # 如果已经过期，立即检查；如果没过期，计算剩余时间
        delay = check_ts - current_time
        
        # 即使过期了，我们也给它 5 秒缓冲，避免启动瞬间请求由于网络未就绪而失败
        if delay < 0: delay = 5 
        
        print(f"  ↪️ 恢复任务: {wallet[:6]} -> {symbol} (剩余 {delay}s)")
        asyncio.create_task(perform_delayed_check(session, wallet, token, entry, symbol, check_ts))

async def perform_delayed_check(session, wallet, token_addr, entry_price, symbol, check_ts):
    """
    实际执行检查逻辑 (Wait -> Check -> Delete DB -> Alert)
    """
    # 1. 智能等待
    now = time.time()
    wait_seconds = check_ts - now
    if wait_seconds > 0:
        await asyncio.sleep(wait_seconds)
        
    # 2. 检查完成后，无论结果如何，都要从 pending_checks 删除
    # 为了防止删错，我们使用 wallet + token + check_ts 组合定位
    delete_sql = '''
        DELETE FROM pending_checks 
        WHERE wallet_address = ? AND token_address = ? AND check_timestamp = ?
    '''
    db_manager.execute_async(delete_sql, (wallet, token_addr, check_ts))

    # 3. 获取最新价格
    current_data = await get_market_data_async(session, token_addr)
    if not current_data: return

    try:
        exit_price = float(current_data.get('priceUsd', 0))
        if exit_price <= 0: return

        pnl_percent = (exit_price - entry_price) / entry_price
        
        # 4. 只有达到阈值才报警并记录
        if pnl_percent >= PROFIT_THRESHOLD:
            is_new = persist_smart_money_address(wallet)
            if is_new:
                print(f"  🏆 发现赢家: {wallet[:6]} (+{pnl_percent*100:.1f}%)")
                msg = (
                    f"🎯 *发现超级猎手 (Super Hunter)* 🎯\n\n"
                    f"🕵️ *地址*: `{wallet}`\n"
                    f"🚀 *战绩*: 买入 {symbol} 后涨幅 *{pnl_percent*100:.2f}%*\n"
                    f"✅ *已自动加入监控列表*"
                )
                await send_telegram_alert(session, msg)
        else:
            # print(f"  📉 未达标: {symbol} (+{pnl_percent*100:.1f}%)")
            pass
            
    except Exception as e:
        print(f"  ⚠️ 性能计算出错: {e}")

# ===========================
# 业务逻辑
# ===========================

async def calculate_score_async(from_addr, timestamp, received_value_usd):
    current_time = int(time.time())
    timing_score = 0
    time_diff = current_time - timestamp
    
    if time_diff < 300: timing_score = 1.0
    elif time_diff < 1800: timing_score = 0.7
    else: timing_score = 0.3
    
    value_score = min(received_value_usd / 100000, 1.0) 
    reputation_score = 0.9 if from_addr.lower() in load_initial_addresses() else 0.5
    
    raw_score = (timing_score * WEIGHTS['timing'] + value_score * WEIGHTS['value'] + reputation_score * WEIGHTS['reputation'])
    return int(raw_score * MAX_SCORE)

async def get_market_data_async(session, token_address):
    if not token_address: return None
    now = time.time()
    if token_address in token_cache and (now - token_cache[token_address]['ts'] < CACHE_TTL):
        return token_cache[token_address]['data']

    url = f"https://api.dexscreener.com/latest/dex/tokens/{token_address}"
    data = await async_get_request(session, url)
    result = None
    if data and data.get('pairs'):
        pair = data['pairs'][0]
        result = {
            'symbol': pair.get('baseToken', {}).get('symbol', 'UNK'),
            'priceUsd': pair.get('priceUsd', '0'),
            'fdv': pair.get('fdv', 0),
            'url': pair.get('url', '')
        }
        token_cache[token_address] = {'data': result, 'ts': now}
    return result

async def decode_tx_details_async(session, tx_hash, smart_money_address):
    payload = {
        "id": 1, "jsonrpc": "2.0", "method": "alchemy_getAssetTransfers",
        "params": [{"fromBlock": "0x0", "toBlock": "latest", "txHash": tx_hash, "category": ["external", "erc20"]}]
    }
    data = await async_post_request(session, ALCHEMY_HTTP_URL, payload)
    sent, received, involved_tokens = [], [], {}

    if data and 'result' in data and 'transfers' in data['result']:
        for t in data['result']['transfers']:
            val = float(t.get('value', 0) or 0)
            symbol = t.get('asset', 'UNK')
            raw_contract = t.get('rawContract', {}).get('address')
            if raw_contract and symbol not in ['ETH']: involved_tokens[symbol] = raw_contract

            amt = f"{val:g} {symbol}" if val > 0.000001 else f"<{0.000001} {symbol}"
            if t['from'].lower() == smart_money_address.lower(): sent.append(amt)
            if t['to'].lower() == smart_money_address.lower(): received.append(amt)
                
    return sent, received, involved_tokens

async def process_transaction(session, tx_hash, from_addr, to_addr, timestamp):
    dex_name = DEX_ROUTERS[to_addr]
    
    # 1. 解析资金流
    sent, received, token_map = await decode_tx_details_async(session, tx_hash, from_addr)
    if not sent and not received: return

    # 2. 交易方向判断 (简单版)
    target_token_addr = None
    trade_direction = "UNKNOWN"
    
    # 这里的逻辑我做了一点小优化，优先判断收到的非BaseToken
    for asset_str in received:
        sym = asset_str.split()[-1]
        if sym not in BASE_TOKENS and sym in token_map:
            target_token_addr = token_map[sym]
            trade_direction = "BUY"
            break
            
    # 如果没找到，再看卖出
    if not target_token_addr:
        for asset_str in sent:
            sym = asset_str.split()[-1]
            if sym not in BASE_TOKENS and sym in token_map:
                target_token_addr = token_map[sym]
                trade_direction = "SELL"
                break

    # 3. 市场数据
    market_info = {}
    entry_price = 0.0
    market_msg = ""
    
    if target_token_addr:
        market_info = await get_market_data_async(session, target_token_addr)
        if market_info:
            entry_price = float(market_info.get('priceUsd', 0))
            market_msg = f"\n💎 *Token*: {market_info['symbol']} | ${entry_price:.4f}\n[DexScreener]({market_info['url']})"

    # <--- 触发性能追踪 (Persistent) --->
    if (trade_direction == "BUY" and 
        from_addr not in DYNAMIC_MONITORED_ADDRESSES and 
        entry_price > 0):
        
        # 使用新函数，先存库再追踪
        await start_tracking_task(session, from_addr, target_token_addr, entry_price, market_info.get('symbol', 'UNK'))

    # 如果不是监控目标，到此为止
    if from_addr not in DYNAMIC_MONITORED_ADDRESSES: return 

    print(f"\n🔔 捕获交易: {from_addr} ({trade_direction})")

    # 4. 计算分数 & 保存
    received_value_usd = 0 # 简化估值，实际可用更复杂逻辑
    trade_score = await calculate_score_async(from_addr, timestamp, received_value_usd)

    sql = '''
        INSERT INTO trades (tx_hash, timestamp, wallet_address, dex_platform, assets_sent, assets_received, market_data, score)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    '''
    db_manager.execute_async(sql, (
        tx_hash, timestamp, from_addr, dex_name,
        json.dumps(sent), json.dumps(received), json.dumps(market_info), trade_score
    ))

    # 5. 发送警报
    msg = (f"🚨 *Smart Money Alert* 🚨 [SCORE: **{trade_score}**]\n\n"
           f"*Addr*: `{from_addr}`\n"
           f"*Dex*: {dex_name} ({trade_direction})\n"
           f"📤 *Out*: {', '.join(sent)}\n"
           f"📥 *In*: {', '.join(received)}"
           f"{market_msg}\n"
           f"[Etherscan](https://etherscan.io/tx/{tx_hash})")
    
    asyncio.create_task(send_telegram_alert(session, msg))

# ===========================
# 主循环
# ===========================

async def main():
    global DYNAMIC_MONITORED_ADDRESSES
    DYNAMIC_MONITORED_ADDRESSES = load_initial_addresses()

    print(f"✅ 启动智能监控系统")
    print(f"📋 初始监控名单: {len(DYNAMIC_MONITORED_ADDRESSES)} 个地址")
    
    async with aiohttp.ClientSession() as session:
        # <--- 新增：启动时恢复任务 --->
        await restore_pending_tasks(session)

        print(f"📡 连接 WebSocket: {ALCHEMY_WSS_URL[:25]}...")
        while True:
            try:
                async with websockets.connect(ALCHEMY_WSS_URL, ping_interval=20) as ws:
                    await ws.send(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "eth_subscribe", "params": ["newHeads"]}))
                    print("🟢 WebSocket 已连接，全网扫描中...")

                    while True:
                        msg = await ws.recv()
                        data = json.loads(msg)
                        if 'params' in data:
                            block_hash = data['params']['result']['hash']
                            asyncio.create_task(fetch_and_process_block(session, block_hash))
                            
            except Exception as e:
                print(f"❌ 连接断开: {e}，5秒后重连...")
                await asyncio.sleep(5)

async def fetch_and_process_block(session, block_hash):
    payload = {"jsonrpc": "2.0", "id": 1, "method": "eth_getBlockByHash", "params": [block_hash, True]}
    try:
        data = await async_post_request(session, ALCHEMY_HTTP_URL, payload)
        if not data or 'result' not in data or not data['result']: return

        block = data['result']
        timestamp = int(block['timestamp'], 16)
        transactions = block['transactions']
        tasks = []

        for tx in transactions:
            if not tx.get('from'): continue
            
            to_addr = tx.get('to')
            if to_addr: to_addr = to_addr.lower()
            
            if to_addr in DEX_ROUTERS:
                # 使用 try-except 包裹单个任务创建，防止单个数据错误炸掉整个区块
                try:
                    tasks.append(process_transaction(
                        session, tx['hash'], tx['from'].lower(), to_addr, timestamp
                    ))
                except Exception: pass
        
        if tasks: await asyncio.gather(*tasks)
            
    except Exception as e:
        print(f"⚠️ 区块处理失败: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("🛑 监控已停止")