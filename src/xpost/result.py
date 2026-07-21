"""Result model and JSON serialization."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json


@dataclass(frozen=True)
class PostResult:
    success: bool
    tweet_id: str | None = None
    tweet_url: str | None = None
    error_code: str | None = None
    error_message: str | None = None

    def to_dict(self) -> dict[str, object]:
        """Return the stable public output shape."""

        return asdict(self)

    def to_json(self) -> str:
        """Serialize the result as compact, stable JSON."""

        return json.dumps(self.to_dict(), sort_keys=True, separators=(",", ":"))

    @classmethod
    def success_result(cls, tweet_id: str) -> "PostResult":
        return cls(
            success=True,
            tweet_id=tweet_id,
            tweet_url=f"https://x.com/i/web/status/{tweet_id}",
            error_code=None,
            error_message=None,
        )

    @classmethod
    def failure(cls, error_code: str, error_message: str) -> "PostResult":
        return cls(
            success=False,
            tweet_id=None,
            tweet_url=None,
            error_code=error_code,
            error_message=error_message,
        )
