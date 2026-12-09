"""IU-010 (user_reviewer_teams_in_event) — Bộ test Hộp đen.

Biến đầu vào: danh sách đội `user.cached_teams` (số đội), và với mỗi đội: is_reviewer (bool),
organiser_id (trùng/khác), all_events (bool), limit_event_pks (chứa/không chứa event.pk); event
(organiser_id=1, pk=10). Biên: số đội có biên B = 0 → xét {0, 1, 2} (−1 bất khả thi).
nom: 1 đội reviewer, cùng tổ chức, all_events=True.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace

from pretalx.event.domain.queries.team import user_reviewer_teams_in_event

EVENT = SimpleNamespace(organiser_id=1, pk=10)


def _team(name, *, rev=True, org=1, all_events=True, pks=()):
    return SimpleNamespace(name=name, is_reviewer=rev, organiser_id=org, all_events=all_events, limit_event_pks=set(pks))


def _user(*teams):
    return SimpleNamespace(cached_teams=list(teams))


def test_bb_01_all_nom():
    """Phân hoạch | All-nom: 1 đội reviewer cùng tổ chức, mọi sự kiện (P1) | Không | user_reviewer_teams_in_event(user[T1], event) | [T1]"""
    t = _team("T1")
    assert user_reviewer_teams_in_event(_user(t), EVENT) == [t]


def test_bb_02_not_reviewer():
    """Phân hoạch | is_reviewer: P2 (False) | Không | user_reviewer_teams_in_event(user[T(rev=False)], event) | []"""
    assert user_reviewer_teams_in_event(_user(_team("T", rev=False)), EVENT) == []


def test_bb_03_other_organiser():
    """Phân hoạch | organiser_id: P3 (khác tổ chức) | Không | user_reviewer_teams_in_event(user[T(org=2)], event) | []"""
    assert user_reviewer_teams_in_event(_user(_team("T", org=2)), EVENT) == []


def test_bb_04_limited_contains():
    """Phân hoạch | limit_event_pks: P4 (giới hạn, chứa event.pk) | Không | user_reviewer_teams_in_event(user[T(all_events=False, pks={10})], event) | [T]"""
    t = _team("T", all_events=False, pks={10})
    assert user_reviewer_teams_in_event(_user(t), EVENT) == [t]


def test_bb_05_limited_not_contains():
    """Phân hoạch | limit_event_pks: P5 (giới hạn, không chứa event.pk) | Không | user_reviewer_teams_in_event(user[T(all_events=False, pks={11})], event) | []"""
    assert user_reviewer_teams_in_event(_user(_team("T", all_events=False, pks={11})), EVENT) == []


def test_bb_06_count_0():
    """Biên | Số đội = 0 (B) | Không | user_reviewer_teams_in_event(user[], event) | []"""
    assert user_reviewer_teams_in_event(_user(), EVENT) == []


def test_bb_07_count_2():
    """Cận biên | Số đội = 2 (B+2, một đội thoả một không) | Không | user_reviewer_teams_in_event(user[T1, T2(rev=False)], event) | [T1] (giữ thứ tự)"""
    t1 = _team("T1")
    assert user_reviewer_teams_in_event(_user(t1, _team("T2", rev=False)), EVENT) == [t1]
