"""Page Object for the SauceDemo order-confirmation page."""

from typing import Tuple

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CheckoutCompletePage(BasePage):
    """The 'Checkout: Complete!' page shown after clicking Finish."""

    _COMPLETE_HEADER: Tuple[str, str] = (
        By.CSS_SELECTOR,
        "[data-test='complete-header']",
    )
    _COMPLETE_TEXT: Tuple[str, str] = (
        By.CSS_SELECTOR,
        "[data-test='complete-text']",
    )

    EXPECTED_HEADER_TEXT: str = "Thank you for your order!"

    def wait_until_loaded(self) -> "CheckoutCompletePage":
        """Block until the confirmation header is visible."""
        self.find_visible(self._COMPLETE_HEADER)
        return self

    def confirmation_header(self) -> str:
        """Return the visible confirmation header text."""
        return self.text_of(self._COMPLETE_HEADER)

    def is_order_confirmed(self) -> bool:
        """Return True if the expected confirmation header is shown."""
        return self.confirmation_header() == self.EXPECTED_HEADER_TEXT
