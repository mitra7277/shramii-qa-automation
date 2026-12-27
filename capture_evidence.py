"""Optional Task 3 helper: collect genuine screenshots and observed values.
Uses only normal UI, sequentially. Never invents a failure or sends real data.
Mobile viewport is emulation, NOT a physical-phone test.
"""
import json, os, re, traceback
from pathlib import Path
from playwright.sync_api import sync_playwright
URL = "https://www.saucedemo.com/"
OUT = Path("evidence")
OUT.mkdir(exist_ok=True)
records = []

def login(browser, user, mobile=False):
    opts = {"viewport": {"width": 390, "height": 844}, "is_mobile": True,
            "has_touch": True, "device_scale_factor": 1} if mobile else {
            "viewport": {"width": 1366, "height": 900}}
    ctx = browser.new_context(**opts)
    page = ctx.new_page()
    page.set_default_timeout(10000)
    page.on("dialog", lambda dialog: (print(dialog.message),dialog.accept()))
    page.goto(URL)
    page.get_by_placeholder("Username").fill(user)
    page.get_by_placeholder("Password").fill("secret_sauce")
    page.locator("#login-button").click()
    page.locator(".inventory_list").wait_for()
    return ctx, page

def scenario(page, key):
    if key == "product-images":
        items = page.locator(".inventory_item")
        return items.evaluate_all("""els => els.map(e => ({name:e.querySelector('.inventory_item_name').innerText, image:e.querySelector('img')?.getAttribute('src')}))""")
    if key == "product-detail":
        page.get_by_text("Sauce Labs Backpack", exact=True).click()
        return page.locator(".inventory_details_name").inner_text(timeout=5000)
    if key == "sort-price":
        page.locator(".product_sort_container").select_option("lohi")
        return page.locator(".inventory_item_price").all_text_contents()
    if key == "cart":
        target = page.locator(".inventory_item").filter(has_text="Sauce Labs Fleece Jacket")
        page.screenshot(path=OUT/f"{environment}_before_{user}.png",full_page=True)
        target.get_by_role("button", name="Add to cart").click()
        page.screenshot(path=OUT/f"{environment}_after_{user}.png",full_page=True)
        page.locator(".shopping_cart_link").click()
        return page.locator(".inventory_item_name").all_text_contents()
    if key == "checkout":
        page.locator(".inventory_item").filter(has_text="Sauce Labs Backpack").get_by_role("button", name="Add to cart").click()
        page.locator(".shopping_cart_link").click()
        page.get_by_role("button", name="Checkout").click()
        page.get_by_placeholder("First Name").fill("Demo")
        page.get_by_placeholder("Last Name").press_sequentially("Tester", delay=80)
        page.get_by_placeholder("Zip/Postal Code").fill("12345")
        data = {k:page.get_by_placeholder(k).input_value() for k in ("First Name","Last Name","Zip/Postal Code")}
        page.get_by_role("button", name="Continue").click()
        data["url"] = page.url
        error = page.locator('[data-test="error"]')
        data["error"] = error.inner_text() if error.count() else ""
        return data
    raise ValueError(key)

with sync_playwright() as pw:
    opts={"headless": True,"channel":"chrome"}
    if os.getenv("PLAYWRIGHT_CHANNEL"):
        opts["channel"]=os.environ["PLAYWRIGHT_CHANNEL"]
    browser=pw.chromium.launch(**opts)
    for mobile in (False, True):
        environment="emulated-mobile" if mobile else "desktop"
        for key in ("product-images","product-detail","sort-price","cart","checkout"):
            values={}
            for user in ("standard_user","problem_user"):
                ctx=None; page=None
                try:
                    ctx,page=login(browser,user,mobile)
                    values[user]={"observed":scenario(page,key), "url":page.url}
                    page.wait_for_timeout(400)
                except Exception as exc:
                    values[user]={"execution_error":str(exc)[:400]}
                finally:
                    if page:
                        name=f"{environment}_{key}_{user}.png"
                        page.screenshot(path=OUT/name, full_page=True)
                        values[user]["screenshot"]=name
                    if ctx: ctx.close()
            a=values.get("standard_user",{}); b=values.get("problem_user",{})
            verdict=("Needs review" if "execution_error" in a or "execution_error" in b
                     else "Different - investigate" if a.get("observed")!=b.get("observed")
                     else "No difference observed")
            records.append({"environment":environment,"chromium_version":browser.version,
                            "scenario":key,"comparison":verdict,**values})
            print(environment,key,verdict,flush=True)
    browser.close()
(OUT/"observations.json").write_text(json.dumps(records,indent=2),encoding="utf-8")
print("Review observations and screenshots; differences alone are not confirmed bugs.")

