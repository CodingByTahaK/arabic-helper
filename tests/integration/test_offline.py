"""With the model cached, the app works with no internet (T039; FR-012).

Uses the real model. Skipped if it has not been downloaded yet (run `uv run arabic-helper` once).
"""

import ipaddress
import socket
import unicodedata

import pytest
from fastapi.testclient import TestClient

from arabic_helper.download import FILES, sha256_of
from arabic_helper.settings import model_dir

_model_file = model_dir() / "model.onnx"
pytestmark = pytest.mark.skipif(
    not _model_file.is_file() or sha256_of(_model_file) != FILES["model.onnx"][1],
    reason="model not downloaded yet: run `uv run arabic-helper` once, then rerun the tests",
)


def _is_loopback(address) -> bool:
    if isinstance(address, tuple):
        host = address[0]
        try:
            return ipaddress.ip_address(host).is_loopback
        except ValueError:
            return host == "localhost"
    return True  # Unix sockets are local


@pytest.fixture
def blocked_network(monkeypatch):
    """Make every outbound connection to a non-loopback address fail, and record attempts."""
    attempts = []
    real_connect = socket.socket.connect
    real_connect_ex = socket.socket.connect_ex
    real_getaddrinfo = socket.getaddrinfo

    def connect(self, address):
        if not _is_loopback(address):
            attempts.append(address)
            raise OSError("network blocked by test_offline")
        return real_connect(self, address)

    def connect_ex(self, address):
        if not _is_loopback(address):
            attempts.append(address)
            raise OSError("network blocked by test_offline")
        return real_connect_ex(self, address)

    def getaddrinfo(host, *args, **kwargs):
        if host not in (None, "localhost", "127.0.0.1", "::1"):
            attempts.append(host)
            raise socket.gaierror("name lookup blocked by test_offline")
        return real_getaddrinfo(host, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "connect", connect)
    monkeypatch.setattr(socket.socket, "connect_ex", connect_ex)
    monkeypatch.setattr(socket, "getaddrinfo", getaddrinfo)
    return attempts


def test_tashkil_works_with_the_network_blocked(blocked_network):
    from arabic_helper.app import app

    client = TestClient(app)
    response = client.post("/api/tashkil", json={"text": "ذهب الولد إلى المدرسة"})

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "".join(c for c in body["result"] if not unicodedata.combining(c)) == (
        "ذهب الولد إلى المدرسة"
    )
    assert body["result"] != "ذهب الولد إلى المدرسة"
    assert blocked_network == [], f"the app tried to reach {blocked_network}"


def test_the_block_really_works(blocked_network):
    with pytest.raises(OSError):
        socket.create_connection(("example.com", 80), timeout=1)
