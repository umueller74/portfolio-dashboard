import sys
import types

import pytest

from fetcher import auth_hermes

URL = "https://mcp.example/mcp"


@pytest.fixture
def hermes(monkeypatch):
    """Fake Hermes modules; `provider` is what its OAuth manager returns, `calls` what it was asked for."""
    state = types.SimpleNamespace(provider=object(), calls=[])

    class MCPOAuthManager:
        def get_or_build_provider(self, name, url, config):
            state.calls.append((name, url, config))
            return state.provider

    manager = types.ModuleType("tools.mcp_oauth_manager")
    manager.MCPOAuthManager = MCPOAuthManager
    monkeypatch.setitem(sys.modules, "tools", types.ModuleType("tools"))
    monkeypatch.setitem(sys.modules, "tools.mcp_oauth_manager", manager)
    monkeypatch.setattr(auth_hermes, "bootstrap", lambda: None)
    return state


def test_build_auth_uses_hermes_oauth_manager(hermes):
    assert auth_hermes.build_auth(URL) is hermes.provider
    assert hermes.calls == [("scalable", URL, {"redirect_port": 8765})]


def test_build_auth_fails_when_hermes_has_no_oauth_support(hermes):
    hermes.provider = None
    with pytest.raises(RuntimeError, match="OAuth"):
        auth_hermes.build_auth(URL)
