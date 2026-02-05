import ccxt
import pandas as pd
import os
import json

def load_proxy():
    try:
        # 获取项目根目录的 config.json
        config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config.json')
        with open(config_path, 'r') as f:
            config = json.load(f)
            return config.get('proxy', None)
    except Exception as e:
        print(f"读取配置失败: {e}")
        return None

def download_data(symbol='BTC/USDT', timeframe='1h', limit=500, match_market_type='spot'):
    """
    下载最近的K线数据并保存为CSV
    """
    print(f"正在从 Binance ({match_market_type}) 下载 {symbol} 的 {timeframe} 数据...")
    
    # 配置代理
    proxy = load_proxy()
    exchange_config = {
        'enableRateLimit': True,
        'options': {'defaultType': match_market_type} # 重要：指定是现货还是合约
    }
    if proxy:
        exchange_config['proxies'] = {
            'http': proxy,
            'https': proxy,
        }
        print(f"使用代理: {proxy}")
    
    # 实例化交易所
    exchange = ccxt.binance(exchange_config)

    try:
        # fetch_ohlcv 返回列表: [timestamp, open, high, low, close, volume]
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        
        if not ohlcv:
            print("未获取到数据。")
            return

        # 转换为 DataFrame
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        
        # 转换时间戳格式，方便阅读 (可选)
        df['datetime'] = pd.to_datetime(df['timestamp'], unit='ms')
        
        # 确保数据目录存在
        save_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)
            
        # 保存文件
        filename = f"{symbol.replace('/', '_')}_{timeframe}.csv"
        file_path = os.path.join(save_dir, filename)
        
        df.to_csv(file_path, index=False)
        print(f"✅ 数据成功保存至: {file_path}")
        print(f"数据量: {len(df)} 条")
        print("最新数据:\n", df.tail(3))
        
    except Exception as e:
        print(f"❌ 下载数据出错: {e}")

if __name__ == "__main__":
    # 尝试从 config.json 读取配置
    try:
        config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config.json')
        with open(config_path, 'r') as f:
            config = json.load(f)
            symbol = config.get('symbol', 'BTC/USDT')
            timeframe = config.get('timeframe', '1h')
            
            # 判断是否是合约
            market_type = config.get('market_type', 'spot')
            
            download_data(symbol=symbol, timeframe=timeframe, match_market_type=market_type)
            
    except Exception as e:
        print(f"读取配置失败，使用默认参数: {e}")
        download_data(symbol='BTC/USDT', timeframe='1h')
