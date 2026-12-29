# 运行日志（RUN_LOG）

本包在 Hermes no4 会话（2026-12-29）实跑生成，命令与结果如下，均可复现。

## 1. 构建验证

```bash
cd ~/work/b5/won/20966/pkg
for d in 02_starter variants/alt_1 mutants/m1 mutants/m2 03_reference; do
  (cd "$d" && go build ./...)
done
```

结果：5 个模块全部 BUILD_OK（rc=0），仅用 Go 标准库。

## 2. 参考解实跑

```bash
python3 04_verifier/run_verifier.py --target 03_reference
```

结果：`TOTAL 20/20`，退出码 0。

## 3. 四态矩阵

```bash
python3 04_verifier/run_matrix.py
```

结果：

```text
02_starter  expect=FAIL  got=FAIL  12/20  OK
03_reference  expect=PASS  got=PASS  20/20  OK
alt_1  expect=PASS  got=PASS  20/20  OK
m1  expect=FAIL  got=FAIL  18/20  OK
m2  expect=FAIL  got=FAIL  9/20  OK
MATRIX OK
```

## 4. 证据落盘

```bash
python3 04_verifier/run_verifier.py --target 02_starter > evidence/verifier_02_starter.txt
python3 04_verifier/run_verifier.py --target 03_reference > evidence/verifier_03_reference.txt
python3 04_verifier/run_verifier.py --target variants/alt_1 > evidence/verifier_alt_1.txt
python3 04_verifier/run_verifier.py --target mutants/m1 > evidence/verifier_m1.txt
python3 04_verifier/run_verifier.py --target mutants/m2 > evidence/verifier_m2.txt
python3 04_verifier/run_matrix.py --out evidence/mutant_matrix.txt
```

## 5. 环境

- Go 1.26.8（本机实测），模块声明 go 1.21。
- Python 3.x（verifier，仅标准库）。
- Docker：本机无 docker daemon，Dockerfile 未实跑镜像构建；其内容为 Go 构建 +
  运行 verifier 的标准写法，可在任意带 docker 的机器复现。
