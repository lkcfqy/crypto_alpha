import requests
import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

if not all([TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID]):
    print("❌ 错误：未在 .env 文件中找到 Telegram 配置")
    exit(1)

def send_telegram_alert(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        'chat_id': TELEGRAM_CHAT_ID,
        'text': message,
        'parse_mode': 'Markdown',
        'disable_web_page_preview': True
    }
    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            print("✅ 模拟警报已成功发送！")
        else:
            print(f"❌ 发送失败: {response.text}")
    except Exception as e:
        print(f"❌ 网络错误: {e}")

if __name__ == "__main__":
    mock_wallet = "0xAb5801a7D398351b8bE11C439e05C5B3259aeC9B"
    mock_tx_hash = "0x1a2b3c4d5e6f1a2b3c4d5e6f1a2b3c4d5e6f1a2b3c4d5e6f1a2b3c4d5e6f1a2b"
    
    test_message = (
        f"🚨 *模拟测试警报 (from .env)* 🚨\n\n"
        f"*监控地址:*\n`{mock_wallet}`\n\n"
        f"*测试说明:*\n您的 Telegram 密钥配置正确！\n\n"
        f"[点击查看测试链接](https://etherscan.io/tx/{mock_tx_hash})"
    )
    
    print("正在发送模拟警报...")
    send_telegram_alert(test_message)