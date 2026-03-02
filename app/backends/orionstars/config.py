"""
OrionStars backend configuration.

All URLs, CSS selectors, and credentials are placeholders.
Replace with real values before use.
"""

# ── URLs ────────────────────────────────────────────────────────
BASE_URL = "https://orionstars.example.com"
LOGIN_URL = f"{BASE_URL}/login"
DASHBOARD_URL = f"{BASE_URL}/dashboard"

# ── Credentials (placeholder) ──────────────────────────────────
ADMIN_USERNAME = "admin_placeholder"
ADMIN_PASSWORD = "password_placeholder"

# ── Selectors (placeholder CSS selectors) ──────────────────────
SELECTORS = {
    # Login page
    "login_form": "form#login-form",
    "username_input": "input[name='username']",
    "password_input": "input[name='password']",
    "login_button": "button[type='submit']",

    # Dashboard indicators
    "dashboard_indicator": "div.dashboard-container",

    # Create accounts
    "create_account_btn": "button#create-account",
    "account_username_input": "input#new-username",
    "account_submit_btn": "button#submit-create",

    # Recharge
    "search_user_input": "input#search-user",
    "recharge_amount_input": "input#recharge-amount",
    "recharge_submit_btn": "button#submit-recharge",

    # Withdraw
    "withdraw_amount_input": "input#withdraw-amount",
    "withdraw_submit_btn": "button#submit-withdraw",

    # Reset password
    "reset_pw_btn": "button#reset-password",
    "new_password_input": "input#new-password",
    "reset_pw_submit_btn": "button#submit-reset",

    # Freeplay
    "freeplay_amount_input": "input#freeplay-amount",
    "freeplay_submit_btn": "button#submit-freeplay",

    # Common
    "success_toast": "div.toast-success",
    "error_toast": "div.toast-error",
}
