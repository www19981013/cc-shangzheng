"""数据格式化工具"""


def format_change(amount: float) -> str:
    """格式化涨跌点数，带正负号"""
    if amount > 0:
        return f"+{amount:.2f}"
    elif amount < 0:
        return f"{amount:.2f}"
    return "0.00"


def format_change_pct(pct: float) -> str:
    """格式化涨跌百分比，带正负号"""
    if pct > 0:
        return f"+{pct:.2f}%"
    elif pct < 0:
        return f"{pct:.2f}%"
    return "0.00%"


def format_price(price: float) -> str:
    """格式化价格"""
    return f"{price:.2f}"


def format_turnover(yuan: float) -> str:
    """成交额格式化：元 -> 亿/万"""
    if yuan <= 0:
        return "--"
    yi = yuan / 100000000
    if yi >= 1:
        return f"{yi:.2f}亿"
    wan = yuan / 10000
    return f"{wan:.0f}万"


def format_volume(shou: float) -> str:
    """成交量格式化：手 -> 万手/亿手"""
    if shou <= 0:
        return "--"
    wan = shou / 10000
    if wan >= 10000:
        return f"{wan / 10000:.2f}亿手"
    return f"{wan:.1f}万手"
