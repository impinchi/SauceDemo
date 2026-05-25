"""Page Object for the SauceDemo shopping cart page."""

from typing import List, Tuple

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CartPage(BasePage):
    """The cart page reached by clicking the cart icon from any page."""

    _CART_LIST: Tuple[str, str] = (By.CSS_SELECTOR, "[data-test='cart-list']")
    _CART_ITEM_NAMES: Tuple[str, str] = (
        By.CSS_SELECTOR,
        "[data-test='inventory-item-name']",
    )
    _CHECKOUT_BUTTON: Tuple[str, str] = (
        By.CSS_SELECTOR,
        "[data-test='checkout']",
    )

    def wait_until_loaded(self) -> "CartPage":
        """Block until the cart list container is visible."""
        self.find_visible(self._CART_LIST)
        return self

    def item_names(self) -> List[str]:
        """Return the visible product names currently in the cart."""
        self.find_visible(self._CART_LIST)
        return [el.text for el in self.driver.find_elements(*self._CART_ITEM_NAMES)]

    def proceed_to_checkout(self) -> "CheckoutPage":
        """Click 'Checkout' and return the resulting CheckoutPage."""
        self.click(self._CHECKOUT_BUTTON)
        from pages.checkout_page import CheckoutPage

        return CheckoutPage(self.driver).wait_until_loaded()
