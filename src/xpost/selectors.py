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

TWEET_CARET_SELECTORS = [
    "[data-testid='tweet'] [data-testid='caret']",
    "article[data-testid='tweet'] [data-testid='caret']",
    "[data-testid='caret']",
]

DELETE_MENU_ITEM_SELECTORS = [
    "[role='menuitem']:has-text('Delete')",
    "[data-testid='Dropdown'] [role='menuitem']:has-text('Delete')",
    "div[role='menuitem']:has-text('Delete')",
]

DELETE_CONFIRM_BUTTON_SELECTORS = [
    "[data-testid='confirmationSheetConfirm']",
    "button:has-text('Delete')",
    "div[role='button']:has-text('Delete')",
]

TWEET_NOT_FOUND_INDICATORS = [
    "text=This Post is unavailable",
    "text=This Tweet is unavailable",
    "text=Hmm...this page doesn’t exist",
    "text=Hmm...this page doesn't exist",
    "text=Something went wrong",
]

LOGGED_OUT_INDICATORS = [
    "text=Happening now",
    "text=Sign in to X",
    "text=Continue with phone",
    "text=Create account",
    "input[autocomplete='username']",
    "a[href='/login']",
]
