"""IU-028 (is_reviewer) — Bộ test Hộp đen.

Biến đầu vào: user (đăng nhập / ẩn danh / None), obj (có event / event None / không có thuộc tính
event / None), kết quả user_reviewer_teams_in_event (stub). Biên: số đội reviewer có biên B = 0:
xét {0, 1, 2}. nom: user đăng nhập, obj có event, 1 đội reviewer.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.event.domain.queries import team as team_mod
from pretalx.person.rules import is_reviewer

USER = SimpleNamespace(is_anonymous=False)
OBJ = SimpleNamespace(event=SimpleNamespace(slug="democon"))


@pytest.fixture
def teams(monkeypatch):
    t = {"result": ["T1"], "calls": []}

    def fake(u, e):
        t["calls"].append((u, e))
        return t["result"]

    monkeypatch.setattr(team_mod, "user_reviewer_teams_in_event", fake)
    return t


def test_bb_01_all_nom(teams):
    """Phân hoạch | All-nom (P1) | 1 đội reviewer | is_reviewer(user đăng nhập, obj có event) | True; gọi user_reviewer_teams_in_event(user, obj.event)"""
    assert is_reviewer(USER, OBJ) is True
    assert teams["calls"] == [(USER, OBJ.event)]


def test_bb_02_user_none(teams):
    """Phân hoạch | user: I1 (None) | Không | is_reviewer(None, obj) | False; không gọi tra cứu đội"""
    assert is_reviewer(None, OBJ) is False
    assert teams["calls"] == []


def test_bb_03_anonymous(teams):
    """Phân hoạch | user: I2 (ẩn danh) | Không | is_reviewer(user ẩn danh, obj) | False"""
    assert is_reviewer(SimpleNamespace(is_anonymous=True), OBJ) is False


def test_bb_04_obj_none(teams):
    """Phân hoạch | obj: I3 (None) | Không | is_reviewer(user, None) | False"""
    assert is_reviewer(USER, None) is False


def test_bb_05_obj_without_event(teams):
    """Phân hoạch | obj: I4 (không có thuộc tính event) | Không | is_reviewer(user, obj(name="x")) | False"""
    assert is_reviewer(USER, SimpleNamespace(name="x")) is False


def test_bb_06_event_none(teams):
    """Phân hoạch | obj.event: I5 (None) | Không | is_reviewer(user, obj(event=None)) | False"""
    assert is_reviewer(USER, SimpleNamespace(event=None)) is False


def test_bb_07_teams_0(teams):
    """Biên | Số đội reviewer = 0 (B) | tra cứu → [] | is_reviewer(user, obj) | False"""
    teams["result"] = []
    assert is_reviewer(USER, OBJ) is False


def test_bb_08_teams_2(teams):
    """Cận biên | Số đội reviewer = 2 (B+2) | tra cứu → [T1, T2] | is_reviewer(user, obj) | True"""
    teams["result"] = ["T1", "T2"]
    assert is_reviewer(USER, OBJ) is True
