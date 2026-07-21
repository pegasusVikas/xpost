from xpost.poster import extract_tweet_id


def test_extract_tweet_id_from_result_rest_id() -> None:
    data = {
        "data": {
            "create_tweet": {
                "tweet_results": {
                    "result": {
                        "rest_id": "12345",
                    }
                }
            }
        }
    }

    assert extract_tweet_id(data) == "12345"


def test_extract_tweet_id_from_nested_tweet() -> None:
    data = {
        "data": {
            "create_tweet": {
                "tweet_results": {
                    "result": {
                        "tweet": {
                            "rest_id": "67890",
                        }
                    }
                }
            }
        }
    }

    assert extract_tweet_id(data) == "67890"


def test_extract_tweet_id_from_tweet_fallback() -> None:
    data = {
        "data": {
            "create_tweet": {
                "tweet_results": {
                    "tweet": {
                        "rest_id": "24680",
                    }
                }
            }
        }
    }

    assert extract_tweet_id(data) == "24680"


def test_extract_tweet_id_returns_none_for_errors() -> None:
    assert extract_tweet_id({"errors": [{"message": "failed"}]}) is None
