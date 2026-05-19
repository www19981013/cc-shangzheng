"""HTTP 行情接口客户端（urllib 同步请求 + 重试退避 + 双源容灾）"""
import time
import json
from urllib.request import Request, urlopen
from urllib.error import URLError
from utils.constants import (
    EASTMONEY_API_URL, EASTMONEY_HEADERS,
    SINA_API_URL, SINA_API_HEADERS,
    API_TIMEOUT, API_MAX_RETRIES, API_RETRY_DELAY,
)


class ApiClient:
    """行情接口客户端：优先东方财富，失败则回退新浪"""

    def __init__(self):
        self._timeout = API_TIMEOUT

    def fetch(self) -> tuple[dict | None, str | None]:
        """
        同步请求行情数据，返回 (parsed_dict, error_message)，其中之一为 None。
        优先使用东方财富接口（字段完整），失败回退新浪接口。
        """
        # 主接口：东方财富
        raw, err = self._request(EASTMONEY_API_URL, EASTMONEY_HEADERS)
        if raw is not None:
            data = self._parse_eastmoney(raw)
            if data is not None:
                return data, None

        # 备用接口：新浪
        raw, err = self._request(SINA_API_URL, SINA_API_HEADERS)
        if raw is not None:
            data = self._parse_sina(raw)
            if data is not None:
                return data, None

        return None, err or "网络异常，行情加载失败"

    def _request(self, url: str, headers: dict) -> tuple[bytes | None, str | None]:
        """带重试的 HTTP GET 请求"""
        delay = API_RETRY_DELAY
        for attempt in range(API_MAX_RETRIES):
            try:
                req = Request(url, headers=headers)
                with urlopen(req, timeout=self._timeout) as resp:
                    return resp.read(), None
            except (URLError, OSError, Exception):
                if attempt < API_MAX_RETRIES - 1:
                    time.sleep(delay)
                    delay *= 2
        return None, "网络异常，行情加载失败"

    def _parse_eastmoney(self, raw: bytes) -> dict | None:
        """解析东方财富 JSON 响应，返回归一化字典"""
        try:
            result = json.loads(raw.decode("utf-8"))
            d = result.get("data", {})
            if not d or d.get("f43") is None:
                return None
            return {
                "name": d.get("f58", "上证指数"),
                "current": d.get("f43", 0) / 100 if d.get("f43") else 0,
                "change": d.get("f169", 0) / 100 if d.get("f169") else 0,
                "change_pct": d.get("f170", 0) / 100 if d.get("f170") else 0,
                "open_price": d.get("f46", 0) / 100 if d.get("f46") else 0,
                "high": d.get("f44", 0) / 100 if d.get("f44") else 0,
                "low": d.get("f45", 0) / 100 if d.get("f45") else 0,
                "prev_close": d.get("f60", 0) / 100 if d.get("f60") else 0,
                "volume": (d.get("f47", 0) / 100) if d.get("f47") else 0,  # 股→手
                "turnover": d.get("f48", 0) if d.get("f48") else 0,     # 元
                "source": "eastmoney",
            }
        except Exception:
            return None

    def _parse_sina(self, raw: bytes) -> dict | None:
        """解析新浪 JS 变量响应，返回归一化字典"""
        import re
        try:
            text = raw.decode("gbk", errors="replace")
            match = re.search(r'"([^"]*)"', text)
            if not match:
                return None
            fields = match.group(1).split(",")
            if len(fields) < 4:
                return None
            current = float(fields[1])
            change = float(fields[2])
            return {
                "name": fields[0].strip() if fields[0] else "上证指数",
                "current": current,
                "change": change,
                "change_pct": float(fields[3]),
                "open_price": float(fields[6]) if len(fields) > 6 and fields[6] else 0,
                "high": float(fields[7]) if len(fields) > 7 and fields[7] else 0,
                "low": float(fields[8]) if len(fields) > 8 and fields[8] else 0,
                "prev_close": current - change,
                "volume": float(fields[4]) if len(fields) > 4 and fields[4] else 0,
                "turnover": float(fields[5]) * 10000 if len(fields) > 5 and fields[5] else 0,
                # 新浪返回万元，统一转为元
                "source": "sina",
            }
        except Exception:
            return None
