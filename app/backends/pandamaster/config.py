"""
PandaMaster backend configuration.
All URLs, selectors, and credentials are placeholders.
"""

BASE_URL = "https://pandamaster.example.com"
LOGIN_URL = f"{BASE_URL}/login"
DASHBOARD_URL = f"{BASE_URL}/dashboard"

ADMIN_USERNAME = "admin_placeholder"
ADMIN_PASSWORD = "password_placeholder"

SELECTORS = {
    "login_form": "form#login-form",
    "username_input": "input[name='username']",
    "password_input": "input[name='password']",
    "login_button": "button[type='submit']",
    "dashboard_indicator": "div.dashboard-container",
    "create_account_btn": "button#create-account",
    "account_username_input": "input#new-username",
    "account_submit_btn": "button#submit-create",
    "search_user_input": "input#search-user",
    "recharge_amount_input": "input#recharge-amount",
    "recharge_submit_btn": "button#submit-recharge",
    "withdraw_amount_input": "input#withdraw-amount",
    "withdraw_submit_btn": "button#submit-withdraw",
    "reset_pw_btn": "button#reset-password",
    "new_password_input": "input#new-password",
    "reset_pw_submit_btn": "button#submit-reset",
    "freeplay_amount_input": "input#freeplay-amount",
    "freeplay_submit_btn": "button#submit-freeplay",
    "success_toast": "div.toast-success",
    "error_toast": "div.toast-error",
}
