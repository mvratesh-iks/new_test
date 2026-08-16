import re
from utils.logger import setup_logger

logger = setup_logger("news_indian")

POSITIVE_WORDS = [
    "profit", "growth", "surge", "rally", "gain", "bull", "outperform",
    "upgrade", "buy", "strong", "record", "high", "boost", "rise", "jump",
    "soar", "beat", "exceed", "positive", "strong", "growth", "expand",
]

NEGATIVE_WORDS = [
    "loss", "decline", "fall", "drop", "crash", "bear", "underperform",
    "downgrade", "sell", "weak", "low", "slump", "plunge", "miss",
    "negative", "risk", "debt", "recession", "slowdown", "cut", "warn",
]


class IndianNewsAnalyzer:
    def __init__(self):
        logger.info("Indian News Analyzer initialized")

    def analyze_sentiment(self, headline: str) -> dict:
        headline_lower = headline.lower()
        words = re.findall(r'\b\w+\b', headline_lower)

        positive_count = sum(1 for word in words if word in POSITIVE_WORDS)
        negative_count = sum(1 for word in words if word in NEGATIVE_WORDS)

        total = positive_count + negative_count
        if total == 0:
            sentiment_score = 50
        else:
            sentiment_score = (positive_count / total) * 100

        if sentiment_score > 60:
            sentiment = "POSITIVE"
        elif sentiment_score < 40:
            sentiment = "NEGATIVE"
        else:
            sentiment = "NEUTRAL"

        return {
            "headline": headline,
            "sentiment": sentiment,
            "score": round(sentiment_score, 2),
            "positive_words": positive_count,
            "negative_words": negative_count,
        }

    def analyze_multiple_news(self, headlines: list) -> dict:
        if not headlines:
            return {
                "average_score": 50,
                "overall_sentiment": "NEUTRAL",
                "news_count": 0,
            }

        results = [self.analyze_sentiment(h) for h in headlines]
        avg_score = sum(r["score"] for r in results) / len(results)

        if avg_score > 60:
            overall = "POSITIVE"
        elif avg_score < 40:
            overall = "NEGATIVE"
        else:
            overall = "NEUTRAL"

        return {
            "average_score": round(avg_score, 2),
            "overall_sentiment": overall,
            "news_count": len(headlines),
            "details": results,
        }

    def get_stock_news(self, symbol: str) -> list:
        try:
            import yfinance as yf
            ticker = yf.Ticker(symbol)
            news = ticker.news
            if news:
                return [n.get("title", "") for n in news[:5]]
        except Exception as e:
            logger.warning(f"Could not fetch news for {symbol}: {e}")

        return []
