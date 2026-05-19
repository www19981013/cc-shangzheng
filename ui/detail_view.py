"""展开完整详情界面：今开/最高/最低/昨收/成交额/成交量 + 市场状态"""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout
from ui.widgets import HorizontalLine
from utils.constants import FONT_FAMILY, FONT_SIZE_MAP, COLOR_GRAY
from utils.formatters import format_price, format_turnover, format_volume
from utils.trading_calendar import STATUS_LABELS


class DetailView(QWidget):
    """完整详情展开视图"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._font_size_index = 1
        self._theme = "dark"
        self._text_color = "#cdd6f4"
        self._secondary_color = "#a0a0b0"
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 2, 8, 6)
        layout.setSpacing(2)

        # 分割线
        self.separator = HorizontalLine()
        layout.addWidget(self.separator)

        # 第一行：今开  最高
        row1 = QHBoxLayout()
        row1.setContentsMargins(0, 0, 0, 0)
        self.open_label = QLabel("今开：--")
        self.open_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.high_label = QLabel("最高：--")
        self.high_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        row1.addWidget(self.open_label)
        row1.addWidget(self.high_label)
        layout.addLayout(row1)

        # 第二行：最低  昨收
        row2 = QHBoxLayout()
        row2.setContentsMargins(0, 0, 0, 0)
        self.low_label = QLabel("最低：--")
        self.low_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.prev_close_label = QLabel("昨收：--")
        self.prev_close_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        row2.addWidget(self.low_label)
        row2.addWidget(self.prev_close_label)
        layout.addLayout(row2)

        # 第三行：成交额
        row3 = QHBoxLayout()
        row3.setContentsMargins(0, 0, 0, 0)
        self.turnover_label = QLabel("成交额：--")
        self.turnover_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.volume_label = QLabel("成交量：--")
        self.volume_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        row3.addWidget(self.turnover_label)
        row3.addWidget(self.volume_label)
        layout.addLayout(row3)

        # 第四行：市场状态
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)

    def update_data(self, data, status, change_color: str):
        """更新详情数据"""
        font_style = (
            f"font-size: {FONT_SIZE_MAP[self._font_size_index]}px; "
            f"font-family: {FONT_FAMILY}; color: {self._text_color};"
        )

        self.open_label.setText(f"今开：{format_price(data.open_price) if data.open_price else '--'}")
        self.high_label.setText(f"最高：{format_price(data.high) if data.high else '--'}")
        self.low_label.setText(f"最低：{format_price(data.low) if data.low else '--'}")
        self.prev_close_label.setText(f"昨收：{format_price(data.prev_close) if data.prev_close else '--'}")
        self.turnover_label.setText(f"成交额：{format_turnover(data.turnover)}")
        self.volume_label.setText(f"成交量：{format_volume(data.volume)}")

        for lbl in [self.open_label, self.high_label, self.low_label,
                     self.prev_close_label, self.turnover_label, self.volume_label]:
            lbl.setStyleSheet(font_style)

        # 市场状态用涨跌色
        status_text = STATUS_LABELS.get(status, "")
        self.status_label.setText(f"【{status_text}】")
        self.status_label.setStyleSheet(
            f"color: {change_color}; font-weight: bold; "
            f"font-size: {FONT_SIZE_MAP[self._font_size_index]}px; "
            f"font-family: {FONT_FAMILY};"
        )

    def update_error(self, error_msg: str):
        """显示错误状态"""
        font_style = (
            f"font-size: {FONT_SIZE_MAP[self._font_size_index]}px; "
            f"font-family: {FONT_FAMILY}; color: {COLOR_GRAY};"
        )
        self.open_label.setText(f"今开：--")
        self.high_label.setText(f"最高：--")
        self.low_label.setText(f"最低：--")
        self.prev_close_label.setText(f"昨收：--")
        self.turnover_label.setText(f"成交额：--")
        self.volume_label.setText(f"成交量：--")
        for lbl in [self.open_label, self.high_label, self.low_label,
                     self.prev_close_label, self.turnover_label, self.volume_label]:
            lbl.setStyleSheet(font_style)
        self.status_label.setText(error_msg)
        self.status_label.setStyleSheet(
            f"color: {COLOR_GRAY}; font-weight: bold; "
            f"font-size: {FONT_SIZE_MAP[self._font_size_index]}px; "
            f"font-family: {FONT_FAMILY};"
        )

    def update_no_data(self, status_text: str):
        """非交易时段无数据"""
        font_style = (
            f"font-size: {FONT_SIZE_MAP[self._font_size_index]}px; "
            f"font-family: {FONT_FAMILY}; color: {COLOR_GRAY};"
        )
        for lbl in [self.open_label, self.high_label, self.low_label,
                     self.prev_close_label, self.turnover_label, self.volume_label]:
            lbl.setStyleSheet(font_style)
        self.status_label.setText(f"【{status_text}】")
        self.status_label.setStyleSheet(
            f"color: {COLOR_GRAY}; font-weight: bold; "
            f"font-size: {FONT_SIZE_MAP[self._font_size_index]}px; "
            f"font-family: {FONT_FAMILY};"
        )

    def set_font_size(self, index: int):
        self._font_size_index = index

    def set_theme(self, theme: str):
        self._theme = theme
        self._text_color = "#cdd6f4" if theme == "dark" else "#1e1e1e"
        self._secondary_color = "#a0a0b0" if theme == "dark" else "#666666"
        self.separator.setStyleSheet(
            f"background-color: {'#45475a' if theme == 'dark' else '#cccccc'};"
        )
