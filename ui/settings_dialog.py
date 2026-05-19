"""程序设置面板"""
import sys
import os
import winreg
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QComboBox, QSlider, QCheckBox, QPushButton, QLabel,
    QDialogButtonBox, QGroupBox,
)
from utils.constants import FONT_FAMILY


class SettingsDialog(QDialog):
    """可视化设置面板"""

    REFRESH_OPTIONS = ["1秒", "3秒", "5秒", "10秒"]
    REFRESH_VALUES = [1, 3, 5, 10]
    FONT_OPTIONS = ["小", "中", "大"]
    FONT_VALUES = [0, 1, 2]
    THEME_OPTIONS = ["深色", "浅色"]
    THEME_VALUES = ["dark", "light"]

    def __init__(self, config, parent=None):
        super().__init__(parent)
        self._config = config
        self.setWindowTitle("设置")
        self.setWindowFlags(
            Qt.WindowType.Dialog |
            Qt.WindowType.WindowCloseButtonHint |
            Qt.WindowType.WindowTitleHint
        )
        self.setFixedSize(360, 450)
        self._init_ui()
        self._load_values()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # 标题
        title = QLabel("上证指数监控 - 设置")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"font-size: 14px; font-weight: bold; font-family: {FONT_FAMILY};")
        layout.addWidget(title)

        # 表单
        form = QFormLayout()
        form.setSpacing(10)

        # 刷新间隔
        self.refresh_combo = QComboBox()
        self.refresh_combo.addItems(self.REFRESH_OPTIONS)
        form.addRow("行情刷新速度：", self.refresh_combo)

        # 透明度
        opacity_layout = QHBoxLayout()
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(20, 100)
        self.opacity_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.opacity_slider.setTickInterval(10)
        self.opacity_label = QLabel("90%")
        self.opacity_label.setFixedWidth(40)
        self.opacity_slider.valueChanged.connect(
            lambda v: self.opacity_label.setText(f"{v}%")
        )
        opacity_layout.addWidget(self.opacity_slider)
        opacity_layout.addWidget(self.opacity_label)
        form.addRow("窗口透明度：", opacity_layout)

        # 字体大小
        self.font_combo = QComboBox()
        self.font_combo.addItems(self.FONT_OPTIONS)
        form.addRow("界面字体：", self.font_combo)

        # 置顶
        self.top_check = QCheckBox()
        form.addRow("窗口置顶：", self.top_check)

        # 开机自启
        self.auto_start_check = QCheckBox()
        form.addRow("开机自启：", self.auto_start_check)

        # 主题
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(self.THEME_OPTIONS)
        form.addRow("主题模式：", self.theme_combo)

        # 异动提醒
        self.alert_check = QCheckBox()
        form.addRow("异动提醒 (±0.5%)：", self.alert_check)

        layout.addLayout(form)

        # 按钮区
        btn_layout = QHBoxLayout()

        reset_btn = QPushButton("恢复默认设置")
        reset_btn.clicked.connect(self._on_reset)
        btn_layout.addWidget(reset_btn)

        btn_layout.addStretch()

        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("保存")
        save_btn.setDefault(True)
        save_btn.clicked.connect(self._on_save)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

        self.setStyleSheet(f"""
            QDialog {{
                background-color: #2a2a3e;
                color: #cdd6f4;
                font-family: {FONT_FAMILY};
                font-size: 13px;
            }}
            QLabel {{
                color: #cdd6f4;
            }}
            QComboBox {{
                background-color: #1e1e2e;
                color: #cdd6f4;
                border: 1px solid #45475a;
                border-radius: 3px;
                padding: 4px 8px;
                min-width: 120px;
            }}
            QComboBox::drop-down {{
                border: none;
            }}
            QComboBox QAbstractItemView {{
                background-color: #1e1e2e;
                color: #cdd6f4;
                selection-background-color: #45475a;
            }}
            QSlider::groove:horizontal {{
                height: 6px;
                background: #45475a;
                border-radius: 3px;
            }}
            QSlider::handle:horizontal {{
                width: 16px;
                height: 16px;
                background: #cdd6f4;
                border-radius: 8px;
                margin: -5px 0;
            }}
            QCheckBox {{
                color: #cdd6f4;
            }}
            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
                border: 1px solid #45475a;
                border-radius: 3px;
                background-color: #1e1e2e;
            }}
            QCheckBox::indicator:checked {{
                background-color: #89b4fa;
            }}
            QPushButton {{
                background-color: #45475a;
                color: #cdd6f4;
                border: none;
                border-radius: 4px;
                padding: 6px 16px;
            }}
            QPushButton:hover {{
                background-color: #585b70;
            }}
            QPushButton:default {{
                background-color: #89b4fa;
                color: #1e1e2e;
                font-weight: bold;
            }}
        """)

    def _load_values(self):
        """从配置加载当前值"""
        interval = self._config.get("refresh_interval")
        try:
            idx = self.REFRESH_VALUES.index(interval)
            self.refresh_combo.setCurrentIndex(idx)
        except ValueError:
            self.refresh_combo.setCurrentIndex(1)

        opacity = self._config.get("opacity")
        self.opacity_slider.setValue(opacity)
        self.opacity_label.setText(f"{opacity}%")

        font_size = self._config.get("font_size")
        try:
            idx = self.FONT_VALUES.index(font_size)
            self.font_combo.setCurrentIndex(idx)
        except ValueError:
            self.font_combo.setCurrentIndex(1)

        self.top_check.setChecked(self._config.get("always_on_top"))
        self.auto_start_check.setChecked(self._config.get("auto_start"))

        theme = self._config.get("theme")
        try:
            idx = self.THEME_VALUES.index(theme)
            self.theme_combo.setCurrentIndex(idx)
        except ValueError:
            self.theme_combo.setCurrentIndex(0)

        self.alert_check.setChecked(self._config.get("alert_enabled"))

    def _on_save(self):
        """保存设置"""
        self._config.set("refresh_interval",
                         self.REFRESH_VALUES[self.refresh_combo.currentIndex()])
        self._config.set("opacity", self.opacity_slider.value())
        self._config.set("font_size",
                         self.FONT_VALUES[self.font_combo.currentIndex()])
        self._config.set("always_on_top", self.top_check.isChecked())
        self._config.set("auto_start", self.auto_start_check.isChecked())
        self._config.set("theme",
                         self.THEME_VALUES[self.theme_combo.currentIndex()])
        self._config.set("alert_enabled", self.alert_check.isChecked())

        # 开机自启注册表
        _set_auto_start(self.auto_start_check.isChecked())

        self.accept()

    def _on_reset(self):
        """恢复默认设置"""
        self.refresh_combo.setCurrentIndex(1)  # 3秒
        self.opacity_slider.setValue(90)
        self.font_combo.setCurrentIndex(1)     # 中
        self.top_check.setChecked(True)
        self.auto_start_check.setChecked(False)
        self.theme_combo.setCurrentIndex(0)    # 深色
        self.alert_check.setChecked(False)


def _set_auto_start(enabled: bool):
    """Windows 注册表开机自启"""
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    app_name = "SHIndexMonitor"
    try:
        if getattr(sys, 'frozen', False):
            exe_path = sys.executable
        else:
            exe_path = sys.executable
            # 如果是开发环境，用 pythonw.exe 启动 main.py
            # 实际打包后直接用 exe 路径

        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0,
                             winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE)
        if enabled:
            winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, exe_path)
        else:
            try:
                winreg.DeleteValue(key, app_name)
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
    except Exception:
        pass
