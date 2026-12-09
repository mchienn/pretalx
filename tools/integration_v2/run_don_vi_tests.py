#!/usr/bin/env python3
"""Step I3c: run the unit test suites of the 42 interface units and keep the evidence.

Runs, from ``kiemthu_tests/`` with the project's ``pytest.ini``:

1. black-box suite ``Integration_v2/don_vi/bo_test_hop_den`` (no coverage);
2. C2 suite ``Integration_v2/don_vi/bo_test_c2`` with branch coverage per test
   (``--cov-context=test``), using the coverage settings of pretalx;
3. the C2 tests of the units whose whole function is excluded by those settings
   (see ``don_vi_cfg.py``), again with ``coverage_khong_loai_noqa.toml``.

Evidence (integration_v2/don_vi/minh_chung/): junit_hop_den.xml, junit_c2.xml,
junit_c2_khong_loai_noqa.xml and the console logs 01_*.txt, 02_*.txt, 03_*.txt.
Coverage data: .wb_cache/.coverage_i3_c2 and .wb_cache/.coverage_i3_c2_khong_loai_noqa
(read by build_don_vi_reports.py).
"""

from __future__ import annotations

import csv
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TESTS = ROOT / "kiemthu_tests"
DON_VI = ROOT / "integration_v2" / "don_vi"
EVIDENCE = DON_VI / "minh_chung"
CACHE = ROOT / ".wb_cache"
PY = sys.executable
COV_MAIN = CACHE / ".coverage_i3_c2"
COV_ALT = CACHE / ".coverage_i3_c2_khong_loai_noqa"


def run(args: list[str], log_name: str, env_extra: dict[str, str] | None = None) -> int:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", **(env_extra or {})}
    proc = subprocess.run(
        [PY, "-m", "pytest", "-c", "pytest.ini", "-p", "no:cacheprovider", *args],
        cwd=TESTS, env=env, capture_output=True, text=True, encoding="utf-8",
    )
    (EVIDENCE / log_name).write_text(proc.stdout + proc.stderr, encoding="utf-8")
    last = [ln for ln in proc.stdout.splitlines() if ln.strip()][-1:]
    print(f"{log_name}: {last[0] if last else '(no output)'}")
    return proc.returncode


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(exist_ok=True)
    for f in (COV_MAIN, COV_ALT):
        f.unlink(missing_ok=True)
    with (DON_VI / "danh_sach_don_vi.csv").open(encoding="utf-8", newline="") as f:
        alt_tests = [
            r["test_c2"].removeprefix("kiemthu_tests/")
            for r in csv.DictReader(f)
            if r["cau_hinh_coverage"] == "khong_loai_noqa"
        ]
    rel = lambda p: os.path.relpath(p, TESTS)  # noqa: E731

    run(
        ["Integration_v2/don_vi/bo_test_hop_den", "-q", "--no-cov",
         f"--junitxml={rel(EVIDENCE / 'junit_hop_den.xml')}"],
        "01_bo_test_hop_den.txt",
    )
    run(
        ["Integration_v2/don_vi/bo_test_c2", "-q", "--cov=pretalx", "--cov-branch",
         "--cov-context=test", "--cov-fail-under=0", "--cov-report=",
         f"--junitxml={rel(EVIDENCE / 'junit_c2.xml')}"],
        "02_bo_test_c2.txt",
        {"COVERAGE_FILE": str(COV_MAIN)},
    )
    if alt_tests:
        run(
            [*alt_tests, "-q", "--cov=pretalx", "--cov-branch", "--cov-context=test",
             "--cov-fail-under=0", "--cov-report=",
             "--cov-config=Integration_v2/coverage_khong_loai_noqa.toml",
             f"--junitxml={rel(EVIDENCE / 'junit_c2_khong_loai_noqa.xml')}"],
            "03_bo_test_c2_khong_loai_noqa.txt",
            {"COVERAGE_FILE": str(COV_ALT)},
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
