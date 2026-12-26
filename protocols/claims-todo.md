# claims 待登记清单（自动扫描，非结论）

本文件由 `frontier-watch/tools/claim_scan.py` 扫描本仓 Markdown 生成。
**它不是结论，也不判定真伪**——只是把带数字的表述摆出来，让作者决定哪些要登记。

## 为什么要有这一步

`protocols/claims.json` 为空时，CI 门禁必然通过。这意味着**接入不等于受约束**：
真正的约束从第一条 claim 登记开始。本清单是那个起点。

规则：**未登记进 `claims.json` 的量化表述，对外不构成结论。**

## 扫描结果

本仓共扫描 6 个 Markdown 文件，命中 5 条量化表述候选。

| 位置 | 建议 kind | 信号 | 摘录 |
|---|---|---|---|
| `README.md:20` | stat_test | pct | 「4 万+」口径 RECONCILED（+5.3%）可引用；**「5.3 万」口径 UNRECONCILED |
| `README.md:21` | stat_test | pct | （+39.5%），不得引用**。 |
| `docs/RESULTS.md:18` | stat_test | pct | - 媒体口径「4 万+」→ **RECONCILED**（偏差 +5.3%，在 10% 阈内，可引用）； |
| `docs/RESULTS.md:19` | stat_test | pct | - 媒体口径「5.3 万」（3 万 + 1.3 万 + 1 万）→ **UNRECONCILED**（偏差 +39.5%）。 |
| `external/PREREGISTRATION.md:14` | stat_test | pct | \| E-J1 \| 台账数字 vs 发射追踪原始数偏差 \| ≤2% 复核通过；>2% 更新台账（append-only） \| |


## 怎么处理每一条

三种处置，选一种写进 `protocols/claims.json`：

| 处置 | 含义 | 示例 |
|---|---|---|
| 登记为 claim | 这是对外结论，需满足协议字段 | `{"id": "...", "kind": "stat_test", "evidence": "docs/RESULTS.md", ...}` |
| 标 `kind: general` | 是描述性数字，不构成结论 | 阈值、预算、参数设定 |
| 从文档删除 | 既不是结论又不该保留 | 无来源的漂亮数字 |

字段要求见 [docs/90-unified-ci.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/90-unified-ci.md)，
阈值依据见 [docs/91-field-calibration.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/91-field-calibration.md)。

## 建议 kind 的局限

自动给出的 `agent_eval` / `stat_test` 只是按上下文词猜的：

- 猜成 `agent_eval` 但本仓没有 k 次重复试验 → 应改 `stat_test` 或 `general`
- 猜成 `stat_test` 但其实是预注册阈值 → 应改 `general`

## 扫描器的已知漏报与误报

- **漏**：中文数字（"三倍""一半"）、区间表述（"60 到 80"）、表格跨行的数值
- **误**：预注册判据表里的阈值、预算表里的金额、审计判据（如 `≥20%` 是判据不是结果）

清单里出现不等于有问题；清单里不出现也不等于没问题。

## 当前状态（v0.4.2 更新）

5 条候选中的 **3 条已登记**进 `protocols/claims.json`，全部逐字取自 `docs/RESULTS.md` 第 16–20 行：

| claim | 值 | 判决 | 可引用 |
|---|---|---|---|
| `wanxing-total-38k` | 38000 颗 | 分项求和（derivation） | 是 |
| `media-40k` | 40000 颗 | 偏差 5.3% ≤ 10% 阈 | 是 |
| `media-53k` | 53000 颗 | 偏差 39.5%，「3 万」无官方分项 | **否** |

`external/PREREGISTRATION.md:14` 的「偏差 ≤2% 复核通过」是**判据不是结果**，不登记为 claim。

登记后门禁 exit 1，三条均 `SUPPORTED_WITH_WARNINGS`，唯一警告是 `source_date missing`——文档确实没写这些数字何时成立。该警告保留，不消除：消除它的正确方式是补日期，不是改规则。

