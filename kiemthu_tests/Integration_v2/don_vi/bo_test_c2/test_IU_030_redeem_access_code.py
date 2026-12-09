"""IU-030 (redeem_access_code) — Bộ test Hộp trắng (C2), 2 nhánh.

SubmitterAccessCode.objects → stub; gọi qua `__wrapped__`.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from pretalx.common.exceptions import SubmissionError
from pretalx.submission.domain import access_code as mod

fn = mod.redeem_access_code.__wrapped__


@pytest.fixture
def env(monkeypatch):
    e = {"locked": None, "updated": 0}

    class _Objects:
        def select_for_update(self):
            return SimpleNamespace(filter=lambda **k: SimpleNamespace(first=lambda: e["locked"]))

        def filter(self, **k):
            return SimpleNamespace(update=lambda **u: e.__setitem__("updated", e["updated"] + 1))

    monkeypatch.setattr(mod, "SubmitterAccessCode", SimpleNamespace(objects=_Objects()))
    return e


def test_c2_p1_invalid(env):
    """L31→L32 (Đúng) | redeem_access_code(code), bản ghi khoá None | Ném SubmissionError"""
    with pytest.raises(SubmissionError):
        fn(SimpleNamespace(pk=1, refresh_from_db=MagicMock()))


def test_c2_p2_valid(env):
    """L31→L33 (Sai) | redeem_access_code(code), bản ghi còn lượt | update 1 lần; refresh_from_db(fields=["redeemed"])"""
    env["locked"] = SimpleNamespace(redemptions_valid=True)
    code = SimpleNamespace(pk=1, refresh_from_db=MagicMock())
    fn(code)
    assert env["updated"] == 1
    code.refresh_from_db.assert_called_once_with(fields=["redeemed"])
