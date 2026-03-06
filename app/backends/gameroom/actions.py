"""
GameRoom action methods. All stubs – replace with real automation logic.
"""

from playwright.async_api import Page, TimeoutError as PlaywrightTimeoutError
from app.backends.gameroom import config
from app.backends.gameroom.utils import generate_credentials
import random

async def create(page: Page, number_of_accounts: int) -> dict:
    """
    Create new player accounts.

    Args:
        page: Authenticated Playwright page.
        number_of_accounts: How many accounts to create.

    Returns:
        dict with created account details.
    """
    result = {"action": "create", "backend_name": "gameroom", "count": number_of_accounts, "status": "processing", "accounts_created": []}

    for _ in range(number_of_accounts):
        main_frame = page.frame_locator('iframe[src="/admin/player/index"]')
        create_acc = main_frame.locator(config.SELECTORS["create_account_btn"])
        await create_acc.wait_for(timeout=10_000)
        await create_acc.click(timeout=10_000)

        dialog = main_frame.frame_locator('iframe[src="https://agentserver1.gameroom777.com/admin/player/insert"]')
        await dialog.locator('input[name="username"][type="text"][autocomplete="off"][lay-verify="required"]').wait_for(timeout=10_000)

        while True:
            delay = random.randint(1000, 3000)
            account_id, password = generate_credentials()
            print(f"Generated credentials: {account_id} / {password}")

            await dialog.locator(config.SELECTORS["account_username_input"]).fill(account_id)
            await dialog.locator('input[name="money"]').fill("0")
            await dialog.locator(config.SELECTORS["account_password_input"]).fill(password)
            await dialog.locator(config.SELECTORS["account_confirm_password_input"]).fill(password)
            await page.wait_for_timeout(delay)
            await dialog.locator(config.SELECTORS["account_submit_btn"]).click()
            await page.wait_for_timeout(delay)
            try:
                # wait for the post‐submit message
                msg = dialog.locator("div.layui-layer.layui-layer-dialog")
                await msg.wait_for(state="visible", timeout=30000)
                text = (await msg.inner_text()).strip().lower()

                if "username already exists" in text:
                    print(f"Account ID already exists: {account_id}")
                    await page.wait_for_timeout(delay)
                    continue
                elif "successful" in text:
                    print(f"Account created successfully: {account_id}")
                    await page.wait_for_timeout(1_000)
                    await main_frame.locator('a:has-text("Close")').click()
                    await page.wait_for_timeout(delay)
                    result["accounts_created"].append({"username": account_id, "password": password})
                    result["status"] = "success"
                    break
                else:
                    print(f"Unexpected message after creating account: {text}")
                    page.wait_for_timeout(delay)
                    result["status"] = "failed"
                    break

            except PlaywrightTimeoutError:
                print("Failed to detect result dialog after account creation.")
                await page.wait_for_timeout(delay)
                result["status"] = "failed"
                break
    return result



async def recharge(page: Page, username: str, amount: int) -> dict:
    result = {
        "action": "recharge",
        "backend_name": "gameroom",
        "user_name": username,
        "amount": amount,
        "previous_balance": None,
        "new_balance": None,
        "status": "processing",
    }

    main_iframe = page.frame_locator('iframe[src="/admin/player/index"]')

    # search
    await main_iframe.locator('input[name="account"]').fill(username)
    await main_iframe.locator("button:has-text('Search')").click()

    table_box = main_iframe.locator("div.layui-table-box")
    await table_box.wait_for(state="visible", timeout=50000)

    main_body = main_iframe.locator("div.layui-table-body.layui-table-main")
    # Wait for any row or accept that table may be empty (we'll handle not found gracefully)
    try:
        await main_body.locator("tbody tr").first.wait_for(state="visible", timeout=50000)
    except PlaywrightTimeoutError:
        raise Exception("Timeout while waiting for table rows")

    await page.wait_for_timeout(5000)
    r = main_body.locator(
        f"//tr[td[@data-field='Account']/div[normalize-space()='{username}']]"
    ).first

    current_score  = (await r.locator('td[data-field="score"]').inner_text())
    result["previous_balance"] = current_score

    btn = r.locator(f"td[data-field='10'] a[lay-event='recharge'] button")
    await btn.wait_for(state="visible", timeout=5000)
    await r.scroll_into_view_if_needed()
    await btn.click()

    recharge_iframe = main_iframe.frame_locator('iframe[src*="recharge"]')
    await recharge_iframe.locator('input[name="balance"]').fill(str(amount))

    await recharge_iframe.locator("button:has-text('Submit')").click()

    try:
        response = recharge_iframe.locator("div.layui-layer.layui-layer-dialog")
        await response.wait_for(timeout=30000)
        text = (await response.inner_text()).strip().lower()

        if "successful" in text:
            print("Recharge successful")
            result["status"] = "success"
            result["new_balance"] = amount + float(current_score)
            result["message"] = "Recharge successful"

        elif "recharge balance is greater than available balance" in text:
            print("backend out of balance")
            result["status"] = "failed"
            result["message"] = "backend is out of balance"
        else:
            print("unexpected message after recharge")
            result["status"] = "failed"
            result["message"] = "unexpected message after recharge"

    except PlaywrightTimeoutError:
        print("Failed to detect result dialog after recharge")
        result["status"] = "failed"
        result["message"] = "Failed to detect result dialog after recharge"

    return result


async def withdraw(page: Page, username: str, amount: float) -> dict:
    result = {
        "action": "withdraw",
        "backend_name": "gameroom",
        "user_name": username,
        "amount": amount,
        "previous_balance": None,
        "new_balance": None,
        "status": "processing",
    }

    main_iframe = page.frame_locator('iframe[src="/admin/player/index"]')

    # search
    await main_iframe.locator('input[name="account"]').fill(username)
    await main_iframe.locator("button:has-text('Search')").click()

    table_box = main_iframe.locator("div.layui-table-box")
    await table_box.wait_for(state="visible", timeout=50000)

    main_body = main_iframe.locator("div.layui-table-body.layui-table-main")
    # Wait for any row or accept that table may be empty (we'll handle not found gracefully)
    try:
        await main_body.locator("tbody tr").first.wait_for(state="visible", timeout=50000)
    except PlaywrightTimeoutError:
        raise Exception("Timeout while waiting for table rows")

    await page.wait_for_timeout(5000)
    r = main_body.locator(
        f"//tr[td[@data-field='Account']/div[normalize-space()='{username}']]"
    ).first

    current_score = (await r.locator('td[data-field="score"]').inner_text())
    result["previous_balance"] = current_score

    btn = r.locator(f"td[data-field='10'] a[lay-event='withdraw'] button")
    await btn.wait_for(state="visible", timeout=5000)
    await r.scroll_into_view_if_needed()
    await btn.click()

    withdraw_iframe = main_iframe.frame_locator('iframe[src*="withdraw"]')
    await withdraw_iframe.locator("div.layui-form-item:has(label:text('Withdraw Balance')) input").fill(str(amount))

    await withdraw_iframe.locator("button:has-text('Submit')").click()

    try:
        response = withdraw_iframe.locator("div.layui-layer.layui-layer-dialog")
        await response.wait_for(timeout=30000)
        text = (await response.inner_text()).strip().lower()

        if "successful" in text:
            print("Withdraw successful")
            result["status"] = "success"
            result["new_balance"] = float(current_score) - amount
            result["message"] = "Withdraw successful"

        elif "withdrawal amount is greater than customer balance" in text:
            print("customer out of balance")
            result["status"] = "failed"
            result["message"] = "customer is out of balance"
        else:
            print("unexpected message after withdrawal")
            result["status"] = "failed"
            result["message"] = f"unexpected message after withdrawal: {text}"

    except PlaywrightTimeoutError:
        print("Failed to detect result dialog after withdrawal")
        result["status"] = "failed"
        result["message"] = "Failed to detect result dialog after withdrawal"

    return result


async def reset_password(page: Page, username: str) -> dict:
    result = {
        "action": "reset_password",
        "backend_name": "gameroom",
        "user_name": username,
        "new_password": None,
        "status": "processing",
    }

    __, password = generate_credentials(use_special_char=True)

    main_iframe = page.frame_locator('iframe[src="/admin/player/index"]')

    # search
    await main_iframe.locator('input[name="account"]').fill(username)
    await main_iframe.locator("button:has-text('Search')").click()

    table_box = main_iframe.locator("div.layui-table-box")
    await table_box.wait_for(state="visible", timeout=50000)

    main_body = main_iframe.locator("div.layui-table-body.layui-table-main")
    # Wait for any row or accept that table may be empty (we'll handle not found gracefully)
    try:
        await main_body.locator("tbody tr").first.wait_for(state="visible", timeout=50000)
    except PlaywrightTimeoutError:
        raise Exception("Timeout while waiting for table rows")

    await page.wait_for_timeout(5000)
    r = main_body.locator(
        f"//tr[td[@data-field='Account']/div[normalize-space()='{username}']]"
    ).first

    btn = r.locator(f"td[data-field='10'] a[lay-event='reset_password'] button")
    await btn.wait_for(state="visible", timeout=5000)
    await r.scroll_into_view_if_needed()
    await btn.click()

    reset_pw_iframe = main_iframe.frame_locator('iframe[src*="resetpw"]')
    await reset_pw_iframe.get_by_placeholder("Please enter Login password").fill(password)
    await reset_pw_iframe.get_by_placeholder("Please enter Confirm password").fill(password)
    await reset_pw_iframe.locator("button:has-text('Submit')").click()

    try:
        response = reset_pw_iframe.locator("div.layui-layer.layui-layer-dialog")
        await response.wait_for(timeout=30000)
        text = (await response.inner_text()).strip().lower()

        if "reset successful" in text:
            print("Password reset successful")
            result["status"] = "success"
            result["message"] = "Password reset successful"
            result["new_password"] = password
        else:
            print("unexpected message after reset password")
            result["status"] = "failed"
            result["message"] = f"unexpected message after reset password: {text}"

    except PlaywrightTimeoutError:
        print("Failed to detect result dialog after reset password")
        result["status"] = "failed"
        result["message"] = "Failed to detect result dialog after reset password"

    return result



async def freeplay(page: Page, username: str, amount: int) -> dict:
    result = {
        "action": "recharge",
        "backend_name": "gameroom",
        "user_name": username,
        "amount": amount,
        "previous_balance": None,
        "new_balance": None,
        "status": "processing",
    }

    main_iframe = page.frame_locator('iframe[src="/admin/player/index"]')

    # search
    await main_iframe.locator('input[name="account"]').fill(username)
    await main_iframe.locator("button:has-text('Search')").click()

    table_box = main_iframe.locator("div.layui-table-box")
    await table_box.wait_for(state="visible", timeout=50000)

    main_body = main_iframe.locator("div.layui-table-body.layui-table-main")
    # Wait for any row or accept that table may be empty (we'll handle not found gracefully)
    try:
        await main_body.locator("tbody tr").first.wait_for(state="visible", timeout=50000)
    except PlaywrightTimeoutError:
        raise Exception("Timeout while waiting for table rows")

    await page.wait_for_timeout(5000)
    r = main_body.locator(
        f"//tr[td[@data-field='Account']/div[normalize-space()='{username}']]"
    ).first

    current_score = (await r.locator('td[data-field="score"]').inner_text())
    result["previous_balance"] = current_score

    btn = r.locator(f"td[data-field='10'] a[lay-event='recharge'] button")
    await btn.wait_for(state="visible", timeout=5000)
    await r.scroll_into_view_if_needed()
    await btn.click()

    recharge_iframe = main_iframe.frame_locator('iframe[src*="recharge"]')
    await recharge_iframe.locator('input[name="balance"]').fill(str(amount))

    await recharge_iframe.locator("button:has-text('Submit')").click()

    try:
        response = recharge_iframe.locator("div.layui-layer.layui-layer-dialog")
        await response.wait_for(timeout=30000)
        text = (await response.inner_text()).strip().lower()

        if "successful" in text:
            print("Freeplay Recharge successful")
            result["status"] = "success"
            result["new_balance"] = amount + float(current_score)
            result["message"] = "Freeplay Recharge successful"

        elif "recharge balance is greater than available balance" in text:
            print("backend out of balance")
            result["status"] = "failed"
            result["message"] = "backend is out of balance"
        else:
            print("unexpected message after recharge")
            result["status"] = "failed"
            result["message"] = "unexpected message after freeplay recharge"

    except PlaywrightTimeoutError:
        print("Failed to detect result dialog after recharge")
        result["status"] = "failed"
        result["message"] = "Failed to detect result dialog after freeplay recharge"

    return result



async def read(page: Page, username: str) -> dict:
    result = {
        "action": "read",
        "backend_name": "gameroom",
        "user_name": username,
        "user_data": None,
        "status": "processing",
    }

    main_iframe = page.frame_locator('iframe[src="/admin/player/index"]')

    # search
    await main_iframe.locator('input[name="account"]').fill(username)
    await main_iframe.locator("button:has-text('Search')").click()

    table_box = main_iframe.locator("div.layui-table-box")
    await table_box.wait_for(state="visible", timeout=50000)

    main_body = main_iframe.locator("div.layui-table-body.layui-table-main")
    # Wait for any row or accept that table may be empty (we'll handle not found gracefully)
    try:
        await main_body.locator("tbody tr").first.wait_for(state="visible", timeout=50000)
    except PlaywrightTimeoutError:
        raise Exception("Timeout while waiting for table rows")

    await page.wait_for_timeout(5000)
    r = main_body.locator(
        f"//tr[td[@data-field='Account']/div[normalize-space()='{username}']]"
    ).first

    data = {
        "id": (await r.locator("td[data-field='Id']").inner_text()).strip(),
        "account": (await r.locator("td[data-field='Account']").inner_text()).strip(),
        "nickname": (await r.locator("td[data-field='nickname']").inner_text()).strip(),
        "balance": (await r.locator("td[data-field='score']").inner_text()).strip(),
        "created_at": (await r.locator("td[data-field='AddDate']").inner_text()).strip(),
        "login_count": (await r.locator("td[data-field='LoginCount']").inner_text()).strip(),
        "last_login": (await r.locator("td[data-field='lasttime']").inner_text()).strip(),
        "last_login_ip": (await r.locator("td[data-field='loginip']").inner_text()).strip(),
    }

    result["status"] = "success"
    result["user_data"] = data
    return result


