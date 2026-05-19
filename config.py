"""配置管理器（QSettings 持久化）"""
from PyQt6.QtCore import QSettings, QObject, pyqtSignal
from utils.constants import (
    SETTINGS_ORG, SETTINGS_APP,
    DEFAULT_REFRESH_INTERVAL, DEFAULT_OPACITY, DEFAULT_FONT_SIZE,
    DEFAULT_THEME, DEFAULT_ALWAYS_ON_TOP, DEFAULT_AUTO_START,
    DEFAULT_ALERT_ENABLED, DEFAULT_WINDOW_LOCKED, DEFAULT_EXPANDED,
)


class ConfigManager(QObject):
    """应用配置管理器，读写 QSettings，变更时发射信号"""

    settings_changed = pyqtSignal(str, object)  # key, new_value

    DEFAULTS = {
        "refresh_interval": DEFAULT_REFRESH_INTERVAL,
        "opacity": DEFAULT_OPACITY,
        "font_size": DEFAULT_FONT_SIZE,
        "theme": DEFAULT_THEME,
        "always_on_top": DEFAULT_ALWAYS_ON_TOP,
        "auto_start": DEFAULT_AUTO_START,
        "alert_enabled": DEFAULT_ALERT_ENABLED,
        "window_locked": DEFAULT_WINDOW_LOCKED,
        "expanded": DEFAULT_EXPANDED,
        "window_x": -1,
        "window_y": -1,
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self._settings = QSettings(SETTINGS_ORG, SETTINGS_APP)

    def get(self, key: str):
        """获取配置值，不存在时返回默认值"""
        default = self.DEFAULTS.get(key)
        value = self._settings.value(key, default)
        # QSettings 返回字符串时做类型转换
        if isinstance(default, bool) and isinstance(value, str):
            return value.lower() == "true"
        if isinstance(default, int) and isinstance(value, str):
            try:
                return int(value)
            except ValueError:
                return default
        if isinstance(default, float) and isinstance(value, str):
            try:
                return float(value)
            except ValueError:
                return default
        return value

    def set(self, key: str, value):
        """设置配置值并持久化"""
        self._settings.setValue(key, value)
        self._settings.sync()
        self.settings_changed.emit(key, value)

    def reset_all(self):
        """恢复所有默认设置"""
        for key, value in self.DEFAULTS.items():
            self.set(key, value)
