# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.4.0] - 2026-12-18

### 新增
- 添加股票可以直接输名称，代码自动带出来
- 支持填持仓数量（手）

### 变更
- 成本价改成三位小数
- 收益率列悬停可看持仓和浮动盈亏

## [1.3.0] - 2026-12-03

### 新增 / Added
- **成本价录入与编辑**：设置 → 股票列表 → 选中股票 →「设置成本价」；添加股票时也可直接录入。
  留空或填 `0` 表示不计算该股票的收益率
- **收益率列**：主窗口表格新增「收益率」列，按 `(最新价 − 成本价) / 成本价` 自动计算，
  涨用红色、跌用绿色；未设置成本价显示 `--`，上证指数固定行不参与计算

### 变更 / Changed
- 表格列结构由 6 列调整为 7 列：名称 | 最新价 | 涨跌幅 | 收益率 | 买1 | 卖1 | 封成比
- 配置文件新增 `cost` 字段；旧配置自动迁移为 `0`（等于未设置），不影响原有行为

## [1.2.2] - 2026-12-02

### 修复 / Fixed
- **中文日志在非 UTF-8 控制台不再崩溃**：Windows 控制台默认 cp1252 / cp936，直接 `print` 中文会抛
  `UnicodeEncodeError`，在英文系统与 CI runner 上会直接终止程序。启动时统一把 stdout/stderr 切到 UTF-8，
  并对无法编码的字符做降级处理
- **GitHub Actions 由红转绿**（此前自 v1.0.0 起一直失败，Release 的 exe 从未由 CI 自动构建）：
  - Windows：`UnicodeEncodeError: 'charmap' codec` → job 增加 `PYTHONUTF8` / `PYTHONIOENCODING`，
    并在代码层根治（见上一条）
  - Ubuntu：`E: Package 'libgl1-mesa-glx' has no installation candidate`（Ubuntu 26.04 已移除该包）
    → 改用 `libgl1`，并补装 `libx11-xcb1`
  - macOS / Python 3.8：`PyObjC: Need at least Python 3.9`（pynput 依赖的 pyobjc 要求 ≥3.9）
    → CI 矩阵调整为 3.9 / 3.10 / 3.12
  - Ubuntu / Python 3.9：`The version '3.9' with architecture 'x64' was not found for Ubuntu 26.04`
    → 3.9 这一格改用 `ubuntu-24.04` 运行
  - Release 上传：`Resource not accessible by integration` → `build-exe` job 补 `permissions: contents: write`

### 变更 / Changed
- 仓库历史整理：原先 78 条经 GitHub API 逐文件上传产生的 `Update xxx` 提交，重写为 9 条语义化提交
  （逐个里程碑的树哈希校验一致，旧历史保留在 `archive/api-import-history` 分支）
- Python 支持版本策略调整：CI 矩阵改为 3.9 / 3.10 / 3.12，README 徽章同步更新为 3.9+
- `build_exe.py` 文档中的产物路径由 `dist/stock_desktop.exe` 更正为实际产物 `dist/ashare-watch-helper.exe`

## [1.2.1] - 2026-12-02

### 修复 / Fixed
- `CHANGELOG.md` 历史版本日期仍为 `2024-XX-XX` 占位符，已替换为实际发布日（1.0.0 = 2026-09-09，1.1.0 = 2026-11-30，1.2.0 = 2026-12-01）

### 变更 / Changed
- 新增 `AGENTS.md`，明确工作目录、构建产物与"推送前先确认"的协作约定
- `.gitignore` 补充 `build_work/` 与 `dist_*/`，避免 PyInstaller 构建产物（含 42MB 单文件 exe）被误提交到仓库

## [1.2.0] - 2026-12-01

### 新增 / Added
- **买一 / 卖一挂单量（手）** 两列，实时盘口挂单量
- **涨停封成比** 列 = 涨停封单金额 / 流通市值（仅在封住涨停时显示）
- **上证指数固定在第一行**，作为大盘基准，不可删除 / 不可排序
- **集合竞价实时数据**
  - 09:15-09:25 开盘集合竞价、14:57-15:00 收盘集合竞价
  - 显示虚拟撮合价与实时挂单变化
  - 底部状态栏显示 `集合竞价` / `连续竞价` / `午间休市` / `休市`
- **按交易时段自适应刷新频率**：交易时段高频、午休减半、休市大幅降低
- 盘前 / 集合竞价接口返回 price=0 时，用买一价 / 卖一价兜底

### 变更 / Changed
- **数据源改用腾讯财经完整接口**（`qt.gtimg.cn/q=sh600519`）
  - 字段齐全：五档盘口、涨停价、跌停价、流通市值、总市值
  - 新浪接口降级为备源，仅提供价格兜底
- 表格列结构：`名称 | 最新价 | 涨跌幅 | 买1 | 卖1 | 封成比`
- 表头与数据行放在同一个 `QGridLayout`，列宽天然对齐
- 内置指数改用内部 ID（`IDX_SH` / `IDX_SZ` / `IDX_CY`），避免与 `000001` 平安银行混淆

### 修复 / Fixed
- 上证指数与深市 `000001`（平安银行）代码反查冲突，导致数据串行
- 收盘集合竞价时段边界（14:57）归类错误

## [1.1.0] - 2026-11-30

### 新增 / Added
- **任务栏不再显示窗口图标**，仅保留右下角系统托盘图标
  - 实现方式：Windows 原生 `WS_EX_TOOLWINDOW` 扩展样式
  - 相比 `Qt.Tool` 标志的优势：不会丢失鼠标 move 事件，拖动照常工作
  - 托盘图标（`QSystemTrayIcon`）完全独立，不受影响

### 修复 / Fixed
- 64 位环境下 HWND 被截断导致 Win32 扩展样式设置失效（补充 `ctypes.argtypes` 声明）

## [1.0.0] - 2026-09-09

### 🎉 Initial Release

#### 新增 / Added
- 实时 A 股行情显示（新浪 + 腾讯双数据源，自动重试）
- 完全透明背景（0% 不透明度，文字保持完全不透明）
- 横向滑块调节背景透明度（0% – 100%）
- 字体家族选择（`QFontComboBox`，支持所有系统字体）
- 字体大小可调（6 – 48 pt）
- 9 种主题颜色可自定义（文字、价格、表头、时间、分隔线、涨色、跌色、背景、边框）
- 实时颜色选择（`QColorDialog` + 色块预览）
- 全局快捷键自定义（默认 `Alt+E`，可在设置中改）
- 快捷键捕获控件（点击按钮 → 按下任意组合键即生效）
- 系统托盘 + 双击恢复
- 配置文件实时落盘（无需手动"保存"按钮）
- 原子写入配置（`.tmp` + `os.replace`，防止写崩溃损坏）
- 在线/离线状态指示
- 涨跌幅前缀箭头（▲ / ▼）
- 拖动窗口到任意位置（自动保存坐标）
- 双主题（dark / light），每个主题的颜色都可被用户覆盖
- 右键菜单（设置 / 立即刷新 / 隐藏 / 退出）
- **完整支持中文路径**（项目目录 / exe 所在目录 / config 文件名）
- **PyInstaller 单文件 exe 打包**（带自定义图标）
- **配置文件自动存放在 exe 同级目录**
- **顶级窗口（Qt.Window）** + 加大可拖动标题栏

#### 技术 / Technical
- PyQt5 5.15+
- Python 3.8+
- 模块化设计：UI / 主题 / 配置 / 热键 分层清晰
- 跨 pynput 版本兼容（`GlobalHotKeys` 主路径 + `add_hotkey` 备选 + Qt 窗口级兜底）
- GitHub Actions CI（3 OS × 3 Python 矩阵）

[1.4.0]: https://github.com/Easter127/ashare-watch-helper/releases/tag/v1.4.0
[1.3.0]: https://github.com/Easter127/ashare-watch-helper/releases/tag/v1.3.0
[1.2.2]: https://github.com/Easter127/ashare-watch-helper/releases/tag/v1.2.2
[1.2.1]: https://github.com/Easter127/ashare-watch-helper/releases/tag/v1.2.1
[1.0.0]: https://github.com/Easter127/ashare-watch-helper/releases/tag/v1.0.0
[1.1.0]: https://github.com/Easter127/ashare-watch-helper/releases/tag/v1.1.0
[1.2.0]: https://github.com/Easter127/ashare-watch-helper/releases/tag/v1.2.0
