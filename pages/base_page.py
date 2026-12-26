from playwright.sync_api import Locator, Page, expect


class BasePage:
    """Classe base para Page Objects do Salesforce Lightning."""

    def __init__(self, page: Page) -> None:
        self.page = page
        # No Lightning, Toasts de sucesso/erro possuem role="status" ou role="alert"
        self.toast: Locator = page.get_by_role("status")

    def expect_toast_message(self, expected_substring: str) -> None:
        """Web-First Assertion: aguarda automaticamente o Toast assíncrono aparecer."""
        expect(self.toast).to_contain_text(expected_substring)
