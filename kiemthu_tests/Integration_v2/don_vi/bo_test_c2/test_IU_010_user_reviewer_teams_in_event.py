"""IU-010 (user_reviewer_teams_in_event) — Bộ test Hộp trắng (C2).

cfg.txt: V(G) = 1 (điều kiện nằm trong list comprehension, coverage.py không tách nhánh); 1 đường đi.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace

from pretalx.event.domain.queries.team import user_reviewer_teams_in_event


def test_c2_p1_single_path():
    """Đường duy nhất | user_reviewer_teams_in_event(user[T thoả, T2 không reviewer], event) | [T]"""
    t = SimpleNamespace(is_reviewer=True, organiser_id=1, all_events=True, limit_event_pks=set())
    t2 = SimpleNamespace(is_reviewer=False, organiser_id=1, all_events=True, limit_event_pks=set())
    assert user_reviewer_teams_in_event(SimpleNamespace(cached_teams=[t, t2]), SimpleNamespace(organiser_id=1, pk=2)) == [t]
