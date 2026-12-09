"""IU-002 (actions_by) — Bộ test Hộp đen.

Biến đầu vào: `person` (User hoặc None). Không có biên số → chỉ phân hoạch.
nom: một User chưa lưu (pk=7). Hàm chỉ dựng QuerySet, không chạy truy vấn.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
(generic_event_prefetch được thay bằng stub vì đọc bảng ContentType.)
"""

import pytest

from pretalx.common.domain.queries import log as mod
from pretalx.common.domain.queries.log import actions_by
from pretalx.common.models import ActivityLog
from pretalx.person.models import User


@pytest.fixture(autouse=True)
def stub_generic_prefetch(monkeypatch):
    # generic_event_prefetch() reads ContentType rows; it is a dependency, so it is stubbed.
    monkeypatch.setattr(mod, "generic_event_prefetch", lambda: "STUB_GENERIC_PREFETCH")


def test_bb_01_all_nom():
    """Phân hoạch | All-nom: person là User (P1) | Không | actions_by(User(pk=7)) | QuerySet của ActivityLog lọc person_id = 7, select_related "event", prefetch ["person__profile_picture", "STUB_GENERIC_PREFETCH"]"""
    qs = actions_by(User(pk=7))
    assert qs.model is ActivityLog
    assert qs.query.select_related == {"event": {}}
    assert list(qs._prefetch_related_lookups) == ["person__profile_picture", "STUB_GENERIC_PREFETCH"]
    where = str(qs.query.where)
    assert "person" in where and "7" in where


def test_bb_02_person_none():
    """Phân hoạch | person: P2 (None) | Không | actions_by(None) | QuerySet của ActivityLog lọc person IS NULL"""
    qs = actions_by(None)
    assert qs.model is ActivityLog
    assert "IsNull" in repr(qs.query.where) or "isnull" in str(qs.query.where).lower()
