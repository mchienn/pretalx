"""IU-008 (build_login_redirect_url) — Bộ test Hộp trắng (C2), 6 nhánh.

Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace

from pretalx.common.views.redirect import build_login_redirect_url


class _Url(str):
    def full(self):
        return "https://h" + self


EVENT = SimpleNamespace(urls=SimpleNamespace(login=_Url("/e/login/")), orga_urls=SimpleNamespace(login=_Url("/orga/e/login/")))


def test_c2_p1_no_event_no_extras():
    """L79→L80 (Đúng); L84→L86 (Sai); L87→L89 (Sai) | build_login_redirect_url(None, "/p/") | "/orga/login/?next=/p/\""""
    assert build_login_redirect_url(None, "/p/") == "/orga/login/?next=/p/"


def test_c2_p2_event_fragment_extra():
    """L79→L82 (Sai); L84→L85 (Đúng); L87→L88 (Đúng) | build_login_redirect_url(event, "/p/", fragment="f", orga=True, absolute=True, extra_params="a=1") | "https://h/orga/e/login/?next=/p/%23f&a=1\""""
    out = build_login_redirect_url(EVENT, "/p/", fragment="f", orga=True, absolute=True, extra_params="a=1")
    assert out == "https://h/orga/e/login/?next=/p/%23f&a=1"
