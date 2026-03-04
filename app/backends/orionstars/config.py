"""
OrionStars backend configuration.

All URLs, CSS selectors, and credentials are placeholders.
Replace with real values before use.
"""

# ── URLs ────────────────────────────────────────────────────────
BASE_URL = "https://orionstars.vip:8781"
LOGIN_URL = f"{BASE_URL}/default.aspx"
DASHBOARD_URL = f"{BASE_URL}/Cashier.aspx"

# ── Credentials (placeholder) ──────────────────────────────────
ADMIN_USERNAME = "TestOS159"
ADMIN_PASSWORD = "Test@159872!!"

CAPTCHA_ATTEMPTS = 5

# ── Selectors (placeholder CSS selectors) ──────────────────────
SELECTORS = {
    # Login page
    "login_form": "form#login-form",
    "username_input": "#txtLoginName",
    "password_input": "#txtLoginPass",
    "login_button": "#btnLogin",
    "captcha_img_el": "img#ImageCheck",
    "captcha_code_input": "#txtVerifyCode",

    # Dashboard indicators
    "dashboard_indicator": "iframe#frm_main_content",

    # Create accounts
    "create_account_btn": "xpath=//a[contains(text(),'Create Player')]",
    "account_username_input": "#txtAccount",
    "account_password_input": "#txtLogonPass",
    "account_confirm_password_input": "#txtLogonPass2",

    "account_submit_btn": "xpath=//a[contains(@class,'btn13') and contains(text(),'Create Player')]",

    #search
    "search_user_input": 'input[name="txtSearch"]',
    "search_btn": "a:has-text('Search')",

    # Recharge
    "recharge_amount_input": "input#txtAddGold",
    "recharge_submit_btn": 'input[type="button"][value="Recharge"]',

    # Withdraw
    "withdraw_amount_input": "input#txtAddGold",
    "withdraw_submit_btn": 'input[type="button"][value="Redeem"]',

    # Reset password
    "reset_pw_submit_btn": 'input[type="button"][value="Reset"]',
    "reset_pw_input": "input#txtConfirmPass",
    "reset_pw_confirm_input": "input#txtSureConfirmPass",

    # Freeplay
    "freeplay_amount_input": "input#freeplay-amount",
    "freeplay_submit_btn": "button#submit-freeplay",

    # Common
    "success_toast": "div.toast-success",
    "error_toast": "div.toast-error",
}
