# leo-constellation-audit — 低轨星座公开数字核对（garden-feasibility 15 号执行线）

> [!NOTE]
> **📌 仓库状态** · 🟢 活跃 · `Python` · 最近推送 2026-12-24 · 提交历史见 [commits](https://github.com/YIMENGLAOSHI/leo-constellation-audit/commits/main) · **research-os 方法与执行线**
> 🏠 [账户主页](https://github.com/YIMENGLAOSHI) ｜ 🗂 [全目录 garden-index](https://github.com/YIMENGLAOSHI/garden-index) ｜ 📜 [运营登记 garden-registry](https://github.com/YIMENGLAOSHI/garden-registry)

「万星计划」总量对账器 + 星座数字台账审计。零第三方依赖（Python 3.8+）。
本赛道审计价值 > 开发价值，只做核数不做开发。

## 一键复现

```
python tools/constellation_audit.py     # J1-J4
python -m unittest discover tests       # 11 tests
```

## 核心结论（docs/RESULTS.md）

- **「万星计划」= 3.8 万颗**（千帆 1.5 万 + GW 1.3 万 + 鸿鹄 1 万，逐条挂来源）。
  「4 万+」口径 RECONCILED（+5.3%）可引用；**「5.3 万」口径 UNRECONCILED
  （+39.5%），不得引用**。
- Starlink「2026 年中 >1000 万用户」待核（现有 600 万/1000 万两来源时点差 11 月）。
- 中国低轨单次发射成本：公开域未找到（E0 排除）。

## 目录

- `tools/constellation_audit.py` — 核对器（总量对账 + 冲突检测 + E0 排除）
- `ledger/constellations.csv` — 16 条数字（含合成冲突/负对照）
- `external/` — C-LEO2 外协五件套（Space Track 原始核数，EXTERNAL_NOT_RUN）
- `tests/` — 11 项 unittest
