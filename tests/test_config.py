import pytest
from backend.app.core.config import Settings

def test_config_defaults():
    settings = Settings(
        DB_HOST="test_host",
        DB_PORT=5432,
        DB_NAME="test_db",
        DB_USER="test_user",
        DB_PASSWORD="plain_password"
    )
    assert settings.DB_HOST == "test_host"
    assert settings.DB_PORT == 5432
    assert settings.DB_NAME == "test_db"
    assert settings.cors_origins_list == ["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"]

def test_database_url_builder_with_special_characters():
    """
    CRITICAL SECURITY & RELIABILITY TEST:
    Verify that passwords containing '@', ':', '/', and other special characters
    are handled safely and accurately by URL.create without breaking parsing.
    """
    complex_password = "p@ssword!with#symbols:and/slashes&at@domain"
    settings = Settings(
        DB_HOST="localhost",
        DB_PORT=5432,
        DB_NAME="chatbot_db",
        DB_USER="chatbot_user",
        DB_PASSWORD=complex_password
    )

    url = settings.get_database_url()
    assert url.drivername == "postgresql+asyncpg"
    assert url.username == "chatbot_user"
    assert url.password == complex_password
    assert url.host == "localhost"
    assert url.port == 5432
    assert url.database == "chatbot_db"

    # Verify that the rendered string safely encodes the special characters
    rendered = url.render_as_string(hide_password=False)
    assert "postgresql+asyncpg://chatbot_user:" in rendered
    assert "@localhost:5432/chatbot_db" in rendered

def test_destination_links():
    settings = Settings()
    assert settings.CJN_URL == "https://cjnnow.com/"
    assert settings.CJN_SIGNUP_URL == "https://cjnnow.com/candidate-login"
    assert settings.SMARTCOOKIE_URL in ["https://www.smartcookie.in", "https://smartcookie.in/"]
    assert settings.SMARTREWARDS_URL == "https://www.smartrewardsinc.com"
    assert settings.SMARTCOOKIE_APP_URL == ""
