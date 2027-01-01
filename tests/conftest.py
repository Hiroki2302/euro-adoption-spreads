import pytest
import requests


@pytest.fixture(autouse=True)
def _no_network(monkeypatch):
    """Fail any test that tries to reach the network through requests."""

    def blocked(*args, **kwargs):
        raise AssertionError("network access attempted in tests")

    monkeypatch.setattr(requests, "get", blocked)
    monkeypatch.setattr(requests.Session, "request", blocked)
