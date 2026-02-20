import os

from extralit_server.settings import Settings


def test_cors_origins_default_is_secure():
    """Verify that the default cors_origins is secure (empty)."""
    # Temporarily unset env var to test default
    original_env = os.environ.get("EXTRALIT_CORS_ORIGINS")
    if original_env:
        del os.environ["EXTRALIT_CORS_ORIGINS"]

    try:
        settings = Settings()
        assert settings.cors_origins == []
    finally:
        if original_env:
            os.environ["EXTRALIT_CORS_ORIGINS"] = original_env

def test_cors_origins_override():
    """Verify that cors_origins can be overridden by environment variable."""
    original_env = os.environ.get("EXTRALIT_CORS_ORIGINS")

    # Test setting it to a specific origin
    os.environ["EXTRALIT_CORS_ORIGINS"] = '["http://example.com"]'

    try:
        settings = Settings()
        assert settings.cors_origins == ["http://example.com"]
    finally:
        if original_env:
            os.environ["EXTRALIT_CORS_ORIGINS"] = original_env
        else:
            del os.environ["EXTRALIT_CORS_ORIGINS"]
