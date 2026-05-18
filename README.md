# crypto_alpha

链上聪明钱与新币交易监控原型。项目通过 Alchemy WebSocket 监听新区块，筛选 DEX Router 交易，解析地址资金流，写入 SQLite，并通过 Streamlit Dashboard 和 Telegram 消息展示交易线索。

## 当前状态

当前主流程在 `monitor_async.py` 中：监听区块、识别 Uniswap/Sushi/1inch/BananaGun/Maestro 等 Router、解析 ERC20 资产流、调用 DexScreener 获取代币市场数据，并对新地址的买入表现做延迟追踪。若某地址买入后 1 小时涨幅超过 50%，会被写入 `addresses.txt` 作为后续监控对象。

这不是投资系统，也不构成交易建议。代码中的打分、阈值、价格和“聪明钱”判断都是实验性规则。

## 主要文件

- `monitor_async.py`：异步链上监控主程序。
- `dashboard.py`：Streamlit 实时看板，读取 `alpha_trades.db`。
- `add_test_data.py`：初始化数据库表并注入两条模拟数据。
- `check_balance.py`：检查地址/钱包余额的辅助脚本。
- `send_test_alert.py`：Telegram 推送测试。
- `environment.yml`：Conda 环境。
- `run.txt`：历史运行命令记录。

## 环境准备

```bash
conda env create -f environment.yml
conda activate crypto_alpha
```

在仓库根目录创建 `.env`：

```ini
ALCHEMY_HTTP_URL=https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY
ALCHEMY_WSS_URL=wss://eth-mainnet.g.alchemy.com/v2/YOUR_KEY
TELEGRAM_BOT_TOKEN=YOUR_TELEGRAM_BOT_TOKEN
TELEGRAM_CHAT_ID=YOUR_TELEGRAM_CHAT_ID
```

Telegram 配置为空时，监控仍可运行，但不会发送告警。

## 启动流程

先初始化本地数据库结构：

```bash
python add_test_data.py
```

注意：`add_test_data.py` 会删除已有 `alpha_trades.db` 并注入模拟数据。已有真实数据时不要再次运行它。

启动监控：

```bash
python monitor_async.py
```

启动看板：

```bash
streamlit run dashboard.py
```

## 数据库说明

当前使用 `alpha_trades.db`：

- `trades`：监控到的交易、资产流、市场数据和 alpha 分数。
- `pending_checks`：延迟价格检查任务，用于判断新地址是否进入监控名单。

`DBManager` 使用后台线程串行写入，并开启 SQLite WAL，主要是为了减少异步监控中的数据库锁冲突。

## 风险提示

- DexScreener 价格、Alchemy RPC 和链上解析都可能失败或延迟。
- `WETH_USD_PRICE` 和部分估值逻辑仍是简化占位。
- 自动加入 `addresses.txt` 的规则很粗糙，需要人工复核。
- 本项目仅用于技术研究和数据观察，不提供任何投资建议。

## 许可证

当前仓库未包含独立 `LICENSE` 文件。如需公开复用或分发，请先补充明确的开源许可证。
