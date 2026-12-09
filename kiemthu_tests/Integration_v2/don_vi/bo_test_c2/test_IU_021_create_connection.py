"""IU-021 (create_connection) — Bộ test Hộp trắng (C2), thiết kế từ cfg.txt (V(G) = 10).

Cấu hình coverage của pretalx loại cả hàm này (dòng `def` có chú thích `noqa`), nên nhánh của nó được
đo bằng cấu hình riêng `coverage_khong_loai_noqa.toml` (giống cấu hình gốc, chỉ bỏ quy tắc loại `noqa`).
Module `socket` và should_block_access → stub.
Docstring mỗi test: Nhánh mục tiêu | Input | EO
"""

import socket as real_socket
from types import SimpleNamespace

import pytest

from pretalx.mail import smtp as mod


class _Sock:
    def __init__(self, env):
        self.env, self.calls = env, []
        env["sockets"].append(self)

    def settimeout(self, t):
        self.calls.append("settimeout")

    def bind(self, a):
        self.calls.append("bind")

    def connect(self, sa):
        if sa[0] in self.env["fail"]:
            raise OSError("refused " + sa[0])
        self.calls.append("connect")

    def close(self):
        self.calls.append("close")


@pytest.fixture
def env(monkeypatch):
    e = {"addrs": [], "fail": set(), "block": set(), "sockets": [], "socket_error": False}

    def make_socket(af, st, pr):
        if e["socket_error"]:
            raise OSError("no socket")
        return _Sock(e)

    monkeypatch.setattr(mod, "socket", SimpleNamespace(
        getaddrinfo=lambda h, p, f, t: [(2, 1, 6, "", (a, p)) for a in e["addrs"]],
        socket=make_socket, SOCK_STREAM=real_socket.SOCK_STREAM,
        _GLOBAL_DEFAULT_TIMEOUT=real_socket._GLOBAL_DEFAULT_TIMEOUT,
    ))
    monkeypatch.setattr(mod, "should_block_access", lambda sa: (sa[0] in e["block"], "blocked"))
    return e


def test_c2_p1_empty(env):
    """L33→L59 (thoát vòng lặp); L59→L68 (Sai) | create_connection(("h", 25)), getaddrinfo → [] | Ném OSError("getaddrinfo returns an empty list")"""
    with pytest.raises(OSError, match="empty list"):
        mod.create_connection(("h", 25))


def test_c2_p2_blocked(env):
    """L33→L34 (lặp); L37→L38 (Đúng) | create_connection(("h", 25)), địa chỉ 10.0.0.1 bị chặn | Ném OSError("blocked")"""
    env["addrs"], env["block"] = ["10.0.0.1"], {"10.0.0.1"}
    with pytest.raises(OSError, match="blocked"):
        mod.create_connection(("h", 25))


def test_c2_p3_connect_with_timeout_and_source(env):
    """L37→L40 (Sai); L43→L44 (Đúng); L45→L46 (Đúng) | create_connection(("h", 25), 5, ("1.2.3.4", 0)), connect thành công | socket gọi settimeout, bind, connect"""
    env["addrs"] = ["8.8.8.8"]
    assert mod.create_connection(("h", 25), 5, ("1.2.3.4", 0)).calls == ["settimeout", "bind", "connect"]


def test_c2_p4_connect_defaults(env):
    """L43→L45 (Sai); L45→L47 (Sai) | create_connection(("h", 25)), connect thành công | socket chỉ gọi connect"""
    env["addrs"] = ["8.8.8.8"]
    assert mod.create_connection(("h", 25)).calls == ["connect"]


def test_c2_p5_fail_then_last_error(env):
    """L52→L53; L53→L54 (Đúng); L56→L57 (Đúng); L57→L33; L59→L60 (Đúng); L61→L62 (Đúng) | create_connection(("h", 25)), 1 địa chỉ connect lỗi | Ném OSError("refused 1.1.1.1"); socket được đóng"""
    env["addrs"], env["fail"] = ["1.1.1.1"], {"1.1.1.1"}
    with pytest.raises(OSError, match="refused 1.1.1.1"):
        mod.create_connection(("h", 25))
    assert env["sockets"][0].calls == ["close"]


def test_c2_p6_socket_error_all_errors(env):
    """L53→L55 (Sai); L56→L33 (Sai); L61→L63 (Sai) | create_connection(("h", 25), all_errors=True), socket.socket ném OSError | Ném ExceptionGroup("create_connection failed")"""
    env["addrs"], env["socket_error"] = ["1.1.1.1"], True
    with pytest.raises(ExceptionGroup, match="create_connection failed"):
        mod.create_connection(("h", 25), all_errors=True)
