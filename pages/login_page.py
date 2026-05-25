"""Page Object for the SauceDemo login page."""

from typing import Tuple

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage
from pages.inventory_page import InventoryPage


class LoginPage(BasePage):
    """The login page at https://www.saucedemo.com/."""

    URL: str = "https://www.saucedemo.com/"

    _USERNAME_INPUT: Tuple[str, str] = (By.CSS_SELECTOR, "[data-test='username']")
    _PASSWORD_INPUT: Tuple[str, str] = (By.CSS_SELECTOR, "[data-test='password']")
    _LOGIN_BUTTON: Tuple[str, str] = (By.CSS_SELECTOR, "[data-test='login-button']")
    _ERROR_MESSAGE: Tuple[str, str] = (By.CSS_SELECTOR, "[data-test='error']")

    def __init__(self, driver: WebDriver):
        """Initialize with a configured driver."""
        super().__init__(driver)

    def load(self) -> "LoginPage":
        """Navigate to the login page and wait for it to be interactive."""
        self.driver.get(self.URL)
        self.find_visible(self._USERNAME_INPUT)
        return self

    def login(self, username: str, password: str) -> InventoryPage:
        """Submit the login form and return the resulting InventoryPage.

        The caller should only use this when a successful login is expected.
        For negative cases, use ``attempt_login`` and then ``error_message``.
        """
        self.attempt_login(username, password)
        return InventoryPage(self.driver).wait_until_loaded()

    def attempt_login(self, username: str, password: str) -> None:
        """Fill the credentials and click the login button without asserting."""
        self.type_text(self._USERNAME_INPUT, username)
        self.type_text(self._PASSWORD_INPUT, password)
        self.click(self._LOGIN_BUTTON)

    def error_message(self) -> str:
        """Return the visible error-banner text after a failed login attempt."""
        return self.text_of(self._ERROR_MESSAGE)
