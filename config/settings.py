import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

LOG_DIR = BASE_DIR / "logs"
DATA_DIR = BASE_DIR / "data"

TRADING_HOURS_START = "09:15"
TRADING_HOURS_END = "15:30"

MAX_RISK_PER_TRADE = 0.02
MAX_POSITION_SIZE = 0.10
DAILY_LOSS_LIMIT = 0.05
STOP_LOSS_PERCENT = 0.03
TAKE_PROFIT_PERCENT = 0.06

DEFAULT_CAPITAL = 10000

STRATEGIES = {
    "moving_average": {
        "short_window": 9,
        "long_window": 21,
        "trend_filter": 50,
    },
    "rsi": {
        "period": 10,
        "oversold": 25,
        "overbought": 75,
    },
    "macd": {
        "fast_period": 8,
        "slow_period": 21,
        "signal_period": 5,
    },
}

NSE_WATCHLIST = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS",
    "HINDUNILVR.NS", "SBIN.NS", "BHARTIARTL.NS", "KOTAKBANK.NS", "ITC.NS",
]

FUNDAMENTAL_WEIGHTS = {
    "earnings_growth": 0.25,
    "revenue_growth": 0.20,
    "pe_ratio": 0.15,
    "debt_equity": 0.15,
    "profit_margin": 0.15,
    "dividend_yield": 0.10,
}
