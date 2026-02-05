import json
import ccxt
import os
import sys

def load_config():
    try:
        root_dir = os.path.dirname(os.path.dirname(__file__))
        config_path = os.path.join(root_dir, 'config.json')
        with open(config_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"配置文件读取失败: {e}")
        return None

def check_keys():
    config = load_config()
    if not config: return

    api_key = config['api_key']
    secret = config['secret']
    proxy = config.get('proxy')
    
    print(f"=== 正在检测 Key 类型 (Proxy: {proxy}) ===\n")
    print(f"Key 前缀: {api_key[:10]}...")

    proxies = {
        'http': proxy,
        'https': proxy,
    } if proxy else None

    # 1. 测试合约测试网 (Futures Testnet)
    print("\n[1] 尝试连接: 🟢 币安【合约】测试网 (Futures Testnet)...")
    try:
        futures_test = ccxt.binance({
            'apiKey': api_key,
            'secret': secret,
            'options': {'defaultType': 'future'},
            'proxies': proxies
        })
        # 强制覆写为合约测试网地址
        futures_test.urls['api']['fapiPublic'] = 'https://testnet.binancefuture.com/fapi/v1'
        futures_test.urls['api']['fapiPrivate'] = 'https://testnet.binancefuture.com/fapi/v1'
        futures_test.urls['api']['fapiPrivateV2'] = 'https://testnet.binancefuture.com/fapi/v2'
        
        balance = futures_test.fetch_balance()
        print("   ✅ 连接成功！")
        print(f"   💰 USDT余额: {balance['USDT']['free']}")
        print("   => 结论: 这是一个【合约测试网】Key (程序应能正常运行)")
    except Exception as e:
        print(f"   ❌ 连接失败: {e}")

    # 2. 测试现货测试网 (Spot Testnet)
    print("\n[2] 尝试连接: 🟡 币安【现货】测试网 (Spot Testnet)...")
    try:
        spot_test = ccxt.binance({
            'apiKey': api_key,
            'secret': secret,
            'options': {'defaultType': 'spot'},
            'proxies': proxies
        })
        spot_test.set_sandbox_mode(True) # 标准现货沙箱
        
        balance = spot_test.fetch_balance()
        print("   ✅ 连接成功！")
        print("   => 结论: 这是一个【现货测试网】Key")
        print("   ⚠️ 警告: 您现在的配置是跑合约即 future，所以用这个 Key 会报错 Invalid Api-Key ID。")
    except Exception as e:
        print(f"   ❌ 连接失败: {e}")

    # 3. 测试实盘 (Real Exchange)
    print("\n[3] 尝试连接: 🔴 币安【实盘】(Real Exchange)...")
    try:
        real = ccxt.binance({
            'apiKey': api_key,
            'secret': secret,
            'proxies': proxies
        })
        # 不设置 sandbox
        balance = real.fetch_balance()
        print("   ✅ 连接成功！")
        print("   => 结论: 这是一个【真实交易】Key")
        print("   ⚠️ 警告: Config 里开启了 sandbox: true，所以程序连的是测试网，导致报错 Invalid Api-Key ID。")
    except Exception as e:
        print(f"   ❌ 连接失败: {e}")

if __name__ == "__main__":
    check_keys()
