from dataclasses import dataclass, field
from typing import Dict
from utils.logger import setup_logger

logger = setup_logger("portfolio")


@dataclass
class Position:
    symbol: str
    quantity: int
    avg_entry_price: float
    current_price: float = 0.0

    @property
    def market_value(self) -> float:
        return self.quantity * self.current_price

    @property
    def unrealized_pnl(self) -> float:
        return (self.current_price - self.avg_entry_price) * self.quantity

    @property
    def unrealized_pnl_pct(self) -> float:
        if self.avg_entry_price == 0:
            return 0.0
        return ((self.current_price - self.avg_entry_price) / self.avg_entry_price) * 100


class Portfolio:
    def __init__(self, initial_capital: float):
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.positions: Dict[str, Position] = {}
        self.trade_history = []

    def buy(self, symbol: str, quantity: int, price: float, strategy: str = None) -> bool:
        cost = quantity * price
        if cost > self.cash:
            logger.warning(f"Insufficient cash: need ${cost:.2f}, have ${self.cash:.2f}")
            return False

        if symbol in self.positions:
            pos = self.positions[symbol]
            total_qty = pos.quantity + quantity
            pos.avg_entry_price = (pos.avg_entry_price * pos.quantity + price * quantity) / total_qty
            pos.quantity = total_qty
        else:
            self.positions[symbol] = Position(
                symbol=symbol,
                quantity=quantity,
                avg_entry_price=price,
                current_price=price,
            )

        self.cash -= cost
        self.trade_history.append({
            "action": "BUY",
            "symbol": symbol,
            "quantity": quantity,
            "price": price,
            "strategy": strategy,
        })
        logger.info(f"BUY {quantity} {symbol} @ ${price:.2f} | Cash: ${self.cash:.2f}")
        return True

    def sell(self, symbol: str, quantity: int, price: float, strategy: str = None) -> float:
        if symbol not in self.positions:
            logger.warning(f"No position in {symbol}")
            return 0.0

        pos = self.positions[symbol]
        if quantity > pos.quantity:
            quantity = pos.quantity

        pnl = (price - pos.avg_entry_price) * quantity
        self.cash += quantity * price

        if quantity == pos.quantity:
            del self.positions[symbol]
        else:
            pos.quantity -= quantity

        self.trade_history.append({
            "action": "SELL",
            "symbol": symbol,
            "quantity": quantity,
            "price": price,
            "pnl": pnl,
            "strategy": strategy,
        })
        logger.info(f"SELL {quantity} {symbol} @ ${price:.2f} | P&L: ${pnl:.2f}")
        return pnl

    def update_prices(self, prices: dict):
        for symbol, price in prices.items():
            if symbol in self.positions:
                self.positions[symbol].current_price = price

    def get_total_value(self) -> float:
        positions_value = sum(pos.market_value for pos in self.positions.values())
        return self.cash + positions_value

    def get_summary(self) -> dict:
        total_value = self.get_total_value()
        return {
            "cash": round(self.cash, 2),
            "positions_value": round(total_value - self.cash, 2),
            "total_value": round(total_value, 2),
            "total_return_pct": round((total_value - self.initial_capital) / self.initial_capital * 100, 2),
            "positions": {
                symbol: {
                    "qty": pos.quantity,
                    "avg_entry": pos.avg_entry_price,
                    "current": pos.current_price,
                    "pnl": round(pos.unrealized_pnl, 2),
                    "pnl_pct": round(pos.unrealized_pnl_pct, 2),
                }
                for symbol, pos in self.positions.items()
            },
        }

    def print_summary(self):
        summary = self.get_summary()
        logger.info("=" * 50)
        logger.info("PORTFOLIO SUMMARY")
        logger.info("=" * 50)
        logger.info(f"Cash:             ${summary['cash']:,.2f}")
        logger.info(f"Positions Value:  ${summary['positions_value']:,.2f}")
        logger.info(f"Total Value:      ${summary['total_value']:,.2f}")
        logger.info(f"Total Return:     {summary['total_return_pct']:.2f}%")

        if summary["positions"]:
            logger.info("-" * 50)
            logger.info("POSITIONS:")
            for symbol, data in summary["positions"].items():
                logger.info(f"  {symbol}: {data['qty']} shares | Entry: ${data['avg_entry']:.2f} | Current: ${data['current']:.2f} | P&L: ${data['pnl']:.2f} ({data['pnl_pct']:.1f}%)")
        logger.info("=" * 50)
