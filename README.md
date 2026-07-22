# xpost

Unofficial local Playwright tool for posting text to your own X account.

This project automates a local browser session. It is not affiliated with X,
does not use the official X API, is experimental, and may stop working when X
changes its website.

## Important Warnings

- Use may violate X's terms, automation rules, or developer policies.
- Your account may be rate-limited, locked, challenged, or suspended.
- `auth_token` and `ct0` are account session secrets.
- Anyone with those cookie values may be able to access your account.
- Never commit cookies, paste them into issues, or share screenshots showing them.
- For production systems or compliance-sensitive use cases, use the official X API.

## Features

- Posts one text-only tweet through a local Playwright Chromium browser.
- Deletes one of your tweets by id through a local Playwright Chromium browser.
- Requires `auth_token`; supports optional `ct0` for compatibility.
- Reads credentials from explicit CLI flags, environment variables, or `--env-file`.
- Returns stable JSON from the CLI and Python API.
- Includes a dry run that verifies credential presence and browser launch.

## Non-Goals

- No scraping.
- No engagement automation.
- No bulk posting.
- No scheduling.
- No multi-account support.
- No proxy rotation.
- No CAPTCHA solving.
- No hosted bot service.

## Installation

```bash
pip install xpost
python -m playwright install chromium
```

For local development from this repository:

```bash
pip install -e .
python -m playwright install chromium
```

## Credentials

The tool needs cookies from an X account you control:

- `X_AUTH_TOKEN` is required.
- `X_CT0` is optional, but recommended for compatibility.

To find these values:

1. Log in to `https://x.com` in your browser.
2. Open DevTools.
3. Go to Application or Storage, then Cookies, then `https://x.com`.
4. Copy only the `auth_token` cookie value.
5. Optionally copy the `ct0` cookie value.
6. Store them in environment variables or a local `.env` file.

Example `.env`:

```env
X_AUTH_TOKEN=your_auth_token_here
# X_CT0=your_ct0_here
```

Do not commit `.env`.

Credential precedence is: explicit CLI flag, environment variable, then
`--env-file` value.

## CLI Usage

Post from an argument:

```bash
x-post "hello from my local browser" --env-file .env
```

Post from stdin:

```bash
echo "hello from stdin" | x-post --stdin --env-file .env
```

Verify credential presence and Playwright browser launch without posting:

```bash
x-post --dry-run --env-file .env
```

Run with a visible browser:

```bash
x-post "hello" --env-file .env --headed
```

Delete one of your tweets by id:

```bash
x-post --delete 1234567890 --env-file .env
```

Save opt-in debug screenshots for failures:

```bash
x-post "hello" --env-file .env --debug-dir debug
```

Debug screenshots may contain account information. Treat them as sensitive.

## Python API

```python
from xpost import PosterOptions, XCredentials, post_tweet

credentials = XCredentials.from_env(".env")
result = post_tweet(
    "hello from Python",
    credentials=credentials,
    options=PosterOptions(headless=True),
)

print(result.to_json())
```

## JSON Output

Successful post:

```json
{"error_code":null,"error_message":null,"success":true,"tweet_id":"1234567890","tweet_url":"https://x.com/i/web/status/1234567890"}
```

Failure:

```json
{"error_code":"NOT_LOGGED_IN","error_message":"The provided cookies did not create an authenticated X session.","success":false,"tweet_id":null,"tweet_url":null}
```

The CLI exits with `0` on success and non-zero on failure.

## Troubleshooting

- `CREDENTIALS_MISSING`: set `X_AUTH_TOKEN` or pass `--auth-token`.
- `NOT_LOGGED_IN`: the cookie is expired, invalid, or challenged by X.
- `COMPOSE_NOT_FOUND`: X changed the compose UI or the account is blocked by an interstitial.
- `POST_BUTTON_NOT_FOUND`: X changed the button selectors.
- `POST_BUTTON_DISABLED`: X accepted the text field but would not enable posting.
- `NO_RESPONSE` or `UNKNOWN_RESULT`: the tool did not confirm a CreateTweet result, so it reports failure instead of guessing.
- `TWEET_NOT_FOUND`: the tweet does not exist, is not visible, or does not belong to this account.
- `DELETE_MENU_NOT_FOUND`: the tweet menu did not expose a delete action.
- `DELETE_CONFIRM_NOT_FOUND`: the delete confirmation button was not found.
- `DELETE_FAILED`: X returned an error from the DeleteTweet request.
- `BROWSER_ERROR`: install Chromium with `python -m playwright install chromium`.

## Limitations

X can change selectors, login flows, cookie requirements, anti-automation
behavior, or response shapes at any time. Headless browser behavior may differ
by operating system, network, account state, and browser version.

## Security

See `SECURITY.md`.

## License

MIT
