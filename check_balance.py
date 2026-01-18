from web3 import Web3
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

alchemy_url = os.getenv("ALCHEMY_HTTP_URL")

if not alchemy_url:
    print("❌ 错误：未在 .env 文件中找到 ALCHEMY_HTTP_URL")
    exit(1)

w3 = Web3(Web3.HTTPProvider(alchemy_url))

print("正在尝试连接到以太坊节点...")
if w3.is_connected():
    print("✅ 成功连接到以太坊节点！")
else:
    print("❌ 连接失败！请检查 .env 文件配置。")
    exit()

# 测试地址 (Vitalik)
address_to_check = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"

try:
    checksum_address = Web3.to_checksum_address(address_to_check)
    balance_wei = w3.eth.get_balance(checksum_address)
    balance_eth = w3.from_wei(balance_wei, 'ether')

    print("-" * 30)
    print(f"查询成功！")
    print(f"地址: {checksum_address}")
    print(f"余额: {balance_eth} ETH")
    print("-" * 30)

except Exception as e:
    print(f"查询过程中发生错误: {e}")