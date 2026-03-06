"""
GameRoom backend configuration.
All URLs, selectors, and credentials are placeholders.
"""

BASE_URL = "https://agentserver1.gameroom777.com"
LOGIN_URL = f"{BASE_URL}/admin/login"
DASHBOARD_URL = f"{BASE_URL}/admin"

CAPTCHA_ATTEMPTS=5

ADMIN_USERNAME = "TestGR159"
ADMIN_PASSWORD = "TestGR1122@"

SELECTORS = {
    "login_form": "form#login-form",
    "username_input": 'input[name="username"]',
    "password_input": 'input[name="password"]',
    "captcha_img_el": "div#captchaImg",
    "captcha_code_input": 'input[name="captcha"]',
    "login_button": 'button:has-text("Login")',
    "dashboard_indicator": 'a#logout',
    "create_account_btn": 'button[lay-event="add"]',
    "account_username_input": 'input[name="username"][type="text"][autocomplete="off"][lay-verify="required"]',
    "account_password_input": 'input#password[name="password"]',
    "account_confirm_password_input": 'input[name="password_confirmation"]',
    "account_submit_btn": 'button:has-text("Submit")',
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
