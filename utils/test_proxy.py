import requests
import time

def test_proxy(proxy_url):
    print(f"正在测试代理: {proxy_url} ...")
    proxies = {
        "http": proxy_url,
        "https": proxy_url,
    }
    
    # 测试 Google (验证是否翻墙成功)
    try:
        start = time.time()
        print("1. 尝试连接 Google...", end="", flush=True)
        resp = requests.get("https://www.google.com", proxies=proxies, timeout=5)
        print(f" 成功! (状态码: {resp.status_code}, 耗时: {time.time()-start:.2f}s)")
    except Exception as e:
        print(f" 失败: {type(e).__name__}")
        
    # 测试 Binance (验证是否能连交易所)
    try:
        start = time.time()
        print("2. 尝试连接 Binance API...", end="", flush=True)
        resp = requests.get("https://api.binance.com/api/v3/ping", proxies=proxies, timeout=5)
        print(f" 成功! (状态码: {resp.status_code}, 耗时: {time.time()-start:.2f}s)")
    except Exception as e:
        print(f" 失败: {type(e).__name__} - {e}")

if __name__ == "__main__":
    # 这里填你 config.json 里的那个地址
    # 常见端口: 7890, 10809, 1080, 4780
    current_proxy = "http://127.0.0.1:7897"
    
    test_proxy(current_proxy)
