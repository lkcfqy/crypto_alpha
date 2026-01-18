import streamlit as st
import pandas as pd
import sqlite3
import json
import time

# --- 1. 页面基础配置 ---
st.set_page_config(
    page_title="Crypto Alpha Pro", 
    page_icon="⚡️", 
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_FILE = 'alpha_trades.db'

# --- 2. 自定义 CSS (打造明亮科技风) ---
st.markdown("""
    <style>
        /* 全局背景色调整 (极淡的科技灰) */
        .stApp {
            background-color: #f8f9fa;
        }
        
        /* 顶部标题样式 */
        h1 {
            font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
            font-weight: 700;
            color: #111827;
            letter-spacing: -0.5px;
        }
        
        /* KPI 指标卡片化设计 */
        div[data-testid="stMetric"] {
            background-color: #ffffff;
            border: 1px solid #e5e7eb;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
            transition: transform 0.2s;
        }
        div[data-testid="stMetric"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05);
        }
        
        /* 指标文字颜色 */
        div[data-testid="stMetricLabel"] {
            color: #6b7280; /* 灰色标签 */
            font-size: 14px;
            font-weight: 500;
        }
        div[data-testid="stMetricValue"] {
            color: #111827; /* 深黑数值 */
            font-size: 28px;
            font-weight: 700;
        }
        
        /* 表格容器微调 */
        .stDataFrame {
            background-color: white;
            border-radius: 12px;
            padding: 5px;
            box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
        }
        
        /* 侧边栏样式 */
        section[data-testid="stSidebar"] {
            background-color: #ffffff;
            border-right: 1px solid #e5e7eb;
        }
    </style>
""", unsafe_allow_html=True)

# --- 3. 侧边栏 ---
st.sidebar.header("🎛️ 监控控制台")
st.sidebar.markdown("---")
auto_refresh = st.sidebar.checkbox("✅ 实时自动刷新", value=True)
refresh_rate = st.sidebar.slider("刷新频率 (秒)", 5, 60, 10)
st.sidebar.markdown("---")
st.sidebar.info("💡 **提示**: 点击表格中的 📈 图标可直接跳转查看 K 线。")

# --- 4. 数据处理函数 ---
def format_fdv(val):
    if not val: return "-"
    try:
        v = float(val)
        if v > 1_000_000_000: return f"${v/1_000_000_000:.2f}B"
        if v > 1_000_000: return f"${v/1_000_000:.2f}M"
        if v > 1_000: return f"${v/1_000:.0f}K"
        return f"${v:,.0f}"
    except: return "-"

@st.cache_data(ttl=5)
def load_data():
    try:
        conn = sqlite3.connect(f"file:{DB_FILE}?mode=ro", uri=True)
        df = pd.read_sql_query("SELECT * FROM trades ORDER BY timestamp DESC LIMIT 100", conn)
        conn.close()
        
        if df.empty: return df
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s')
        
        def safe_json_list(x):
            try: return ', '.join(json.loads(x)) if x else ''
            except: return str(x)

        df['assets_sent'] = df['assets_sent'].apply(safe_json_list)
        df['assets_received'] = df['assets_received'].apply(safe_json_list)
        
        def parse_market(x):
            try:
                d = json.loads(x)
                return d.get('symbol', '-'), d.get('fdv', 0), d.get('url', '')
            except: return '-', 0, ''
            
        parsed = df['market_data'].apply(parse_market)
        df['Token'] = [x[0] for x in parsed]
        df['Raw_FDV'] = [x[1] for x in parsed]
        df['Link'] = [x[2] if x[2].startswith('http') else None for x in parsed]
        df['FDV'] = df['Raw_FDV'].apply(format_fdv)
        
        return df
    except Exception:
        return pd.DataFrame()

# --- 5. 渲染主界面 ---

# 标题区域
c1, c2 = st.columns([3, 1])
with c1:
    st.title("⚡️ Crypto Alpha Monitor")
    st.caption("实时链上聪明钱 & 金狗嗅探终端")
with c2:
    #这里可以放状态指示灯
    st.markdown("") 

st.markdown("---")

df = load_data()

if not df.empty:
    # KPI 区域 (卡片式)
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    
    kpi1.metric("📡 24h 捕获交易", len(df), delta=None)
    
    unique_wallets = df['wallet_address'].nunique()
    kpi2.metric("🕵️ 活跃猎手", unique_wallets, delta="在线")
    
    gems = df[(df['Raw_FDV'] > 0) & (df['Raw_FDV'] < 5000000)]
    kpi3.metric("💎 潜在金狗 (<5M)", len(gems), delta_color="normal")
    
    last_time = df['timestamp'].iloc[0].strftime('%H:%M:%S')
    kpi4.metric("⏱ 最后更新", last_time)

    st.markdown("### 📊 实时交易流")

    # --- 样式逻辑升级 (适合明亮背景) ---
    def highlight_rows(s):
        styles = []
        try:
            # 🔥 高分交易: 淡橙色背景 + 深橙红色文字 (警示感)
            if s['score'] >= 70:
                return ['background-color: #fff7ed; color: #c2410c; font-weight: 600'] * len(s)
            
            # 💎 金狗项目: 淡薄荷绿背景 + 深青色文字 (清爽感)
            elif 0 < s['Raw_FDV'] < 5000000:
                return ['background-color: #ecfdf5; color: #047857; font-weight: 600'] * len(s)
            
            # 默认偶数行: 纯白
            else:
                return ['color: #374151'] * len(s)
        except:
            return [''] * len(s)

    # 渲染表格
    st.dataframe(
        df[['timestamp', 'score', 'wallet_address', 'dex_platform', 'assets_sent', 'assets_received', 'Token', 'FDV', 'Link']].style.apply(highlight_rows, axis=1),
        column_config={
            "Link": st.column_config.LinkColumn("分析", display_text="📈 K线", width="small"),
            "timestamp": st.column_config.DatetimeColumn("时间", format="HH:mm:ss", width="small"),
            "score": st.column_config.ProgressColumn("Alpha 分数", format="%d", min_value=0, max_value=100, width="small"), # 使用进度条展示分数
            "wallet_address": st.column_config.TextColumn("猎手地址", width="medium"),
            "Token": st.column_config.TextColumn("代币", width="small"),
            "assets_sent": st.column_config.TextColumn("支出", width="small"),
            "assets_received": st.column_config.TextColumn("获得", width="medium"),
            "dex_platform": st.column_config.TextColumn("交易所", width="small"),
        },
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("⏳ 正在初始化数据流... 请稍候 (Monitor Is Running)")

# --- 6. 自动刷新逻辑 (放在最后) ---
if auto_refresh:
    time.sleep(refresh_rate)
    st.rerun()