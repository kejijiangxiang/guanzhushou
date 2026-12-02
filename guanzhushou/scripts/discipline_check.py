#!/usr/bin/env python3
"""管住手 · 7条纪律自检清单计算器

用法（示例）:
  python discipline_check.py --price 14.10 --ma20 14.99 --low60 13.32 \
      --vol-ratio 1.13 --fund-wan -451 --risk-day 无 --plan yes

  ETF 没有"主力资金"口径，用 --amount-wan 成交额替代 --fund-wan:
  python discipline_check.py --etf --price 0.985 --ma20 0.99 --low60 0.96 \
      --vol-ratio 1.1 --amount-wan 61000 --risk-day 无 --plan yes

所有价格单位为元；主力净额单位为万元（流出为负）。
缺数据的条目标 [?]——7条纪律是 AND 逻辑，缺一条都不算通过。
"""
import argparse
import sys

# 门槛阈值（与配置驱动的生产系统保持一致的默认值）
GATE = {
    "max_dev20": 0.0,        # 距MA20 ≤ 0%
    "low_band": (3.0, 8.0),  # 距60日低 3%~8%
    "max_vr": 1.2,           # 量比 ≤ 1.2
    "min_fund_wan": -500,    # 主力流出收敛 ≥ -500万
    "min_amount_wan": 5000,  # ETF成交额 ≥ 5000万
    "min_rr": 2.0,           # 盈亏比 ≥ 2.0
}
RISK_DAYS = {"黑色周四": 3, "股指交割日": 4}  # weekday编号
WEEK_CN = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]


def pct(a, b):
    return (a / b - 1) * 100 if b else None


def main():
    ap = argparse.ArgumentParser(description="7条门槛纪律检查")
    ap.add_argument("--price", type=float, help="现价")
    ap.add_argument("--ma20", type=float, help="20日均线价")
    ap.add_argument("--low60", type=float, help="60日最低价")
    ap.add_argument("--vol-ratio", type=float, help="量比")
    ap.add_argument("--fund-wan", type=float, help="当日主力净额（万元，流出为负）")
    ap.add_argument("--amount-wan", type=float, help="当日成交额（万元，ETF替代主力口径）")
    ap.add_argument("--etf", action="store_true", help="ETF模式（第4条用成交额）")
    ap.add_argument("--risk-day", default="无", help="风险日类型：黑色周四/股指交割日/无")
    ap.add_argument("--is-t1", action="store_true", help="今天是风险日的T-1")
    ap.add_argument("--weekday", default="", help="今天星期几（如 周五），用于禁建日")
    ap.add_argument("--plan", default="", help="是否已写死买入价/止损价/目标价/仓位（yes/no）")
    a = ap.parse_args()

    if not (a.price and a.ma20 and a.low60):
        print("必填：--price 现价、--ma20 20日均线、--low60 60日最低价")
        sys.exit(1)

    dev20 = pct(a.price, a.ma20)
    from_low = pct(a.price, a.low60)
    stop = max(a.price * 0.95, a.low60 * 0.98)   # 先触发者：价格下跌先碰到更高的止损线
    target = a.price * 1.10
    risk = a.price - stop
    rr = (target - a.price) / risk if risk > 0 else 0

    rows = []

    def add(name, ok, detail):
        mark = "✓ 过" if ok else "✗ 不过"
        if ok is None:
            mark = "? 缺数据"
        rows.append((name, mark, detail))

    add("1 距MA20≤0%", dev20 <= GATE["max_dev20"], "现价距MA20 %+.1f%%（自定纪律：只在均线之下）" % dev20)
    lo, hi = GATE["low_band"]
    ok2 = lo <= from_low < hi
    detail2 = "距60日低 %+.1f%%（区间 %g%%~%g%%）" % (from_low, lo, hi)
    if from_low < lo:
        detail2 += " —— 离前低太近，止损空间不足（证伪桶）"
    add("2 距60日低 3~8%", ok2, detail2)
    add("3 缩量量比≤%.1f" % GATE["max_vr"],
        (0 < a.vol_ratio <= GATE["max_vr"]) if a.vol_ratio else None,
        "量比 %s（放量的回调是出货，不是回调）" % (a.vol_ratio or "?"))
    if a.etf or (a.amount_wan and not a.fund_wan):
        add("4 成交额≥%d万(ETF)" % GATE["min_amount_wan"],
            (a.amount_wan >= GATE["min_amount_wan"]) if a.amount_wan else None,
            "成交额 %s 万（ETF流动性替代主力口径）" % (a.amount_wan or "?"))
    else:
        add("4 主力流出收敛≥%d万" % GATE["min_fund_wan"],
            (a.fund_wan >= GATE["min_fund_wan"]) if a.fund_wan is not None else None,
            "主力净额 %s 万（资金在跑=位置再好也是陷阱）" % (a.fund_wan or "?"))
    add("5 盈亏比≥%.1f" % GATE["min_rr"], rr >= GATE["min_rr"],
        "止损%.2f 目标%.2f 盈亏比 %.2f" % (stop, target, rr))

    risk_ok = True
    risk_txt = []
    if a.risk_day != "无":
        risk_ok = False
        risk_txt.append("今天是%s" % a.risk_day)
    if a.is_t1:
        risk_ok = False
        risk_txt.append("今天是风险日T-1")
    if a.weekday and a.weekday.lower() in ("周五", "friday"):
        risk_ok = False
        risk_txt.append("周五不建仓（T+1要扛48小时）")
    add("6 非风险日/非禁建日", risk_ok, "；".join(risk_txt) or "日历干净")

    plan_ok = a.plan.strip().lower() == "yes"
    add("7 买前写死计划", plan_ok if a.plan else None,
        "写死=触发价/止损价/目标价/仓位四样，写不出来就不通过自检")

    print("=" * 62)
    print("管住手 · 7条纪律自检（行为核对，非买卖建议）")
    print("=" * 62)
    passed = 0
    unknown = 0
    for name, mark, detail in rows:
        print(" [%s] %-16s %s" % (mark[0] if mark != "? 缺数据" else "?", name, detail))
        if mark == "✓ 过":
            passed += 1
        elif mark == "? 缺数据":
            unknown += 1
    print("-" * 62)
    print("结论：%d/7 条纪律自检通过，%d 条缺数据" % (passed, unknown))
    if passed == 7:
        print("✅ 自检全过（未违反自定纪律）。注意：这不构成买入建议，决策请自负。")
    else:
        print("❌ 纪律未通过。7条是AND逻辑——缺一条都不算通过，没有'差不多'。")
        print("   记住：不成交=纪律执行到位，不是错过。管住手。")


if __name__ == "__main__":
    main()
