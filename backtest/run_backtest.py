import pandas as pd
import matplotlib.pyplot as plt
import os
import sys

# 添加项目根目录到 path，以便导入 strategies
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from strategies.demo_strategy import DemoStrategy

def run_backtest(file_path):
    print(f"正在加载数据: {file_path} ...")
    if not os.path.exists(file_path):
        print("错误: 数据文件不存在。请先运行 data/download_data.py 下载数据。")
        return

    df = pd.read_csv(file_path)
    df['timestamp'] = pd.to_datetime(df['datetime'])
    
    # 1. 加载策略
    strategy = DemoStrategy()
    print(f"正在运行回测，策略: {strategy.__class__.__name__}")
    
    # 2. 计算信号
    df = strategy.calculate_signals(df)
    
    # 3. 模拟持仓 (Position)
    # 信号 1 = 买入 (持仓 1)
    # 信号 -1 = 卖出 (持仓 0)
    # fillna(method='ffill') 意味着如果没有新信号，保持上一次的持仓状态
    df['position'] = df['signal'].replace(to_replace=0, method='ffill')
    df['position'] = df['position'].replace(to_replace=-1, value=0)
    df['position'] = df['position'].fillna(0) # 初始状态为空仓

    # 4. 计算收益
    # 策略收益 = 持仓状态(昨天) * 今天的涨跌幅
    # shift(1) 是因为今天的持仓是昨天决定的（或者是通过今天的开盘决定的，这里简化处理）
    df['bnh_returns'] = df['close'].pct_change() # 买入并持有收益 (Buy & Hold)
    df['strategy_returns'] = df['position'].shift(1) * df['bnh_returns']
    
    df['strategy_cum_returns'] = (1 + df['strategy_returns']).cumprod()
    df['bnh_cum_returns'] = (1 + df['bnh_returns']).cumprod()
    
    # 5. 输出结果
    total_return = df['strategy_cum_returns'].iloc[-1] - 1
    bnh_return = df['bnh_cum_returns'].iloc[-1] - 1
    
    print("-" * 30)
    print(f"回测结束")
    print(f"策略总收益: {total_return:.2%}")
    print(f"基准(持币)收益: {bnh_return:.2%}")
    print("-" * 30)
    
    # 6. 绘图 (可选)
    try:
        plt.figure(figsize=(12, 6))
        plt.plot(df['timestamp'], df['bnh_cum_returns'], label='Buy & Hold', color='gray', linestyle='--')
        plt.plot(df['timestamp'], df['strategy_cum_returns'], label='Strategy', color='red')
        plt.title('Backtest Result: DemoStrategy vs Buy & Hold')
        plt.legend()
        plt.grid(True)
        plt.show() # 如果在服务器上运行，可以注释掉这行，改为保存图片
        plt.savefig('backtest_result.png')
        print("回测资金曲线已保存为 backtest_result.png")
    except Exception as e:
        print(f"绘图失败 (可能是缺少 matplotlib 库): {e}")

if __name__ == "__main__":
    # 默认读取 data 目录下的第一个 csv 文件
    data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
    files = [f for f in os.listdir(data_dir) if f.endswith('.csv')]
    
    if files:
        run_backtest(os.path.join(data_dir, files[0]))
    else:
        print("Data 目录下没有找到 CSV 文件。")
