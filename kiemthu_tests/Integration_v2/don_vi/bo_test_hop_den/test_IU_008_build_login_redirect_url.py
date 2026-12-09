"""IU-008 (build_login_redirect_url) — Bộ test Hộp đen.

Biến đầu vào: event (Event / None), return_path (str), fragment (str / None), orga (bool),
absolute (bool), extra_params (str). Biên: độ dài fragment và extra_params có biên B = 0
(rỗng → không thêm): xét {0, 1} (độ dài -1 bất khả thi). nom: event có URL đăng nhập
"/democon/login/" (đầy đủ "https://pretalx.example/democon/login/"), return_path "/democon/me/",
fragment None, orga False, absolute False, extra_params "".
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace

from pretalx.common.views.redirect import build_login_redirect_url


class _Url(str):
    def full(self):
        return "https://pretalx.example" + self


def _event():
    return SimpleNamespace(
        urls=SimpleNamespace(login=_Url("/democon/login/")),
        orga_urls=SimpleNamespace(login=_Url("/orga/event/democon/login/")),
    )


def test_bb_01_all_nom():
    """Phân hoạch | All-nom: event có, orga=False, absolute=False (P1) | Không | build_login_redirect_url(event, "/democon/me/") | "/democon/login/?next=/democon/me/\""""
    assert build_login_redirect_url(_event(), "/democon/me/") == "/democon/login/?next=/democon/me/"


def test_bb_02_event_none():
    """Phân hoạch | event: P2 (None) | Không | build_login_redirect_url(None, "/orga/") | "/orga/login/?next=/orga/\""""
    assert build_login_redirect_url(None, "/orga/") == "/orga/login/?next=/orga/"


def test_bb_03_orga():
    """Phân hoạch | orga: P3 (True) | Không | build_login_redirect_url(event, "/x/", orga=True) | "/orga/event/democon/login/?next=/x/\""""
    assert build_login_redirect_url(_event(), "/x/", orga=True) == "/orga/event/democon/login/?next=/x/"


def test_bb_04_absolute():
    """Phân hoạch | absolute: P4 (True) | Không | build_login_redirect_url(event, "/x/", absolute=True) | "https://pretalx.example/democon/login/?next=/x/\""""
    assert build_login_redirect_url(_event(), "/x/", absolute=True) == "https://pretalx.example/democon/login/?next=/x/"


def test_bb_05_return_path_special():
    """Phân hoạch | return_path: P5 (có ký tự cần mã hoá) | Không | build_login_redirect_url(event, "/a b?c=1&d=2") | "/democon/login/?next=/a%20b%3Fc%3D1%26d%3D2\""""
    assert build_login_redirect_url(_event(), "/a b?c=1&d=2") == "/democon/login/?next=/a%20b%3Fc%3D1%26d%3D2"


def test_bb_06_fragment_len0():
    """Biên | Độ dài fragment = 0 (B) | Không | build_login_redirect_url(event, "/x/", fragment="") | "/democon/login/?next=/x/" (không thêm #)"""
    assert build_login_redirect_url(_event(), "/x/", fragment="") == "/democon/login/?next=/x/"


def test_bb_07_fragment_len1():
    """Cận biên | Độ dài fragment = 1 (B+1) | Không | build_login_redirect_url(event, "/x/", fragment="a") | "/democon/login/?next=/x/%23a\""""
    assert build_login_redirect_url(_event(), "/x/", fragment="a") == "/democon/login/?next=/x/%23a"


def test_bb_08_extra_len0():
    """Biên | Độ dài extra_params = 0 (B) | Không | build_login_redirect_url(event, "/x/", extra_params="") | "/democon/login/?next=/x/" (không thêm &)"""
    assert build_login_redirect_url(_event(), "/x/", extra_params="") == "/democon/login/?next=/x/"


def test_bb_09_extra_len1():
    """Cận biên | Độ dài extra_params = 1 (B+1) | Không | build_login_redirect_url(event, "/x/", extra_params="a") | "/democon/login/?next=/x/&a\""""
    assert build_login_redirect_url(_event(), "/x/", extra_params="a") == "/democon/login/?next=/x/&a"


def test_bb_10_fragment_none_extra_typical():
    """Phân hoạch | extra_params: P6 (chuỗi query thường) | Không | build_login_redirect_url(event, "/x/", extra_params="lang=vi") | "/democon/login/?next=/x/&lang=vi\""""
    assert build_login_redirect_url(_event(), "/x/", extra_params="lang=vi") == "/democon/login/?next=/x/&lang=vi"
