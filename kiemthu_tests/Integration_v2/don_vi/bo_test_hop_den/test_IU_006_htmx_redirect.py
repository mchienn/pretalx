"""IU-006 (htmx_redirect) — Bộ test Hộp đen.

Biến đầu vào: `url` (str hoặc đối tượng có __str__). Không có biên số → chỉ phân hoạch.
nom: "/democon/me/".
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from pretalx.common.views.helpers import htmx_redirect


def test_bb_01_all_nom():
    """Phân hoạch | All-nom: url tương đối (P1) | Không | htmx_redirect("/democon/me/") | status 286, header HX-Redirect = "/democon/me/", thân rỗng"""
    resp = htmx_redirect("/democon/me/")
    assert resp.status_code == 286
    assert resp["HX-Redirect"] == "/democon/me/"
    assert resp.content == b""


def test_bb_02_absolute():
    """Phân hoạch | url: P2 (URL tuyệt đối) | Không | htmx_redirect("https://pretalx.example/orga/") | HX-Redirect = "https://pretalx.example/orga/\""""
    assert htmx_redirect("https://pretalx.example/orga/")["HX-Redirect"] == "https://pretalx.example/orga/"


def test_bb_03_object():
    """Phân hoạch | url: P3 (đối tượng không phải str) | Không | htmx_redirect(Obj()) với str(Obj()) = "/x/" | HX-Redirect = "/x/\""""

    class Obj:
        def __str__(self):
            return "/x/"

    assert htmx_redirect(Obj())["HX-Redirect"] == "/x/"
