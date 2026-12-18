<div align="center">

# 📈 盯盘助手 · Ashare Watch Helper

**桌面悬浮的极简 A 股盯盘小工具 / A lightweight floating A-share stock ticker**

[![GitHub release](https://img.shields.io/github/v/release/Easter127/ashare-watch-helper?style=flat-square)](https://github.com/Easter127/ashare-watch-helper/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)](#-系统要求)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![PyQt5](https://img.shields.io/badge/PyQt5-5.15%2B-green?logo=qt&logoColor=white)](https://www.riverbankcomputing.com/software/pyqt/)

[English](#english) · [中文](#中文)

---

![Banner](assets/banner.png)

</div>

---

# 中文

## ✨ 这是什么

**盯盘助手** 是一个轻量级的桌面悬浮股票盯盘工具，专为 A 股设计：

- 🪟 **完全透明背景** — 0% 也能清晰阅读文字
- 🎨 **9 种颜色全可自定义** — 涨红/跌绿（中国 A 股习惯）
- 📊 **买一 / 卖一挂单量（手）** — 实时盘口挂单
- 💹 **成本价 + 收益率** — 录入持仓成本，自动算出当前收益率（红涨绿跌）
- 🔍 **按名称添加** — 输「贵州茅台」直接出代码，不用记 6 位数字
- 🔥 **涨停封成比** — 封单金额 / 流通市值，判断封板强度
- 📈 **上证指数固定首行** — 大盘基准永远可见，不可删除
- ⏱️ **集合竞价实时数据** — 09:15-09:25 / 14:57-15:00 也能看到虚拟撮合价与挂单变化
- ⌨️ **可自定义全局快捷键** — 默认 `Alt+E`
- 🔄 **腾讯 + 新浪双数据源** — 自动重试
- 📌 **窗口置顶 / 自由拖动**
- 🖥️ **系统托盘 + 双击恢复**（任务栏不占位）
- 💾 **配置实时保存**
- 🇨🇳 **完整支持中文路径和中文 alias**
- 📦 **单文件 exe，绿色无依赖**

## 📸 预览

![preview](assets/preview.png)

| 半透明背景 | 完全透明（仅文字） |
| :---: | :---: |
| 半透明深色背景，文字清晰可读 | 0% 透明度，只剩文字悬浮桌面 |

## 📥 下载

> 推荐普通用户直接下载 exe，**无需安装 Python**。

### 最新版 (v1.2.0)

| 平台 | 文件 | 大小 |
| :--- | :--- | :---: |
| 🪟 Windows (x64) | [**ashare-watch-helper.exe**](https://github.com/Easter127/ashare-watch-helper/releases/latest/download/ashare-watch-helper.exe) | ~42 MB |
| 🐧 Linux / 🍎 macOS | 需要自行 `pip install` + 运行 `.py` | — |

> 📌 点击文件名称即可下载。下载后**双击运行**，首次启动会在 exe 旁边生成 `monitor_config.json`。
>
> 💡 Windows Defender 首次可能误报，添加信任即可。

## 🚀 快速开始

### 方式一：直接用 exe（推荐）

1. 从上方 [📥 下载](#-下载) 下载 exe
2. 放到任意目录（支持中文路径）
3. 双击运行
4. 配置自动保存在 exe 旁边的 `monitor_config.json`

### 方式二：从源码运行

```bash
git clone https://github.com/Easter127/ashare-watch-helper.git
cd ashare-watch-helper
pip install -r requirements.txt
python src/stock_desktop.py
```

## ⚙️ 配置

所有配置保存在 `monitor_config.json`（首次自动生成）。配置项：

| 字段 | 说明 | 默认 |
|---|---|---|
| `stocks[].code` | 6 位 A 股代码 | `600519` 贵州茅台 |
| `stocks[].alias` | 显示别名 | `贵州茅台` |
| `refresh_interval` | 刷新间隔（毫秒） | `500` |
| `window.opacity` | 背景不透明度 | `0.0` |
| `window.font_family` | 字体 | `Microsoft YaHei` |
| `window.font_size` | 字号 | `9` |
| `window.theme` | `dark` / `light` | `dark` |
| `window.hotkey` | pynput 格式热键 | `<alt>+e` |
| `colors.{theme}.{key}` | 颜色覆盖 | （无） |

可覆盖颜色键：`text` `price` `header` `time` `sep` `up` `down` `bg` `border`

## 📊 表格字段说明

| 列 | 含义 | 单位 |
|---|---|---|
| 名称 | 股票别名（上证指数固定第一行） | — |
| 最新价 | 当前价（集合竞价期间为虚拟撮合价） | 元 |
| 涨跌幅 | 相对昨收 | % |
| 收益率 | (最新价 − 成本价) / 成本价，未设置成本价显示 `--` | % |
| 买1 | 买一档挂单量 | 手 |
| 卖1 | 卖一档挂单量 | 手 |
| 封成比 | 涨停封单金额 / 流通市值 | % |

**封成比**只在个股已封住涨停价时有意义（现价 = 涨停价），未涨停显示 `--`。

**收益率**按持仓成本计算：在 设置 → 股票列表 → 选中股票 →「成本价/持仓」里录入，
留空或填 `0` 表示不计算该股票的收益率（显示 `--`）。上证指数是固定基准行，不参与成本价计算。
鼠标悬停在收益率上能看到持仓手数（1 手 = 100 股）和浮动盈亏金额。

## ⏱️ 交易时段

| 时段 | 状态 | 说明 |
|---|---|---|
| 09:15 - 09:25 | 集合竞价 | 显示虚拟撮合价与实时挂单 |
| 09:30 - 11:30 | 连续竞价 | 正常行情 |
| 11:30 - 13:00 | 午间休市 | 降低刷新频率 |
| 13:00 - 14:57 | 连续竞价 | 正常行情 |
| 14:57 - 15:00 | 集合竞价 | 收盘集合竞价 |
| 其他 | 休市 | 大幅降低刷新频率 |

## 🎮 使用

| 操作 | 方法 |
|---|---|
| 移动窗口 | 鼠标按住任意位置拖动 |
| 显示/隐藏 | `Alt+E`（可自定义） |
| 打开设置 | 右上角 ⚙ |
| 隐藏到托盘 | `Esc` 或 ✕ |
| 恢复显示 | 双击托盘图标 |

## 🏗️ 自行打包

```bash
pip install -r requirements-dev.txt
python build_exe.py
```

输出：`dist/ashare-watch-helper.exe`（~42 MB 单文件）

## 🐛 常见问题

**Q: Alt+E 不响应？**
A: 部分安全软件会拦截 pynput 全局钩子。打开设置 → 快捷键，换成 `Ctrl+Shift+Q` 等不冲突组合。

**Q: 数据刷新失败？**
A: 检查网络。状态栏离线时会显示 ◌。

**Q: 想多只股票？**
A: 设置 → 股票列表 → 添加，输代码或名称都行（输「贵州茅台」自动匹配 600519）。

**Q: exe 启动时杀毒误报？**
A: PyInstaller 打包偶尔被启发式扫描误报，是已知问题。添加信任或改用源码运行。

## 🤝 贡献

欢迎 PR！详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 📜 许可证

[MIT](LICENSE) © 2024 ashare-watch-helper contributors

---

# English

## ✨ What is this

**Ashare Watch Helper** is a lightweight floating desktop stock ticker designed for A-shares (China stock market):

- 🪟 **Fully transparent background** — even at 0% text remains crisp
- 🎨 **9 colors fully customizable** — red-up / green-down (A-share convention)
- ⌨️ **Customizable global hotkey** — defaults to `Alt+E`
- 🔄 **Sina + Tencent dual data source** — auto-retry
- 📌 **Always-on-top / freely draggable**
- 🖥️ **System tray / double-click to restore** (no taskbar button)
- 💾 **Config saved in real time**
- 🇨🇳 **Full Chinese path & alias support**
- 📦 **Single-file exe, zero dependencies**

## 📸 Preview

![preview](assets/preview.png)

## 📥 Download

> Most users should grab the prebuilt exe. **No Python required.**

### Latest release (v1.2.0)

| Platform | File | Size |
| :--- | :--- | :---: |
| 🪟 Windows (x64) | [**ashare-watch-helper.exe**](https://github.com/Easter127/ashare-watch-helper/releases/latest/download/ashare-watch-helper.exe) | ~42 MB |
| 🐧 Linux / 🍎 macOS | Run from source: `pip install` + `python src/stock_desktop.py` | — |

> 📌 Click the filename to download. After downloading, **double-click to run**. On first launch, `monitor_config.json` will be created next to the exe.

## 🚀 Quick Start

### Option 1: Prebuilt exe (recommended)

1. Download the exe from [📥 Download](#-download) above
2. Place it anywhere (Chinese paths supported)
3. Double-click to run
4. Config is auto-saved next to the exe as `monitor_config.json`

### Option 2: From source

```bash
git clone https://github.com/Easter127/ashare-watch-helper.git
cd ashare-watch-helper
pip install -r requirements.txt
python src/stock_desktop.py
```

## ⚙️ Configuration

All settings are stored in `monitor_config.json` (auto-generated on first run). Key fields:

| Field | Description | Default |
|---|---|---|
| `stocks[].code` | 6-digit A-share code | `600519` (Kweichow Moutai) |
| `stocks[].alias` | Display alias | `贵州茅台` |
| `refresh_interval` | Refresh interval (ms) | `500` |
| `window.opacity` | Background opacity | `0.0` |
| `window.font_family` | Font family | `Microsoft YaHei` |
| `window.font_size` | Font size | `9` |
| `window.theme` | `dark` / `light` | `dark` |
| `window.hotkey` | Hotkey (pynput format) | `<alt>+e` |
| `colors.{theme}.{key}` | Color overrides | (none) |

Color override keys: `text` `price` `header` `time` `sep` `up` `down` `bg` `border`

## 🎮 Usage

| Action | Method |
|---|---|
| Move window | Drag with mouse |
| Show/hide | `Alt+E` (customizable) |
| Open settings | ⚙ top-right |
| Hide to tray | `Esc` or ✕ |
| Restore | Double-click tray icon |

## 🏗️ Build from source

```bash
pip install -r requirements-dev.txt
python build_exe.py
```

Output: `dist/ashare-watch-helper.exe` (~42 MB single file)

## 🐛 FAQ

**Q: Alt+E doesn't work?**
A: Some security software blocks pynput's global hooks. Open Settings → Hotkey and switch to e.g. `Ctrl+Shift+Q`.

**Q: Data refresh failed?**
A: Check network. Status bar shows ◌ when offline.

**Q: Add more stocks?**
A: Settings → Stock list → Add (e.g. `000001`, `300750`).

**Q: Antivirus false positive?**
A: PyInstaller executables are occasionally flagged. Add to trust list or run from source.

## 🤝 Contributing

PRs welcome! See [CONTRIBUTING.md](CONTRIBUTING.md).

## 📜 License

[MIT](LICENSE) © 2024 ashare-watch-helper contributors

---

<div align="center">

**[⭐ Star this repo](https://github.com/Easter127/ashare-watch-helper)** if you find it useful!

</div>
