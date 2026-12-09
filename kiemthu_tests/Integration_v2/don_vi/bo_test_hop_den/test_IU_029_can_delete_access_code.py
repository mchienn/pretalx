"""IU-029 (can_delete_access_code) — Bộ test Hộp đen.

Biến đầu vào: access_code.submissions.exists() (bool, stub). Không có biên số → chỉ phân hoạch.
nom: chưa có đề xuất dùng mã.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace

from pretalx.submission.domain.access_code import can_delete_access_code


def _code(used):
    return SimpleNamespace(submissions=SimpleNamespace(exists=lambda: used))


def test_bb_01_all_nom():
    """Phân hoạch | All-nom: chưa dùng (P1) | submissions.exists() → False | can_delete_access_code(code) | True"""
    assert can_delete_access_code(_code(False)) is True


def test_bb_02_used():
    """Phân hoạch | Đã dùng: P2 | submissions.exists() → True | can_delete_access_code(code) | False"""
    assert can_delete_access_code(_code(True)) is False
