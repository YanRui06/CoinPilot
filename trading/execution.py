import ccxt
import time

class ExecutionEngine:
    def __init__(self, api_key, secret, exchange_id='binance', sandbox=False, proxy=None, market_type='spot'):
        exchange_class = getattr(ccxt, exchange_id)
        
        # 确定交易类型
        options = {'adjustForTimeDifference': True}
        if market_type == 'future':
            options['defaultType'] = 'future' # 永续合约
        elif market_type == 'current_quarter':
             options['defaultType'] = 'future' # Binance API 中 future 包含了 delivery(交割) 和 swap(永续)，通常用 future 即可，具体区分看 symbol
        elif market_type == 'spot':
            options['defaultType'] = 'spot'
            
        config = {
            'apiKey': api_key,
            'secret': secret,
            'enableRateLimit': True,
            'options': options, 
        }
        
        if proxy:
            config['proxies'] = {
                'http': proxy,
                'https': proxy,
            }
            
        self.exchange = exchange_class(config)
        
        # 强制同步一次时间
        try:
            self.exchange.load_time_difference()
            print("系统时间已校准")
        except Exception as e:
            print(f"警告: 自动校准时间失败: {e}")
        
        if sandbox:
            # 针对 Binance Futures 的特殊处理：绕过 ccxt 的 NotSupported 检查，手动设置 Testnet URL
            if exchange_id == 'binance' and market_type in ['future', 'current_quarter']:
                print("⚠️ 强制切换至 Binance Futures Testnet 地址...")
                self.exchange.urls['api']['fapiPublic'] = 'https://testnet.binancefuture.com/fapi/v1'
                self.exchange.urls['api']['fapiPrivate'] = 'https://testnet.binancefuture.com/fapi/v1'
                self.exchange.urls['api']['fapiPrivateV2'] = 'https://testnet.binancefuture.com/fapi/v2'
            else:
                self.exchange.set_sandbox_mode(True)  # 标准沙箱环境

    def set_leverage(self, symbol, leverage):
        """设置杠杆倍数"""
        try:
            # 只有合约交易才需要设置杠杆
            if self.exchange.options['defaultType'] == 'future':
                self.exchange.set_leverage(leverage, symbol)
                print(f"✅ 已将 {symbol} 杠杆设置为 {leverage}x")
        except Exception as e:
            print(f"❌ 设置杠杆失败: {e}")

    def fetch_ohlcv(self, symbol, timeframe, limit=100):
        """获取K线数据"""
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            return ohlcv
        except Exception as e:
            print(f"Error fetching data ({type(e).__name__}): {e}")
            return []

    def fetch_balance(self):
        """查询余额"""
        try:
            return self.exchange.fetch_balance()
        except Exception as e:
            print(f"Error fetching balance ({type(e).__name__}): {e}")
            return None

    def place_order(self, symbol, side, amount, type='limit', price=None):
        """下单"""
        try:
            if type == 'limit' and price:
                return self.exchange.create_order(symbol, type, side, amount, price)
            elif type == 'market':
                return self.exchange.create_order(symbol, type, side, amount)
            else:
                print("Invalid order parameters")
                return None
        except Exception as e:
            print(f"Order failed: {e}")
            return None
