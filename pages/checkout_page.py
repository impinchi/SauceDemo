"""Page Objects for the SauceDemo two-step checkout flow."""

from typing import Tuple

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    """Step one of checkout: 'Your Information' form."""

    _FIRST_NAME_INPUT: Tuple[str, str] = (
        By.CSS_SELECTOR,
        "[data-test='firstName']",
    )
    _LAST_NAME_INPUT: Tuple[str, str] = (
        By.CSS_SELECTOR,
        "[data-test='lastName']",
    )
    _POSTAL_CODE_INPUT: Tuple[str, str] = (
        By.CSS_SELECTOR,
        "[data-test='postalCode']",
    )
    _CONTINUE_BUTTON: Tuple[str, str] = (
        By.CSS_SELECTOR,
        "[data-test='continue']",
    )
    _ERROR_MESSAGE: Tuple[str, str] = (
        By.CSS_SELECTOR,
        "[data-test='error']",
    )

    def wait_until_loaded(self) -> "CheckoutPage":
        """Block until the first-name input is visible."""
        self.find_visible(self._FIRST_NAME_INPUT)
        return self

    def fill_information(
        self,
        first_name: str,
        last_name: str,
        postal_code: str,
    ) -> "CheckoutPage":
        """Populate the three required fields without submitting."""
        self.type_text(self._FIRST_NAME_INPUT, first_name)
        self.type_text(self._LAST_NAME_INPUT, last_name)
        self.type_text(self._POSTAL_CODE_INPUT, postal_code)
        return self

    def submit_information(self) -> "CheckoutOverviewPage":
        """Click 'Continue' and return the overview page.

        Uses a URL-change-verified click because the first click on this
        submit button can intermittently fail to trigger navigation when a
        text input still owns focus in headless Chrome. Only call this
        when the form is expected to validate successfully; for negative
        cases use ``click_continue_expecting_error``.
        """
        self.click_and_wait_for_url_change(self._CONTINUE_BUTTON)
        return CheckoutOverviewPage(self.driver).wait_until_loaded()

    def click_continue_expecting_error(self) -> None:
        """Click 'Continue' and wait for the validation error to appear.

        Used by negative tests. Uses a click-with-JS-fallback because the
        first plain click in headless Chrome is occasionally silent (no
        event handler fires), which would otherwise hide the error
        banner the test is asserting on.
        """
        self.click_and_wait_for_visible(self._CONTINUE_BUTTON, self._ERROR_MESSAGE)

    def error_message(self) -> str:
        """Return the validation-error banner text."""
        return self.text_of(self._ERROR_MESSAGE)


class CheckoutOverviewPage(BasePage):
    """Step two of checkout: order summary before finishing.

    Uses a slightly longer default timeout than other pages because this
    navigation also recomputes totals server-side and is consistently the
    slowest transition in the journey.
    """

    OVERVIEW_TIMEOUT_SECONDS: int = 20

    _SUMMARY_CONTAINER: Tuple[str, str] = (
        By.CSS_SELECTOR,
        "[data-test='checkout-summary-container']",
    )
    _FINISH_BUTTON: Tuple[str, str] = (
        By.CSS_SELECTOR,
        "[data-test='finish']",
    )

    def __init__(self, driver):
        """Initialize with an extended timeout for the slowest step."""
        super().__init__(driver, timeout=self.OVERVIEW_TIMEOUT_SECONDS)

    def wait_until_loaded(self) -> "CheckoutOverviewPage":
        """Block until the order-summary container is visible."""
        self.find_visible(self._SUMMARY_CONTAINER)
        return self

    def finish(self) -> "CheckoutCompletePage":
        """Click 'Finish' and return the confirmation page.

        Uses a URL-change-verified click for the same reason as the
        Continue button on the previous step: intermittent missed clicks
        in headless Chrome.
        """
        self.click_and_wait_for_url_change(self._FINISH_BUTTON)
        from pages.checkout_complete_page import CheckoutCompletePage

        return CheckoutCompletePage(self.driver).wait_until_loaded()
