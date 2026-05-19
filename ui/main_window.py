"""主悬浮窗：无边框、置顶、可拖拽、展开/收起"""
import sys
import os
from PyQt6.QtCore import Qt, QPoint, QTimer
from PyQt6.QtGui import QAction, QFont
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QApplication
)
from models import IndexData, MarketStatus
from ui.compact_view import CompactView
from ui.detail_view import DetailView
from ui.context_menu import build_menu
from ui.alert_dialog import AlertChecker
from utils.constants import (
    FONT_FAMILY, DEFAULT_OPACITY, DEFAULT_FONT_SIZE,
    DARK_BG, DARK_FG, LIGHT_BG, LIGHT_FG,
    COLOR_GRAY,
)
from utils.color_rules import get_stylesheet_color
from utils.trading_calendar import STATUS_LABELS


class MainWindow(QWidget):
    """上证指数桌面悬浮主窗口"""

    def __init__(self, config, fetcher):
        super().__init__()
        self._config = config
        self._fetcher = fetcher
        self._last_data: IndexData = IndexData.empty()
        self._last_status: MarketStatus = MarketStatus.NON_TRADING_DAY
        self._error_msg: str = ""
        self._has_data: bool = False

        # 从配置恢复状态
        self._expanded = config.get("expanded")
        self._locked = config.get("window_locked")
        self._always_on_top = config.get("always_on_top")
        self._opacity = config.get("opacity") / 100.0

        # 拖拽相关
        self._drag_pos: QPoint | None = None

        # 异动提醒
        self._alert_checker = AlertChecker()
        self._alert_checker.set_enabled(config.get("alert_enabled"))

        self._init_ui()
        self._apply_config()
        self._connect_signals()
        self._restore_position()

    # ---- 界面初始化 ----

    def _init_ui(self):
        """初始化界面"""
        self.setWindowTitle("上证指数监控")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.Tool |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # 主布局
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(0)

        # 内容容器（用于背景色）
        self._content = QWidget(self)
        self._content.setObjectName("content")
        content_layout = QVBoxLayout(self._content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # 紧凑视图（始终显示）
        self.compact_view = CompactView()
        content_layout.addWidget(self.compact_view)

        # 详情视图（展开时显示）
        self.detail_view = DetailView()
        self.detail_view.setVisible(self._expanded)
        content_layout.addWidget(self.detail_view)

        self._layout.addWidget(self._content)

        # 设置最小宽度
        self._content.setMinimumWidth(280)
        self._content.setMaximumWidth(320)

        self._apply_theme()

    def _apply_theme(self):
        """应用深色/浅色主题"""
        theme = self._config.get("theme")
        if theme == "dark":
            bg = DARK_BG
            border_color = "#45475a"
        else:
            bg = LIGHT_BG
            border_color = "#cccccc"

        self._content.setStyleSheet(f"""
            #content {{
                background-color: {bg};
                border: 1px solid {border_color};
                border-radius: 6px;
            }}
        """)
        self.compact_view.set_theme(theme)
        self.detail_view.set_theme(theme)

    def _apply_config(self):
        """应用配置到窗口"""
        self._update_top_flag()
        self.setWindowOpacity(self._opacity)
        fs = self._config.get("font_size")
        self.compact_view.set_font_size(fs)
        self.detail_view.set_font_size(fs)

    def _update_top_flag(self):
        """更新置顶状态"""
        self._always_on_top = self._config.get("always_on_top")
        if self._always_on_top:
            self.setWindowFlags(self.windowFlags() | Qt.WindowType.WindowStaysOnTopHint)
        else:
            self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowStaysOnTopHint)
        self.show()

    # ---- 信号连接 ----

    def _connect_signals(self):
        """连接信号与槽"""
        self._fetcher.data_ready.connect(self._on_data_ready)
        self._fetcher.fetch_error.connect(self._on_fetch_error)
        self._config.settings_changed.connect(self._on_config_changed)

    # ---- 数据更新 ----

    def _on_data_ready(self, data, status: MarketStatus):
        """收到行情数据（或状态更新）"""
        self._last_status = status
        change_color = COLOR_GRAY

        if data is not None:
            self._last_data = data
            self._has_data = True
            self._error_msg = ""
            change_color = get_stylesheet_color(data.change)

            # 异动检测
            self._alert_checker.check(data.change_pct)
        else:
            # 无新数据，仅状态更新
            pass

        if self._has_data:
            self.compact_view.update_data(self._last_data, change_color)
            if self._expanded:
                self.detail_view.update_data(self._last_data, status, change_color)
        else:
            status_text = STATUS_LABELS.get(status, "")
            self.compact_view.update_no_data(status_text)
            if self._expanded:
                self.detail_view.update_no_data(status_text)

    def _on_fetch_error(self, error_msg: str):
        """收到网络错误"""
        self._error_msg = error_msg
        self.compact_view.update_error(error_msg)
        if self._expanded:
            self.detail_view.update_error(error_msg)

    def _on_config_changed(self, key: str, value):
        """响应配置变更"""
        if key == "theme":
            self._apply_theme()
            # 刷新当前数据显示
            self._refresh_display()
        elif key == "opacity":
            self._opacity = value / 100.0
            self.setWindowOpacity(self._opacity)
        elif key == "font_size":
            self.compact_view.set_font_size(value)
            self.detail_view.set_font_size(value)
            self._refresh_display()
            self.adjustSize()
        elif key == "always_on_top":
            self._update_top_flag()
        elif key == "expanded":
            self._expanded = value
            self.detail_view.setVisible(value)
            self.adjustSize()
            self._refresh_display()
        elif key == "window_locked":
            self._locked = value
        elif key == "alert_enabled":
            self._alert_checker.set_enabled(value)

    def _refresh_display(self):
        """刷新当前显示内容（主题/字体变更后）"""
        if self._error_msg:
            self.compact_view.update_error(self._error_msg)
            if self._expanded:
                self.detail_view.update_error(self._error_msg)
        elif self._has_data:
            change_color = get_stylesheet_color(self._last_data.change)
            self.compact_view.update_data(self._last_data, change_color)
            if self._expanded:
                self.detail_view.update_data(self._last_data, self._last_status, change_color)
        else:
            status_text = STATUS_LABELS.get(self._last_status, "")
            self.compact_view.update_no_data(status_text)
            if self._expanded:
                self.detail_view.update_no_data(status_text)

    # ---- 鼠标交互 ----

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
        elif event.button() == Qt.MouseButton.RightButton:
            self._show_context_menu(event.globalPosition().toPoint())

    def mouseMoveEvent(self, event):
        if self._locked:
            return
        if event.buttons() == Qt.MouseButton.LeftButton and self._drag_pos is not None:
            new_pos = event.globalPosition().toPoint() - self._drag_pos
            # 限制在屏幕内
            screen = QApplication.screenAt(new_pos)
            if screen:
                geo = screen.availableGeometry()
                x = max(geo.left(), min(new_pos.x(), geo.right() - self.width()))
                y = max(geo.top(), min(new_pos.y(), geo.bottom() - self.height()))
                self.move(x, y)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = None
            self._save_position()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._toggle_expand()

    # ---- 右键菜单 ----

    def _show_context_menu(self, pos):
        menu = build_menu(self)
        menu.exec(pos)

    # ---- 菜单触发的操作 ----

    def _on_refresh(self):
        """手动刷新"""
        from data_parser import parse
        from utils.trading_calendar import get_market_status
        from api_client import ApiClient

        client = ApiClient()
        raw_dict, err = client.fetch()
        if raw_dict:
            data = parse(raw_dict)
            status = get_market_status()
            if data:
                self._on_data_ready(data, status)
            else:
                self._on_fetch_error("数据解析失败")
        elif err:
            self._on_fetch_error(err)

    def _on_toggle_top(self):
        new_val = not self._config.get("always_on_top")
        self._config.set("always_on_top", new_val)

    def _on_toggle_lock(self):
        new_val = not self._config.get("window_locked")
        self._config.set("window_locked", new_val)
        self._locked = new_val

    def _on_hide_to_tray(self):
        self.hide()

    def _on_open_settings(self):
        from ui.settings_dialog import SettingsDialog
        dlg = SettingsDialog(self._config, self)
        dlg.exec()

    def _on_quit(self):
        self._fetcher.stop()
        QApplication.quit()

    # ---- 展开/收起 ----

    def _toggle_expand(self):
        self._expanded = not self._expanded
        self._config.set("expanded", self._expanded)

    # ---- 窗口位置 ----

    def _restore_position(self):
        """恢复保存的窗口位置"""
        x = self._config.get("window_x")
        y = self._config.get("window_y")
        if x >= 0 and y >= 0:
            self.move(x, y)
        else:
            # 默认右下角
            screen = QApplication.primaryScreen()
            if screen:
                geo = screen.availableGeometry()
                self.adjustSize()
                x = geo.right() - self.width() - 20
                y = geo.bottom() - self.height() - 40
                self.move(x, y)

    def _save_position(self):
        """保存窗口位置"""
        pos = self.pos()
        self._config.set("window_x", pos.x())
        self._config.set("window_y", pos.y())

    # ---- 生命周期 ----

    def closeEvent(self, event):
        self._save_position()
        self._fetcher.stop()
        super().closeEvent(event)

    def show_and_start(self):
        """显示窗口并启动数据拉取"""
        self.show()
        self._fetcher.start()
