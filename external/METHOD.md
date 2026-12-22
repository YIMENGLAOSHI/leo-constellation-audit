# 外协方法 — C-LEO2

1. **取数**：Space Track（space-track.org）按 NORAD 目录筛星座；
   官方发射直播的入轨清单截图/PDF 存档。
2. **双取数**：两名独立提取者各导一遍（E-J3）。
3. **对账**：`analyze_leo_external.py` 比对台账（E-J1），逐条核官方文档出处（E-J2）。
4. **溯源**：原始导出文件 SHA256 登记进 data_template.csv。
