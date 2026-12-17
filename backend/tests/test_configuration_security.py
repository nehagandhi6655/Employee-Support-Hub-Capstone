import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import (
    PROJECT_ROOT,
    Settings,
    _resolve_settings_env_file,
    validate_production_authentication,
)


def test_settings_env_file_is_resolved_from_project_root():
    assert _resolve_settings_env_file(None) == (
        PROJECT_ROOT / ".env",
        PROJECT_ROOT / ".env.development",
    )


def test_missing_explicit_env_file_fails_closed(tmp_path):
    with pytest.raises(FileNotFoundError, match="SUPPORT_HUB_ENV_FILE"):
        _resolve_settings_env_file(str(tmp_path / "missing.env"))


def test_production_rejects_default_jwt_secret():
    settings = Settings(_env_file=None, app_env="production", debug=False)

    with pytest.raises(ValueError, match="JWT_SECRET_KEY") as error:
        validate_production_authentication(settings)

    assert "development-only-change-this-secret" not in str(error.value)


def test_production_accepts_configured_secret_and_disabled_debug():
    settings = Settings(
        _env_file=None,
        app_env="production",
        debug=False,
        jwt_secret_key="a" * 48,
    )

    validate_production_authentication(settings)


def test_production_rejects_debug_mode():
    settings = Settings(
        _env_file=None,
        app_env="production",
        debug=True,
        jwt_secret_key="sensitive-test-value-" + "x" * 40,
    )

    with pytest.raises(ValueError, match="DEBUG") as error:
        validate_production_authentication(settings)

    assert settings.jwt_secret_key not in str(error.value)
