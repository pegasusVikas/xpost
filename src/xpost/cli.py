"""Command-line interface for x-playwright-poster."""

from __future__ import annotations

import argparse
import sys

from .credentials import CredentialsError, load_credentials
from .errors import ErrorCode, message_for
from .poster import PosterOptions, delete_tweet, post_tweet, validate_tweet_text
from .result import PostResult


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    text = ""
    if args.stdin:
        text = sys.stdin.read()
    elif args.text:
        text = args.text

    try:
        credentials = load_credentials(
            auth_token=args.auth_token,
            ct0=args.ct0,
            env_file=args.env_file,
        )
    except (CredentialsError, OSError):
        result = PostResult.failure(ErrorCode.CREDENTIALS_MISSING, message_for(ErrorCode.CREDENTIALS_MISSING))
        print(result.to_json())
        return 1

    if args.dry_run:
        result = _dry_run(credentials, args)
    elif args.delete:
        result = delete_tweet(
            args.delete,
            credentials=credentials,
            options=PosterOptions(
                headless=not args.headed,
                timeout_ms=args.timeout * 1000,
                debug_dir=args.debug_dir,
                dry_run=False,
            ),
        )
    else:
        validation_error = validate_tweet_text(text)
        if validation_error:
            print(validation_error.to_json())
            return 1
        result = post_tweet(
            text,
            credentials=credentials,
            options=PosterOptions(
                headless=not args.headed,
                timeout_ms=args.timeout * 1000,
                debug_dir=args.debug_dir,
                dry_run=False,
            ),
        )

    print(result.to_json())
    return 0 if result.success else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="x-post",
        description="Unofficial local Playwright tool for posting text to your own X account.",
    )
    parser.add_argument("text", nargs="?", help="Tweet text to post.")
    parser.add_argument("--delete", metavar="TWEET_ID", help="Delete one of your tweets by id.")
    parser.add_argument("--stdin", action="store_true", help="Read tweet text from stdin.")
    parser.add_argument("--dry-run", action="store_true", help="Verify credentials and browser without posting.")
    parser.add_argument("--env-file", help="Load X_AUTH_TOKEN and X_CT0 from a specific .env file.")
    parser.add_argument("--auth-token", help="X auth_token cookie value. Prefer env vars or .env files.")
    parser.add_argument("--ct0", help="Optional X ct0 cookie value.")
    parser.add_argument("--headed", action="store_true", help="Run Chromium with a visible browser window.")
    parser.add_argument("--debug-dir", help="Directory for opt-in debug screenshots.")
    parser.add_argument("--timeout", type=int, default=45, help="Browser timeout in seconds. Default: 45.")
    return parser


def _dry_run(credentials, args: argparse.Namespace) -> PostResult:
    try:
        try:
            from playwright.sync_api import Error as PlaywrightError
            from playwright.sync_api import sync_playwright
        except ImportError:
            return PostResult.failure(
                ErrorCode.BROWSER_ERROR,
                "Playwright is not installed. Run `pip install x-playwright-poster`.",
            )

        credentials.validate()
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=not args.headed)
            browser.close()
        return PostResult(success=True)
    except PlaywrightError as exc:
        message = str(exc).strip()[:500] or message_for(ErrorCode.BROWSER_ERROR)
        return PostResult.failure(ErrorCode.BROWSER_ERROR, message)


if __name__ == "__main__":
    raise SystemExit(main())
