import sys
import time
from datetime import datetime
import pandas as pd

from strategies.demo_strategy import DemoStrategy
from trading.execution import ExecutionEngine
from utils.config import load_config
from utils.logger import trade_logger

def main():
    print("=== 加密货币量化交易系统启动 ===")
    
    # 1. 加载配置
    config = load_config()
    symbol = config['symbol']
    timeframe = config['timeframe']
    
    # 2. 初始化模块
    # 注意：这里需要填写真实的API Key才能连接，或者使用模拟模式
    print("正在初始化交易引擎...")
    try:
        # 获取代理配置 (如果 config.json 里有的话)
        proxy = config.get('proxy', None)
        if proxy == "": proxy = None 
        
        # 获取沙箱模式配置
        sandbox = config.get('sandbox', False)
        if sandbox:
            print("⚠️ 注意：当前正在使用沙箱模式 (Binance Testnet)")
            
        # 获取交易类型 (spot / future)
        market_type = config.get('market_type', 'spot')
        # Config 中如果是 current_quarter 或者 swap 其实在 execution 里都映射为 future
        if market_type not in ['spot', 'future']:
             market_type = 'future' # 默认为合约

        engine = ExecutionEngine(config['api_key'], config['secret'], config['exchange'], 
                               proxy=proxy, sandbox=sandbox, market_type=market_type)
        
        # 如果是合约，设置杠杆
        if market_type == 'future' or market_type == 'current_quarter':
            leverage = config.get('leverage', 1)
            engine.set_leverage(symbol, leverage)
        
        # 验证连接：查询余额
        balance = engine.fetch_balance()
        if balance:
            print(f"账户连接成功! USDT 余额: {balance.get('USDT', {}).get('free', 0)}")
        else:
            print("❌ 账户连接失败或无法获取余额，程序将停止。")
            return
    except Exception as e:
        print(f"初始化交易引擎失败: {e}")
        return

    strategy = DemoStrategy()
    print(f"策略已加载: {strategy.__class__.__name__}")

    # 3. 主循环流程
    print(f"开始监控 {symbol} ({timeframe})...")
    print("按 Ctrl+C 停止程序")

    while True:
        try:
            cycle_start_time = time.time() # 记录开始时间
            print("-" * 50)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] 正在获取数据...")
            
            # 获取真实数据
            ohlcv = engine.fetch_ohlcv(symbol, timeframe, limit=100)
            if not ohlcv or len(ohlcv) == 0:
                print("无法获取K线数据，稍后重试。")
                time.sleep(5)
                continue
                
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            
            # 计算信号
            df_with_signals = strategy.calculate_signals(df)
            
            # 检查最新信号
            # 注意：使用最新的数据点进行判断，如果是高频，可能会有信号闪烁（Repainting）
            latest_signal = df_with_signals.iloc[-1]['signal']
            
            # 打印状态
            last_close = df.iloc[-1]['close']
            sma_short = df_with_signals.iloc[-1]['sma_short']
            sma_long = df_with_signals.iloc[-1]['sma_long']
            rsi = df_with_signals.iloc[-1]['rsi']
            
            print(f"当前价格: {last_close} | EMA({strategy.short_window}): {sma_short:.4f} | EMA({strategy.long_window}): {sma_long:.4f} | RSI: {rsi:.2f}")
            print(f"当前信号: {latest_signal} (1=买入, -1=卖出, 0=持有)")
            
            # 获取下单数量
            amount = config.get('order_amount', 0.001)
            
            # 为了准确记录余额，交易后再次查询余额 (这会增加一次API消耗，可按需开启)
            current_balance = None

            if latest_signal == 1:
                print(f"🌊 触发买入信号！准备买入 {amount} {symbol.split('/')[0]}")
                order = engine.place_order(symbol, 'buy', amount, 'market')
                if order:
                    print(f"✅ 买入成功！订单ID: {order['id']}")
                    current_balance = engine.fetch_balance()
                    trade_logger.log_order(order, current_balance)
                    
            elif latest_signal == -1:
                print(f"🔥 触发卖出信号！准备卖出 {amount} {symbol.split('/')[0]}")
                order = engine.place_order(symbol, 'sell', amount, 'market')
                if order:
                    try:
                        print(f"✅ 卖出成功！订单ID: {order['id']}")
                        current_balance = engine.fetch_balance()
                        trade_logger.log_order(order, current_balance)
                    except Exception as e:
                        print(f"⚠️ 记录订单时发生错误: {e}")
            else:
                print("...等待信号...")

            # === 精确控制循环耗时，确保每 10s 运行一次 ===
            # 计算本次循环已消耗的时间
            cycle_duration = time.time() - cycle_start_time
            sleep_time = max(0, 10 - cycle_duration) # 目标间隔 10s
            
            print(f"本次耗时 {cycle_duration:.2f}s，等待 {sleep_time:.2f}s...")
            time.sleep(sleep_time)

        except KeyboardInterrupt:
            print("\n程序由用户停止。")
            break
        except Exception as e:
            print(f"运行循环出错: {e}")
            time.sleep(10)

if __name__ == "__main__":
    main()
