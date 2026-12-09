"""IU-002 (actions_by) — Bộ test Hộp trắng (C2).

cfg.txt: V(G) = 1, không có nhánh; 1 đường đi.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from pretalx.common.domain.queries import log as mod
from pretalx.common.models import ActivityLog


def test_c2_p1_single_path(monkeypatch):
    """Đường duy nhất | actions_by(None), generic_event_prefetch → stub | QuerySet ActivityLog, select_related "event\""""
    monkeypatch.setattr(mod, "generic_event_prefetch", lambda: "STUB")
    qs = mod.actions_by(None)
    assert qs.model is ActivityLog and qs.query.select_related == {"event": {}}
