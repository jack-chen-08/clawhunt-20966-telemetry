# 范围复核记录（scope review）

- 复核人：no4
- 日期：2026-12-29
- 对象：pid 20966 交付包全部源码与文档

## 覆盖范围

| 目录 | 内容 | 复核结论 |
|------|------|----------|
| 02_starter | 初始 workspace（4 处适配缺陷） | 已实跑 12/20（预期 FAIL） |
| 03_reference | 参考解（switch 分派） | 已实跑 20/20（预期 PASS） |
| variants/alt_1 | 等价正确解（adapter 注册表） | 已实跑 20/20（预期 PASS） |
| mutants/m1、m2 | 两类规避实现 | 各被抓红（18/20、9/20） |
| 04_verifier | 独立验收器 + 矩阵 + 口径 | 20 断言，可复现 |
| evidence | 四态证据 + 台账 + 哈希清单 | 全量落盘 |

## 结论

范围与 5 项 acceptance_criteria 一一对应，无遗漏、无越界；四态矩阵实测符合「starter 失败、
reference/alt_1 通过、m1/m2 抓红」。
