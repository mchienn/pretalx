"""IU-006 (htmx_redirect) — Bộ test Hộp trắng (C2).

cfg.txt: V(G) = 1, không có nhánh; 1 đường đi.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from pretalx.common.views.helpers import htmx_redirect


def test_c2_p1_single_path():
    """Đường duy nhất | htmx_redirect("/a/") | status 286; HX-Redirect "/a/\""""
    r = htmx_redirect("/a/")
    assert r.status_code == 286 and r["HX-Redirect"] == "/a/"
