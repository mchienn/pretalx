"""IU-022 (speaker_by_email) — Bộ test Hộp trắng (C2), 2 nhánh.

submitters_for_event → stub QuerySet.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.person.domain.queries import profile as mod


class _QS:
    def __init__(self, item):
        self.item = item

    def filter(self, **k):
        return self

    def annotate(self, **k):
        return self

    def order_by(self, *f):
        return self

    def first(self):
        return self.item


@pytest.fixture
def result(monkeypatch):
    r = {"item": None}
    monkeypatch.setattr(mod, "submitters_for_event", lambda ev, **kw: _QS(r["item"]))
    return r


def test_c2_p1_found(result):
    """L27→L28 (Đúng) | speaker_by_email(E, "a@x") với 1 hồ sơ khớp | Hồ sơ có event = E"""
    result["item"] = SimpleNamespace()
    assert mod.speaker_by_email("E", "a@x").event == "E"


def test_c2_p2_not_found(result):
    """L27→L29 (Sai) | speaker_by_email(E, "a@x") không hồ sơ | None"""
    assert mod.speaker_by_email("E", "a@x") is None
