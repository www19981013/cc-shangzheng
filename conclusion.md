  ---
  项目完成总结

  文件结构 (18个Python文件)

  firstCC/
  ├── main.py                    # 入口 + 单实例保护
  ├── config.py                  # QSettings 配置持久化
  ├── api_client.py              # 双源容灾（东方财富主 + 新浪备用）
  ├── data_parser.py             # dict → IndexData 转换
  ├── data_fetcher.py            # QThread 后台定时拉取
  ├── models.py                  # IndexData / MarketStatus / UITheme
  ├── ui/
  │   ├── main_window.py         # 无边框置顶主窗口（拖拽/双击/右键）
  │   ├── compact_view.py        # 单行极简界面
  │   ├── detail_view.py         # 多行完整详情界面
  │   ├── settings_dialog.py     # 8 项可调设置面板
  │   ├── alert_dialog.py        # ±0.5% 异动提醒弹窗
  │   ├── context_menu.py        # 右键菜单
  │   ├── system_tray.py         # Windows 系统托盘
  │   └── widgets.py             # 可复用组件
  ├── utils/
  │   ├── constants.py           # 全局常量 / 颜色 / 默认值
  │   ├── trading_calendar.py    # 交易时段判定 + 节假日
  │   ├── color_rules.py         # 涨红跌绿平灰
  │   └── formatters.py          # 数值格式化
  ├── resources/
  │   ├── icon.ico               # 程序图标
  │   └── holidays.txt           # 2026 中国节假日
  ├── requirements.txt
  ├── build.spec                 # PyInstaller 配置
  └── build.bat                  # 一键打包脚本

  已实现功能

  - 桌面悬浮置顶窗口，可自由拖拽，双击展开/收起详情
  - 双数据源容灾（东方财富 + 新浪），3秒默认刷新
  - 完整交易时段状态机（集合竞价/早盘/午休/午盘/收盘/非交易日）
  - 涨红跌绿灰平颜色规则
  - 系统托盘常驻 + 右键菜单
  - 8 项可配置设置（刷新速度/透明度/字体/置顶/开机自启/主题/默认恢复/异动提醒）
  - 网络异常提示 + 自动恢复
  - 单实例保护

  输出文件

  - 源码: firstCC/ 完整项目文件夹
  - EXE: dist/上证指数监控.exe (36MB，免安装双击运行)

  运行方式

  # 开发模式
  python main.py

  # 打包
  python -m PyInstaller build.spec --clean --noconfirm
  # 或运行 build.bat