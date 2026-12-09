"""IU-022 (speaker_by_email) — Bộ test Hộp đen.

Biến đầu vào: event, email (str), tập hồ sơ do submitters_for_event trả về (stub QuerySet ghi lại
chuỗi lời gọi). Biên: số hồ sơ khớp email có biên B = 0: xét {0, 1, 2}.
nom: email "Speaker@Example.org", 1 hồ sơ khớp.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

from types import SimpleNamespace

import pytest

from pretalx.person.domain.queries import profile as mod


class _QS:
    def __init__(self, items, log):
        self.items, self.log = items, log

    def filter(self, **kw):
        self.log.append(("filter", kw))
        return self

    def annotate(self, **kw):
        self.log.append(("annotate", sorted(kw)))
        return self

    def order_by(self, *f):
        self.log.append(("order_by", f))
        return self

    def first(self):
        return self.items[0] if self.items else None


@pytest.fixture
def env(monkeypatch):
    e = {"items": [SimpleNamespace(code="P1")], "log": [], "calls": []}

    def fake_submitters(event, **kw):
        e["calls"].append((event, kw))
        return _QS(e["items"], e["log"])

    monkeypatch.setattr(mod, "submitters_for_event", fake_submitters)
    return e


def test_bb_01_all_nom(env):
    """Phân hoạch | All-nom: 1 hồ sơ khớp (P1) | Không | speaker_by_email(E, "Speaker@Example.org") | Trả hồ sơ P1 với profile.event = E; submitters_for_event(E, include_bare=True); lọc effective_email__iexact; sắp "-has_submissions", "pk\""""
    ev = object()
    p = mod.speaker_by_email(ev, "Speaker@Example.org")
    assert p.code == "P1" and p.event is ev
    assert env["calls"] == [(ev, {"include_bare": True})]
    assert env["log"] == [("filter", {"effective_email__iexact": "Speaker@Example.org"}), ("annotate", ["has_submissions"]), ("order_by", ("-has_submissions", "pk"))]


def test_bb_02_count_0(env):
    """Biên | Số hồ sơ khớp = 0 (B) | Không | speaker_by_email(E, "khong@co.org") | None"""
    env["items"] = []
    assert mod.speaker_by_email(object(), "khong@co.org") is None


def test_bb_03_count_2(env):
    """Cận biên | Số hồ sơ khớp = 2 (B+2) | Thứ tự sau sắp xếp: P_có_đề_xuất, P_không | speaker_by_email(E, "x@y.org") | Trả hồ sơ đầu tiên (P_có_đề_xuất)"""
    env["items"] = [SimpleNamespace(code="CO"), SimpleNamespace(code="KHONG")]
    assert mod.speaker_by_email(object(), "x@y.org").code == "CO"
