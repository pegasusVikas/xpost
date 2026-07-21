from pathlib import Path

import pytest

from xpost.credentials import CredentialsError, XCredentials, load_credentials


def test_load_credentials_from_environment() -> None:
    credentials = load_credentials(environ={"X_AUTH_TOKEN": "auth", "X_CT0": "ct0"})

    assert credentials.auth_token == "auth"
    assert credentials.ct0 == "ct0"


def test_cli_values_override_environment_and_env_file(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("X_AUTH_TOKEN=file_auth\nX_CT0=file_ct0\n", encoding="utf-8")

    credentials = load_credentials(
        auth_token="cli_auth",
        ct0="cli_ct0",
        env_file=env_file,
        environ={"X_AUTH_TOKEN": "env_auth", "X_CT0": "env_ct0"},
    )

    assert credentials.auth_token == "cli_auth"
    assert credentials.ct0 == "cli_ct0"


def test_environment_overrides_env_file(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("X_AUTH_TOKEN=file_auth\nX_CT0=file_ct0\n", encoding="utf-8")

    credentials = load_credentials(env_file=env_file, environ={"X_AUTH_TOKEN": "env_auth"})

    assert credentials.auth_token == "env_auth"
    assert credentials.ct0 == "file_ct0"


def test_env_file_supports_quotes_and_export(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        "export X_AUTH_TOKEN='quoted auth'\nX_CT0=\"quoted_ct0\" # comment\n",
        encoding="utf-8",
    )

    credentials = load_credentials(env_file=env_file, environ={})

    assert credentials.auth_token == "quoted auth"
    assert credentials.ct0 == "quoted_ct0"


def test_missing_auth_token_fails_fast() -> None:
    with pytest.raises(CredentialsError) as exc_info:
        load_credentials(environ={})

    assert exc_info.value.error_code == "CREDENTIALS_MISSING"


def test_auth_token_only_cookie_works() -> None:
    cookies = XCredentials(auth_token="auth").as_cookie_list()

    assert [cookie["name"] for cookie in cookies] == ["auth_token"]


def test_ct0_cookie_is_optional_but_supported() -> None:
    cookies = XCredentials(auth_token="auth", ct0="ct0").as_cookie_list()

    assert [cookie["name"] for cookie in cookies] == ["auth_token", "ct0"]


def test_mask_does_not_echo_full_token() -> None:
    masked = XCredentials(auth_token="abcdefghijklmnop", ct0=None).masked()

    assert masked["auth_token"] == "abcd...mnop"
    assert masked["ct0"] == "missing"
