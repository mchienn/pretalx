"""IU-013 (build_trusted_mail) — Bộ test Hộp trắng (C2).

cfg.txt: V(G) = 1, không có nhánh; 1 đường đi.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

from pretalx.mail.domain.render import build_trusted_mail


def test_c2_p1_single_path():
    """Đường duy nhất | build_trusted_mail(event=None, to="a@x", subject="s", text="t") | QueuedMail to "a@x", subject "s", text "t\""""
    m = build_trusted_mail(event=None, to="a@x", subject="s", text="t")
    assert (m.to, m.subject, m.text) == ("a@x", "s", "t")
