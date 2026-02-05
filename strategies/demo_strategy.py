import pandas as pd
import numpy as np

class DemoStrategy:
    def __init__(self, short_window=None, long_window=None):
        import json
        try:
            with open('config.json', 'r') as f:
                config = json.load(f)
                self.short_window = short_window or config.get('strategy_short_window', 5)
                self.long_window = long_window or config.get('strategy_long_window', 15)
        except:
            self.short_window = short_window or 5
            self.long_window = long_window or 15
        
        self.rsi_period = 14

    def calculate_rsi(self, series, period=14):
        """计算相对强弱指标 (RSI)"""
        delta = series.diff()
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)
        
        # 使用 Wilder's Smoothing (alpha = 1/n)
        avg_gain = gain.ewm(alpha=1/period, adjust=False).mean()
        avg_loss = loss.ewm(alpha=1/period, adjust=False).mean()
        
        rs = avg_gain / avg_loss
        return 100 - (100 / (1 + rs))

    def calculate_signals(self, df):
        """
        优化策略: EMA趋势 + RSI动量过滤
        1. 使用 EMA (指数移动平均) 代替 SMA，对价格反应更灵敏
        2. 增加 RSI 过滤，避免在超买区高位接盘
        """
        df = df.sort_values('timestamp')
        
        # 1. 计算 EMA (指数加权移动平均)
        df['ema_short'] = df['close'].ewm(span=self.short_window, adjust=False).mean()
        df['ema_long'] = df['close'].ewm(span=self.long_window, adjust=False).mean()
        
        # 兼容旧代码变量名，方便 main.py 显示，实际是用 EMA
        df['sma_short'] = df['ema_short'] 
        df['sma_long'] = df['ema_long']

        # 2. 计算 RSI
        df['rsi'] = self.calculate_rsi(df['close'], self.rsi_period)
        
        df['signal'] = 0
        
        # === 信号逻辑 ===
        
        # 金叉：短线上穿长线
        cross_up = (df['ema_short'] > df['ema_long']) & (df['ema_short'].shift(1) <= df['ema_long'].shift(1))
        # 死叉：短线下穿长线
        cross_down = (df['ema_short'] < df['ema_long']) & (df['ema_short'].shift(1) >= df['ema_long'].shift(1))

        # 买入条件: 金叉 AND RSI不过热 (< 70) 
        # (避免在 RSI=80 这种随时可能回调的地方追高)
        condition_buy = cross_up & (df['rsi'] < 70)
        
        # 卖出条件: 死叉 OR RSI极度超买 (> 85)
        # (如果RSI冲破85，大概率要回调，不管有没有死叉先止盈)
        condition_sell = cross_down | (df['rsi'] > 85)
        
        df.loc[condition_buy, 'signal'] = 1
        df.loc[condition_sell, 'signal'] = -1
        
        return df
