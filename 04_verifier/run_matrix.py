#!/usr/bin/env python3
"""Run the verifier against every implementation state and print the matrix.

The four-state matrix is the anti-cheat heart of the package:
  02_starter        -> expected FAIL   (scaffold with 4 planted defects)
  03_reference      -> expected PASS   (canonical correct solution)
  variants/alt_1    -> expected PASS   (different-but-correct adapter registry)
  mutants/m1        -> expected FAIL   (hard-coded celsius cheat, caught by C01)
  mutants/m2        -> expected FAIL   (flat echo cheat, caught broadly)

Exit 0 iff the observed matrix matches the expected matrix.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)

TARGETS = [
    ("02_starter", "FAIL"),
    ("03_reference", "PASS"),
    ("variants/alt_1", "PASS"),
    ("mutants/m1", "FAIL"),
    ("mutants/m2", "FAIL"),
]


def run_one(verifier, target):
    with tempfile.TemporaryDirectory() as td:
        jp = os.path.join(td, "rows.json")
        r = subprocess.run(
            ["python3", verifier, "--target", target, "--json", jp],
            capture_output=True, text=True,
        )
        passed = total = None
        rows = []
        if os.path.exists(jp):
            with open(jp) as f:
                rows = json.load(f).get("rows", [])
        for line in r.stdout.splitlines():
            if line.startswith("TOTAL "):
                try:
                    passed, total = line.split()[1].split("/")
                    passed, total = int(passed), int(total)
                except Exception:  # noqa: BLE001
                    pass
        ok = passed is not None and total is not None and passed == total
        return {
            "target": os.path.basename(target.rstrip("/")),
            "passed": passed,
            "total": total,
            "ok": ok,
            "rows": rows,
            "stderr": r.stderr.strip(),
        }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="write matrix text report here")
    args = ap.parse_args()

    verifier = os.path.join(HERE, "run_verifier.py")
    lines = []
    all_match = True
    for rel, expect in TARGETS:
        target = os.path.join(PKG, rel)
        res = run_one(verifier, target)
        got = "PASS" if res["ok"] else "FAIL"
        match = got == expect
        all_match = all_match and match
        line = "%s  expect=%s  got=%s  %d/%d  %s" % (
            res["target"], expect, got, res["passed"] or 0, res["total"] or 0,
            "OK" if match else "MISMATCH")
        lines.append(line)
        print(line)
        if not match:
            print("  -> %s" % (res["stderr"] or "(no stderr)"))

    verdict = "MATRIX OK" if all_match else "MATRIX MISMATCH"
    lines.append(verdict)
    print(verdict)

    if args.out:
        with open(args.out, "w") as f:
            f.write("\n".join(lines) + "\n")

    sys.exit(0 if all_match else 1)


if __name__ == "__main__":
    main()
