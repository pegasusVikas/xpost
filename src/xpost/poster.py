"""Core Playwright posting implementation."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import random
import time
from typing import Any

from .credentials import CredentialsError, XCredentials
from .errors import ErrorCode, message_for
from .result import PostResult
from .selectors import (
    COMPOSE_TEXTAREA_SELECTORS,
    DELETE_CONFIRM_BUTTON_SELECTORS,
    DELETE_MENU_ITEM_SELECTORS,
    LOGGED_OUT_INDICATORS,
    POST_BUTTON_SELECTORS,
    TWEET_CARET_SELECTORS,
    TWEET_NOT_FOUND_INDICATORS,
)

MAX_TWEET_CHARS = 280
DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36"
)

try:
    from playwright.sync_api import Error as PlaywrightError
    from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
    from playwright.sync_api import sync_playwright
except ImportError:
    PlaywrightError = Exception
    PlaywrightTimeoutError = TimeoutError
    sync_playwright = None


@dataclass(frozen=True)
class PosterOptions:
    headless: bool = True
    timeout_ms: int = 45_000
    debug_dir: str | Path | None = None
    dry_run: bool = False


def post_tweet(
    text: str,
    credentials: XCredentials,
    options: PosterOptions | None = None,
) -> PostResult:
    """Post one text tweet and return a stable result object."""

    validation_error = validate_tweet_text(text)
    if validation_error:
        return validation_error

    try:
        credentials.validate()
    except CredentialsError:
        return PostResult.failure(ErrorCode.CREDENTIALS_MISSING, message_for(ErrorCode.CREDENTIALS_MISSING))
    options = options or PosterOptions()

    browser = None
    context = None
    try:
        if sync_playwright is None:
            return PostResult.failure(
                ErrorCode.BROWSER_ERROR,
                "Playwright is not installed. Run `pip install x-playwright-poster`.",
            )
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                headless=options.headless,
                args=["--disable-blink-features=AutomationControlled", "--no-first-run"],
            )
            context = browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent=DEFAULT_USER_AGENT,
                locale="en-US",
            )
            context.set_default_timeout(options.timeout_ms)
            context.add_cookies(credentials.as_cookie_list())
            page = context.new_page()

            page.goto("https://x.com/home", wait_until="domcontentloaded", timeout=options.timeout_ms)
            _pause(3000, 5000)

            if _is_logged_out(page):
                _debug_screenshot(page, options.debug_dir, "not-logged-in.png")
                return PostResult.failure(ErrorCode.NOT_LOGGED_IN, message_for(ErrorCode.NOT_LOGGED_IN))

            if options.dry_run:
                return PostResult(success=True)

            page.goto("https://x.com/compose/post", wait_until="domcontentloaded", timeout=options.timeout_ms)
            _pause(2000, 4000)

            composer = _first_visible(page, COMPOSE_TEXTAREA_SELECTORS, timeout_ms=15_000)
            if composer is None:
                _debug_screenshot(page, options.debug_dir, "compose-not-found.png")
                return PostResult.failure(ErrorCode.COMPOSE_NOT_FOUND, message_for(ErrorCode.COMPOSE_NOT_FOUND))

            composer.click()
            _pause(300, 700)
            for char in text:
                page.keyboard.type(char, delay=random.randint(20, 80))
                if random.random() < 0.03:
                    _pause(80, 220)
            _pause(1000, 2000)

            post_button = _first_visible(page, POST_BUTTON_SELECTORS, timeout_ms=5_000)
            if post_button is None:
                _debug_screenshot(page, options.debug_dir, "post-button-not-found.png")
                return PostResult.failure(
                    ErrorCode.POST_BUTTON_NOT_FOUND,
                    message_for(ErrorCode.POST_BUTTON_NOT_FOUND),
                )

            if _is_button_disabled(post_button):
                _debug_screenshot(page, options.debug_dir, "post-button-disabled.png")
                return PostResult.failure(
                    ErrorCode.POST_BUTTON_DISABLED,
                    message_for(ErrorCode.POST_BUTTON_DISABLED),
                )

            try:
                with page.expect_response(
                    lambda response: "/CreateTweet" in response.url,
                    timeout=max(30_000, options.timeout_ms),
                ) as resp_info:
                    post_button.click()

                response = resp_info.value
                body = response.text()
                data = json.loads(body)
                tweet_id = extract_tweet_id(data)
                if tweet_id:
                    return PostResult.success_result(tweet_id)
                errors = data.get("errors")
                if errors:
                    return PostResult.failure(ErrorCode.X_POST_FAILED, _summarize_x_errors(errors))
                return PostResult.failure(
                    ErrorCode.UNKNOWN_RESULT,
                    "CreateTweet response did not include a tweet id or errors.",
                )
            except (PlaywrightError, json.JSONDecodeError):
                _debug_screenshot(page, options.debug_dir, "no-response.png")
                return PostResult.failure(ErrorCode.NO_RESPONSE, message_for(ErrorCode.NO_RESPONSE))
    except PlaywrightError as exc:
        return PostResult.failure(ErrorCode.BROWSER_ERROR, _safe_error_message(exc))
    finally:
        if context is not None:
            try:
                context.close()
            except PlaywrightError:
                pass
        if browser is not None:
            try:
                browser.close()
            except PlaywrightError:
                pass


def delete_tweet(
    tweet_id: str,
    credentials: XCredentials,
    options: PosterOptions | None = None,
) -> PostResult:
    """Delete one tweet by id and return a stable result object."""

    tweet_id = str(tweet_id).strip()
    if not tweet_id:
        return PostResult.failure(ErrorCode.TWEET_NOT_FOUND, message_for(ErrorCode.TWEET_NOT_FOUND))

    try:
        credentials.validate()
    except CredentialsError:
        return PostResult.failure(ErrorCode.CREDENTIALS_MISSING, message_for(ErrorCode.CREDENTIALS_MISSING))
    options = options or PosterOptions()

    browser = None
    context = None
    try:
        if sync_playwright is None:
            return PostResult.failure(
                ErrorCode.BROWSER_ERROR,
                "Playwright is not installed. Run `pip install x-playwright-poster`.",
            )
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                headless=options.headless,
                args=["--disable-blink-features=AutomationControlled", "--no-first-run"],
            )
            context = browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent=DEFAULT_USER_AGENT,
                locale="en-US",
            )
            context.set_default_timeout(options.timeout_ms)
            context.add_cookies(credentials.as_cookie_list())
            page = context.new_page()

            tweet_url = f"https://x.com/i/web/status/{tweet_id}"
            page.goto(tweet_url, wait_until="domcontentloaded", timeout=options.timeout_ms)
            _pause(3000, 5000)

            if _is_logged_out(page):
                _debug_screenshot(page, options.debug_dir, "delete-not-logged-in.png")
                return PostResult.failure(ErrorCode.NOT_LOGGED_IN, message_for(ErrorCode.NOT_LOGGED_IN))

            if _is_tweet_not_found(page):
                _debug_screenshot(page, options.debug_dir, "tweet-not-found.png")
                return PostResult.failure(ErrorCode.TWEET_NOT_FOUND, message_for(ErrorCode.TWEET_NOT_FOUND))

            if options.dry_run:
                return PostResult.success_result(tweet_id)

            caret = _first_visible(page, TWEET_CARET_SELECTORS, timeout_ms=15_000)
            if caret is None:
                _debug_screenshot(page, options.debug_dir, "tweet-caret-not-found.png")
                return PostResult.failure(ErrorCode.DELETE_MENU_NOT_FOUND, message_for(ErrorCode.DELETE_MENU_NOT_FOUND))

            caret.click()
            _pause(500, 1000)

            delete_menu_item = _first_visible(page, DELETE_MENU_ITEM_SELECTORS, timeout_ms=5_000)
            if delete_menu_item is None:
                _debug_screenshot(page, options.debug_dir, "delete-menu-not-found.png")
                return PostResult.failure(ErrorCode.DELETE_MENU_NOT_FOUND, message_for(ErrorCode.DELETE_MENU_NOT_FOUND))

            delete_menu_item.click()
            _pause(500, 1000)

            confirm_button = _first_visible(page, DELETE_CONFIRM_BUTTON_SELECTORS, timeout_ms=5_000)
            if confirm_button is None:
                _debug_screenshot(page, options.debug_dir, "delete-confirm-not-found.png")
                return PostResult.failure(
                    ErrorCode.DELETE_CONFIRM_NOT_FOUND,
                    message_for(ErrorCode.DELETE_CONFIRM_NOT_FOUND),
                )

            try:
                with page.expect_response(
                    lambda response: "/DeleteTweet" in response.url,
                    timeout=max(30_000, options.timeout_ms),
                ) as resp_info:
                    confirm_button.click()

                response = resp_info.value
                body = response.text()
                data = json.loads(body)
                if response.ok and not data.get("errors"):
                    return PostResult.success_result(tweet_id)
                errors = data.get("errors")
                if errors:
                    return PostResult.failure(ErrorCode.DELETE_FAILED, _summarize_delete_errors(errors))
                return PostResult.failure(
                    ErrorCode.UNKNOWN_RESULT,
                    "DeleteTweet response did not include a confirmed success or errors.",
                )
            except (PlaywrightError, json.JSONDecodeError):
                _debug_screenshot(page, options.debug_dir, "delete-no-response.png")
                return PostResult.failure(ErrorCode.NO_RESPONSE, "No DeleteTweet response was captured after confirming Delete.")
    except PlaywrightError as exc:
        return PostResult.failure(ErrorCode.BROWSER_ERROR, _safe_error_message(exc))
    finally:
        if context is not None:
            try:
                context.close()
            except PlaywrightError:
                pass
        if browser is not None:
            try:
                browser.close()
            except PlaywrightError:
                pass


def validate_tweet_text(text: str) -> PostResult | None:
    if not text or not text.strip():
        return PostResult.failure(ErrorCode.EMPTY_TEXT, message_for(ErrorCode.EMPTY_TEXT))
    if len(text) > MAX_TWEET_CHARS:
        return PostResult.failure(
            ErrorCode.CHARACTER_LIMIT_EXCEEDED,
            message_for(ErrorCode.CHARACTER_LIMIT_EXCEEDED),
        )
    return None


def extract_tweet_id(data: dict[str, Any]) -> str | None:
    try:
        tweet_results = data["data"]["create_tweet"]["tweet_results"]
    except (KeyError, TypeError):
        return None

    candidates = [
        tweet_results.get("result") if isinstance(tweet_results, dict) else None,
        tweet_results.get("tweet") if isinstance(tweet_results, dict) else None,
    ]
    for candidate in candidates:
        tweet_id = _find_rest_id(candidate)
        if tweet_id:
            return tweet_id
    return None


def _find_rest_id(value: Any) -> str | None:
    if isinstance(value, dict):
        rest_id = value.get("rest_id")
        if rest_id:
            return str(rest_id)
        for nested in value.values():
            found = _find_rest_id(nested)
            if found:
                return found
    elif isinstance(value, list):
        for nested in value:
            found = _find_rest_id(nested)
            if found:
                return found
    return None


def _first_visible(page: Any, selectors: list[str], timeout_ms: int) -> Any | None:
    for selector in selectors:
        locator = page.locator(selector).first
        try:
            locator.wait_for(state="visible", timeout=timeout_ms)
            return locator
        except PlaywrightTimeoutError:
            continue
    return None


def _is_logged_out(page: Any) -> bool:
    for selector in LOGGED_OUT_INDICATORS:
        try:
            if page.locator(selector).first.is_visible(timeout=2_000):
                return True
        except PlaywrightError:
            continue
    return False


def _is_tweet_not_found(page: Any) -> bool:
    for selector in TWEET_NOT_FOUND_INDICATORS:
        try:
            if page.locator(selector).first.is_visible(timeout=1_000):
                return True
        except PlaywrightError:
            continue
    return False


def _is_button_disabled(locator: Any) -> bool:
    try:
        if locator.is_disabled():
            return True
    except PlaywrightError:
        pass
    try:
        return locator.get_attribute("aria-disabled") == "true"
    except PlaywrightError:
        return False


def _debug_screenshot(page: Any, debug_dir: str | Path | None, name: str) -> None:
    if debug_dir is None:
        return
    path = Path(debug_dir)
    path.mkdir(parents=True, exist_ok=True)
    try:
        page.screenshot(path=str(path / name), full_page=True)
    except PlaywrightError:
        pass


def _summarize_x_errors(errors: Any) -> str:
    try:
        return json.dumps(errors[:2], separators=(",", ":"))[:500]
    except Exception:
        return "X returned an error while creating the tweet."


def _summarize_delete_errors(errors: Any) -> str:
    try:
        return json.dumps(errors[:2], separators=(",", ":"))[:500]
    except Exception:
        return "X returned an error while deleting the tweet."


def _safe_error_message(exc: Exception) -> str:
    message = str(exc).strip()
    if not message:
        return message_for(ErrorCode.BROWSER_ERROR)
    return message[:500]


def _pause(min_ms: int, max_ms: int) -> None:
    time.sleep(random.uniform(min_ms / 1000, max_ms / 1000))


if __name__ == "__main__":
    from .cli import main

    raise SystemExit(main())
