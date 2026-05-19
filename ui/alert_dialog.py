"""异动提醒弹窗（指数涨跌幅度超过 ±0.5%）"""
import time
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel
from utils.constants import ALERT_THRESHOLD, ALERT_COOLDOWN, ALERT_AUTO_CLOSE
from utils.color_rules import get_stylesheet_color


class AlertDialog(QDialog):
    """非模态异动提醒弹窗，自动关闭"""

    def __init__(self, change_pct: float, parent=None):
        super().__init__(parent)
        self.setWindowTitle("异动提醒")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.Tool |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        color = get_stylesheet_color(change_pct)
        sign = "▲" if change_pct > 0 else "▼"

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        content = QLabel(f"  {sign} 上证指数 {change_pct:+.2f}%  {sign}  ")
        content.setAlignment(Qt.AlignmentFlag.AlignCenter)
        content.setStyleSheet(f"""
            background-color: #2a2a3e;
            color: {color};
            font-size: 16px;
            font-weight: bold;
            font-family: Microsoft YaHei;
            border: 2px solid {color};
            border-radius: 8px;
            padding: 12px 20px;
        """)
        layout.addWidget(content)

        self.adjustSize()

        # 自动关闭
        QTimer.singleShot(ALERT_AUTO_CLOSE * 1000, self.close)

        # 定位到桌面右下角
        from PyQt6.QtWidgets import QApplication
        screen = QApplication.primaryScreen()
        if screen:
            geo = screen.availableGeometry()
            self.move(geo.right() - self.width() - 30, geo.bottom() - self.height() - 30)


class AlertChecker:
    """异动检测器（带冷却时间，防止频繁弹窗）"""

    def __init__(self):
        self._last_alert_time: float = 0
        self._enabled: bool = False

    def set_enabled(self, enabled: bool):
        self._enabled = enabled

    def check(self, change_pct: float):
        """检查是否需要弹窗提醒"""
        if not self._enabled:
            return
        if abs(change_pct) < ALERT_THRESHOLD:
            return
        now = time.time()
        if now - self._last_alert_time < ALERT_COOLDOWN:
            return
        self._last_alert_time = now
        alert = AlertDialog(change_pct)
        alert.show()
