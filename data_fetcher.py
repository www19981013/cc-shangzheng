"""行情数据拉取工作线程"""
import time
from datetime import datetime
from PyQt6.QtCore import QThread, pyqtSignal
from api_client import ApiClient
from data_parser import parse
from models import IndexData, MarketStatus
from utils.trading_calendar import get_market_status, should_fetch
from utils.constants import DEFAULT_REFRESH_INTERVAL


class DataFetcher(QThread):
    """后台行情拉取线程，定时请求、交易时段感知、信号抛送"""

    data_ready = pyqtSignal(object, object)   # (IndexData | None, MarketStatus)
    fetch_error = pyqtSignal(str)             # 错误消息

    def __init__(self, parent=None):
        super().__init__(parent)
        self._client = ApiClient()
        self._running = False
        self._interval = DEFAULT_REFRESH_INTERVAL

    def set_interval(self, seconds: int):
        """动态修改刷新间隔"""
        self._interval = seconds

    def run(self):
        """线程主循环"""
        self._running = True
        while self._running:
            try:
                now = datetime.now()
                status = get_market_status(now)

                if should_fetch(status):
                    raw_dict, err = self._client.fetch()
                    if raw_dict:
                        data = parse(raw_dict)
                        if data:
                            self.data_ready.emit(data, status)
                        else:
                            self.fetch_error.emit("数据解析失败")
                    elif err:
                        self.fetch_error.emit(err)
                else:
                    # 非拉取时段，发送状态更新（保留缓存数据）
                    self.data_ready.emit(None, status)
            except Exception as e:
                self.fetch_error.emit(f"数据获取异常: {e}")

            # 分段 sleep，以便能及时响应 stop()
            for _ in range(self._interval * 2):
                if not self._running:
                    break
                time.sleep(0.5)

    def stop(self):
        """安全停止线程"""
        self._running = False
        self.wait(3000)
