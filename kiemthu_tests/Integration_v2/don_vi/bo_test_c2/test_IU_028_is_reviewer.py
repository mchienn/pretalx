"""IU-028 (is_reviewer) — Bộ test Hộp trắng (C2), 2 nhánh.

user_reviewer_teams_in_event → stub.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.event.domain.queries import team as team_mod
from pretalx.person.rules import is_reviewer


@pytest.fixture(autouse=True)
def teams(monkeypatch):
    monkeypatch.setattr(team_mod, "user_reviewer_teams_in_event", lambda u, e: ["T"])


def test_c2_p1_guard():
    """L20→L21 (Đúng) | is_reviewer(None, obj) | False"""
    assert is_reviewer(None, SimpleNamespace(event="E")) is False


def test_c2_p2_lookup():
    """L20→L25 (Sai) | is_reviewer(user đăng nhập, obj có event) | True"""
    assert is_reviewer(SimpleNamespace(is_anonymous=False), SimpleNamespace(event="E")) is True
