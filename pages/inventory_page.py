"""Page Object for the SauceDemo inventory (product listing) page."""

from typing import Tuple

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class InventoryPage(BasePage):
    """The product listing shown immediately after a successful login."""

    _INVENTORY_CONTAINER: Tuple[str, str] = (
        By.CSS_SELECTOR,
        "[data-test='inventory-container']",
    )
    _SHOPPING_CART_LINK: Tuple[str, str] = (
        By.CSS_SELECTOR,
        "[data-test='shopping-cart-link']",
    )
    _SHOPPING_CART_BADGE: Tuple[str, str] = (
        By.CSS_SELECTOR,
        "[data-test='shopping-cart-badge']",
    )

    @staticmethod
    def _add_to_cart_locator(product_slug: str) -> Tuple[str, str]:
        """Build the locator for a specific product's 'Add to cart' button.

        Args:
            product_slug: The hyphenated product name used by SauceDemo,
                e.g. ``sauce-labs-backpack``.
        """
        return (By.CSS_SELECTOR, f"[data-test='add-to-cart-{product_slug}']")

    def wait_until_loaded(self) -> "InventoryPage":
        """Block until the inventory container is visible."""
        self.find_visible(self._INVENTORY_CONTAINER)
        return self

    def add_product_to_cart(self, product_slug: str) -> "InventoryPage":
        """Click the 'Add to cart' button for the given product."""
        self.click(self._add_to_cart_locator(product_slug))
        return self

    def cart_item_count(self) -> int:
        """Return the integer shown on the cart badge, or 0 if no badge."""
        if not self.is_visible(self._SHOPPING_CART_BADGE):
            return 0
        return int(self.text_of(self._SHOPPING_CART_BADGE))

    def open_cart(self) -> "CartPage":
        """Click the cart icon and return the resulting CartPage."""
        self.click(self._SHOPPING_CART_LINK)
        from pages.cart_page import CartPage

        return CartPage(self.driver).wait_until_loaded()
