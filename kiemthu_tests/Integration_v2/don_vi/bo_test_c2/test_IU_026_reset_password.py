"""IU-026 (reset_password) — Bộ test Hộp trắng (C2).

cfg.txt: V(G) = 1 (`mail_text or …` không là nhánh của coverage.py); 1 đường đi (gọi qua `__wrapped__`).
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

from pretalx.person.domain import user as mod


def test_c2_p1_single_path(monkeypatch):
    """Đường duy nhất | reset_password(user) | token 32 ký tự; save; gửi mail; log_action"""
    sent = []
    monkeypatch.setattr(mod, "get_password_reset_url", lambda u, **kw: "URL")
    monkeypatch.setattr(mod, "send_system_mail", lambda **kw: sent.append(kw))
    u = SimpleNamespace(email="a", locale="en", save=MagicMock(), log_action=MagicMock())
    mod.reset_password.__wrapped__(u)
    assert len(u.pw_reset_token) == 32 and len(sent) == 1
    u.log_action.assert_called_once()
