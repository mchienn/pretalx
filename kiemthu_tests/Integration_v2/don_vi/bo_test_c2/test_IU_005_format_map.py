"""IU-005 (format_map) — Bộ test Hộp trắng (C2), thiết kế từ cfg.txt (8 nhánh).

Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

import pytest
from django.core.exceptions import SuspiciousOperation

from pretalx.common.text.formatting import MODE_HTML, FormattedString, SafeFormatter, format_map


def test_c2_p1_formatted_string():
    """L158→L159 (Đúng) | format_map(FormattedString("a"), {}) | Ném SuspiciousOperation"""
    with pytest.raises(SuspiciousOperation):
        format_map(FormattedString("a"), {})


def test_c2_p2_non_str_mapping():
    """L158→L162 (Sai); L162→L163 (Đúng); L164→L171 (Sai) | format_map(42, {}) | "42\""""
    assert format_map(42, {}) == "42"


def test_c2_p3_safeformatter_wrong_formatter():
    """L162→L164 (Sai); L164→L165 (Đúng); L165→L166 (Đúng) | format_map("x", SafeFormatter({}), formatter=Sub) | Ném TypeError"""

    class Sub(SafeFormatter):
        pass

    with pytest.raises(TypeError):
        format_map("x", SafeFormatter({}), formatter=Sub)


def test_c2_p4_safeformatter_ok():
    """L164→L165 (Đúng); L165→L169 (Sai) | format_map("{a}", SafeFormatter({"a": "<i>"}), mode=MODE_HTML) | "&lt;i&gt;\""""
    assert format_map("{a}", SafeFormatter({"a": "<i>"}), mode=MODE_HTML) == "&lt;i&gt;"
