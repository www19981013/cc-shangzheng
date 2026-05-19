"""行情数据解析器（将 API 返回的 dict 转为 IndexData）"""
from models import IndexData


def parse(raw_dict: dict) -> IndexData | None:
    """将 API 返回的归一化字典转为 IndexData"""
    try:
        data = IndexData()
        data.name = raw_dict.get("name", "上证指数")
        data.current = float(raw_dict.get("current", 0))
        data.change = float(raw_dict.get("change", 0))
        data.change_pct = float(raw_dict.get("change_pct", 0))
        data.open_price = float(raw_dict.get("open_price", 0))
        data.high = float(raw_dict.get("high", 0))
        data.low = float(raw_dict.get("low", 0))
        data.prev_close = float(raw_dict.get("prev_close", 0))
        data.volume = float(raw_dict.get("volume", 0))
        data.turnover = float(raw_dict.get("turnover", 0))
        return data if data.is_valid else None
    except (ValueError, TypeError):
        return None
