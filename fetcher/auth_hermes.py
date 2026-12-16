import sys

HERMES_DIR = "/home/hermes/.hermes/hermes-agent"
SERVER = "scalable"
REDIRECT_PORT = 8765  # same as mcp_servers.scalable.oauth.redirect_port in Hermes' config


def bootstrap() -> None:
    """Make Hermes' dependencies (`mcp`, `tools.mcp_oauth_manager`) importable. Call before importing `mcp`."""
    if HERMES_DIR not in sys.path:
        sys.path.insert(0, HERMES_DIR)
    import hermes_bootstrap  # noqa: F401  (adds Hermes' venv with `mcp` to sys.path)


def build_auth(url: str):
    """OAuth provider backed by Hermes' token store. Raises if no cached tokens exist."""
    bootstrap()
    from tools.mcp_oauth_manager import MCPOAuthManager

    # A new manager per call: Hermes' shared one caches the provider, but the listener runs each call in its own loop.
    auth = MCPOAuthManager().get_or_build_provider(SERVER, url, {"redirect_port": REDIRECT_PORT})
    if auth is None:
        raise RuntimeError("Hermes' MCP OAuth support is unavailable")
    return auth
