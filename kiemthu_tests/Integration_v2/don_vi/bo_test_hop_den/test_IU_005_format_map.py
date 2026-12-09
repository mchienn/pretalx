"""IU-005 (format_map) — Bộ test Hộp đen.

Biến đầu vào: template (str / FormattedString / không phải str), context (dict / SafeFormatter),
raise_on_missing (bool), mode (MODE_PLAIN / MODE_HTML), formatter (lớp). Không biến nào có biên
số → chỉ phân hoạch. nom: template "Chào {name}", context {"name": "An"}, raise_on_missing=True,
mode=MODE_PLAIN, formatter=SafeFormatter.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

import pytest
from django.core.exceptions import SuspiciousOperation

from pretalx.common.text.formatting import (
    MODE_HTML,
    MODE_PLAIN,
    FormattedString,
    SafeFormatter,
    format_map,
)


def test_bb_01_all_nom():
    """Phân hoạch | All-nom: template str, context dict (P1) | Không | format_map("Chào {name}", {"name": "An"}) | FormattedString "Chào An\""""
    out = format_map("Chào {name}", {"name": "An"})
    assert isinstance(out, FormattedString)
    assert out == "Chào An"


def test_bb_02_formatted_string():
    """Phân hoạch | template: I1 (FormattedString) | Không | format_map(FormattedString("Chào {name}"), {"name": "An"}) | Ném SuspiciousOperation"""
    with pytest.raises(SuspiciousOperation):
        format_map(FormattedString("Chào {name}"), {"name": "An"})


def test_bb_03_non_str_template():
    """Phân hoạch | template: P2 (không phải str, số 5) | Không | format_map(5, {}) | FormattedString "5\""""
    assert format_map(5, {}) == "5"


def test_bb_04_context_safeformatter():
    """Phân hoạch | context: P3 (SafeFormatter) | Không | format_map("Chào {name}", SafeFormatter({"name": "An"})) | FormattedString "Chào An\""""
    assert format_map("Chào {name}", SafeFormatter({"name": "An"})) == "Chào An"


def test_bb_05_wrong_formatter():
    """Phân hoạch | formatter: I2 (khác SafeFormatter khi context là SafeFormatter) | context = SafeFormatter | format_map("x", SafeFormatter({}), formatter=Sub) | Ném TypeError"""

    class Sub(SafeFormatter):
        pass

    with pytest.raises(TypeError):
        format_map("x", SafeFormatter({}), formatter=Sub)


def test_bb_06_missing_raise():
    """Phân hoạch | raise_on_missing: P4 (True, thiếu placeholder) | Không | format_map("Chào {ten}", {}) | Ném KeyError"""
    with pytest.raises(KeyError):
        format_map("Chào {ten}", {})


def test_bb_07_missing_no_raise():
    """Phân hoạch | raise_on_missing: P5 (False, thiếu placeholder) | Không | format_map("Chào {ten}", {}, raise_on_missing=False) | Không ném lỗi, trả FormattedString"""
    out = format_map("Chào {ten}", {}, raise_on_missing=False)
    assert isinstance(out, FormattedString)


def test_bb_08_mode_html():
    """Phân hoạch | mode: P6 (MODE_HTML, giá trị có thẻ) | Không | format_map("{x}", {"x": "<b>"}, mode=MODE_HTML) | "&lt;b&gt;" (giá trị được escape)"""
    assert format_map("{x}", {"x": "<b>"}, mode=MODE_HTML) == "&lt;b&gt;"


def test_bb_09_mode_plain_keeps():
    """Phân hoạch | mode: P7 (MODE_PLAIN, giá trị có thẻ) | Không | format_map("{x}", {"x": "<b>"}, mode=MODE_PLAIN) | "<b>" (giữ nguyên)"""
    assert format_map("{x}", {"x": "<b>"}, mode=MODE_PLAIN) == "<b>"
