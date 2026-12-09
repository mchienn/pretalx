"""IU-007 (is_htmx) — Bộ test Hộp trắng (C2).

cfg.txt: V(G) = 1, không có nhánh; 1 đường đi.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from django.test import RequestFactory

from pretalx.common.views.helpers import is_htmx


def test_c2_p1_single_path():
    """Đường duy nhất | is_htmx(GET / với HX-Request "true") | True"""
    assert is_htmx(RequestFactory().get("/", headers={"HX-Request": "true"})) is True
