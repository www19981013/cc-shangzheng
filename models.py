"""数据模型定义"""
from dataclasses import dataclass, field
from enum import Enum, auto


class MarketStatus(Enum):
    """交易时段状态"""
    PRE_MARKET = auto()        # 9:15-9:25 集合竞价
    TRADING_MORNING = auto()   # 9:30-11:30 早盘交易
    LUNCH_BREAK = auto()       # 11:30-13:00 午间休市
    TRADING_AFTERNOON = auto() # 13:00-15:00 午盘交易
    POST_MARKET = auto()       # 15:00后 已收盘
    NON_TRADING_DAY = auto()   # 周末/节假日


class UITheme(Enum):
    DARK = "dark"
    LIGHT = "light"


class FontSize(Enum):
    SMALL = 0
    MEDIUM = 1
    LARGE = 2


@dataclass
class IndexData:
    """上证指数行情数据"""
    name: str = "上证指数"
    current: float = 0.0      # 最新点位
    change: float = 0.0       # 涨跌点数
    change_pct: float = 0.0   # 涨跌百分比
    open_price: float = 0.0   # 今开
    high: float = 0.0         # 最高
    low: float = 0.0          # 最低
    prev_close: float = 0.0   # 昨收
    volume: float = 0.0       # 成交量（手）
    turnover: float = 0.0     # 成交额（万元）
    timestamp: str = ""       # 行情时间戳

    @property
    def is_valid(self) -> bool:
        return self.current > 0

    @classmethod
    def empty(cls) -> "IndexData":
        return cls(name="上证指数")
