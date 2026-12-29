# 溯源说明（PROVENANCE）

## 一、交付物身份

- pid：20966
- 题型：B5 跨端适配 · Go 微服务 · 中等（客户代发，平台托管）
- 交付形态：完整题包（任务说明 + 初始 workspace + 参考解 + verifier + 四态证据）

## 二、构建链路（本单如何从零产出）

1. 读取派发 brief（`deliver12/BRIEF12.md`）与需求全文（`deliver12/REQ_FULL_20966.md`），
   逐条对齐 5 项 acceptance_criteria。
2. 设计题域「三端遥测归一化 telemetry」：三平台（desktop / mobile / embedded）以不同
   字段名与单位上报，服务端归一化为 canonical 记录。
3. 编写参考解 `03_reference`（switch 分派），逐文件手工编写，未复制任何母版内容。
4. 从参考解派生出其余四态：`02_starter`（植入 4 处适配缺陷）、`variants/alt_1`
   （adapter 注册表等价实现）、`mutants/m1`（写死摄氏温度作弊）、`mutants/m2`
   （扁平回显作弊）。
5. 独立编写 verifier（仅面向 HTTP 行为，不读实现），并实跑生成 evidence 与矩阵。

## 三、四态派生关系

- `03_reference` 为唯一正确基准，其余四态均从它派生：
  - `02_starter`：删改 4 处适配逻辑 → 12/20（FAIL）
  - `variants/alt_1`：switch 改为 adapter 注册表，行为等价 → 20/20（PASS）
  - `mutants/m1`：mobile 摄氏温度写死 62.5 → 18/20（FAIL）
  - `mutants/m2`：Normalize 仅回显标识字段 → 9/20（FAIL）

## 四、证据清单

- `evidence/verifier_*.txt`：五态各自的 TAP 输出（真实运行，非手写）。
- `evidence/mutant_matrix.txt`：四态矩阵汇总，`MATRIX OK`。
- `evidence/manifest.json`：范围台账 + 8 项 criteria（sha256 可核）。
- `evidence/SHA256SUMS.txt`：全包文件哈希（`scripts/gen_sha256sums.py --check` 可验）。

## 五、独立复核记录

- 见 `evidence/review_scope_*.md` 与 `evidence/review_rights_*.md`（manifest 引用的两份复核说明）。
