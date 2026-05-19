"""涨跌颜色规则：红涨绿跌灰平（中国A股习惯）"""
from PyQt6.QtGui import QColor
from utils.constants import COLOR_RED, COLOR_GREEN, COLOR_GRAY


def get_color(change: float) -> QColor:
    """根据涨跌值返回对应QColor"""
    if change > 0:
        return QColor(COLOR_RED)
    elif change < 0:
        return QColor(COLOR_GREEN)
    return QColor(COLOR_GRAY)


def get_stylesheet_color(change: float) -> str:
    """根据涨跌值返回CSS颜色字符串"""
    if change > 0:
        return COLOR_RED
    elif change < 0:
        return COLOR_GREEN
    return COLOR_GRAY


def get_change_sign(change: float) -> str:
    """获取涨跌符号"""
    if change > 0:
        return "▲"
    elif change < 0:
        return "▼"
    return "—"
