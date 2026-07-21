from xpost import PosterOptions, XCredentials, post_tweet


credentials = XCredentials.from_env(".env")
result = post_tweet(
    "hello from x-playwright-poster",
    credentials=credentials,
    options=PosterOptions(headless=True),
)
print(result.to_json())
