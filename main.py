import sys
import time
from datetime import datetime
from utils.logger import setup_logger
from utils.helpers import is_market_open
from config.settings import NSE_WATCHLIST, DEFAULT_CAPITAL
from data.indian_fetcher import IndianDataFetcher
from data.store import DataStore
from data.fundamentals import FundamentalAnalyzer
from data.news_indian import IndianNewsAnalyzer
from strategies.moving_average import MovingAverageStrategy
from strategies.rsi import RSIStrategy
from strategies.macd import MACDStrategy
from strategies.hybrid import HybridStrategy
from backtesting.engine import BacktestEngine
from backtesting.analyzer import PerformanceAnalyzer
from trading.portfolio import Portfolio
from trading.risk_manager import RiskManager

logger = setup_logger("main")


def run_backtest_india():
    logger.info("=" * 60)
    logger.info("INDIAN MARKET BACKTESTS (NSE)")
    logger.info("=" * 60)

    fetcher = IndianDataFetcher()
    store = DataStore()
    fundamental_analyzer = FundamentalAnalyzer()
    news_analyzer = IndianNewsAnalyzer()

    strategies = [
        MovingAverageStrategy(),
        RSIStrategy(),
        MACDStrategy(),
    ]

    symbols = NSE_WATCHLIST[:5]

    all_results = {}

    for symbol in symbols:
        logger.info(f"\n{'='*60}")
        logger.info(f"Testing {symbol}")
        logger.info(f"{'='*60}")

        df = fetcher.get_historical_data(symbol, period="2y")

        if df.empty:
            logger.warning(f"No data for {symbol}")
            continue

        store.save_historical_data(symbol, df)

        fundamentals = fetcher.get_fundamentals(symbol)
        fund_result = fundamental_analyzer.analyze(fundamentals)

        all_results[symbol] = {
            "fundamentals": fund_result,
            "strategies": {},
        }

        for strategy in strategies:
            engine = BacktestEngine(initial_capital=DEFAULT_CAPITAL)
            results = engine.run(df, strategy)
            analysis = PerformanceAnalyzer.analyze(results)
            all_results[symbol]["strategies"][strategy.name] = analysis
            PerformanceAnalyzer.print_report(analysis, f"{strategy.name} - {symbol}")

    logger.info("\n" + "="*70)
    logger.info("INDIAN MARKET SUMMARY")
    logger.info("="*70)

    for symbol, data in all_results.items():
        strats = data["strategies"]
        fund = data["fundamentals"]

        best_name = max(strats, key=lambda x: strats[x].get("total_return_pct", 0))
        best = strats[best_name]

        logger.info(f"\n{symbol}")
        logger.info(f"  Fundamental: {fund['rating']} (Score: {fund['total_score']:.0f}/100)")
        logger.info(f"  Best Strategy: {best_name}")
        logger.info(f"  Return: {best.get('total_return_pct', 0):.1f}% | Win Rate: {best.get('win_rate', 0):.0f}%")


def run_indian_alerts():
    logger.info("=" * 60)
    logger.info("INDIAN MARKET LIVE ALERTS")
    logger.info("=" * 60)

    fetcher = IndianDataFetcher()
    fundamental_analyzer = FundamentalAnalyzer()
    news_analyzer = IndianNewsAnalyzer()
    hybrid = HybridStrategy()

    symbols = NSE_WATCHLIST[:5]

    logger.info(f"Monitoring: {', '.join(symbols)}")
    logger.info("Press Ctrl+C to stop\n")

    try:
        while True:
            for symbol in symbols:
                df = fetcher.get_historical_data(symbol, period="3mo", interval="1d")

                if df.empty:
                    continue

                fundamentals = fetcher.get_fundamentals(symbol)
                fund_result = fundamental_analyzer.analyze(fundamentals)

                news_headlines = news_analyzer.get_stock_news(symbol)
                news_result = news_analyzer.analyze_multiple_news(news_headlines)

                hybrid_result = hybrid.generate_hybrid_signal(
                    df,
                    fundamentals=fundamentals,
                    news_sentiment=news_result["average_score"]
                )

                signal = hybrid_result["final_signal"]
                confidence = hybrid_result["confidence"]
                current_price = df["close"].iloc[-1]

                if signal.value == "BUY":
                    logger.info(f"{'='*50}")
                    logger.info(f"BUY SIGNAL: {symbol}")
                    logger.info(f"Price: ₹{current_price:.2f}")
                    logger.info(f"Confidence: {confidence}")
                    logger.info(f"Fundamental Score: {hybrid_result['fundamental_score']:.0f}/100")
                    logger.info(f"News Sentiment: {hybrid_result['news_sentiment']:.0f}/100")
                    logger.info(f"Action: Buy on Groww app")
                    logger.info(f"{'='*50}\n")

                elif signal.value == "SELL":
                    logger.info(f"{'='*50}")
                    logger.info(f"SELL SIGNAL: {symbol}")
                    logger.info(f"Price: ₹{current_price:.2f}")
                    logger.info(f"Confidence: {confidence}")
                    logger.info(f"Action: Sell on Groww app")
                    logger.info(f"{'='*50}\n")

            logger.info(f"Next scan in 5 minutes... ({datetime.now().strftime('%H:%M:%S')})")
            time.sleep(300)

    except KeyboardInterrupt:
        logger.info("\nStopped by user")


def main():
    logger.info("=" * 60)
    logger.info("Indian Stock Trading Bot")
    logger.info("=" * 60)

    logger.info(f"Watching: {', '.join(NSE_WATCHLIST)}")

    if "--backtest-india" in sys.argv:
        run_backtest_india()
    elif "--alerts" in sys.argv:
        run_indian_alerts()
    else:
        logger.info("Commands:")
        logger.info("  py main.py --backtest-india   Run backtests on Indian stocks")
        logger.info("  py main.py --alerts           Live alerts (Ctrl+C to stop)")


if __name__ == "__main__":
    main()
