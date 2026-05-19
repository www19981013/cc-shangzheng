"""右键上下文菜单工厂"""
from PyQt6.QtWidgets import QMenu, QWidget


def build_menu(parent: QWidget) -> QMenu:
    """构建悬浮窗右键菜单"""
    menu = QMenu(parent)

    menu.addAction("立即刷新", parent._on_refresh)
    menu.addSeparator()

    # 置顶开关
    top_action = menu.addAction("取消窗口置顶" if parent._always_on_top else "窗口置顶")
    top_action.triggered.connect(parent._on_toggle_top)

    # 锁定开关
    lock_action = menu.addAction("解锁窗口位置" if parent._locked else "锁定窗口位置")
    lock_action.triggered.connect(parent._on_toggle_lock)

    menu.addSeparator()

    menu.addAction("隐藏到托盘", parent._on_hide_to_tray)
    menu.addAction("设置...", parent._on_open_settings)
    menu.addSeparator()
    menu.addAction("退出程序", parent._on_quit)

    return menu


def build_tray_menu(parent: QWidget) -> QMenu:
    """构建系统托盘右键菜单"""
    menu = QMenu(parent)

    menu.addAction("显示主窗口", parent._on_show_window)
    menu.addAction("立即刷新", parent._on_refresh)
    menu.addSeparator()

    top_action = menu.addAction("取消置顶" if parent._always_on_top else "窗口置顶")
    top_action.triggered.connect(parent._on_toggle_top)

    menu.addSeparator()
    menu.addAction("设置...", parent._on_open_settings)
    menu.addSeparator()
    menu.addAction("退出程序", parent._on_quit)

    return menu
