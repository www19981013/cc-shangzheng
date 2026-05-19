"""极简常态界面：单行展示 名称 + 点位 + 涨跌点 + 涨跌幅"""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel
from utils.constants import FONT_FAMILY, PRICE_FONT_SIZE_MAP, FONT_SIZE_MAP, COLOR_GRAY
from utils.color_rules import get_stylesheet_color
from utils.formatters import format_change, format_change_pct, format_price


class CompactView(QWidget):
    """单行紧凑视图"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._font_size_index = 1
        self._theme = "dark"
        self._text_color = "#cdd6f4"
        self._init_ui()

    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(6)

        self.name_label = QLabel("上证指数")
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        self.price_label = QLabel("----.--")
        self.price_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.change_label = QLabel("+0.00(+0.00%)")
        self.change_label.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        layout.addWidget(self.name_label)
        layout.addWidget(self.price_label)
        layout.addWidget(self.change_label)

    def update_data(self, data, change_color: str):
        """更新行情数据"""
        self.price_label.setText(format_price(data.current))
        self.price_label.setStyleSheet(
            f"color: {change_color}; font-weight: bold; "
            f"font-size: {PRICE_FONT_SIZE_MAP[self._font_size_index]}px; "
            f"font-family: {FONT_FAMILY};"
        )

        change_text = f"{format_change(data.change)}({format_change_pct(data.change_pct)})"
        self.change_label.setText(change_text)
        self.change_label.setStyleSheet(
            f"color: {change_color}; font-weight: bold; "
            f"font-size: {FONT_SIZE_MAP[self._font_size_index]}px; "
            f"font-family: {FONT_FAMILY};"
        )

        self.name_label.setStyleSheet(
            f"color: {self._text_color}; "
            f"font-size: {FONT_SIZE_MAP[self._font_size_index]}px; "
            f"font-family: {FONT_FAMILY};"
        )

    def update_error(self, error_msg: str):
        """显示错误信息"""
        self.price_label.setText("----.--")
        self.price_label.setStyleSheet(
            f"color: {COLOR_GRAY}; font-weight: bold; "
            f"font-size: {PRICE_FONT_SIZE_MAP[self._font_size_index]}px; "
            f"font-family: {FONT_FAMILY};"
        )
        self.change_label.setText(error_msg)
        self.change_label.setStyleSheet(
            f"color: {COLOR_GRAY}; font-size: {FONT_SIZE_MAP[self._font_size_index]}px; "
            f"font-family: {FONT_FAMILY};"
        )

    def update_no_data(self, status_text: str):
        """非交易时段无数据时的显示"""
        self.price_label.setText("----.--")
        self.price_label.setStyleSheet(
            f"color: {COLOR_GRAY}; font-weight: bold; "
            f"font-size: {PRICE_FONT_SIZE_MAP[self._font_size_index]}px; "
            f"font-family: {FONT_FAMILY};"
        )
        self.change_label.setText(f"【{status_text}】")
        self.change_label.setStyleSheet(
            f"color: {COLOR_GRAY}; font-size: {FONT_SIZE_MAP[self._font_size_index]}px; "
            f"font-family: {FONT_FAMILY};"
        )

    def set_font_size(self, index: int):
        self._font_size_index = index

    def set_theme(self, theme: str):
        self._theme = theme
        self._text_color = "#cdd6f4" if theme == "dark" else "#1e1e1e"
