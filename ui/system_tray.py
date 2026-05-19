"""系统托盘管理"""
import os
import sys
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtWidgets import QSystemTrayIcon, QMenu, QApplication


def get_icon_path() -> str:
    """获取图标文件路径（兼容开发与打包）"""
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base, "resources", "icon.ico")


def setup_tray(main_window) -> QSystemTrayIcon:
    """创建并配置系统托盘图标"""
    icon_path = get_icon_path()
    if os.path.exists(icon_path):
        icon = QIcon(icon_path)
    else:
        # 降级：使用空白图标
        from PyQt6.QtGui import QPixmap
        pixmap = QPixmap(32, 32)
        pixmap.fill(Qt.GlobalColor.transparent)
        icon = QIcon(pixmap)

    tray = QSystemTrayIcon(icon, main_window)
    tray.setToolTip("上证指数监控")

    # 构建菜单
    menu = QMenu()

    show_action = QAction("显示主窗口")
    show_action.triggered.connect(main_window.show)
    menu.addAction(show_action)

    refresh_action = QAction("立即刷新")
    refresh_action.triggered.connect(main_window._on_refresh)
    menu.addAction(refresh_action)

    menu.addSeparator()

    top_action = QAction("取消置顶" if main_window._always_on_top else "窗口置顶")
    top_action.triggered.connect(main_window._on_toggle_top)
    menu.addAction(top_action)

    menu.addSeparator()

    settings_action = QAction("设置...")
    settings_action.triggered.connect(main_window._on_open_settings)
    menu.addAction(settings_action)

    menu.addSeparator()

    quit_action = QAction("退出程序")
    quit_action.triggered.connect(main_window._on_quit)
    menu.addAction(quit_action)

    tray.setContextMenu(menu)

    # 托盘双击显示窗口
    tray.activated.connect(lambda reason: _on_tray_activated(reason, main_window))

    tray.show()
    return tray


def _on_tray_activated(reason, main_window):
    """托盘图标激活事件"""
    if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
        if main_window.isVisible():
            main_window.hide()
        else:
            main_window.show()
