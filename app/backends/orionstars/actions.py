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


async def create(page: Page, number_of_accounts: int) -> dict:
    """
    Create new player accounts.

    Args:
        page: Authenticated Playwright page.
        number_of_accounts: How many accounts to create.

    Returns:
        dict with created account details.
    """
    # TODO: Implement real creation flow
    # Example skeleton:
    # created = []
    # for i in range(number_of_accounts):
    #     await page.click(config.SELECTORS["create_account_btn"])
    #     await page.fill(config.SELECTORS["account_username_input"], f"user_{i}")
    #     await page.click(config.SELECTORS["account_submit_btn"])
    #     await page.wait_for_selector(config.SELECTORS["success_toast"])
    #     created.append({"username": f"user_{i}", "status": "created"})
    # return {"accounts": created}
    result = {"action": "create", "count": number_of_accounts, "status": "processing", "accounts_created": []}

    for _ in range(number_of_accounts):
        await page.wait_for_selector(config.SELECTORS["dashboard_indicator"], timeout=10_000)
        main_frame = page.frame_locator(config.SELECTORS["dashboard_indicator"])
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
            account_id, password = generate_credentials()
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
                result["accounts_created"].append({
                    "username": account_id,
                    "password": password
                })
                break
            elif "too frequent" in msg:
                print("automation detected. Aborting...")
                raise Exception(
                    f"Automation script detected on {self.settings.target_url} while creating accounts. Please try again later."
                )
            else:
                print(f"Unexpected message after creating account: {msg}")
                await page.locator("#mb_btn_ok").click()
                await page.wait_for_timeout(delay)
                break


    return result


async def recharge(page: Page, username: str, amount: float) -> dict:
    """
    Add balance to a player's account.

    Args:
        page: Authenticated Playwright page.
        username: Target player username.
        amount: Amount to recharge.

    Returns:
        dict with recharge result.
    """
    # TODO: Implement real recharge flow
    return {"action": "recharge", "username": username, "amount": amount, "status": "stub"}


async def withdraw(page: Page, username: str, amount: float) -> dict:
    """
    Withdraw balance from a player's account.

    Args:
        page: Authenticated Playwright page.
        username: Target player username.
        amount: Amount to withdraw.

    Returns:
        dict with withdrawal result.
    """
    # TODO: Implement real withdraw flow
    return {"action": "withdraw", "username": username, "amount": amount, "status": "stub"}


async def reset_password(page: Page, username: str) -> dict:
    """
    Reset a player's password.

    Args:
        page: Authenticated Playwright page.
        username: Target player username.

    Returns:
        dict with new password or confirmation.
    """
    # TODO: Implement real reset password flow
    return {"action": "reset_password", "username": username, "status": "stub"}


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
    # TODO: Implement real freeplay flow
    return {"action": "freeplay", "username": username, "amount": amount, "status": "stub"}
