# 代码架构与变量说明文档 (Code Analysis)

本文档旨在解释本系统的代码执行流程、模块调用关系以及核心变量的具体用途，帮助开发者快速理解系统内部运作机制。

## 1. 系统调用流程图

整个系统的核心运行逻辑位于 `main.py` 中，其调用关系如下：

```text
[启动 main.py]
    ⬇
[1. 读取配置] --> 调用 utils/config.json
    ⬇
[2. 初始化引擎] --> 实例化 trading.ExecutionEngine (通过 ccxt 连接交易所)
    ⬇
[3. 初始化策略] --> 实例化 strategies.DemoStrategy (加载 EMA/RSI 参数)
    ⬇
[4. 进入主循环 (While True)]
    ⬇
    ├── A. 获取数据: engine.fetch_ohlcv() -> 得到原始 K线数据
    │
    ├── B. 计算信号: strategy.calculate_signals(df)
    │       ├── 计算 EMA (3, 8)
    │       ├── 计算 RSI (14)
    │       └── 判定交叉与超买超卖 -> 生成 'signal' 列
    │
    ├── C. 检查信号: 读取 df 最后一行 signal
    │       ├── 1  = 买入
    │       ├── -1 = 卖出
    │       └── 0  = 观望
    │
    └── D. 执行交易: 
            ├── IF 信号=1: engine.place_order('buy')
            └── IF 信号=-1: engine.place_order('sell')
    ⬇
[休眠等待下一轮]
```

---

## 2. 核心文件与变量详解

### 2.1 主程序 (`main.py`)
**功能**: 系统的指挥中心，负责调度数据、策略和交易执行。

| 变量名 | 类型 | 说明 |
| :--- | :--- | :--- |
| `config` | `dict` | 包含 `config.json` 中的所有配置项 (API Key, Symbol等)。 |
| `symbol` | `str` | 当前交易对，例如 `"DOGE/USDT"`。 |
| `timeframe` | `str` | K线周期，当前为 `"1m"` (1分钟)。 |
| `engine` | `Object` | `ExecutionEngine` 类的实例，用于所有与交易所的网络交互。 |
| `strategy` | `Object` | `DemoStrategy` 类的实例，封装了交易逻辑。 |
| `ohlcv` | `list` | 从交易所拉取的原始数据列表 `[时间戳, 开, 高, 低, 收, 量]`。 |
| `df` | `DataFrame` | `pandas` 数据帧，用于存储和处理 K 线数据。 |
| **`latest_signal`** | `int` | **最关键变量**。当前时刻的决策结果：`1`(买), `-1`(卖), `0`(不动)。 |
| `amount` | `float` | 单笔下单数量，从 `config.json` 获取。 |

---

### 2.2 策略逻辑 (`strategies/demo_strategy.py`)
**功能**: “大脑”，接收行情数据，返回交易信号。

**类属性 (Config):**
*   `self.short_window` (3): 短期均线周期。
*   `self.long_window` (8): 长期均线周期。
*   `self.rsi_period` (14): RSI 计算周期。

**关键计算变量 (DataFrame 列):**
| 列名 (`df[...]`) | 说明 | 计算逻辑 |
| :--- | :--- | :--- |
| `close` | 收盘价 | 原始数据。 |
| `ema_short` | 快线 | `close` 的指数移动平均，对价格反应敏感。 |
| `ema_long` | 慢线 | `close` 的指数移动平均，代表短期趋势。 |
| `rsi` | 相对强弱指标 | 0-100 的数值，用于判断超买(>70)/超卖(<30)。 |
| `signal` | **最终信号** | 逻辑运算的结果。如果满足买入条件则设为 1。 |

**当前策略逻辑:**
*   **买入**: (快线上穿慢线) **且** (RSI < 70)
*   **卖出**: (快线下穿慢线) **或** (RSI > 85 [强制止盈])

---

### 2.3 交易执行 (`trading/execution.py`)
**功能**: “手”，封装了 `ccxt` 库，处理网络请求、鉴权、代理和错误处理。

| 方法/变量 | 说明 |
| :--- | :--- |
| `self.exchange` | `ccxt` 交易所实例，最底层的连接对象。 |
| `fetch_ohlcv()` | 获取历史 K 线数据。会自动处理时间戳和数据格式化。 |
| `place_order()` | 下单函数。参数包括 `side` ('buy'/'sell'), `amount` (数量), `type` ('market'/'limit')。 |
| `load_time_difference()` | **重要**。用于校准本地电脑与币安服务器的时间差，防止验证失败。 |
| `options['defaultType']` | 设置为 `'spot'` (现货) 或 `'future'` (合约)，决定了 API 的请求路径。 |

---

### 2.4 配置文件 (`config.json`)
**功能**: 这是你唯一需要经常修改的地方。

| 键 (Key) | 值示例 | 用途 |
| :--- | :--- | :--- |
| `symbol` | `"DOGE/USDT"` | 决定交易哪个币种。 |
| `timeframe` | `"1m"` | 决定看着几分钟的 K 线做交易 (1m=高频, 1h=中低频)。 |
| `sandbox` | `true` | `true` = 使用虚拟盘 (Testnet); `false` = 实盘 (Mainnet)。 |
| `order_amount` | `100` | 每次信号触发时买卖的币的数量。 |
| `strategy_short_window` | `3` | 策略参数，调整它可以改变策略的灵敏度。 |

---

### 2.5 数据下载与回测
*   **`data/download_data.py`**:
    *   调用 `fetch_ohlcv` 循环下载 500 条数据，保存为 CSV 文件。
    *   主要用于为回测提供素材。
*   **`backtest/run_backtest.py`**:
    *   读取 CSV -> 喂给 `strategy` -> 模拟持仓 -> 画图。
    *   **`df['position']`**: 模拟持仓状态列。它将 `signal` 填充， signal=1 时 position=1 (持币)，signal=-1 时 position=0 (空仓)。
    *   **`strategy_returns`**: 计算公式大致为 `昨天持仓 * 今天涨跌幅`。

## 3. 常见问题排查

*   **Q: 为什么日志显示 `latest_signal: 0` 一直不动？**
    *   A: 因为均线没有交叉，且 RSI 没到极端值。这是正常的，策略大部分时间都在“等待”。
*   **Q: 为什么报错 `Timestamp for this request...`？**
    *   A: 电脑时间不准。`execution.py` 中已有自动校准代码，重启程序通常能解决。
*   **Q: 为什么回测结果和实盘不一样？**
    *   A: 回测是基于历史数据的“完美模拟”，不包含滑点（Slippage，即下单价格和成交价格的偏差）和手续费。实盘中，高频交易的手续费影响非常大。

---

## 4. 依赖库说明 (Libraries & Dependencies)

本项目使用了一些强大的 Python 第三方库，以下是它们在本项目中的具体作用：

### 4.1 核心库

*   **`ccxt` (CryptoCurrency eXchange Trading Library)**
    *   **作用**: 这是本项目的核心连接器。它封装了全球 100+ 个交易所（包括 Binance）的 API。
    *   **本项目中用于**:
        *   连接币安服务器。
        *   标准化 API 请求（你不需要自己写 HTTP 请求、处理签名验证）。
        *   `fetch_ohlcv`: 获取 K 线数据。
        *   `place_order`: 发送买卖指令。
        *   `fetch_balance`: 查询余额。

*   **`pandas` (Python Data Analysis Library)**
    *   **作用**: 数据处理神器，类似于 Python 版的 Excel。
    *   **本项目中用于**:
        *   将 API 返回的杂乱列表转换为结构化的表格 (`DataFrame`)。
        *   **计算技术指标**: 利用其强大的列运算功能，计算移动平均线 (`ewm`), RSI 等指标。
        *   **回测数据管理**: 在回测中，整张 K 线表和交易信号都存储在 DataFrame 中。

*   **`numpy` (Numerical Python)**
    *   **作用**: 高性能科学计算库，是 pandas 的底层基础。
    *   **本项目中用于**:
        *   处理一些底层的数值运算。
        *   在计算 RSI 或处理 `NaN` (空值) 时提供支持。

### 4.2 工具与辅助库

*   **`matplotlib`**
    *   **作用**: 绘图库。
    *   **本项目中用于**:
        *   回测结束时，画出资金曲线图 (`backtest_result.png`)，让你直观看到策略是赚钱还是赔钱。

*   **`requests`**
    *   **作用**: 简单的 HTTP 请求库。
    *   **本项目中用于**:
        *   `utils/test_proxy.py` 中用来测试你的 VPN/代理是否通畅（Ping Google 和 Binance）。

*   **`json`** (Python 内置)
    *   **作用**: 处理 JSON 格式数据。
    *   **本项目中用于**: 读取和解析 `config.json` 配置文件。

*   **`ta-lib`** (Technical Analysis Library)
    *   **说明**: 这是一个专业的金融技术指标库（如 MACD, Bollinger Bands）。
    *   **现状**: 虽然在依赖列表中，但为了降低安装难度（Windows 下很难装），目前的 `DemoStrategy` 是**纯手写**实现的指标计算（基于 pandas），暂时没有直接调用 `talib`。如果你以后需要更复杂的指标，可以启用它。
