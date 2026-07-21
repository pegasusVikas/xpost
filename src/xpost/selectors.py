"""Centralized selectors for X's web UI."""

COMPOSE_TEXTAREA_SELECTORS = [
    "[data-testid^='tweetTextarea_']",
    "[data-testid='tweetTextarea_0']",
    "div[role='textbox'][contenteditable='true']",
    "[aria-label='Post text']",
    "[aria-label='Tweet text']",
]

POST_BUTTON_SELECTORS = [
    "[data-testid='tweetButton']",
    "[data-testid='tweetButtonInline']",
    "button:has-text('Post')",
    "button:has-text('Tweet')",
    "div[role='button']:has-text('Post')",
    "div[role='button']:has-text('Tweet')",
]

LOGGED_OUT_INDICATORS = [
    "text=Happening now",
    "text=Sign in to X",
    "text=Continue with phone",
    "text=Create account",
    "input[autocomplete='username']",
    "a[href='/login']",
]
