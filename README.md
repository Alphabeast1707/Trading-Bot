# 🤖 Binance Futures Testnet Trading Bot

A lightweight Python CLI application for placing orders on the **Binance Futures Testnet (USDT-M)**. Built with clean architecture, robust error handling, and comprehensive logging.

---

## ✨ Features

| Feature | Description |
|---|---|
| **Order Types** | MARKET, LIMIT, and STOP_MARKET (bonus) |
| **CLI Interface** | Built with [Typer](https://typer.tiangolo.com/) + [Rich](https://rich.readthedocs.io/) for beautiful terminal output |
| **Interactive Mode** | Step-by-step guided order placement with prompts & confirmation |
| **Input Validation** | Strict validation of all parameters before API calls |
| **Structured Logging** | File + console logging with timestamped log files |
| **Error Handling** | Graceful handling of API errors, network failures, and invalid inputs |
| **Account Info** | View your testnet account balance and margin details |

---

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package metadata
│   ├── client.py            # Binance API wrapper (HMAC-SHA256 signing, HTTP)
│   ├── orders.py            # Order execution logic & formatting
│   ├── validators.py        # Input validation & OrderParams dataclass
│   └── logging_config.py    # Structured logging configuration
├── logs/                    # Generated log files (auto-created)
│   └── sample_logs/         # Real example logs from actual test orders
│       ├── market_order.log # BUY MARKET BTCUSDT — orderId: 13121653988
│       └── limit_order.log  # SELL LIMIT ETHUSDT — orderId: 8692401837
├── cli.py                   # CLI entry point (Typer app)
├── requirements.txt         # Python dependencies
├── .env.example             # Template for API credentials
├── .gitignore
└── README.md
```

---

## 🚀 Setup Instructions

### 1. Prerequisites

- Python 3.10+ installed
- A [Binance Futures Testnet](https://testnet.binancefuture.com/) account with API keys

### 2. Clone the Repository

```bash
git clone https://github.com/Alphabeast1707/Trading-Bot.git
cd Trading-Bot
```

### 3. Create a Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate    # macOS/Linux
# venv\Scripts\activate     # Windows
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API Credentials

```bash
export BINANCE_API_KEY='your_testnet_api_key'
export BINANCE_API_SECRET='your_testnet_api_secret'
```

> ⚠️ **Never commit your `.env` file or expose API keys.** They are excluded via `.gitignore`.

### 6. How to Get Testnet API Keys

1. Go to [Binance Demo Trading](https://testnet.binancefuture.com/)
2. Log in with your Binance account
3. Navigate to **Account → API Management**
4. Click **Create API** → choose **System generated (HMAC)**
5. Label it (e.g. `trading_bot`) and click **Next**
6. Copy the **API Key** and **Secret Key**

---

## 📖 Usage & Commands

### Place a MARKET Order

```bash
python cli.py order \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.01
```

### Place a LIMIT Order

```bash
python cli.py order \
  --symbol ETHUSDT \
  --side SELL \
  --type LIMIT \
  --quantity 0.1 \
  --price 3500
```

### Place a STOP_MARKET Order (Bonus)

```bash
python cli.py order \
  --symbol BTCUSDT \
  --side SELL \
  --type STOP_MARKET \
  --quantity 0.01 \
  --stop-price 95000
```

### Interactive Mode (Bonus)

```bash
python cli.py interactive
```

### Test API Connectivity

```bash
python cli.py ping
```

### View Account Info

```bash
python cli.py account
```

### Help

```bash
python cli.py --help
python cli.py order --help
```

---

## 📸 Real Examples (Actual Testnet Execution)

All examples below are from **real orders placed on Binance Futures Testnet** on May 9, 2026.

### ✅ Example 1: MARKET Order — BUY 0.01 BTCUSDT

**Command:**
```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

**Output:**
```
╔══════════════════════════════════════════╗
║   🤖  Binance Futures Trading Bot       ║
║       Testnet • USDT-M Futures           ║
╚══════════════════════════════════════════╝

==================================================
  📋  ORDER REQUEST SUMMARY
==================================================
  Symbol     :  BTCUSDT
  Side       :  BUY
  Type       :  MARKET
  Quantity   :  0.01
==================================================

==================================================
  ✅  ORDER PLACED SUCCESSFULLY
==================================================
  orderId       :  13121653988
  symbol        :  BTCUSDT
  side          :  BUY
  type          :  MARKET
  status        :  NEW
  origQty       :  0.0100
  executedQty   :  0.0000
  price         :  0.00
  avgPrice      :  0.00
  stopPrice     :  0.00
  timeInForce   :  GTC
  updateTime    :  1778271243091
==================================================
```

> 📝 Full log: [`logs/sample_logs/market_order.log`](logs/sample_logs/market_order.log)

---

### ✅ Example 2: LIMIT Order — SELL 0.1 ETHUSDT @ 3500

**Command:**
```bash
python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3500
```

**Output:**
```
╔══════════════════════════════════════════╗
║   🤖  Binance Futures Trading Bot       ║
║       Testnet • USDT-M Futures           ║
╚══════════════════════════════════════════╝

==================================================
  📋  ORDER REQUEST SUMMARY
==================================================
  Symbol     :  ETHUSDT
  Side       :  SELL
  Type       :  LIMIT
  Quantity   :  0.1
  Price      :  3500.0
==================================================

==================================================
  ✅  ORDER PLACED SUCCESSFULLY
==================================================
  orderId       :  8692401837
  symbol        :  ETHUSDT
  side          :  SELL
  type          :  LIMIT
  status        :  NEW
  origQty       :  0.100
  executedQty   :  0.000
  price         :  3500.00
  avgPrice      :  0.00
  stopPrice     :  0.00
  timeInForce   :  GTC
  updateTime    :  1778271252361
==================================================
```

> 📝 Full log: [`logs/sample_logs/limit_order.log`](logs/sample_logs/limit_order.log)

---

### ✅ Example 3: API Connectivity Test

**Command:**
```bash
python cli.py ping
```

**Output:**
```
╔══════════════════════════════════════════╗
║   🤖  Binance Futures Trading Bot       ║
║       Testnet • USDT-M Futures           ║
╚══════════════════════════════════════════╝
✅ API is reachable!
Server time: 1778271234366
```

---

### ✅ Example 4: Account Balance

**Command:**
```bash
python cli.py account
```

**Output:**
```
╔══════════════════════════════════════════╗
║   🤖  Binance Futures Trading Bot       ║
║       Testnet • USDT-M Futures           ║
╚══════════════════════════════════════════╝

           💰 Account Summary
┏━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┓
┃ Field                ┃ Value         ┃
┡━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━┩
│ Total Wallet Balance │ 4999.67921568 │
│ Available Balance    │ 4942.06980093 │
│ Total Unrealised PnL │ 0.17149499    │
│ Total Margin Balance │ 4999.85071067 │
└──────────────────────┴───────────────┘
```

---

### ❌ Example 5: Validation Error (Missing Price for LIMIT)

**Command:**
```bash
python cli.py order --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01
```

**Output:**
```
╔══════════════════════════════════════════╗
║   🤖  Binance Futures Trading Bot       ║
║       Testnet • USDT-M Futures           ║
╚══════════════════════════════════════════╝

Validation Error: Price is required for LIMIT orders and must be a positive number.
```

---

### 🖥️ CLI Help

**Command:**
```bash
python cli.py --help
```

**Output:**
```
 Usage: cli.py [OPTIONS] COMMAND [ARGS]...

 🤖 Binance Futures Testnet Trading Bot — Place MARKET, LIMIT, and STOP_MARKET orders.

╭─ Options ─────────────────────────────────────────────────╮
│ --help          Show this message and exit.                │
╰───────────────────────────────────────────────────────────╯
╭─ Commands ────────────────────────────────────────────────╮
│ order        Place an order on Binance Futures Testnet.    │
│ interactive  Launch interactive menu mode for orders.      │
│ ping         Test connectivity to the Binance API.         │
│ account      Display account information.                  │
╰───────────────────────────────────────────────────────────╯
```

---

## 📝 Logging

All API interactions are logged to timestamped files in the `logs/` directory.

Each log file captures:
- **API Requests** — endpoint, method, parameters (signature excluded for security)
- **API Responses** — status code, full response body
- **Errors/Exceptions** — full stack traces for debugging

**Example log entry (from real MARKET order):**
```
2026-05-09 01:44:02 | INFO     | trading_bot.place_order:120 | Placing BUY MARKET order: symbol=BTCUSDT qty=0.01 price=None stop=None
2026-05-09 01:44:02 | DEBUG    | trading_bot._request:127 | API Request  → POST /fapi/v1/order | params={'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': '0.01', 'timestamp': 1778271242991, 'recvWindow': 5000}
2026-05-09 01:44:03 | DEBUG    | trading_bot._request:140 | API Response ← POST /fapi/v1/order | status=200 | body={"orderId":13121653988,"symbol":"BTCUSDT","status":"NEW",...}
2026-05-09 01:44:03 | INFO     | trading_bot.place_order:135 | Order placed — orderId=13121653988 status=NEW
```

Real log files are included in [`logs/sample_logs/`](logs/sample_logs/).

---

## 🏗️ Architecture

```
┌─────────────┐     ┌──────────────┐     ┌────────────────┐
│   CLI Layer  │────▶│ Order Logic   │────▶│  API Client    │
│   (cli.py)   │     │ (orders.py)  │     │  (client.py)   │
└─────────────┘     └──────────────┘     └────────────────┘
       │                    │                     │
       ▼                    ▼                     ▼
┌─────────────┐     ┌──────────────┐     ┌────────────────┐
│  Validators  │     │   Logging    │     │  Binance API   │
│(validators.py│     │(logging_cfg) │     │   (Testnet)    │
└─────────────┘     └──────────────┘     └────────────────┘
```

**Separation of concerns:**

| Layer | File | Responsibility |
|-------|------|---------------|
| **CLI Interface** | `cli.py` | Typer app, argument parsing, interactive menus, Rich output |
| **Business Logic** | `bot/orders.py` | Order construction, API payload building, result formatting |
| **API Client** | `bot/client.py` | HMAC-SHA256 signing, HTTP transport via httpx, error mapping |
| **Validation** | `bot/validators.py` | Pure validation functions, `OrderParams` dataclass |
| **Logging** | `bot/logging_config.py` | Dual handler setup (file + console), timestamped log files |

---

## 🧪 Assumptions

1. **Testnet Only** — This bot is configured exclusively for `https://testnet.binancefuture.com`. Do NOT use with real funds.
2. **USDT-M Futures** — Only USDT-margined futures pairs are supported (e.g., BTCUSDT, ETHUSDT).
3. **Credentials via Environment** — API keys are loaded from environment variables for security (no hardcoded secrets).
4. **Time Sync** — The bot uses local system time for request signing. Ensure your clock is synced (NTP).
5. **GTC for LIMIT** — LIMIT orders default to Good 'Til Cancelled (GTC) time-in-force.
6. **httpx over requests** — Chosen for modern async-ready HTTP with connection pooling and better timeout handling.

---

## 🎁 Bonus Features Implemented

- ✅ **STOP_MARKET order type** — Third order type beyond MARKET and LIMIT, using `--stop-price` flag
- ✅ **Interactive CLI Mode** — `python cli.py interactive` with guided Rich prompts, input validation, and order confirmation before submission
- ✅ **Enhanced CLI UX** — Beautiful terminal output with Rich panels, tables, colored text, and emoji indicators

---

## 📄 License

MIT License
