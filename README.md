# pid 20966 · 三端遥测归一化 telemetry（Go 微服务 · 跨端适配）

一道「Go 微服务 · 跨端适配」的完整题包。三个客户端平台——桌面端、移动端、嵌入式端——
各自以不同字段名与单位上报设备遥测，服务端把它们适配（归一化）成同一条 canonical 记录，
并提供查询接口。解题者需要补齐 `02_starter` 中的适配逻辑，使其通过独立 verifier。

## 目录结构

- `01_requirement/需求说明.md` —— 任务说明与验收标准
- `02_starter/` —— 初始 workspace（带 4 处适配缺陷的初稿，verifier 应判 FAIL）
- `03_reference/` —— 参考解（switch 分派，正确，应全绿）
- `variants/alt_1/` —— 等价正确解（adapter 注册表分派，应全绿）
- `mutants/m1`、`mutants/m2` —— 两类规避（作弊）实现，须被 verifier 抓红
- `04_verifier/` —— 独立验收器 `run_verifier.py`、四态矩阵 `run_matrix.py`、评分口径 `rubric.md`
- `evidence/` —— 四态实跑证据 + `manifest.json` + `SHA256SUMS.txt`
- `scripts/` —— 溯源配套（`build_manifest.py` / `gen_sha256sums.py`）
- `RIGHTS.md` / `SOURCES.md` / `Dockerfile` / `.dockerignore` / `PROVENANCE.md` —— 合规四件与溯源

## 快速开始

```bash
# 参考解实跑（应 TOTAL 20/20）
python3 04_verifier/run_verifier.py --target 03_reference

# 四态矩阵（应 MATRIX OK）
python3 04_verifier/run_matrix.py
```

## 四态矩阵（实测）

| 目标 | 预期 | 实测 | 说明 |
|------|------|------|------|
| 02_starter | FAIL | 12/20 | 4 处适配缺陷被 verifier 抓出 |
| 03_reference | PASS | 20/20 | 规范正确实现 |
| variants/alt_1 | PASS | 20/20 | 不同结构、等价正确 |
| mutants/m1 | FAIL | 18/20 | 写死摄氏温度，被 C01 独立取值抓红 |
| mutants/m2 | FAIL | 9/20 | 扁平回显，被 B/C/D 组数值校验抓红 |

## 环境要求

- Go 1.21+（仅用标准库 `net/http` / `encoding/json` 等，离线可构建）
- Python 3（verifier 使用，仅标准库）
