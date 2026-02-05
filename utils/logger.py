import os
import csv
import pandas as pd
from datetime import datetime

class TradeLogger:
    def __init__(self):
        self.log_dir = 'logs'
        self.csv_file = os.path.join(self.log_dir, 'trade_history.csv')
        self.headers = ['Timestamp', 'Symbol', 'Side', 'Type', 'Price', 'Amount', 'Cost', 'Fee', 'PnL', 'Balance', 'Status', 'OrderId']
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)
        if not os.path.isfile(self.csv_file):
            with open(self.csv_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(self.headers)

    def calculate_pnl_fifo(self, symbol, sell_side, sell_price, sell_amount):
        """简单的FIFO PnL计算 (仅供参考)"""
        if sell_side != 'SELL': return 0
        
        try:
            df = pd.read_csv(self.csv_file)
            # 找到该币种所有成功的BUY记录
            buys = df[(df['Symbol'] == symbol) & (df['Side'] == 'BUY') & (df['Status'] != 'canceled')].copy()
            
            # 这里简化逻辑：只对比最近的一笔买入均价 
            # (复杂的FIFO需要维护完整的未平仓队列，文件读写里比较难做)
            if not buys.empty:
                last_buy_price = float(buys.iloc[-1]['Price'])
                pnl = (sell_price - last_buy_price) * sell_amount
                return pnl
        except Exception:
            pass
        return 0

    def log_order(self, order, final_balance=None):
        if not order: return
        try:
            # 解析 CCXT 订单结构
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            symbol = order.get('symbol', 'Unknown')
            side = order.get('side', 'Unknown').upper()
            order_type = order.get('type', 'Unknown')
            status = order.get('status', 'Unknown')
            order_id = order.get('id', '')
            
            price = float(order.get('average') or order.get('price') or 0)
            amount = float(order.get('amount', 0))
            cost = float(order.get('cost') or (price * amount))
            
            # 手续费
            fee_cost = 0
            if 'fee' in order and order['fee']:
                fee_cost = float(order['fee'].get('cost', 0))
            
            # 计算盈亏 (仅在卖出时计算)
            pnl = 0
            if side == 'SELL':
                pnl = self.calculate_pnl_fifo(symbol, side, price, amount)
                
            # 记录余额
            balance_str = ""
            if final_balance:
                usdt = final_balance.get('USDT', {}).get('free', 0)
                balance_str = f"{usdt:.2f}"

            row = [timestamp, symbol, side, order_type, price, amount, cost, fee_cost, f"{pnl:.4f}", balance_str, status, order_id]
            
            with open(self.csv_file, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(row)
                
            # 控制台输出增强
            pnl_str = f"| 💰 PnL: {pnl:+.4f} U" if side == 'SELL' else ""
            print(f"   📝 [交易记录] {side} {amount} {symbol.split('/')[0]} @ {price} {pnl_str}")
                
        except Exception as e:
            print(f"   ❌ [日志] 记录失败: {e}")

# 创建全局实例
trade_logger = TradeLogger()
