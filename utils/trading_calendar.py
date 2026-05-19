"""交易时段判定与节假日管理"""
import os
from datetime import datetime, time, date
from models import MarketStatus

# 节假日缓存
_holidays_cache: set[date] | None = None


def _load_holidays() -> set[date]:
    """从 resources/holidays.txt 加载节假日列表（YYYY-MM-DD 每行一个）"""
    global _holidays_cache
    if _holidays_cache is not None:
        return _holidays_cache
    _holidays_cache = set()
    try:
        import sys
        base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        path = os.path.join(base, "resources", "holidays.txt")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        try:
                            _holidays_cache.add(date.fromisoformat(line))
                        except ValueError:
                            pass
    except Exception:
        pass
    return _holidays_cache


def is_trading_day(d: date) -> bool:
    """判断是否为交易日"""
    if d.weekday() >= 5:  # 周六日
        return False
    if d in _load_holidays():  # 法定节假日
        return False
    return True


def get_market_status(dt: datetime | None = None) -> MarketStatus:
    """根据当前时间判定交易时段状态"""
    if dt is None:
        dt = datetime.now()
    d = dt.date()
    t = dt.time()

    if not is_trading_day(d):
        return MarketStatus.NON_TRADING_DAY

    if t < time(9, 15):
        return MarketStatus.NON_TRADING_DAY
    elif t <= time(9, 25):
        return MarketStatus.PRE_MARKET
    elif t < time(9, 30):
        return MarketStatus.PRE_MARKET  # 9:25-9:30 竞价结束等待开盘
    elif t <= time(11, 30):
        return MarketStatus.TRADING_MORNING
    elif t < time(13, 0):
        return MarketStatus.LUNCH_BREAK
    elif t <= time(15, 0):
        return MarketStatus.TRADING_AFTERNOON
    else:
        return MarketStatus.POST_MARKET


def should_fetch(status: MarketStatus) -> bool:
    """判断该状态下是否需要拉取实时数据"""
    return status in (
        MarketStatus.PRE_MARKET,
        MarketStatus.TRADING_MORNING,
        MarketStatus.TRADING_AFTERNOON,
    )


STATUS_LABELS: dict[MarketStatus, str] = {
    MarketStatus.PRE_MARKET:        "集合竞价",
    MarketStatus.TRADING_MORNING:   "盘中交易",
    MarketStatus.LUNCH_BREAK:       "午市休市",
    MarketStatus.TRADING_AFTERNOON: "盘中交易",
    MarketStatus.POST_MARKET:       "已收盘",
    MarketStatus.NON_TRADING_DAY:   "非交易日",
}
