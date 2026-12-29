# 协议引用（PROTOCOLS）

本仓是 `frontier-watch` 协议体系的**被审计方**，不是协议定义方。协议正文与版本历史在
[frontier-watch](https://github.com/YIMENGLAOSHI/frontier-watch)，本文件只做两件事：声明本仓适用哪些协议、声明本仓对外数字在哪里。

## 1. 适用协议

| 协议 | 名称 | 对本仓的约束力 |
|---|---|---|
| [REPRO-004](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/40-repro-audit.md) | 复现双门 | **强制**。任何"复现/重现"结论须 `reproduced = numeric_match AND execution_audit_passed`；只对数字不对执行，记 `numeric_only`，不得称复现 |
| [STAT-006](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/60-stat-integrity.md) | 统计完整性 | **强制**。多指标对比须报校正方法（Bonferroni/Holm/FDR）；阴性结论须给 MDE；合并结果须报 `I²`；置信度须报 ECE 与分箱 |
| [EVAL-005](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/50-agent-eval.md) | Agent 评估 | **条件强制**。本仓若使用 LLM/Agent 做抽取、判定、评级，须同时报 `pass@k` 与 `pass^k` 及 95% CI |
| [FA-001](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/10-formal-acceptance.md) | 形式化接受 | **条件强制**。本仓若出现形式化验证/机器证明宣称，须给三证与 `trust_anchor` |
| [DATA-003](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/30-synthetic-data-admission.md) | 合成数据准入 | **条件强制**。本仓若引入合成数据，须过六件套准入，禁止未声明用途的合成样本混入评测 |
| [SIM-002](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/20-residual-attribution.md) | 残差三分解 | **条件强制**。本仓若做仿真/外推，须把误差拆为模型形式、参数、状态漂移三层 |

「条件强制」= 触发即强制，未触发须在 `protocols/claims.json` 里显式写 `not_applicable` 及理由；不写视为未声明。

## 2. 对外数字的声明入口

本仓所有对外宣称的量化结论登记在 [protocols/claims.json](protocols/claims.json)。未登记的数字按描述性信息处理，不构成结论。

字段定义见 [docs/90-unified-ci.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/90-unified-ci.md)。

## 3. CI 门禁

`.github/workflows/protocols.yml` 在每次 push / PR 时调用 `frontier-watch/tools/protocol_check.py`
校验声明文件。退出码 0 通过、1 有警告、2 存在 unsupported。

本地复现：

```bash
python .frontier-watch/tools/protocol_check.py --claims protocols/claims.json --docs .
```

## 4. 反面证据

本仓若产出了被推翻的宣称，须同时登记到 [counter-evidence](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/70-counter-evidence.md) 的格式中：具体数字、可追溯来源、明确失效机制。三者缺一不入库。

## 5. 本仓专属条款

本节三条约束全部针对同一类量：星座在轨规模。本仓 3 条 claim 是同一指标的三个口径（申报 38000、媒体 40000、媒体 53000），因此通用条款里「给出数值与来源」不足以防止误用，必须再规定口径与偏差如何绑定。

**5.1 规模数字必须带口径与基准。** 每个规模数字须在 `derivation` 写明它是申报值、媒体值还是实测值，以及基准值是什么。`wanxing-total-38k`（38000，申报）与 `media-40k`（40000，媒体）是两个不同口径，不是同一数字的两个版本。缺少基准的数字不得登记。

**5.2 媒体口径必须报相对偏差，偏差与引用资格绑定。** `media-40k` 相对申报值偏差 5.3%（≤10%），`media-53k` 偏差 39.5%（>10%，`can_be_quoted=false`）。本仓收严为：媒体口径条目必须在 `derivation` 写出偏差计算式；偏差 >10% 一律 `can_be_quoted=false`。该阈值如需变更，先改本节、再改台账，不得只改台账。

**5.3 不同口径之间不得互相换算。** 38000 与 53000 的差不能推出「在轨规模差 15000」，因为两者基准不同、统计时点不同。本仓禁止从两个不同口径的规模数字推导演生量；需要衍生量时须先取得同一基准下的两个观测。

**5.4 不可引用不等于来源失真。** 上述媒体口径不可引用，指的是不可作为本仓结论引用，不等于该报道本身有错。误用与他错要分开记录。
