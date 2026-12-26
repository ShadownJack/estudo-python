from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class LoginPage(BasePage):
    """Page Object da tela de Login do Salesforce Sandbox."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        # Usamos get_by_label e get_by_role porque os IDs (#lwc-input-XXX) mudam a cada reload!
        self.username_input = page.get_by_label("Username")
        self.password_input = page.get_by_label("Password")
        self.login_button = page.get_by_role("button", name="Log In to Sandbox")
        self.error_alert = page.get_by_role("alert")

    def navigate(self, base_url: str) -> None:
        self.page.goto(base_url)

    def login(self, username: str, password: str) -> None:
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.login_button.click()

    def expect_invalid_login_error(self) -> None:
        expect(self.error_alert).to_be_visible()
