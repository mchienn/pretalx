"""IU-033 (question_scope_speakers) — Bộ test Hộp đen.

Biến đầu vào: event, submissions (None / tập rỗng / tập có phần tử). submitters_for_event → stub
ghi lại chuỗi lời gọi. Biên: số phần tử submissions B = 0 (khác None): xét {0, 1}.
nom: submissions None.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

import pytest

from pretalx.submission.domain.queries import question as mod


class _QS:
    def __init__(self, log):
        self.log = log

    def filter(self, **k):
        self.log.append(("filter", k))
        return self

    def distinct(self):
        self.log.append(("distinct",))
        return self


@pytest.fixture
def log(monkeypatch):
    out = []

    def fake(ev, **kw):
        out.append(("submitters", kw))
        return _QS(out)

    monkeypatch.setattr(mod, "submitters_for_event", fake)
    return out


def test_bb_01_all_nom(log):
    """Phân hoạch | All-nom: submissions None (P1) | Không | question_scope_speakers(E) | submitters_for_event(E, include_bare=True), không lọc thêm"""
    mod.question_scope_speakers(object())
    assert log == [("submitters", {"include_bare": True})]


def test_bb_02_some(log):
    """Phân hoạch | submissions: P2 (có 2 đề xuất) | Không | question_scope_speakers(E, ["S1", "S2"]) | submitters_for_event(E) rồi filter(submissions__in=["S1", "S2"]).distinct()"""
    mod.question_scope_speakers(object(), ["S1", "S2"])
    assert log == [("submitters", {}), ("filter", {"submissions__in": ["S1", "S2"]}), ("distinct",)]


def test_bb_03_len_0(log):
    """Biên | Số phần tử submissions = 0 (B, danh sách rỗng) | Không | question_scope_speakers(E, []) | submitters_for_event(E).filter(submissions__in=[]).distinct()"""
    mod.question_scope_speakers(object(), [])
    assert log == [("submitters", {}), ("filter", {"submissions__in": []}), ("distinct",)]


def test_bb_04_len_1(log):
    """Cận biên | Số phần tử submissions = 1 (B+1) | Không | question_scope_speakers(E, ["S1"]) | filter(submissions__in=["S1"]).distinct()"""
    mod.question_scope_speakers(object(), ["S1"])
    assert log[1] == ("filter", {"submissions__in": ["S1"]})
