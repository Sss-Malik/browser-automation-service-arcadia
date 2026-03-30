"""
OrionStars action methods.

Each function takes a Playwright Page and the action-specific parameters,
performs the browser automation steps, and returns a result dict.

All implementations below are stubs – replace with real automation logic.
"""

from playwright.async_api import Page, TimeoutError as PlaywrightTimeoutError
import random
from app.backends.orionstars import config
from app.backends.orionstars.utils import generate_credentials


async def create(page: Page, number_of_accounts: int, full_name: str) -> dict:
    """
    Create new player accounts.

    Args:
        page: Authenticated Playwright page.
        number_of_accounts: How many accounts to create.

    Returns:
        dict with created account details.
    """
    result = {"action": "create", "backend_name": "orionstars", "count": number_of_accounts, "status": "processing", "account_created": [], "message": None}

    for _ in range(number_of_accounts):
        await page.wait_for_selector(config.SELECTORS["dashboard_indicator"], timeout=10_000)
        main_frame = page.frame_locator("iframe#frm_main_content")
        create_acc = main_frame.locator(config.SELECTORS["create_account_btn"])
        await create_acc.wait_for(timeout=10_000)
        await create_acc.click(timeout=10_000)

        await page.wait_for_selector(
            "xpath=//iframe[contains(@src,'CreateAccount.aspx')]", timeout=15_000
        )
        dialog = page.frame_locator(
            "xpath=//iframe[contains(@src,'CreateAccount.aspx')]"
        )

        while True:
            delay = random.randint(1000, 3000)
            account_id, password = generate_credentials(full_name)
            print(f"Generated credentials: {account_id} / {password}")

            await dialog.locator(config.SELECTORS["account_username_input"]).fill(account_id)
            await dialog.locator(config.SELECTORS["account_password_input"]).fill(password)
            await dialog.locator(config.SELECTORS["account_confirm_password_input"]).fill(password)
            await page.wait_for_timeout(delay)
            await dialog.locator(config.SELECTORS["account_submit_btn"]).click()
            await page.wait_for_timeout(delay)
            # Wait for the feedback modal
            await page.locator("#mb_con").wait_for(timeout=10_000)
            msg = (await page.locator("#mb_msg").inner_text()).strip().lower()

            if "already exists" in msg:
                print(f"Account ID already exists: {account_id}")
                await page.locator("#mb_btn_ok").click()
                await page.wait_for_timeout(delay)
                continue
            elif "success" in msg:
                print(f"Account created successfully: {account_id}")
                await page.locator("#mb_btn_ok").click()
                await page.wait_for_timeout(delay)
                result["account_created"].append({
                    "username": account_id,
                    "password": password
                })
                result["status"] = "success"
                result["message"] = "Account created successfully"
                break
            elif "too frequent" in msg:
                print("automation detected. Aborting...")
                raise Exception(
                    f"Automation script detected on {config.BASE_URL} while creating accounts. Please try again later."
                )
            else:
                print(f"Unexpected message after creating account: {msg}")
                raise Exception(
                    f"Unexpected message after creating account: {msg}"
                )

    return result


async def recharge(page: Page, username: str, amount: int) -> dict:
    """
    Add balance to a player's account.

    Args:
        page: Authenticated Playwright page.
        username: Target player username.
        amount: Amount to recharge.

    Returns:
        dict with recharge result.
    """
    result = {
        "action": "recharge",
        "backend_name": "orionstars",
        "user_name": username,
        "amount": amount,
        "previous_balance": None,
        "new_balance": None,
        "status": "processing",
    }

    main = page.frame_locator("iframe#frm_main_content")
    await main.locator(config.SELECTORS["search_user_input"]).fill(username)
    await main.locator(config.SELECTORS["search_btn"]).click()
    await page.wait_for_timeout(4000)

    table = main.locator("table#item")
    await table.wait_for(timeout=5000, state="visible")

    row = table.locator(
        f"//tr[contains(@class, 'list')][td[3][normalize-space(text())='{username}']]"
    ).first
    await row.wait_for(timeout=5000)
    if not (await row.is_visible()):
        result["status"] = "failed"
        result["message"] = "Row not visible"

    print("Account row located in table.")
    update_btn = row.locator("td:nth-child(1) a")
    await update_btn.click()
    await page.wait_for_timeout(2000)
    current_balance = (await main.locator("#txtBalance").inner_text()).strip()

    await page.frame_locator("iframe#frm_main_content").locator("a", has_text="Recharge").click(timeout=5000)

    recharge = page.frame_locator('iframe[src*="AccountManager"]')
    await recharge.locator(config.SELECTORS["recharge_amount_input"]).fill(str(amount))
    await recharge.locator(config.SELECTORS["recharge_submit_btn"]).click()

    try:
        await page.locator("#mb_con").wait_for(timeout=25000, state="visible")
        result_text = (await page.locator("#mb_msg").inner_text()).lower().strip()

        if "successful" in result_text:
            print("Recharge successful")
            result["status"] = "success"
            result["message"] = "Recharge successful"
            result["previous_balance"] = current_balance
            result["new_balance"] = float(current_balance) + amount

        elif "insufficient" in result_text:
            print("Backend out of balance")
            result["status"] = "failed"
            result["message"] = "Backend out of balance"

        elif "unknown" in result_text:
            print("unknown error")
            result["status"] = "failed"
            result["message"] = "Unknown error"
        else:
            print(f"Unexpected result: {result_text}")
    except PlaywrightTimeoutError:
        result["status"] = "failed"
        result["message"] = "Failed to detect result"

    return result


async def withdraw(page: Page, username: str, amount: int) -> dict:
    """
    Withdraw balance from a player's account.

    Args:
        page: Authenticated Playwright page.
        username: Target player username.
        amount: Amount to withdraw.

    Returns:
        dict with withdrawal result.
    """
    result = {
        "action": "withdraw",
        "backend_name": "orionstars",
        "user_name": username,
        "amount": amount,
        "previous_balance": None,
        "new_balance": None,
        "status": "processing",
    }

    main = page.frame_locator("iframe#frm_main_content")
    await main.locator(config.SELECTORS["search_user_input"]).fill(username)
    await main.locator(config.SELECTORS["search_btn"]).click()
    await page.wait_for_timeout(4000)

    table = main.locator("table#item")
    await table.wait_for(timeout=5000, state="visible")

    row = table.locator(
        f"//tr[contains(@class, 'list')][td[3][normalize-space(text())='{username}']]"
    ).first
    await row.wait_for(timeout=5000)
    if not (await row.is_visible()):
        result["status"] = "failed"
        result["message"] = "Row not visible"

    print("Account row located in table.")
    update_btn = row.locator("td:nth-child(1) a")
    await update_btn.click()
    await page.wait_for_timeout(2000)
    current_balance = (await main.locator("#txtBalance").inner_text()).strip()

    if amount > float(current_balance):
        print("Insufficient customer balance")
        result["status"] = "failed"
        result["message"] = "Insufficient customer balance"

    await main.locator("a", has_text="Redeem").click()
    redeem = page.frame_locator('iframe[src*="AccountManager"]')
    await redeem.locator(config.SELECTORS["withdraw_amount_input"]).fill(str(amount))
    await redeem.locator(config.SELECTORS["withdraw_submit_btn"]).click()

    try:
        await page.locator("#mb_con").wait_for(timeout=25000)
        text = (await page.locator("#mb_con").inner_text()).lower().strip()
        if "successful" in text:
            print("Withdraw successful.")
            result["status"] = "success"
            result["message"] = "Withdraw successful"
            result["previous_balance"] = current_balance
            result["new_balance"] = float(current_balance) - amount

        elif "not enough gold" in text:
            print("Withdrawal failed due to insufficient gold.")
            result["status"] = "failed"
            result["message"] = "Insufficient customer balance"

        else:
            print(f"Unexpected withdrawal response: {text}")
            result["status"] = "failed"
            result["message"] = f"Unexpected withdrawal response: {text}"
    except PlaywrightTimeoutError:
        result["status"] = "failed"
        result["message"] = "Failed to detect result"

    return result


async def reset_password(page: Page, username: str) -> dict:
    """
    Reset a player's password.

    Args:
        page: Authenticated Playwright page.
        username: Target player username.

    Returns:
        dict with new password or confirmation.
    """
    result = {
        "action": "reset_password",
        "backend_name": "orionstars",
        "user_name": username,
        "new_password": None,
        "status": "processing",
    }

    _, password = generate_credentials("IGNORE_FULL_NAME")

    main = page.frame_locator("iframe#frm_main_content")
    await main.locator(config.SELECTORS["search_user_input"]).fill(username)
    await main.locator(config.SELECTORS["search_btn"]).click()
    await page.wait_for_timeout(4000)

    table = main.locator("table#item")
    await table.wait_for(timeout=5000, state="visible")

    row = table.locator(
        f"//tr[contains(@class, 'list')][td[3][normalize-space(text())='{username}']]"
    ).first
    await row.wait_for(timeout=5000)
    if not (await row.is_visible()):
        result["status"] = "failed"
        result["message"] = "Row not visible"

    print("Account row located in table.")
    update_btn = row.locator("td:nth-child(1) a")
    await update_btn.click()
    await page.wait_for_timeout(2000)

    await page.frame_locator("iframe#frm_main_content").locator("a", has_text="Reset Password").click(timeout=5000)
    reset = page.frame_locator('iframe[src*="AccountManager"]')

    await reset.locator(config.SELECTORS["reset_pw_input"]).fill(password)
    await reset.locator(config.SELECTORS["reset_pw_confirm_input"]).fill(password)

    await reset.locator(config.SELECTORS["reset_pw_submit_btn"]).click()

    try:
        await page.locator("#mb_con").wait_for(timeout=25000)
        text = (await page.locator("#mb_con").inner_text()).lower().strip()
        if "modified success" in text:
            print("Reset password successful.")
            result["status"] = "success"
            result["message"] = "Reset password successful"
            result["new_password"] = password
        else:
            print(f"Unexpected reset password response: {text}")
            result["status"] = "failed"
            result["message"] = f"Unexpected reset password response: {text}"
    except PlaywrightTimeoutError:
        result["status"] = "failed"
        result["message"] = "Failed to detect result"

    return result


async def freeplay(page: Page, username: str, amount: float) -> dict:
    """
    Grant freeplay credits to a player.

    Args:
        page: Authenticated Playwright page.
        username: Target player username.
        amount: Freeplay amount.

    Returns:
        dict with freeplay result.
    """
    result = {
        "action": "freeplay",
        "backend_name": "orionstars",
        "user_name": username,
        "amount": amount,
        "previous_balance": None,
        "new_balance": None,
        "status": "processing",
    }

    main = page.frame_locator("iframe#frm_main_content")
    await main.locator(config.SELECTORS["search_user_input"]).fill(username)
    await main.locator(config.SELECTORS["search_btn"]).click()
    await page.wait_for_timeout(4000)

    table = main.locator("table#item")
    await table.wait_for(timeout=5000, state="visible")

    row = table.locator(
        f"//tr[contains(@class, 'list')][td[3][normalize-space(text())='{username}']]"
    ).first
    await row.wait_for(timeout=5000)
    if not (await row.is_visible()):
        result["status"] = "failed"
        result["message"] = "Could not find user profile"
        return result

    print("Account row located in table.")
    update_btn = row.locator("td:nth-child(1) a")
    await update_btn.click()
    await page.wait_for_timeout(2000)
    current_balance = (await main.locator("#txtBalance").inner_text()).strip()

    await page.frame_locator("iframe#frm_main_content").locator("a", has_text="Recharge").click(timeout=5000)

    recharge = page.frame_locator('iframe[src*="AccountManager"]')
    await recharge.locator(config.SELECTORS["recharge_amount_input"]).fill(str(amount))
    await recharge.locator(config.SELECTORS["recharge_submit_btn"]).click()

    try:
        await page.locator("#mb_con").wait_for(timeout=25000, state="visible")
        result_text = (await page.locator("#mb_msg").inner_text()).lower().strip()

        if "successful" in result_text:
            print("Freeplay Recharge successful")
            result["status"] = "success"
            result["message"] = "Freeplay Recharge successful"
            result["previous_balance"] = current_balance
            result["new_balance"] = float(current_balance) + amount

        elif "insufficient" in result_text:
            print("Backend out of balance")
            result["status"] = "failed"
            result["message"] = "Backend out of balance. Please try again later"

        elif "unknown" in result_text:
            print("unknown error")
            result["status"] = "failed"
            result["message"] = "Unknown error"
        else:
            print(f"Unexpected result: {result_text}")
    except PlaywrightTimeoutError:
        result["status"] = "failed"
        result["message"] = "Failed to detect result"

    return result


async def read(page: Page, username: str) -> dict:
    result = {
        "action": "read",
        "backend_name": "orionstars",
        "user_name": username,
        "user_data": None,
        "status": "processing",
    }
    main = page.frame_locator("iframe#frm_main_content")
    await main.locator(config.SELECTORS["search_user_input"]).fill(username)
    await main.locator(config.SELECTORS["search_btn"]).click()
    await page.wait_for_timeout(4000)

    table = main.locator("table#item")
    await table.wait_for(timeout=5000, state="visible")

    row = table.locator(
        f"//tr[contains(@class, 'list')][td[3][normalize-space(text())='{username}']]"
    ).first
    await row.wait_for(timeout=5000)
    if await row.is_visible():
        print("Account row located in table.")
        update_btn = row.locator("td:nth-child(1) a")
        await update_btn.click()
        await page.wait_for_timeout(2000)
        backend_account_id = (await row.locator("td:nth-child(2)").inner_text()).strip()
        data = {
            "id": backend_account_id,
            "account_id": (await row.locator("td:nth-child(3)").inner_text()).strip(),
            "nickname": (await row.locator("td:nth-child(4)").inner_text()).strip(),
            "balance": (await main.locator("#txtBalance").inner_text()).strip(),
            "register_date": (await row.locator("td:nth-child(5)").inner_text()).strip(),
            "last_login": (await row.locator("td:nth-child(6)").inner_text()).strip(),
            "manager": (await row.locator("td:nth-child(7)").inner_text()).strip(),
            "status": (await row.locator("td:nth-child(8)").inner_text()).strip(),
        }

        print(f"Account read data: {data}")
        result["user_data"] = data
        result["status"] = "success"
    return result