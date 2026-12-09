"""IU-017 (send_system_mail) — Bộ test Hộp trắng (C2).

cfg.txt: V(G) = 1, không có nhánh; 1 đường đi.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from types import SimpleNamespace

from pretalx.mail.domain import send as mod


def test_c2_p1_single_path(monkeypatch):
    """Đường duy nhất | send_system_mail(subject="s", text="t", to="a@x") | send_transient(mail to="a@x", force_global_backend=True)"""
    sent = []
    monkeypatch.setattr(mod, "render_to_mail", lambda **kw: SimpleNamespace(to=None))
    monkeypatch.setattr(mod, "send_transient", lambda m, **kw: sent.append((m.to, kw)))
    mod.send_system_mail(subject="s", text="t", to="a@x")
    assert sent == [("a@x", {"force_global_backend": True})]
