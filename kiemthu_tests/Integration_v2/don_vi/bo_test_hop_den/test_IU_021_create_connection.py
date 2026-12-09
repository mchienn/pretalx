"""IU-021 (create_connection) — Bộ test Hộp đen.

Biến đầu vào: address (host, port), timeout (sentinel / số), source_address (None / tuple),
all_errors (bool), danh sách địa chỉ getaddrinfo trả về (stub), kết quả should_block_access (stub),
kết quả connect từng địa chỉ (stub). Module `socket` được thay bằng stub nên không mở mạng thật.
Biên: số địa chỉ phân giải có biên B = 0: xét {0, 1, 2}. nom: 1 địa chỉ công cộng 93.184.216.34,
kết nối thành công, timeout mặc định, không source_address, all_errors False.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
"""

import socket as real_socket
from types import SimpleNamespace

import pytest

from pretalx.mail import smtp as mod


class _Sock:
    def __init__(self, af, st, pr, env):
        self.env, self.calls = env, []
        env["sockets"].append(self)

    def settimeout(self, t):
        self.calls.append(("settimeout", t))

    def bind(self, a):
        self.calls.append(("bind", a))

    def connect(self, sa):
        self.calls.append(("connect", sa))
        if sa[0] in self.env["fail"]:
            raise OSError(f"refused {sa[0]}")

    def close(self):
        self.calls.append(("close",))


@pytest.fixture
def env(monkeypatch):
    e = {"addrs": ["93.184.216.34"], "fail": set(), "block": set(), "sockets": []}
    fake_socket = SimpleNamespace(
        getaddrinfo=lambda h, p, f, t: [(2, 1, 6, "", (a, p)) for a in e["addrs"]],
        socket=lambda af, st, pr: _Sock(af, st, pr, e),
        SOCK_STREAM=real_socket.SOCK_STREAM,
        _GLOBAL_DEFAULT_TIMEOUT=real_socket._GLOBAL_DEFAULT_TIMEOUT,
    )
    monkeypatch.setattr(mod, "socket", fake_socket)
    monkeypatch.setattr(mod, "should_block_access", lambda sa: (sa[0] in e["block"], f"blocked {sa[0]}"))
    return e


def test_bb_01_all_nom(env):
    """Phân hoạch | All-nom (P1) | getaddrinfo → [93.184.216.34]; connect thành công | create_connection(("smtp.example.org", 587)) | Trả socket đã connect tới ("93.184.216.34", 587); không gọi settimeout, bind"""
    s = mod.create_connection(("smtp.example.org", 587))
    assert s.calls == [("connect", ("93.184.216.34", 587))]


def test_bb_02_timeout_and_source(env):
    """Phân hoạch | timeout, source_address: P2 (timeout 10, source ("10.0.0.5", 0)) | connect thành công | create_connection(("smtp.example.org", 587), 10, ("10.0.0.5", 0)) | socket gọi settimeout(10), bind(("10.0.0.5", 0)), connect"""
    s = mod.create_connection(("smtp.example.org", 587), 10, ("10.0.0.5", 0))
    assert s.calls == [("settimeout", 10), ("bind", ("10.0.0.5", 0)), ("connect", ("93.184.216.34", 587))]


def test_bb_03_blocked(env):
    """Phân hoạch | Địa chỉ phân giải: I1 (bị chặn – địa chỉ nội bộ) | should_block_access → True | create_connection(("internal", 25)) với getaddrinfo → [10.0.0.1] | Ném OSError("blocked 10.0.0.1"); không tạo socket"""
    env["addrs"], env["block"] = ["10.0.0.1"], {"10.0.0.1"}
    with pytest.raises(OSError, match="blocked 10.0.0.1"):
        mod.create_connection(("internal", 25))
    assert env["sockets"] == []


def test_bb_04_all_fail_last_error(env):
    """Phân hoạch | all_errors: P3 (False, mọi địa chỉ lỗi) | connect lỗi với 2 địa chỉ | create_connection(("h", 25)) với [1.1.1.1, 8.8.8.8] | Ném OSError "refused 8.8.8.8" (lỗi cuối); 2 socket đều được đóng"""
    env["addrs"] = ["1.1.1.1", "8.8.8.8"]
    env["fail"] = {"1.1.1.1", "8.8.8.8"}
    with pytest.raises(OSError, match="refused 8.8.8.8"):
        mod.create_connection(("h", 25))
    assert all(("close",) in s.calls for s in env["sockets"])


def test_bb_05_all_errors_group(env):
    """Phân hoạch | all_errors: P4 (True, mọi địa chỉ lỗi) | connect lỗi với 2 địa chỉ | create_connection(("h", 25), all_errors=True) | Ném ExceptionGroup "create_connection failed" chứa 2 OSError"""
    env["addrs"] = ["1.1.1.1", "8.8.8.8"]
    env["fail"] = {"1.1.1.1", "8.8.8.8"}
    with pytest.raises(ExceptionGroup) as ei:
        mod.create_connection(("h", 25), all_errors=True)
    assert ei.value.message == "create_connection failed" and len(ei.value.exceptions) == 2


def test_bb_06_addrs_0(env):
    """Biên | Số địa chỉ phân giải = 0 (B) | getaddrinfo → [] | create_connection(("h", 25)) | Ném OSError("getaddrinfo returns an empty list")"""
    env["addrs"] = []
    with pytest.raises(OSError, match="getaddrinfo returns an empty list"):
        mod.create_connection(("h", 25))


def test_bb_07_addrs_2_first_fails(env):
    """Cận biên | Số địa chỉ phân giải = 2 (B+2, địa chỉ đầu lỗi) | connect lỗi với 1.1.1.1 | create_connection(("h", 25)) với [1.1.1.1, 8.8.8.8] | Trả socket connect tới 8.8.8.8; socket đầu được đóng"""
    env["addrs"], env["fail"] = ["1.1.1.1", "8.8.8.8"], {"1.1.1.1"}
    s = mod.create_connection(("h", 25))
    assert s.calls == [("connect", ("8.8.8.8", 25))]
    assert ("close",) in env["sockets"][0].calls
