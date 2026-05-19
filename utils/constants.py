"""全局常量定义"""

# 东方财富上证指数实时行情接口（主）
EASTMONEY_API_URL = (
    "http://push2.eastmoney.com/api/qt/stock/get?"
    "secid=1.000001&"
    "fields=f43,f44,f45,f46,f47,f48,f57,f58,f60,f169,f170"
)
EASTMONEY_HEADERS = {
    "Referer": "https://quote.eastmoney.com/",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
}

# 新浪财经接口（备用）
SINA_API_URL = "http://hq.sinajs.cn/list=s_sh000001"
SINA_API_HEADERS = {
    "Referer": "https://finance.sina.com.cn",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
}
API_TIMEOUT = 5  # 请求超时秒数
API_MAX_RETRIES = 3  # 最大重试次数
API_RETRY_DELAY = 2.0  # 初始重试延迟秒数（指数退避）

# 默认配置
DEFAULT_REFRESH_INTERVAL = 3  # 秒
DEFAULT_OPACITY = 90  # 百分比
DEFAULT_FONT_SIZE = 1  # 0=小, 1=中, 2=大
DEFAULT_THEME = "dark"
DEFAULT_ALWAYS_ON_TOP = True
DEFAULT_AUTO_START = False
DEFAULT_ALERT_ENABLED = False
DEFAULT_WINDOW_LOCKED = False
DEFAULT_EXPANDED = False

# 字体大小映射
FONT_SIZE_MAP = {0: 12, 1: 15, 2: 18}  # 基础字号
PRICE_FONT_SIZE_MAP = {0: 16, 1: 20, 2: 26}  # 价格大字
FONT_FAMILY = "Microsoft YaHei"

# QSettings 组织名和应用名
SETTINGS_ORG = "StockMonitor"
SETTINGS_APP = "SHIndexWidget"

# 异动提醒阈值
ALERT_THRESHOLD = 0.5  # ±0.5%
ALERT_COOLDOWN = 60  # 秒，两次提醒最小间隔
ALERT_AUTO_CLOSE = 5  # 秒后自动关闭

# 颜色定义（CSS 十六进制）
COLOR_RED = "#ff4444"
COLOR_GREEN = "#00aa55"
COLOR_GRAY = "#888888"

# 深色主题
DARK_BG = "#1e1e2e"
DARK_FG = "#cdd6f4"
DARK_BORDER = "#45475a"
DARK_SECONDARY = "#a0a0b0"

# 浅色主题
LIGHT_BG = "#f5f5f5"
LIGHT_FG = "#1e1e1e"
LIGHT_BORDER = "#cccccc"
LIGHT_SECONDARY = "#666666"

# 窗口尺寸
WINDOW_MIN_WIDTH = 280
WINDOW_MAX_WIDTH = 320
