# 素材来源说明（SOURCES）

## 一、逐条来源对照

| 验收标准 | 素材来源 | 位置 |
|----------|----------|------|
| 1 任务说明、初始 workspace、参考解、verifier 齐全 | 本单原创：任务说明见 `01_requirement/需求说明.md`；初始 workspace 为 `02_starter/`；参考解为 `03_reference/`；verifier 为 `04_verifier/` | 全包 |
| 2 环境能独立启动并稳定复现 | 原创 Go 服务，仅依赖标准库，`go build` 离线可复现；启动与复现步骤见 `README.md`、`RUN_LOG.md` | `README.md` |
| 3 verifier 独立设计复核，覆盖功能与回归，含正确性 | 原创 verifier `04_verifier/run_verifier.py`，20 条断言覆盖 A-F 六组（功能+回归+边界），评分口径见 `04_verifier/rubric.md` | `04_verifier/` |
| 4 不完整实现与规避测试不通过，不同正确实现均通过 | 四态矩阵实测：starter 12/20 失败、reference 与 alt_1 各 20/20 通过、m1 与 m2 各被抓红；证据见 `evidence/mutant_matrix.txt` | `evidence/` |
| 5 附来源与授权说明 | `RIGHTS.md`、`SOURCES.md`、`05_license/` | 根目录 |

## 二、第三方组件

| 组件 | 许可证 | 用途 |
|------|--------|------|
| Go 标准库（net/http、encoding/json、math、strconv、strings、sort、sync 等） | BSD-3-Clause（Go 官方发行） | 服务实现，仅调用公开 API |

无其它第三方依赖（`go.mod` 无 require 项），无开源/购买素材需要附版权页。

## 三、素材性质

全部素材（代码、文档、verifier、证据）均为本单原创合成，来源单一、可追溯、无外部未授权内容。
