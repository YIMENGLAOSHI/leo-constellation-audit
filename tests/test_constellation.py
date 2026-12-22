#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""leo-constellation-audit 测试（零第三方依赖）。"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))

import constellation_audit as ca


class TestAuditRow(unittest.TestCase):
    def _row(self, **kw):
        base = {"id": "X", "metric": "users", "entity": "E", "value": "100",
                "unit": "人", "source": "s", "as_of": "2026-06", "evidence": "E1"}
        base.update(kw)
        return base

    def test_negative_control_j1(self):
        r = ca.audit_row(self._row())
        self.assertFalse(r["excluded"])
        self.assertEqual(r["violations"], [])

    def test_missing_source_e0_j3(self):
        r = ca.audit_row(self._row(source=""))
        self.assertTrue(r["excluded"])

    def test_missing_asof_e0_j3(self):
        r = ca.audit_row(self._row(as_of=""))
        self.assertTrue(r["excluded"])

    def test_nonnumeric_e0_j3(self):
        r = ca.audit_row(self._row(value=""))
        self.assertTrue(r["excluded"])


class TestReconcile(unittest.TestCase):
    def _mk(self, entity, value, metric="target_cn"):
        return ca.audit_row({"id": entity, "metric": metric, "entity": entity,
                             "value": str(value), "unit": "颗", "source": "s",
                             "as_of": "2026-01", "evidence": "E1"})

    def test_reconciled_within_10pct_j2(self):
        rows = [self._mk("A", 15000), self._mk("B", 13000), self._mk("C", 10000)]
        rec = ca.reconcile_total(rows, "target_cn", 40000)
        self.assertEqual(rec["status"], "RECONCILED")

    def test_unreconciled_over_10pct_j2(self):
        rows = [self._mk("A", 15000), self._mk("B", 13000), self._mk("C", 10000)]
        rec = ca.reconcile_total(rows, "target_cn", 53000)
        self.assertEqual(rec["status"], "UNRECONCILED")
        self.assertGreater(rec["dev_pct"], 30)

    def test_excluded_rows_not_summed(self):
        bad = ca.audit_row({"id": "D", "metric": "target_cn", "entity": "D",
                            "value": "99999", "unit": "颗", "source": "",
                            "as_of": "2026-01", "evidence": "E1"})
        rows = [self._mk("A", 15000), self._mk("B", 13000), self._mk("C", 10000), bad]
        rec = ca.reconcile_total(rows, "target_cn", 38000)
        self.assertEqual(rec["sum"], 38000.0)
        self.assertEqual(rec["status"], "RECONCILED")


class TestConflicts(unittest.TestCase):
    def _mk(self, value, as_of, metric="users", entity="合成"):
        return ca.audit_row({"id": "X", "metric": metric, "entity": entity,
                             "value": str(value), "unit": "人", "source": "s",
                             "as_of": as_of, "evidence": "E1"})

    def test_conflict_detected_j4(self):
        rows = [self._mk(5000000, "2026-06"), self._mk(8000000, "2026-06")]
        c = ca.detect_conflicts(rows)
        self.assertEqual(len(c), 1)

    def test_time_series_exempt_j4(self):
        """累计增长类指标（in_orbit）豁免。"""
        rows = [self._mk(100, "2026-01", metric="in_orbit"),
                self._mk(200, "2026-06", metric="in_orbit")]
        self.assertEqual(ca.detect_conflicts(rows), [])

    def test_far_apart_asof_exempt_j4(self):
        """时点相隔 > 3 月：时间演化不算冲突。"""
        rows = [self._mk(6000000, "2025-07"), self._mk(10000000, "2026-06")]
        self.assertEqual(ca.detect_conflicts(rows), [])

    def test_ledger_file(self):
        path = os.path.join(HERE, "..", "ledger", "constellations.csv")
        import csv
        with open(path, encoding="utf-8-sig") as f:
            rows = [ca.audit_row(r) for r in csv.DictReader(f)]
        self.assertTrue(any(not r["excluded"] and not r["violations"] for r in rows))
        conflicts = ca.detect_conflicts(rows)
        self.assertEqual(len(conflicts), 1)  # 合成冲突对照
        self.assertEqual(conflicts[0]["key"][1], "合成星座")


if __name__ == "__main__":
    unittest.main()
