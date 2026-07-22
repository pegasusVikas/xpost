from xpost.errors import ERROR_MESSAGES, ErrorCode, is_known_error_code, message_for
from xpost.credentials import XCredentials
from xpost.poster import MAX_TWEET_CHARS, delete_tweet, post_tweet, validate_tweet_text


def test_required_error_codes_exist() -> None:
    expected = {
        "EMPTY_TEXT",
        "CHARACTER_LIMIT_EXCEEDED",
        "NOT_LOGGED_IN",
        "COMPOSE_NOT_FOUND",
        "POST_BUTTON_NOT_FOUND",
        "POST_BUTTON_DISABLED",
        "NO_RESPONSE",
        "X_POST_FAILED",
        "TWEET_NOT_FOUND",
        "DELETE_MENU_NOT_FOUND",
        "DELETE_CONFIRM_NOT_FOUND",
        "DELETE_FAILED",
        "BROWSER_ERROR",
        "CREDENTIALS_MISSING",
        "UNKNOWN_RESULT",
    }

    assert expected == {code.value for code in ErrorCode}
    assert expected == set(ERROR_MESSAGES)


def test_message_lookup() -> None:
    assert message_for("EMPTY_TEXT") == "Tweet text cannot be empty."
    assert message_for("DOES_NOT_EXIST") == "Unknown error."
    assert is_known_error_code("BROWSER_ERROR")
    assert not is_known_error_code("DOES_NOT_EXIST")


def test_empty_text_validation() -> None:
    result = validate_tweet_text("  \n\t")

    assert result is not None
    assert result.success is False
    assert result.error_code == "EMPTY_TEXT"


def test_character_limit_validation() -> None:
    result = validate_tweet_text("x" * (MAX_TWEET_CHARS + 1))

    assert result is not None
    assert result.success is False
    assert result.error_code == "CHARACTER_LIMIT_EXCEEDED"


def test_valid_text_passes_validation() -> None:
    assert validate_tweet_text("hello") is None


def test_post_tweet_maps_missing_credentials_before_browser_launch() -> None:
    result = post_tweet("hello", XCredentials(auth_token=""))

    assert result.success is False
    assert result.error_code == "CREDENTIALS_MISSING"


def test_delete_tweet_maps_missing_credentials_before_browser_launch() -> None:
    result = delete_tweet("123", XCredentials(auth_token=""))

    assert result.success is False
    assert result.error_code == "CREDENTIALS_MISSING"


def test_delete_tweet_requires_tweet_id_before_browser_launch() -> None:
    result = delete_tweet("", XCredentials(auth_token="token"))

    assert result.success is False
    assert result.error_code == "TWEET_NOT_FOUND"
