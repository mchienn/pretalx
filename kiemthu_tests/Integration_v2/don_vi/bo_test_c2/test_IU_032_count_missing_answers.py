"""IU-032 (count_missing_answers) — Bộ test Hộp trắng (C2), 6 nhánh.

Submission, SpeakerProfile, submitters_for_event → stub QuerySet đếm được.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.submission.domain.queries import question as mod
from pretalx.submission.enums import QuestionTarget


class _QS:
    def __init__(self, n):
        self.n = n

    def __bool__(self):
        return self.n > 0

    def all(self):
        return self

    def none(self):
        return _QS(0)

    def filter(self, *a, **k):
        return self

    def count(self):
        return self.n


@pytest.fixture(autouse=True)
def stubs(monkeypatch):
    monkeypatch.setattr(mod, "Submission", SimpleNamespace(objects=_QS(0)))
    monkeypatch.setattr(mod, "SpeakerProfile", SimpleNamespace(objects=_QS(0)))
    monkeypatch.setattr(mod, "submitters_for_event", lambda ev, **kw: _QS(6))


def _q(target):
    return SimpleNamespace(target=target, answers=_QS(1), event=SimpleNamespace(submissions=_QS(4)))


def test_c2_p1_submission_with_filter():
    """L195→L196 (Đúng); L200→L201 (Đúng) | count_missing_answers(q(SUBMISSION, 1 trả lời), filter_talks=QS(3)) | 2"""
    assert mod.count_missing_answers(_q(QuestionTarget.SUBMISSION), filter_talks=_QS(3)) == 2


def test_c2_p2_speaker_no_filter():
    """L195→L199 (Sai); L200→L203 (Sai); L203→L204 (Đúng) | count_missing_answers(q(SPEAKER, 1 trả lời)), submitters → 6 | 5"""
    assert mod.count_missing_answers(_q(QuestionTarget.SPEAKER)) == 5


def test_c2_p3_reviewer():
    """L195→L199 (Sai); L200→L203 (Sai); L203→L208 (Sai) | count_missing_answers(q(REVIEWER)) | 0"""
    assert mod.count_missing_answers(_q(QuestionTarget.REVIEWER)) == 0
