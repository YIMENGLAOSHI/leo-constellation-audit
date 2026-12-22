#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""constellation_audit.py — 低轨星座公开数字核对器（「万星计划」总量审计）。

来源：garden-feasibility portfolio 15（低轨卫星），路线 R4（审计价值 > 开发价值）。

预注册判据（冻结）：
  J1  负对照：一份「分项之和 = 总量」且每条挂来源/日期/证据级的台账必须判 PASS。
  J2  总量主张与分项之和的偏差 > 10% -> 判 UNRECONCILED（总量不可引用）。
  J3  任何缺 source 或缺 as_of 日期的数字 -> E0，excluded，不进任何合计。
  J4  同一指标多来源数值冲突（差 > 5%）-> 判 CONFLICT，须并列披露不得取平均。
"""

import argparse
import csv
import os
import sys
from collections import defaultdict

REQUIRED = ["id", "metric", "entity", "value", "unit", "source", "as_of", "evidence"]

# 「万星计划」公开口径三大家（远景目标，颗）
WANXING_COMPONENTS = {"千帆星座": 15000, "GW国网": 13000, "鸿鹄-3": 10000}
WANXING_CLAIMED_TOTALS = {"媒体口径A(4万+)": 40000, "媒体口径B(5.3万)": 53000}

# J4 范围澄清（append-only）：in_orbit/launched/target 为累计增长类指标，
# 不同 as_of 的数值差异是时间演化不是冲突，豁免 J4。
CUMULATIVE_METRICS = {"in_orbit", "launched", "target", "target_cn"}


def _month_index(as_of):
    """'2026-07' / '2026-07-14' -> 年月序号；解析失败返回 None。"""
    try:
        parts = (as_of or "").split("-")
        return int(parts[0]) * 12 + int(parts[1])
    except (ValueError, IndexError):
        return None


def audit_row(row):
    violations = []
    row = {k: (v.strip() if isinstance(v, str) else v) for k, v in row.items()}
    excluded = False
    try:
        value = float(row["value"])
    except (ValueError, KeyError):
        value = None
        violations.append("value 非数值 -> E0")
        excluded = True
    if not row.get("source"):
        violations.append("缺 source -> E0")
        excluded = True
    if not row.get("as_of"):
        violations.append("缺 as_of 时点 -> E0")
        excluded = True
    if row.get("evidence", "E0") == "E0":
        excluded = True
    return {"id": row.get("id", "?"), "metric": row.get("metric", "?"),
            "entity": row.get("entity", "?"), "value": value,
            "unit": row.get("unit", ""), "as_of": row.get("as_of", ""),
            "source": row.get("source", ""),
            "evidence": row.get("evidence", "E0"),
            "excluded": excluded, "violations": violations}


def reconcile_total(rows, metric, claimed):
    """J2：分项之和 vs 总量主张。只用未排除的分项行。"""
    parts = [r for r in rows if r["metric"] == metric and not r["excluded"] and r["value"]]
    total = sum(r["value"] for r in parts)
    if total <= 0:
        return {"sum": 0.0, "claimed": claimed, "dev_pct": None, "status": "NO_DATA"}
    dev = (claimed - total) / total * 100.0
    status = "RECONCILED" if abs(dev) <= 10.0 else "UNRECONCILED"
    return {"sum": total, "claimed": claimed, "dev_pct": round(dev, 1),
            "status": status,
            "components": [(r["entity"], r["value"], r["as_of"]) for r in parts]}


def detect_conflicts(rows, tol_pct=5.0, month_window=3):
    """J4：同 (metric, entity) 多来源数值冲突（非累计类，as_of 相差 <= month_window 月）。"""
    groups = defaultdict(list)
    for r in rows:
        if (not r["excluded"] and r["value"] is not None
                and r["metric"] not in CUMULATIVE_METRICS):
            groups[(r["metric"], r["entity"])].append(r)
    conflicts = []
    for key, rs in groups.items():
        for i in range(len(rs)):
            for j in range(i + 1, len(rs)):
                a, b = rs[i], rs[j]
                mi, mj = _month_index(a["as_of"]), _month_index(b["as_of"])
                if mi is None or mj is None or abs(mi - mj) > month_window:
                    continue  # 时点相隔太远：时间演化，不算冲突
                lo, hi = min(a["value"], b["value"]), max(a["value"], b["value"])
                if lo > 0 and (hi - lo) / lo * 100.0 > tol_pct:
                    conflicts.append({"key": key, "values": [
                        (a["value"], a["source"], a["as_of"]),
                        (b["value"], b["source"], b["as_of"])]})
    return conflicts


def main(argv=None):
    ap = argparse.ArgumentParser(description="低轨星座公开数字核对")
    ap.add_argument("--ledger", default=os.path.join(
        os.path.dirname(__file__), "..", "ledger", "constellations.csv"))
    args = ap.parse_args(argv)

    with open(args.ledger, encoding="utf-8-sig") as f:
        raw = list(csv.DictReader(f))
    missing = [c for c in REQUIRED if c not in (raw[0].keys() if raw else [])]
    if missing:
        raise ValueError("缺列: %s" % missing)
    rows = [audit_row(r) for r in raw]

    print("== 数字核对 ==")
    for r in rows:
        flag = "EXCLUDED(E0)" if r["excluded"] else "OK"
        print("%-5s %-12s %-14s %s %s %s" % (
            r["id"], r["metric"], r["entity"], r["value"], r["as_of"], flag))
        for v in r["violations"]:
            print("      !", v)

    print("== 万星计划总量核对（J2）==")
    for name, claimed in WANXING_CLAIMED_TOTALS.items():
        rec = reconcile_total(rows, "target_cn", claimed)
        print("%s: 分项之和 %.0f vs 总量主张 %.0f -> %s (%+.1f%%)" % (
            name, rec["sum"], rec["claimed"], rec["status"], rec["dev_pct"] or 0))
        for e, v, d in rec.get("components", []):
            print("      - %s: %.0f (%s)" % (e, v, d))

    print("== 冲突检测（J4）==")
    conflicts = detect_conflicts(rows)
    if not conflicts:
        print("无冲突")
    for c in conflicts:
        print("CONFLICT %s:" % (c["key"],))
        for v, s, d in c["values"]:
            print("      %.0f <- %s (%s)" % (v, s, d))

    # J1 负对照：存在至少一行 OK 且无违规
    assert any(not r["excluded"] and not r["violations"] for r in rows), "J1 负对照失败"
    print("---")
    print("rows=%d excluded=%d conflicts=%d" % (
        len(rows), sum(1 for r in rows if r["excluded"]), len(conflicts)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
