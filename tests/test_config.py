from app.config import get_settings


def test_settings_defaults():
    settings = get_settings()
    assert settings.default_model
    assert settings.sqlcl_mcp_host == "sqlcl-mcp"
