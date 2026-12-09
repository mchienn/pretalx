"""CFG of a unit for step I3, with one documented exception to the v2 rule.

v2 builds the CFG and measures C2 with the coverage settings of pretalx
(pyproject.toml). Those settings exclude every line matching ``noqa``. When the
``def`` statement of a unit carries a ``noqa`` comment, coverage.py excludes the
whole function, so it has no branch to measure (IU-021 ``create_connection``).

For such a unit only, the CFG and the measurement use
``kiemthu_tests/Integration_v2/coverage_khong_loai_noqa.toml``: the same settings
without the ``noqa`` rule. Every other unit keeps the pretalx settings.
"""

from __future__ import annotations

import sys
from pathlib import Path

import coverage
from coverage.misc import join_regex

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "whitebox"))

import wb_cfg  # noqa: E402

ALT_CONFIG = ROOT / "kiemthu_tests" / "Integration_v2" / "coverage_khong_loai_noqa.toml"


def whole_function_excluded(unit) -> bool:
    parser = wb_cfg.coverage_parser(unit.path)
    return unit.def_line in parser.excluded


def _alt_config():
    cov = coverage.Coverage(config_file=str(ALT_CONFIG))
    return join_regex(cov.config.exclude_list), join_regex(cov.config.partial_list)


def build(unit) -> tuple[dict, object, bool]:
    """Return (cfg, coverage parser, uses_alt_config)."""
    if not whole_function_excluded(unit):
        return wb_cfg.build(unit), wb_cfg.coverage_parser(unit.path), False
    original = wb_cfg.coverage_config
    wb_cfg.coverage_parser.cache_clear()
    wb_cfg.coverage_config = _alt_config
    try:
        cfg = wb_cfg.build(unit)
        parser = wb_cfg.coverage_parser(unit.path)
    finally:
        wb_cfg.coverage_config = original
        wb_cfg.coverage_parser.cache_clear()
    return cfg, parser, True
