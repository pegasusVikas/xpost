"""Credential loading for X session cookies."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os
import shlex

from .errors import ErrorCode, message_for


class CredentialsError(ValueError):
    """Raised when required credentials are missing or invalid."""

    def __init__(self, message: str = message_for(ErrorCode.CREDENTIALS_MISSING)) -> None:
        super().__init__(message)
        self.error_code = ErrorCode.CREDENTIALS_MISSING


@dataclass(frozen=True)
class XCredentials:
    auth_token: str
    ct0: str | None = None

    def validate(self) -> None:
        if not self.auth_token or not self.auth_token.strip():
            raise CredentialsError()

    def as_cookie_list(self) -> list[dict[str, object]]:
        self.validate()
        cookies: list[dict[str, object]] = [
            {
                "name": "auth_token",
                "value": self.auth_token,
                "domain": ".x.com",
                "path": "/",
                "httpOnly": True,
                "secure": True,
                "sameSite": "Lax",
            }
        ]
        if self.ct0 and self.ct0.strip():
            cookies.append(
                {
                    "name": "ct0",
                    "value": self.ct0,
                    "domain": ".x.com",
                    "path": "/",
                    "httpOnly": False,
                    "secure": True,
                    "sameSite": "Lax",
                }
            )
        return cookies

    def masked(self) -> dict[str, str]:
        return {
            "auth_token": _mask(self.auth_token),
            "ct0": _mask(self.ct0),
        }

    @classmethod
    def from_env(cls, env_file: str | Path | None = None) -> "XCredentials":
        return load_credentials(env_file=env_file)


def load_credentials(
    *,
    auth_token: str | None = None,
    ct0: str | None = None,
    env_file: str | Path | None = None,
    environ: dict[str, str] | None = None,
) -> XCredentials:
    """Load credentials from explicit args, environment, and optional env file.

    Precedence is explicit argument, environment variable, then env-file value.
    Token values are never printed or embedded in exceptions.
    """

    env = dict(os.environ if environ is None else environ)
    file_values = _read_env_file(env_file) if env_file else {}

    resolved_auth_token = _first_present(auth_token, env.get("X_AUTH_TOKEN"), file_values.get("X_AUTH_TOKEN"))
    resolved_ct0 = _first_present(ct0, env.get("X_CT0"), file_values.get("X_CT0"))

    credentials = XCredentials(auth_token=resolved_auth_token or "", ct0=resolved_ct0)
    credentials.validate()
    return credentials


def _first_present(*values: str | None) -> str | None:
    for value in values:
        if value is not None and value.strip():
            return value.strip()
    return None


def _read_env_file(path: str | Path | None) -> dict[str, str]:
    if path is None:
        return {}

    values: dict[str, str] = {}
    env_path = Path(path)
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if key.startswith("export "):
            key = key.removeprefix("export ").strip()
        if key not in {"X_AUTH_TOKEN", "X_CT0"}:
            continue
        values[key] = _parse_env_value(value.strip())
    return values


def _parse_env_value(value: str) -> str:
    if not value:
        return ""
    try:
        parsed = shlex.split(value, comments=True, posix=True)
    except ValueError:
        return value.strip().strip("'\"")
    if not parsed:
        return ""
    return parsed[0]


def _mask(value: str | None) -> str:
    if not value:
        return "missing"
    if len(value) <= 8:
        return "set"
    return f"{value[:4]}...{value[-4:]}"
