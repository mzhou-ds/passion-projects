#!/usr/bin/env python3
"""Step 1: download the PhysioNet Fantasia database (40 records).

Each record is ~7 MB (.dat) plus a small .ecg beat-annotation file and a
.hea header. Total ~292 MB. Uses a fresh curl per file: the egress proxy
drops keep-alive connections under sustained polling (see repo AGENTS.md
lessons), so no session reuse and generous retries.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(os.path.dirname(HERE), "data", "raw")
os.makedirs(RAW, exist_ok=True)

BASE = "https://physionet.org/files/fantasia/1.0.0"
SUBJECTS = [f"{p}{i:02d}" for p in ("f1y", "f1o", "f2y", "f2o") for i in range(1, 11)]

failed = []
for rec in SUBJECTS:
    for ext in ("hea", "dat", "ecg"):
        path = os.path.join(RAW, f"{rec}.{ext}")
        if os.path.exists(path) and os.path.getsize(path) > 0:
            continue
        cmd = ["curl", "-sL", "--retry", "5", "--retry-delay", "5",
               "--retry-all-errors", "-o", path, f"{BASE}/{rec}.{ext}"]
        r = subprocess.run(cmd)
        if r.returncode != 0 or os.path.getsize(path) == 0:
            failed.append(f"{rec}.{ext}")
    print(f"{rec} done", flush=True)

if failed:
    print("FAILED:", failed, file=sys.stderr)
    sys.exit(1)
print(f"All 40 records downloaded to {RAW}")
