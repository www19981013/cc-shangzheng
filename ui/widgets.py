"""可复用UI组件"""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QLabel, QWidget, QHBoxLayout


class ColorLabel(QLabel):
    """带颜色更新的标签"""

    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)


class DraggableLabel(QLabel):
    """可拖拽的标签"""

    def __init__(self, text="", parent=None):
        super().__init__(text, parent)


class HorizontalLine(QWidget):
    """水平分割线"""

    def __init__(self, color="#45475a", parent=None):
        super().__init__(parent)
        self.setFixedHeight(1)
        self.setStyleSheet(f"background-color: {color};")
