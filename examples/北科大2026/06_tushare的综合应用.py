"""
06_tushare的综合应用.py
======================
演示 Tushare Pro 的常用接口：股票列表、日线行情、财务指标、资金流向，
并结合简单的技术分析（均线交叉信号）进行综合展示。

用法：
  python examples/北科大2026/06_tushare的综合应用.py [股票代码]

前置：
  在 .env 中设置 TUSHARE_TOKEN=你的Token（注册地址 https://tushare.pro）
  没有 Token 时，会自动回退到 akshare 获取数据。

输出：
  1. 股票基本信息
  2. 最近 60 个交易日行情统计
  3. 简单均线分析（MA5/MA20 交叉信号）
  4. 最近季度财务指标
  5. 资金流向概况
"""

import os
import sys
from datetime import datetime, timedelta

import pandas as pd

# ============================================================
# 1. 初始化数据源
# ============================================================
TUSHARE_AVAILABLE = False
pro = None

try:
    # 尝试从项目 .env 加载 Token
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
    from src.config import setup_env, get_config
    setup_env()
    config = get_config()
    token = config.tushare_token
except Exception:
    token = os.getenv('TUSHARE_TOKEN', '')

if token:
    try:
        import tushare as ts
        ts.set_token(token)
        pro = ts.pro_api()
        TUSHARE_AVAILABLE = True
        print(f"[INFO] Tushare Pro 已连接 (Token: {token[:8]}***)")
    except Exception as e:
        print(f"[WARN] Tushare 连接失败: {e}")
else:
    print("[INFO] 未配置 TUSHARE_TOKEN，将使用 akshare 作为备选数据源")

# 确保 akshare 可用
import akshare as ak


# ============================================================
# 2. 获取股票代码（命令行参数或默认）
# ============================================================
target_code = sys.argv[1] if len(sys.argv) > 1 else '000001'
# 转换为 tushare 格式
if '.' not in target_code:
    if target_code.startswith('6'):
        ts_code = f'{target_code}.SH'
    else:
        ts_code = f'{target_code}.SZ'
else:
    ts_code = target_code

print(f"\n{'='*55}")
print(f"  Tushare 综合应用演示 — {ts_code}")
print(f"{'='*55}\n")


# ============================================================
# 3. 股票基本信息
# ============================================================
print("[1/5] 获取股票基本信息...")

if TUSHARE_AVAILABLE:
    try:
        basic = pro.stock_basic(ts_code=ts_code, fields='ts_code,name,area,industry,list_date')
        if len(basic) > 0:
            info = basic.iloc[0]
            print(f"  代码:     {info['ts_code']}")
            print(f"  名称:     {info['name']}")
            print(f"  地区:     {info['area']}")
            print(f"  行业:     {info['industry']}")
            print(f"  上市日期: {info['list_date']}")
        else:
            print(f"  Tushare 未找到 {ts_code} 的基本信息")
    except Exception as e:
        print(f"  Tushare 查询失败: {e}")
else:
    # akshare fallback
    try:
        df = ak.stock_profile_cninfo(symbol=target_code)
        if len(df) > 0:
            row = df.iloc[0]
            print(f"  公司名称: {row.get('公司名称', 'N/A')}")
            print(f"  A股简称:  {row.get('A股简称', 'N/A')}")
            print(f"  所属行业: {row.get('所属行业', 'N/A')}")
            print(f"  上市日期: {row.get('上市日期', 'N/A')}")
            print(f"  (数据来源: akshare/巨潮资讯网)")
    except Exception as e:
        print(f"  akshare 查询失败: {e}")


# ============================================================
# 4. 日线行情 + 均线分析
# ============================================================
print("\n[2/5] 获取最近 60 个交易日行情...")

end_date = datetime.now().strftime('%Y%m%d')
start_date = (datetime.now() - timedelta(days=120)).strftime('%Y%m%d')

daily = None
if TUSHARE_AVAILABLE:
    try:
        daily = pro.daily(ts_code=ts_code, start_date=start_date, end_date=end_date)
        daily = daily.sort_values('trade_date').reset_index(drop=True)
        print(f"  Tushare: 获取到 {len(daily)} 条日线数据")
    except Exception as e:
        print(f"  Tushare 日线查询失败: {e}")

if daily is None:
    # 尝试 efinance (东方财富 API，不走 push2)
    try:
        import efinance as ef
        raw = ef.stock.get_quote_history(target_code)
        if raw is not None and len(raw) > 0:
            daily = raw.rename(columns={
                '日期': 'trade_date', '开盘': 'open', '收盘': 'close',
                '最高': 'high', '最低': 'low', '成交量': 'vol', '成交额': 'amount',
                '涨跌幅': 'pct_chg'
            })
            daily = daily.sort_values('trade_date').reset_index(drop=True)
            print(f"  efinance: 获取到 {len(daily)} 条日线数据")
    except Exception:
        pass

if daily is None:
    # 最后尝试 yfinance
    try:
        import yfinance as yf
        if target_code.startswith('6'):
            yf_code = f'{target_code}.SS'
        else:
            yf_code = f'{target_code}.SZ'
        ticker = yf.Ticker(yf_code)
        raw = ticker.history(period='3mo')
        if len(raw) > 0:
            raw = raw.reset_index()
            raw['trade_date'] = raw['Date'].dt.strftime('%Y%m%d')
            daily = raw.rename(columns={
                'Open': 'open', 'High': 'high', 'Low': 'low',
                'Close': 'close', 'Volume': 'vol'
            })
            daily['pct_chg'] = daily['close'].pct_change() * 100
            print(f"  yfinance: 获取到 {len(daily)} 条日线数据")
    except Exception as e:
        print(f"  所有日线数据源均失败: {e}")

if daily is not None and len(daily) > 0:
    # 计算均线
    daily['MA5'] = daily['close'].rolling(window=5).mean()
    daily['MA10'] = daily['close'].rolling(window=10).mean()
    daily['MA20'] = daily['close'].rolling(window=20).mean()

    # 最新一行统计
    latest = daily.iloc[-1]
    print(f"\n  最新交易日: {latest['trade_date']}")
    print(f"  收盘价:     {latest['close']:.2f}")
    print(f"  涨跌幅:     {latest.get('pct_chg', 0):.2f}%")
    print(f"  MA5:        {latest['MA5']:.2f}")
    print(f"  MA10:       {latest['MA10']:.2f}")
    print(f"  MA20:       {latest['MA20']:.2f}")

    # 均线多头/空头判断
    if pd.notna(latest['MA5']) and pd.notna(latest['MA10']) and pd.notna(latest['MA20']):
        if latest['MA5'] > latest['MA10'] > latest['MA20']:
            trend = "多头排列 (看涨)"
        elif latest['MA5'] < latest['MA10'] < latest['MA20']:
            trend = "空头排列 (看跌)"
        else:
            trend = "均线交织 (震荡)"
        print(f"  均线形态:   {trend}")

    # 最近 N 日统计
    recent = daily.tail(20)
    print(f"\n  近 20 日统计:")
    print(f"    最高价:   {recent['high'].max():.2f}")
    print(f"    最低价:   {recent['low'].min():.2f}")
    print(f"    日均成交: {recent['vol'].mean():.0f} 手")

    # 金叉/死叉信号
    daily['signal'] = 0
    # 金叉: MA5 上穿 MA20
    golden = (daily['MA5'] > daily['MA20']) & (daily['MA5'].shift(1) <= daily['MA20'].shift(1))
    # 死叉: MA5 下穿 MA20
    death = (daily['MA5'] < daily['MA20']) & (daily['MA5'].shift(1) >= daily['MA20'].shift(1))

    n_golden = golden.sum()
    n_death = death.sum()
    print(f"\n  MA5/MA20 交叉信号 (近 {len(daily)} 日):")
    print(f"    金叉信号: {n_golden} 次")
    print(f"    死叉信号: {n_death} 次")

    # 最近一次信号
    if golden.any():
        last_golden = daily[daily['trade_date'] == daily[golden]['trade_date'].max()]['trade_date'].values[0]
        print(f"    最近金叉: {last_golden}")
    if death.any():
        last_death = daily[daily['trade_date'] == daily[death]['trade_date'].max()]['trade_date'].values[0]
        print(f"    最近死叉: {last_death}")


# ============================================================
# 5. 财务指标
# ============================================================
print("\n[3/5] 获取财务指标...")

if TUSHARE_AVAILABLE:
    try:
        fina = pro.fina_indicator(ts_code=ts_code, start_date='20220101', end_date=end_date)
        if len(fina) > 0:
            fina = fina.sort_values('end_date')
            latest_fina = fina.iloc[-1]
            print(f"  报告期:     {latest_fina.get('end_date', 'N/A')}")
            print(f"  ROE:        {latest_fina.get('roe', 0):.2f}%")
            print(f"  ROA:        {latest_fina.get('roa', 0):.2f}%")
            print(f"  EPS:        {latest_fina.get('eps', 0):.4f}")
            print(f"  资产负债率: {latest_fina.get('debt_to_assets', 0):.2f}%")
            print(f"  流动比率:   {latest_fina.get('current_ratio', 0):.2f}")
            print(f"  营收增长率: {latest_fina.get('or_yoy', 0):.2f}%")
            print(f"  净利增长率: {latest_fina.get('profit_dedt', 0):.2f}%")
        else:
            print(f"  无财务数据")
    except Exception as e:
        print(f"  Tushare 财务查询失败: {e}")
else:
    print("  (需要 Tushare Token 才能获取财务指标)")
    print("  注册: https://tushare.pro")


# ============================================================
# 6. 资金流向
# ============================================================
print("\n[4/5] 获取资金流向...")

if TUSHARE_AVAILABLE:
    try:
        mf = pro.moneyflow(ts_code=ts_code, start_date=(datetime.now()-timedelta(days=30)).strftime('%Y%m%d'), end_date=end_date)
        if len(mf) > 0:
            # 汇总
            total_in = mf['buy_elg_amount'].sum() / 1e8  # 亿
            total_out = mf['sell_elg_amount'].sum() / 1e8
            net = total_in - total_out
            print(f"  近 30 日主力买入: {total_in:.2f} 亿")
            print(f"  近 30 日主力卖出: {total_out:.2f} 亿")
            print(f"  近 30 日主力净额: {net:.2f} 亿")
            direction = "流入" if net > 0 else "流出"
            print(f"  资金方向: {direction}")
        else:
            print(f"  无资金流向数据")
    except Exception as e:
        print(f"  Tushare 资金流向查询失败: {e}")
else:
    print("  (需要 Tushare Token 才能获取资金流向)")


# ============================================================
# 7. 综合研判摘要
# ============================================================
print(f"\n[5/5] {'='*55}")
print(f"  综合研判摘要 — {ts_code}")
print(f"  {'='*55}")

if daily is not None and len(daily) > 0:
    print(f"  数据来源: {'Tushare Pro' if TUSHARE_AVAILABLE else 'akshare'}")
    print(f"  数据范围: {daily['trade_date'].iloc[0]} ~ {daily['trade_date'].iloc[-1]}")
    print(f"  分析接口: stock_basic / daily / fina_indicator / moneyflow (共4类)")
    print(f"  均线状态: {trend if 'trend' in dir() else '—'}")
    print(f"  信号次数: 金叉{n_golden}次 / 死叉{n_death}次")

if not TUSHARE_AVAILABLE:
    print(f"\n  [提示] 配置 TUSHARE_TOKEN 后可获取更完整的财务和资金流向数据。")

print(f"\n{'='*55}")
print(f"  演示完成")
print(f"{'='*55}\n")
