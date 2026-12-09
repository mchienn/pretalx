"""IU-029 (can_delete_access_code) — Bộ test Hộp trắng (C2).

cfg.txt: V(G) = 1, không có nhánh; 1 đường đi.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace

from pretalx.submission.domain.access_code import can_delete_access_code


def test_c2_p1_single_path():
    """Đường duy nhất | can_delete_access_code(code chưa dùng) | True"""
    assert can_delete_access_code(SimpleNamespace(submissions=SimpleNamespace(exists=lambda: False))) is True
