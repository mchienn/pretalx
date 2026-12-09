"""IU-023 (change_password) — Bộ test Hộp trắng (C2).

cfg.txt: V(G) = 1, không có nhánh; 1 đường đi (gọi qua `__wrapped__`).
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace
from unittest.mock import MagicMock

from pretalx.person.domain import user as mod


def test_c2_p1_single_path(monkeypatch):
    """Đường duy nhất | change_password(user, "p") | set_password("p"); save; gửi mail; log_action"""
    monkeypatch.setattr(mod, "send_system_mail", lambda **kw: None)
    u = SimpleNamespace(email="a", locale="en", set_password=MagicMock(), save=MagicMock(), log_action=MagicMock())
    mod.change_password.__wrapped__(u, "p")
    u.set_password.assert_called_once_with("p")
    u.log_action.assert_called_once_with("pretalx.user.password.update")
