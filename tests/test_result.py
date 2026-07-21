import json

from xpost.result import PostResult


def test_success_result_serializes_stable_shape() -> None:
    result = PostResult.success_result("123")

    assert result.to_dict() == {
        "success": True,
        "tweet_id": "123",
        "tweet_url": "https://x.com/i/web/status/123",
        "error_code": None,
        "error_message": None,
    }
    assert json.loads(result.to_json()) == result.to_dict()


def test_failure_result_serializes_stable_shape() -> None:
    result = PostResult.failure("NOT_LOGGED_IN", "not logged in")

    assert result.to_dict() == {
        "success": False,
        "tweet_id": None,
        "tweet_url": None,
        "error_code": "NOT_LOGGED_IN",
        "error_message": "not logged in",
    }
    assert json.loads(result.to_json()) == result.to_dict()
