# ✈️ CoinPilot

**CoinPilot** 是一个基于 **Python + CCXT** 的加密货币量化交易系统，专为初学者和开发者设计。支持 Binance (币安) 的**现货**与**合约**交易，由简单的配置文件驱动。

> ⚠️ **免责声明**: 本项目仅供学习与代码研究使用。数字货币交易风险极高，作者不承担任何因使用本项目代码造成的资金损失。

---

## ✨ 主要功能

*   **双模式支持**: 完美支持 **Spot (现货)** 和 **Futures (USDT本位合约)**。
*   **沙箱环境**: 一键切换 Binance Testnet (模拟盘) 与 Mainnet (实盘)，保护本金。
*   **策略分离**: 策略逻辑与交易执行完全解耦，轻松编写新策略。
*   **数据回测**: 内置数据下载与回测可视化工具，用历史数据验证策略。
*   **网络优化**: 针对国内网络环境，原生支持 HTTP 代理配置。

## 📁 项目结构

```text
/biance
├── main.py              # 🚀 启动入口 (实盘/模拟盘循环监控)
├── config.json          # ⚙️ 用户配置 (API Key, 交易对, 参数)
├── requirements.txt     # 📦 依赖库列表
│
├── strategies/          # 🧠 策略仓库
│   └── demo_strategy.py # 示例: 双均线 + RSI 结合策略
│
├── trading/             # 🔧 交易核心
│   └── execution.py     # 封装 CCXT，处理下单、查余额、杠杆设置
│
├── backtest/            # 📊 回测系统
│   └── run_backtest.py  # 运行回测并生成资金曲线图
│
├── data/                # 💾 数据存储 (K线 CSV 文件)
│   └── download_data.py # 数据下载脚本
│
└── utils/               # 🛠️ 工具箱
    └── test_proxy.py    # 网络连通性测试
```

## 🛠️ 安装指南

### 1. 环境准备
确保已安装 Python 3.8 或更高版本。

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

> **Windows 用户注意**:
> 如果 `pip install ta-lib` 报错，请访问 [UCI库](https://www.lfd.uci.edu/~gohlke/pythonlibs/#ta-lib) 下载对应 Python 版本的 `.whl` 文件，然后手动安装，例如：
> `pip install TA_Lib-0.4.24-cp39-cp39-win_amd64.whl`

## ⚙️ 快速配置

1.  将 `config.example.json` 复制并重命名为 `config.json`。
2.  编辑文件填入你的参数：

```json
{
    "exchange": "binance",
    "api_key": "YOUR_API_KEY",       // 申请到的 API Key
    "secret": "YOUR_SECRET_KEY",     // 申请到的 Secret Key
    "symbol": "ETH/USDT",            // 交易标的
    "timeframe": "1h",               // K线周期 (1m, 15m, 1h, 4h, 1d)
    "market_type": "spot",           // spot(现货) 或 future(合约)
    "order_amount": 0.01,            // 每次交易数量
    "leverage": 1,                   // 合约杠杆倍数 (仅 future 有效)
    "sandbox": true,                 // true = 模拟盘 (强烈建议先开启!)
    "proxy": "http://127.0.0.1:7890" // 本地代理地址 (开启梯子后查看端口)
}
```

## 🚀 使用流程

### Step 1: 检查网络
```bash
python utils/test_proxy.py
# 输出 "连接成功" 代表网络通畅
```

### Step 2: 下载数据 (用于回测)
```bash
python data/download_data.py
# 数据将保存至 data/ 目录
```

### Step 3: 运行回测 (验证策略)
```bash
python backtest/run_backtest.py
# 程序将在终端输出收益率，并生成 backtest_result.png 图片
```

### Step 4: 启动机器人 (模拟/实盘)
```bash
python main.py
```
*   程序会自动同步服务器时间。
*   监控 K 线并在满足策略条件时打印信号。
*   **注意**: 默认为了安全，实际下单函数可能在代码中被注释（视版本而定），请检查 `main.py` 确认。

## 📈 策略逻辑

目前内置的 `DemoStrategy` 是一个经典的趋势跟踪策略：
1.  **EMA 交叉**: 当短期均线 (Short Window) 上穿长期均线 (Long Window) 时看多。
2.  **RSI 过滤**: 结合 RSI 相对强弱指标过滤假突破（防止高位追多）。
3.  **风控**: 包含基础的止盈止损逻辑 (部分实现在策略层)。

*你可以在 `strategies/demo_strategy.py` 中修改这些逻辑，或在 `config.json` 中调整均线周期参数。*

## 🤝 贡献
欢迎提交 Issue 或 Pull Request 来改进代码！
