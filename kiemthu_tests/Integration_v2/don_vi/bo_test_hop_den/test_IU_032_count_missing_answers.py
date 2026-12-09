"""IU-032 (count_missing_answers) — Bộ test Hộp đen.

Biến đầu vào: question.target (SUBMISSION / SPEAKER / REVIEWER), số câu trả lời, số đề xuất của sự
kiện, số speaker, filter_speakers, filter_talks (None / QuerySet có phần tử). Submission,
SpeakerProfile, submitters_for_event → stub QuerySet đếm được. Biên: hiệu (số đối tượng − số câu
trả lời) có ngưỡng 0 (không âm) → xét {−1, 0, 1}. nom: SUBMISSION, 5 đề xuất, 2 câu trả lời,
không bộ lọc.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.submission.domain.queries import question as mod
from pretalx.submission.enums import QuestionTarget


class _QS:
    def __init__(self, n, name="qs"):
        self.n, self.name, self.filters = n, name, []

    def __bool__(self):
        return self.n > 0

    def all(self):
        return self

    def none(self):
        return _QS(0, "none")

    def filter(self, *a, **k):
        self.filters.append((a, k))
        return self

    def count(self):
        return self.n


@pytest.fixture
def env(monkeypatch):
    e = {"speakers": _QS(4, "submitters"), "submitters_calls": []}

    def fake_submitters(ev, **kw):
        e["submitters_calls"].append(kw)
        return e["speakers"]

    monkeypatch.setattr(mod, "Submission", SimpleNamespace(objects=_QS(0)))
    monkeypatch.setattr(mod, "SpeakerProfile", SimpleNamespace(objects=_QS(0)))
    monkeypatch.setattr(mod, "submitters_for_event", fake_submitters)
    return e


def _q(target=QuestionTarget.SUBMISSION, answers=2, subs=5):
    return SimpleNamespace(target=target, answers=_QS(answers, "answers"), event=SimpleNamespace(submissions=_QS(subs, "subs")))


def test_bb_01_all_nom(env):
    """Phân hoạch | All-nom: SUBMISSION, 5 đề xuất, 2 trả lời (P1) | Không | count_missing_answers(q) | 3"""
    assert mod.count_missing_answers(_q()) == 3


def test_bb_02_speaker(env):
    """Phân hoạch | target: P2 (SPEAKER; 4 speaker, 2 trả lời) | submitters_for_event → 4 | count_missing_answers(q(SPEAKER)) | 2; submitters_for_event(include_bare=True)"""
    assert mod.count_missing_answers(_q(QuestionTarget.SPEAKER)) == 2
    assert env["submitters_calls"] == [{"include_bare": True}]


def test_bb_03_reviewer(env):
    """Phân hoạch | target: P3 (REVIEWER) | Không | count_missing_answers(q(REVIEWER)) | 0"""
    assert mod.count_missing_answers(_q(QuestionTarget.REVIEWER)) == 0


def test_bb_04_filter_talks(env):
    """Phân hoạch | filter_talks: P4 (3 đề xuất được lọc) | Không | count_missing_answers(q, filter_talks=QS(3)) | 1 (3 − 2); câu trả lời bị lọc theo bộ lọc"""
    q = _q()
    assert mod.count_missing_answers(q, filter_talks=_QS(3)) == 1
    assert q.answers.filters


def test_bb_05_filter_speakers(env):
    """Phân hoạch | filter_speakers: P5 (3 speaker được lọc, target SPEAKER) | Không | count_missing_answers(q(SPEAKER), filter_speakers=QS(3)) | 1; không gọi submitters_for_event"""
    assert mod.count_missing_answers(_q(QuestionTarget.SPEAKER), filter_speakers=_QS(3)) == 1
    assert env["submitters_calls"] == []


def test_bb_06_diff_minus1(env):
    """Cận biên | Số đề xuất − số trả lời = −1 (B−1) | Không | count_missing_answers(q(5 đề xuất, 6 trả lời)) | 0"""
    assert mod.count_missing_answers(_q(answers=6)) == 0


def test_bb_07_diff_0(env):
    """Biên | Số đề xuất − số trả lời = 0 (B) | Không | count_missing_answers(q(5 đề xuất, 5 trả lời)) | 0"""
    assert mod.count_missing_answers(_q(answers=5)) == 0


def test_bb_08_diff_1(env):
    """Cận biên | Số đề xuất − số trả lời = 1 (B+1) | Không | count_missing_answers(q(5 đề xuất, 4 trả lời)) | 1"""
    assert mod.count_missing_answers(_q(answers=4)) == 1
