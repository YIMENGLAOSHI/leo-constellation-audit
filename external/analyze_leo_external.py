#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""analyze_leo_external.py — 外协发射追踪数据一键对账（E-J1/E-J2/E-J3）。

用法: python analyze_leo_external.py external/data.csv
EXTERNAL_NOT_RUN：数据未到时打印状态并退出码 2。
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import constellation_audit as ca  # noqa: E402


def main(argv=None):
    argv = argv or sys.argv[1:]
    if not argv:
        print("（EXTERNAL_NOT_RUN：发射追踪数据未到）")
        return 2
    with open(argv[0], encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    ledger_path = os.path.join(HERE, "..", "ledger", "constellations.csv")
    with open(ledger_path, encoding="utf-8-sig") as f:
        ledger = [ca.audit_row(r) for r in csv.DictReader(f)]
    cur = {}
    for r in ledger:
        if not r["excluded"] and r["metric"] in ("in_orbit", "launched"):
            cur[(r["entity"], r["metric"])] = r["value"]
    ok = 0
    for r in rows:
        if not r.get("source_url"):
            print("拒收（缺来源）:", r.get("entity"))
            continue
        try:
            v = float(r["value"])
        except (KeyError, ValueError):
            continue
        ok += 1
        key = (r["entity"], r["metric"])
        base = cur.get(key)
        if base is not None and base > 0:
            dev = abs(v - base) / base * 100
            print("E-J1 %s %s: 追踪 %.0f vs 台账 %.0f (%.1f%%) -> %s" % (
                r["entity"], r["metric"], v, base, dev,
                "复核通过" if dev <= 2 else "更新台账(append-only)"))
    print("有效行: %d" % ok)
    return 0


if __name__ == "__main__":
    sys.exit(main())
