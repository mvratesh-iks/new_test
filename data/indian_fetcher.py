import yfinance as yf
import pandas as pd
from datetime import datetime
from utils.logger import setup_logger

logger = setup_logger("indian_fetcher")


class IndianDataFetcher:
    def __init__(self):
        logger.info("Indian Market Data Fetcher initialized")

    def get_historical_data(self, symbol: str, period: str = "2y", interval: str = "1d") -> pd.DataFrame:
        if not symbol.endswith(".NS"):
            symbol = f"{symbol}.NS"

        logger.info(f"Fetching historical data: {symbol} ({period}, {interval})")
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)

            if df.empty:
                logger.warning(f"No data returned for {symbol}")
                return pd.DataFrame()

            df = df[["Open", "High", "Low", "Close", "Volume"]]
            df.columns = ["open", "high", "low", "close", "volume"]
            logger.info(f"Got {len(df)} rows for {symbol}")
            return df
        except Exception as e:
            logger.error(f"Error fetching data for {symbol}: {e}")
            return pd.DataFrame()

    def get_realtime_price(self, symbol: str) -> dict:
        if not symbol.endswith(".NS"):
            symbol = f"{symbol}.NS"

        try:
            ticker = yf.Ticker(symbol)
            info = ticker.fast_info
            return {
                "symbol": symbol,
                "price": float(info.last_price),
                "bid": float(info.bid) if hasattr(info, 'bid') else 0,
                "ask": float(info.ask) if hasattr(info, 'ask') else 0,
                "timestamp": datetime.now(),
            }
        except Exception as e:
            logger.error(f"Error getting price for {symbol}: {e}")
            return {}

    def get_fundamentals(self, symbol: str) -> dict:
        if not symbol.endswith(".NS"):
            symbol = f"{symbol}.NS"

        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info

            fundamentals = {
                "symbol": symbol,
                "pe_ratio": info.get("trailingPE", 0) or 0,
                "forward_pe": info.get("forwardPE", 0) or 0,
                "peg_ratio": info.get("pegRatio", 0) or 0,
                "price_to_book": info.get("priceToBook", 0) or 0,
                "debt_to_equity": info.get("debtToEquity", 0) or 0,
                "return_on_equity": info.get("returnOnEquity", 0) or 0,
                "profit_margins": info.get("profitMargins", 0) or 0,
                "revenue_growth": info.get("revenueGrowth", 0) or 0,
                "earnings_growth": info.get("earningsGrowth", 0) or 0,
                "dividend_yield": info.get("dividendYield", 0) or 0,
                "market_cap": info.get("marketCap", 0) or 0,
                "current_price": info.get("currentPrice", 0) or info.get("regularMarketPrice", 0) or 0,
                "target_price": info.get("targetMeanPrice", 0) or 0,
                "analyst_recommendation": info.get("recommendationKey", "none"),
            }
            logger.info(f"Got fundamentals for {symbol}")
            return fundamentals
        except Exception as e:
            logger.error(f"Error getting fundamentals for {symbol}: {e}")
            return {}

    def get_batch_data(self, symbols: list, period: str = "2y") -> dict:
        data = {}
        for symbol in symbols:
            df = self.get_historical_data(symbol, period)
            if not df.empty:
                data[symbol] = df
        return data
