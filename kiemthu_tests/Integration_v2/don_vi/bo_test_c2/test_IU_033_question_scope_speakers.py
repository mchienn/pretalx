"""IU-033 (question_scope_speakers) — Bộ test Hộp trắng (C2), 2 nhánh.

submitters_for_event → stub.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.submission.domain.queries import question as mod


@pytest.fixture
def calls(monkeypatch):
    out = []

    def fake(ev, **kw):
        out.append(kw)
        return SimpleNamespace(filter=lambda **k: SimpleNamespace(distinct=lambda: "FILTERED"))

    monkeypatch.setattr(mod, "submitters_for_event", fake)
    return out


def test_c2_p1_none(calls):
    """L113→L114 (Đúng) | question_scope_speakers(E) | Kết quả submitters_for_event(E, include_bare=True)"""
    mod.question_scope_speakers("E")
    assert calls == [{"include_bare": True}]


def test_c2_p2_filtered(calls):
    """L113→L115 (Sai) | question_scope_speakers(E, ["S"]) | "FILTERED" (đã filter + distinct)"""
    assert mod.question_scope_speakers("E", ["S"]) == "FILTERED"
    assert calls == [{}]
