"""Task 6: Sauce Demo login assertions, using public demo accounts only."""
import os
import unittest
from playwright.sync_api import sync_playwright, expect

URL = "https://www.saucedemo.com/"
PASSWORD = "secret_sauce"  # public sample password displayed on the practice login page

class LoginTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        options = {"headless": True, "channel":"chrome"}
        if os.getenv("PLAYWRIGHT_CHANNEL"):
            options["channel"] = os.environ["PLAYWRIGHT_CHANNEL"]
        cls.browser = cls.pw.chromium.launch(**options)
        print("Browser", options["channel"], cls.browser.version, flush=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def setUp(self):
        self.context = self.browser.new_context()
        self.page = self.context.new_page()
        self.page.goto(URL)
        self.addCleanup(self.context.close)

    def login(self, username, password):
        self.page.get_by_placeholder("Username").fill(username)
        self.page.get_by_placeholder("Password").fill(password)
        self.page.locator("#login-button").click()

    def test_standard_user_logs_in(self):
        self.login("standard_user", PASSWORD)
        expect(self.page).to_have_url(URL + "inventory.html")
        expect(self.page.get_by_text("Products", exact=True)).to_be_visible()

    def test_locked_out_user_is_refused(self):
        self.login("locked_out_user", PASSWORD)
        expect(self.page.locator('[data-test="error"]')).to_have_text(
            "Epic sadface: Sorry, this user has been locked out.")
        expect(self.page).to_have_url(URL)

    def test_wrong_password_is_refused(self):
        self.login("standard_user", "wrong-password-for-test")
        expect(self.page.locator('[data-test="error"]')).to_have_text(
            "Epic sadface: Username and password do not match any user in this service")
        expect(self.page).to_have_url(URL)

if __name__ == "__main__":
    unittest.main(verbosity=2)

