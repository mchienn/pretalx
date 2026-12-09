"""IU-007 (is_htmx) — Bộ test Hộp đen.

Biến đầu vào: header `HX-Request` của request (str / rỗng / không có). Độ dài giá trị header có
biên B = 0: xét {0, 1} (độ dài -1 bất khả thi). nom: "true".
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from django.test import RequestFactory

from pretalx.common.views.helpers import is_htmx

rf = RequestFactory()


def test_bb_01_all_nom():
    """Phân hoạch | All-nom: có header "true" (P1) | Không | is_htmx(GET / với HX-Request: "true") | True"""
    assert is_htmx(rf.get("/", headers={"HX-Request": "true"})) is True


def test_bb_02_no_header():
    """Phân hoạch | Header: P2 (không có) | Không | is_htmx(GET / không header) | False"""
    assert is_htmx(rf.get("/")) is False


def test_bb_03_len_0():
    """Biên | Độ dài giá trị header = 0 (B) | Không | is_htmx(GET / với HX-Request: "") | False"""
    assert is_htmx(rf.get("/", headers={"HX-Request": ""})) is False


def test_bb_04_len_1():
    """Cận biên | Độ dài giá trị header = 1 (B+1) | Không | is_htmx(GET / với HX-Request: "1") | True"""
    assert is_htmx(rf.get("/", headers={"HX-Request": "1"})) is True
