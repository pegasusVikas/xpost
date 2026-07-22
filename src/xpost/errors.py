"""Stable error codes for x-playwright-poster."""

from __future__ import annotations

from enum import StrEnum


class ErrorCode(StrEnum):
    EMPTY_TEXT = "EMPTY_TEXT"
    CHARACTER_LIMIT_EXCEEDED = "CHARACTER_LIMIT_EXCEEDED"
    NOT_LOGGED_IN = "NOT_LOGGED_IN"
    COMPOSE_NOT_FOUND = "COMPOSE_NOT_FOUND"
    POST_BUTTON_NOT_FOUND = "POST_BUTTON_NOT_FOUND"
    POST_BUTTON_DISABLED = "POST_BUTTON_DISABLED"
    NO_RESPONSE = "NO_RESPONSE"
    X_POST_FAILED = "X_POST_FAILED"
    TWEET_NOT_FOUND = "TWEET_NOT_FOUND"
    DELETE_MENU_NOT_FOUND = "DELETE_MENU_NOT_FOUND"
    DELETE_CONFIRM_NOT_FOUND = "DELETE_CONFIRM_NOT_FOUND"
    DELETE_FAILED = "DELETE_FAILED"
    BROWSER_ERROR = "BROWSER_ERROR"
    CREDENTIALS_MISSING = "CREDENTIALS_MISSING"
    UNKNOWN_RESULT = "UNKNOWN_RESULT"


ERROR_MESSAGES: dict[str, str] = {
    ErrorCode.EMPTY_TEXT: "Tweet text cannot be empty.",
    ErrorCode.CHARACTER_LIMIT_EXCEEDED: "Tweet text exceeds the 280 character limit.",
    ErrorCode.NOT_LOGGED_IN: "The provided cookies did not create an authenticated X session.",
    ErrorCode.COMPOSE_NOT_FOUND: "Could not find the X compose text area.",
    ErrorCode.POST_BUTTON_NOT_FOUND: "Could not find the X post button.",
    ErrorCode.POST_BUTTON_DISABLED: "The X post button is disabled.",
    ErrorCode.NO_RESPONSE: "No CreateTweet response was captured after clicking Post.",
    ErrorCode.X_POST_FAILED: "X returned an error while creating the tweet.",
    ErrorCode.TWEET_NOT_FOUND: "The tweet does not exist, is not visible, or does not belong to this account.",
    ErrorCode.DELETE_MENU_NOT_FOUND: "Could not find the tweet delete menu item.",
    ErrorCode.DELETE_CONFIRM_NOT_FOUND: "Could not find the delete confirmation button.",
    ErrorCode.DELETE_FAILED: "X returned an error while deleting the tweet.",
    ErrorCode.BROWSER_ERROR: "Browser automation failed.",
    ErrorCode.CREDENTIALS_MISSING: "X_AUTH_TOKEN is required.",
    ErrorCode.UNKNOWN_RESULT: "The post result is uncertain; success was not confirmed.",
}


def message_for(code: str) -> str:
    """Return a stable default message for an error code."""

    return ERROR_MESSAGES.get(code, "Unknown error.")


def is_known_error_code(code: str) -> bool:
    """Return whether a code is part of the public error contract."""

    return code in ERROR_MESSAGES
