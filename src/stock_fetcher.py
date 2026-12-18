# -*- coding: utf-8 -*-
"""
行情数据获取模块
================
主源：腾讯财经完整接口（qt.gtimg.cn/q=sh600519）—— 字段齐全，含五档盘口、涨停价、流通市值
备源：新浪财经（hq.sinajs.cn）—— 仅用于价格兜底

提供能力：
- 最新价 / 涨跌幅
- 买一、卖一挂单量（手）
- 涨停封成比（封单金额 / 流通市值）
- 集合竞价期间的虚拟撮合价与实时挂单
"""
import json
import re
import threading
import time
from datetime import datetime
from urllib.parse import quote

import requests

# 请求超时（连接, 读取）
CONNECT_TIMEOUT = 3
READ_TIMEOUT = 5
TIMEOUT = (CONNECT_TIMEOUT, READ_TIMEOUT)

MAX_RETRIES = 3
RETRY_DELAY = 0.5  # 重试间隔秒

HEADERS = {
    'Referer': 'https://finance.sina.com.cn',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

TENCENT_HEADERS = {
    'Referer': 'https://gu.qq.com/',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

# 智能选股（按名称/代码搜索）：smartbox.gtimg.cn
SEARCH_URL = "https://smartbox.gtimg.cn/s3/"
# 只保留沪深的股票和基金，排除港股、窝轮等衍生品
SEARCH_TYPES = ("GP-A", "ETF", "LOF", "FJ")

# 内置指数：内部代码 -> (腾讯前缀代码, 显示名)
# 用内部 ID 避免和个股代码冲突（比如 000001 在深市是平安银行，在沪市是上证指数）
INDEX_SPECS = {
    "IDX_SH": ("sh000001", "上证指数"),
    "IDX_SZ": ("sz399001", "深证成指"),
    "IDX_CY": ("sz399006", "创业板指"),
}


class StockFetcher:
    """行情数据获取器 - 腾讯为主 / 新浪为备"""

    def __init__(self):
        self._lock = threading.Lock()
        self._name_cache = {}
        self._search_cache = {}

    # ------------------------------------------------------------------
    # 代码转换
    # ------------------------------------------------------------------
    def _resolve_code(self, code):
        """把内部代码转成 (市场前缀, 纯数字代码)。

        内置指数（IDX_SH 等）走映射表；其余按数字前缀判断市场。
        """
        code = code.strip()
        if code in INDEX_SPECS:
            full = INDEX_SPECS[code][0]
            return full[:2], full[2:]

        if code.startswith('6'):
            return 'sh', code      # 沪市
        if code.startswith('0') or code.startswith('3'):
            return 'sz', code      # 深市
        if code.startswith('8') or code.startswith('4'):
            return 'bj', code      # 北交所
        if code.startswith('9'):
            return 'sh', code      # 沪B / 指数类
        return 'sz', code          # 默认深市

    def _tencent_code(self, code):
        prefix, num = self._resolve_code(code)
        return f"{prefix}{num}"

    def _sina_code(self, code):
        prefix, num = self._resolve_code(code)
        return f"{prefix}{num}"

    def is_index(self, code):
        return code.strip() in INDEX_SPECS

    # ------------------------------------------------------------------
    # 对外接口
    # ------------------------------------------------------------------
    def search_stocks(self, query, limit=10):
        """按名称或代码搜索，返回 [(代码, 名称)]。

        腾讯智能选股接口，返回形如：
            v_hint="sh~600519~贵州茅台~gzmt~GP-A^sz~000001~..."
        名称是 JSON 转义的，需要解码；候选项用 ^ 分隔。
        """
        query = (query or "").strip()
        if not query:
            return []

        with self._lock:
            cached = self._search_cache.get(query)
        if cached is not None:
            return cached[:limit]

        resp = self._http_get(f"{SEARCH_URL}?q={quote(query)}&t=all", TENCENT_HEADERS)
        if resp is None:
            return []

        text = resp.text
        if '"' not in text:
            return []
        body = text.split('"')[1]

        out = []
        for item in body.split("^"):
            fields = item.split("~")
            if len(fields) < 3:
                continue
            market, code = fields[0].strip(), fields[1].strip()
            if market not in ("sh", "sz"):
                continue
            if len(fields) > 4 and fields[4].strip() not in SEARCH_TYPES:
                continue
            name = self._unescape_name(fields[2])
            if not code or not name:
                continue
            out.append((code, name))

        with self._lock:
            self._search_cache[query] = out
        return out[:limit]

    @staticmethod
    def _unescape_name(raw):
        """腾讯返回的名称是 JSON 转义的（\\uXXXX），这里还原。"""
        raw = (raw or "").strip()
        if "\\u" not in raw:
            return raw
        try:
            return json.loads(f'"{raw}"')
        except Exception:
            return raw

    def get_stock_info(self, code):
        results = self.get_stocks_info([code])
        if results:
            return results[0]
        return self._error_result(code, "获取失败")

    def get_stocks_info(self, codes):
        """批量获取多只标的信息。腾讯优先，失败回退新浪。"""
        if not codes:
            return []

        # 一次请求全部，腾讯格式信息最全
        result = self._fetch_from_tencent(codes)
        if result and any(r.get("valid") for r in result):
            return result

        print("[Fetcher] 腾讯接口失败，回退新浪...")
        fallback = self._fetch_from_sina(codes)
        if fallback and any(r.get("valid") for r in fallback):
            return fallback

        # 都失败：合并两边数据，至少保留能拿到的
        merged = []
        for i, code in enumerate(codes):
            t = result[i] if result and i < len(result) else None
            s = fallback[i] if fallback and i < len(fallback) else None
            merged.append(self._merge(t, s, code))
        return merged

    @staticmethod
    def _merge(t, s, code):
        """合并两个源，优先取有效的。"""
        if t and t.get("valid"):
            return t
        if s and s.get("valid"):
            return s
        return t or s or StockFetcher._error_result(code, "获取失败")

    # ------------------------------------------------------------------
    # 腾讯完整接口
    # ------------------------------------------------------------------
    def _fetch_from_tencent(self, codes):
        """腾讯财经完整行情。字段位置（~ 分隔）：

        1=名字 2=代码 3=当前价 4=昨收 5=今开 6=成交量(手)
        9=买一价 10=买一量(手) 19=卖一价 20=卖一量(手)
        30=时间(yyyymmddhhmmss) 33=最高 34=最低
        44=流通市值(亿) 45=总市值(亿) 47=涨停价 48=跌停价
        """
        tencent_codes = []
        code_map = {}
        for code in codes:
            tc = self._tencent_code(code)
            tencent_codes.append(tc)
            code_map[tc] = code

        url = f"http://qt.gtimg.cn/q={','.join(tencent_codes)}"
        resp = self._http_get(url, TENCENT_HEADERS)
        if resp is None:
            return None

        results = []
        for line in resp.text.strip().split(';'):
            line = line.strip()
            if not line:
                continue
            try:
                m = re.match(r'v_(\w+)="(.*)"', line)
                if not m:
                    continue
                tencent_code = m.group(1)
                content = m.group(2)
                if not content:
                    orig = code_map.get(tencent_code, tencent_code)
                    results.append(self._error_result(orig, "无数据"))
                    continue
                results.append(self._parse_tencent(content, code_map, tencent_code))
            except Exception as e:
                print(f"[Fetcher] 腾讯解析失败: {e}")

        return self._align_results(results, codes)

    def _parse_tencent(self, content, code_map, tencent_code=""):
        f = content.split('~')
        # 原始代码：必须用腾讯唯一代码（sh000001 / sz000001）反查。
        # 不能用 f[2]（纯数字代码），因为上证指数和深市 000001 数字部分相同。
        orig = code_map.get(tencent_code)
        if orig is None:
            tcode = f[2] if len(f) > 2 else ''
            for tk, oc in code_map.items():
                if tk[2:] == tcode:
                    orig = oc
                    break
        if orig is None:
            orig = tencent_code or (f[2] if len(f) > 2 else '')

        name = f[1] if len(f) > 1 else ''
        price = self._f(f, 3)
        pre_close = self._f(f, 4)
        open_price = self._f(f, 5)
        high = self._f(f, 33)
        low = self._f(f, 34)
        volume = self._i(f, 6)              # 手
        amount = self._f(f, 37) * 1e4      # 万元 -> 元

        # 五档盘口
        bid1_price = self._f(f, 9)
        bid1_vol = self._i(f, 10)          # 手
        ask1_price = self._f(f, 19)
        ask1_vol = self._i(f, 20)          # 手

        limit_up = self._f(f, 47)
        limit_down = self._f(f, 48)
        float_cap = self._f(f, 44) * 1e8   # 亿 -> 元
        total_cap = self._f(f, 45) * 1e8

        # 时间
        ts = f[30] if len(f) > 30 else ''
        trade_time = self._parse_time(ts)

        # 集合竞价 / 盘前：接口可能给 price=0，用盘口价兜底
        if price <= 0:
            if bid1_price > 0:
                price = bid1_price
            elif ask1_price > 0:
                price = ask1_price
            elif pre_close > 0:
                price = pre_close

        if pre_close > 0:
            change_amt = price - pre_close
            change_pct = change_amt / pre_close * 100
        else:
            change_amt = 0.0
            change_pct = 0.0

        seal_ratio = self._calc_seal_ratio(price, limit_up, bid1_vol, float_cap)

        self._name_cache[orig] = name
        return {
            'code': orig,
            'name': name,
            'price': price,
            'change_pct': round(change_pct, 2),
            'change_amt': round(change_amt, 3),
            'high': high,
            'low': low,
            'open': open_price,
            'pre_close': pre_close,
            'volume': volume,
            'amount': amount,
            # 五档
            'bid1_price': bid1_price,
            'bid1_vol': bid1_vol,        # 手
            'ask1_price': ask1_price,
            'ask1_vol': ask1_vol,        # 手
            # 涨跌停与市值
            'limit_up': limit_up,
            'limit_down': limit_down,
            'float_cap': float_cap,
            'total_cap': total_cap,
            'seal_ratio': seal_ratio,    # 涨停封成比 %
            'trade_time': trade_time,
            'valid': price > 0,
        }

    @staticmethod
    def _calc_seal_ratio(price, limit_up, bid1_vol_hand, float_cap):
        """涨停封成比 = 涨停价上的封单金额 / 流通市值 × 100%

        - bid1_vol_hand：买一挂单量（手）→ ×100 转股
        - float_cap：流通市值（元）
        仅当现价已封住涨停价时才有意义，否则返回 0。
        """
        if limit_up <= 0 or float_cap <= 0 or bid1_vol_hand <= 0:
            return 0.0
        # 现价未达涨停价（容差半个最小变动单位）
        if price < limit_up - 0.005:
            return 0.0
        seal_value = limit_up * bid1_vol_hand * 100   # 元
        return round(seal_value / float_cap * 100, 3)

    @staticmethod
    def _parse_time(ts):
        """'20261201095033' -> '2026-12-01 09:50:33'；解析失败返回空串。"""
        if not ts or len(ts) < 14:
            return ""
        try:
            return (f"{ts[0:4]}-{ts[4:6]}-{ts[6:8]} "
                    f"{ts[8:10]}:{ts[10:12]}:{ts[12:14]}")
        except Exception:
            return ""

    # ------------------------------------------------------------------
    # 新浪接口（备源，仅价格）
    # ------------------------------------------------------------------
    def _fetch_from_sina(self, codes):
        sina_codes = []
        code_map = {}
        for code in codes:
            sc = self._sina_code(code)
            sina_codes.append(sc)
            code_map[sc] = code

        urls = [
            f"http://hq.sinajs.cn/list={','.join(sina_codes)}",
            f"https://hq.sinajs.cn/list={','.join(sina_codes)}",
            f"http://money.sinajs.cn/list={','.join(sina_codes)}",
        ]

        resp = None
        for url in urls:
            resp = self._http_get(url, HEADERS)
            if resp is not None and resp.text.strip():
                break

        if resp is None or not resp.text.strip():
            return None

        results = []
        for line in resp.text.strip().split('\n'):
            line = line.strip()
            if not line:
                continue
            try:
                m = re.match(r'var hq_str_(\w+)="(.*)"', line)
                if not m:
                    continue
                sina_code = m.group(1)
                content = m.group(2)
                orig = code_map.get(sina_code, sina_code)
                if not content:
                    results.append(self._error_result(orig, "无数据"))
                    continue
                results.append(self._parse_sina(content, orig))
            except Exception as e:
                print(f"[Fetcher] 新浪解析失败: {e}")

        return self._align_results(results, codes)

    def _parse_sina(self, content, orig):
        """新浪格式（仅取可靠的价格字段，盘口格式随版本变化故不依赖）。"""
        f = content.split(',')
        name = f[0] if f else ''
        open_price = self._s(f, 1)
        pre_close = self._s(f, 2)
        price = self._s(f, 3)
        high = self._s(f, 4)
        low = self._s(f, 5)

        if price <= 0:
            if pre_close > 0:
                price = pre_close

        if pre_close > 0:
            change_amt = price - pre_close
            change_pct = change_amt / pre_close * 100
        else:
            change_amt = 0.0
            change_pct = 0.0

        self._name_cache[orig] = name
        return {
            'code': orig,
            'name': name,
            'price': price,
            'change_pct': round(change_pct, 2),
            'change_amt': round(change_amt, 3),
            'high': high,
            'low': low,
            'open': open_price,
            'pre_close': pre_close,
            'volume': 0,
            'amount': 0.0,
            'bid1_price': 0.0, 'bid1_vol': 0,
            'ask1_price': 0.0, 'ask1_vol': 0,
            'limit_up': 0.0, 'limit_down': 0.0,
            'float_cap': 0.0, 'total_cap': 0.0,
            'seal_ratio': 0.0,
            'trade_time': '',
            'valid': price > 0,
        }

    # ------------------------------------------------------------------
    # 工具
    # ------------------------------------------------------------------
    @staticmethod
    def _f(f, idx):
        """安全取 float"""
        try:
            return float(f[idx])
        except (IndexError, ValueError, TypeError):
            return 0.0

    @staticmethod
    def _i(f, idx):
        """安全取 int"""
        try:
            return int(float(f[idx]))
        except (IndexError, ValueError, TypeError):
            return 0

    @staticmethod
    def _s(f, idx):
        """安全取 float（新浪用）"""
        try:
            v = float(f[idx])
            return v if v == v else 0.0
        except (IndexError, ValueError, TypeError):
            return 0.0

    @staticmethod
    def _http_get(url, headers):
        """带重试的 GET"""
        last_err = None
        for attempt in range(MAX_RETRIES):
            try:
                resp = requests.get(url, timeout=TIMEOUT, headers=headers)
                resp.encoding = 'gbk'
                if resp.status_code == 200 and resp.text.strip():
                    return resp
                last_err = f"HTTP {resp.status_code}"
            except Exception as e:
                last_err = e
                time.sleep(RETRY_DELAY)
        print(f"[Fetcher] 请求失败 {url}: {last_err}")
        return None

    def _align_results(self, results, codes):
        """保证返回数量与顺序和输入一致。"""
        by_code = {r.get('code'): r for r in results if r}
        out = []
        for c in codes:
            if c in by_code:
                out.append(by_code[c])
            else:
                out.append(self._error_result(c, "解析失败"))
        return out

    def _error_result(self, code, error_msg=""):
        name = self._name_cache.get(code, code)
        if code in INDEX_SPECS:
            name = INDEX_SPECS[code][1]
        return {
            'code': code,
            'name': name,
            'price': 0.0,
            'change_pct': 0.0,
            'change_amt': 0.0,
            'high': 0.0,
            'low': 0.0,
            'open': 0.0,
            'pre_close': 0.0,
            'volume': 0,
            'amount': 0.0,
            'bid1_price': 0.0, 'bid1_vol': 0,
            'ask1_price': 0.0, 'ask1_vol': 0,
            'limit_up': 0.0, 'limit_down': 0.0,
            'float_cap': 0.0, 'total_cap': 0.0,
            'seal_ratio': 0.0,
            'trade_time': '',
            'valid': False,
            'error': error_msg,
        }

    def clear_cache(self):
        with self._lock:
            self._name_cache.clear()


# 单例模式
_stock_fetcher = None


def get_stock_fetcher():
    global _stock_fetcher
    if _stock_fetcher is None:
        _stock_fetcher = StockFetcher()
    return _stock_fetcher
