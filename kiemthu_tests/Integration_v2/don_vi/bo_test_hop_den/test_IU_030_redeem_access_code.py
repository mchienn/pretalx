"""IU-030 (redeem_access_code) — Bộ test Hộp đen.

Biến đầu vào: access_code (pk), bản ghi khoá (có / None), còn lượt dùng (redemptions_valid).
SubmitterAccessCode.objects → stub. Gọi qua `__wrapped__`. Không có biên số trực tiếp (số lượt còn
lại được tính trong model, ở đây chỉ nhận bool) → chỉ phân hoạch.
nom: tìm thấy bản ghi khoá, còn lượt.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from django.db.models import F

from pretalx.common.exceptions import SubmissionError
from pretalx.submission.domain import access_code as mod

fn = mod.redeem_access_code.__wrapped__


@pytest.fixture
def env(monkeypatch):
    e = {"locked": SimpleNamespace(redemptions_valid=True), "updates": []}

    class _Objects:
        def select_for_update(self):
            return SimpleNamespace(filter=lambda **k: SimpleNamespace(first=lambda: e["locked"]))

        def filter(self, **k):
            return SimpleNamespace(update=lambda **u: e["updates"].append((k, u)))

    monkeypatch.setattr(mod, "SubmitterAccessCode", SimpleNamespace(objects=_Objects()))
    return e


def test_bb_01_all_nom(env):
    """Phân hoạch | All-nom: còn lượt (P1) | bản ghi khoá có redemptions_valid=True | redeem_access_code(code(pk=3)) | update(redeemed=F("redeemed") + 1) trên pk=3; refresh_from_db(fields=["redeemed"]); trả None"""
    code = SimpleNamespace(pk=3, refresh_from_db=MagicMock())
    assert fn(code) is None
    ((flt, upd),) = env["updates"]
    assert flt == {"pk": 3}
    assert upd["redeemed"] == F("redeemed") + 1
    code.refresh_from_db.assert_called_once_with(fields=["redeemed"])


def test_bb_02_no_redemptions(env):
    """Phân hoạch | Lượt dùng: I1 (hết lượt) | redemptions_valid=False | redeem_access_code(code) | Ném SubmissionError "This access code can no longer be used."; không update"""
    env["locked"] = SimpleNamespace(redemptions_valid=False)
    with pytest.raises(SubmissionError, match="can no longer be used"):
        fn(SimpleNamespace(pk=3, refresh_from_db=MagicMock()))
    assert env["updates"] == []


def test_bb_03_not_found(env):
    """Phân hoạch | Bản ghi khoá: I2 (không tìm thấy) | truy vấn → None | redeem_access_code(code) | Ném SubmissionError; không update"""
    env["locked"] = None
    with pytest.raises(SubmissionError):
        fn(SimpleNamespace(pk=3, refresh_from_db=MagicMock()))
    assert env["updates"] == []
