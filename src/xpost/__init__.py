"""Unofficial local Playwright tool for posting text to your own X account."""

from .credentials import CredentialsError, XCredentials, load_credentials
from .poster import MAX_TWEET_CHARS, PosterOptions, delete_tweet, post_tweet, validate_tweet_text
from .result import PostResult

__all__ = [
    "CredentialsError",
    "MAX_TWEET_CHARS",
    "PostResult",
    "PosterOptions",
    "XCredentials",
    "delete_tweet",
    "load_credentials",
    "post_tweet",
    "validate_tweet_text",
]
