"""上证指数桌面悬浮监控小工具 - 程序入口"""
import sys
import os

# 确保工作目录为程序所在目录
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtCore import Qt, QSharedMemory
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont

from config import ConfigManager
from data_fetcher import DataFetcher
from ui.main_window import MainWindow
from ui.system_tray import setup_tray
from utils.constants import FONT_FAMILY


def check_single_instance() -> QSharedMemory | None:
    """单实例检查，防止重复运行"""
    shared = QSharedMemory("SHIndexMonitor_SingleInstance")
    if shared.attach():
        return None
    shared.create(1)
    return shared


def main():
    # 单实例保护
    shared_mem = check_single_instance()
    if shared_mem is None:
        print("程序已在运行中")
        sys.exit(0)

    # 高DPI适配
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    # 全局默认字体
    font = QFont(FONT_FAMILY, 9)
    app.setFont(font)

    # 初始化核心组件
    config = ConfigManager()
    fetcher = DataFetcher()

    # 动态刷新间隔同步
    def on_interval_changed(key, value):
        if key == "refresh_interval":
            fetcher.set_interval(value)
    config.settings_changed.connect(on_interval_changed)
    fetcher.set_interval(config.get("refresh_interval"))

    # 创建主窗口
    window = MainWindow(config, fetcher)

    # 设置系统托盘
    tray = setup_tray(window)

    # 显示窗口并启动数据拉取
    window.show_and_start()

    # 运行
    try:
        sys.exit(app.exec())
    finally:
        fetcher.stop()
        # 单实例共享内存会在进程退出时自动释放


if __name__ == "__main__":
    main()
