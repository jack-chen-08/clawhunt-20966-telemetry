#!/usr/bin/env python3
"""Independent verifier for the telemetry cross-platform normalization service.

Design note: this verifier is written against the *behaviour* of the HTTP API,
not against the reference implementation's internals. It builds the Go service
under --target, boots it on a free loopback port, drives it over HTTP and checks
the canonical-record adaptation rules end to end. Exit status is 0 iff every
assertion passes. Output is TAP plus a "TOTAL P/T" summary line.

The input values are chosen independently of the reference solution so that a
submission that hard-codes the expected answer for one specific input is still
caught (see C01, which feeds a different Fahrenheit value than C04).
"""
import argparse
import http.client
import json
import os
import socket
import subprocess
import sys
import tempfile
import time

TOL = 0.01
TS = 1730000000


def close(a, b):
    return abs(a - b) <= TOL


class Client:
    def __init__(self, port):
        self.port = port

    def req(self, method, path, body=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        headers = {}
        data = None
        if body is not None:
            data = json.dumps(body)
            headers["Content-Type"] = "application/json"
        conn.request(method, path, body=data, headers=headers)
        resp = conn.getresponse()
        raw = resp.read().decode()
        conn.close()
        try:
            parsed = json.loads(raw) if raw else None
        except json.JSONDecodeError:
            parsed = raw
        return resp.status, parsed


def ingest(c, payload):
    return c.req("POST", "/v1/ingest", body=payload)


def find_free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def build(target, bindir):
    subprocess.run(
        ["go", "build", "-o", os.path.join(bindir, "server"), "./cmd/api"],
        cwd=target, check=True, capture_output=True, text=True,
    )


def build_tests(c):
    def a01():
        st, body = c.req("GET", "/healthz")
        assert st == 200, "healthz status %s" % st
        assert body == "ok", "healthz body %r" % body

    def a02():
        st, body = c.req("GET", "/v1/devices")
        assert st == 200, "list status %s" % st
        assert body == [], "initial list not empty: %r" % body

    def b01():
        st, r = ingest(c, {"platform": "desktop", "id": "d1", "temp": 62.5,
                           "res": "1920x1080", "net": "ethernet", "ts": TS})
        assert st == 201, "status %s" % st
        assert close(r["cpu_temp_c"], 62.5), "cpu_temp_c %r" % r.get("cpu_temp_c")

    def b02():
        st, r = ingest(c, {"platform": "desktop", "id": "d1", "temp": 62.5,
                           "res": "1920x1080", "net": "ethernet", "ts": TS})
        assert st == 201, "status %s" % st
        assert r["screen_w"] == 1920 and r["screen_h"] == 1080, \
            "screen %sx%s" % (r.get("screen_w"), r.get("screen_h"))

    def b03():
        st, r = ingest(c, {"platform": "desktop", "id": "d1", "temp": 62.5,
                           "res": "1920x1080", "net": "ethernet", "ts": TS})
        assert r["network"] == "ethernet", "network %r" % r.get("network")

    def b04():
        st, r = ingest(c, {"platform": "desktop", "id": "d1", "temp": 62.5,
                           "res": "1920x1080", "net": "ethernet", "ts": TS})
        assert r["battery_pct"] == 0, "battery %r" % r.get("battery_pct")

    def c01():
        st, r = ingest(c, {"platform": "mobile", "id": "m1", "tempF": 68,
                           "batt": 0.78, "res": "1170x2532", "ts": TS})
        assert st == 201, "status %s" % st
        assert close(r["cpu_temp_c"], 20.0), \
            "cpu_temp_c %r (expect 20.0)" % r.get("cpu_temp_c")

    def c02():
        st, r = ingest(c, {"platform": "mobile", "id": "m1", "tempF": 68,
                           "batt": 0.78, "res": "1170x2532", "ts": TS})
        assert r["battery_pct"] == 78, "battery %r" % r.get("battery_pct")

    def c03():
        st, r = ingest(c, {"platform": "mobile", "id": "m1", "tempF": 68,
                           "batt": 0.78, "res": "1170x2532", "ts": TS})
        assert r["screen_w"] == 1170 and r["screen_h"] == 2532, \
            "screen %sx%s" % (r.get("screen_w"), r.get("screen_h"))

    def c04():
        st, r = ingest(c, {"platform": "mobile", "id": "m2", "tempF": 144.5,
                           "batt": 0.505, "res": "1170x2532", "ts": TS})
        assert st == 201, "status %s" % st
        assert close(r["cpu_temp_c"], 62.5), "cpu_temp_c %r" % r.get("cpu_temp_c")
        assert r["battery_pct"] == 51, "battery %r (expect 51)" % r.get("battery_pct")

    def d01():
        st, r = ingest(c, {"platform": "embedded", "id": "e1", "tempK": 335.65,
                           "adc": 1024, "ts": TS})
        assert st == 201, "status %s" % st
        assert close(r["cpu_temp_c"], 62.5), "cpu_temp_c %r" % r.get("cpu_temp_c")

    def d02():
        st, r = ingest(c, {"platform": "embedded", "id": "e1", "tempK": 335.65,
                           "adc": 1024, "ts": TS})
        assert r["battery_pct"] == 0, "battery %r" % r.get("battery_pct")
        assert r["screen_w"] == 0 and r["screen_h"] == 0, \
            "screen %sx%s" % (r.get("screen_w"), r.get("screen_h"))

    def d03():
        st, r = ingest(c, {"platform": "embedded", "id": "e1", "tempK": 335.65,
                           "adc": 1024, "ts": TS})
        assert "adc" not in r, "adc leaked into canonical: %r" % r

    def e01():
        st, r = c.req("GET", "/v1/devices/m1")
        assert st == 200, "status %s" % st
        assert close(r["cpu_temp_c"], 20.0), "roundtrip cpu_temp_c %r" % r.get("cpu_temp_c")

    def e02():
        st, r = c.req("GET", "/v1/devices")
        ids = [x["device_id"] for x in r]
        assert ids == sorted(ids), "not sorted: %r" % ids
        for want in ("d1", "e1", "m1", "m2"):
            assert want in ids, "missing %s in %r" % (want, ids)

    def e03():
        st, _ = c.req("GET", "/v1/devices/nope")
        assert st == 404, "status %s" % st

    def f01():
        st, _ = ingest(c, {"platform": "watch", "id": "w1", "ts": TS})
        assert st == 400, "status %s" % st

    def f02():
        st, _ = ingest(c, {"platform": "desktop", "id": "d2", "temp": 62.5,
                           "res": "abc", "net": "ethernet", "ts": TS})
        assert st == 400, "status %s" % st

    def f03():
        st, _ = ingest(c, {"platform": "mobile", "id": "m3", "tempF": 68,
                           "batt": 1.5, "res": "1170x2532", "ts": TS})
        assert st == 400, "status %s" % st

    def f04():
        conn = http.client.HTTPConnection("127.0.0.1", c.port, timeout=5)
        conn.request("POST", "/v1/ingest", body="{not json",
                     headers={"Content-Type": "application/json"})
        resp = conn.getresponse()
        resp.read()
        conn.close()
        assert resp.status == 400, "status %s" % resp.status

    return [
        ("A01 healthz 200", a01),
        ("A02 initial list empty", a02),
        ("B01 desktop temp stays celsius", b01),
        ("B02 desktop resolution parsed", b02),
        ("B03 desktop network kept", b03),
        ("B04 desktop battery absent", b04),
        ("C01 mobile fahrenheit to celsius", c01),
        ("C02 mobile battery ratio to percent", c02),
        ("C03 mobile resolution parsed", c03),
        ("C04 mobile temp and battery rounding", c04),
        ("D01 embedded kelvin to celsius", d01),
        ("D02 embedded no battery nor screen", d02),
        ("D03 embedded adc not leaked", d03),
        ("E01 device roundtrip", e01),
        ("E02 list sorted and complete", e02),
        ("E03 unknown device 404", e03),
        ("F01 unknown platform 400", f01),
        ("F02 malformed resolution 400", f02),
        ("F03 battery out of range 400", f03),
        ("F04 malformed json 400", f04),
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True, help="Go module directory (contains go.mod)")
    ap.add_argument("--json", default=None, help="write machine-readable rows here")
    args = ap.parse_args()

    target = os.path.abspath(args.target)
    tmp = tempfile.mkdtemp(prefix="telver_")
    try:
        build(target, tmp)
    except subprocess.CalledProcessError as e:
        print("BUILD FAILED: %s" % (e.stderr or e))
        print("TOTAL 0/0")
        if args.json:
            with open(args.json, "w") as f:
                json.dump({"rows": []}, f)
        sys.exit(2)

    port = find_free_port()
    proc = subprocess.Popen(
        [os.path.join(tmp, "server"), "-port", str(port)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    c = Client(port)
    try:
        for _ in range(100):
            try:
                st, _ = c.req("GET", "/healthz")
                if st == 200:
                    break
            except Exception:
                pass
            time.sleep(0.05)

        results = []
        for name, fn in build_tests(c):
            try:
                fn()
                results.append((name, True, ""))
            except AssertionError as e:
                results.append((name, False, str(e)))
            except Exception as e:  # noqa: BLE001
                results.append((name, False, "error: %s" % e))

        passed = sum(1 for _, ok, _ in results if ok)
        total = len(results)
        for i, (name, ok, note) in enumerate(results, 1):
            if ok:
                print("ok %d - %s" % (i, name))
            else:
                print("not ok %d - %s # %s" % (i, name, note))
        print("TOTAL %d/%d" % (passed, total))

        if args.json:
            rows = [{"label": name, "ok": ok, "note": note}
                    for name, ok, note in results]
            with open(args.json, "w") as f:
                json.dump({"rows": rows}, f, ensure_ascii=False, indent=2)

        sys.exit(0 if passed == total else 1)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:  # noqa: BLE001
            proc.kill()


if __name__ == "__main__":
    main()
