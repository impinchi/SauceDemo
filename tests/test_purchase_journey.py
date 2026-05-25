"""End-to-end tests for the SauceDemo purchase journey.

These tests cover the partial journey described in the case-study brief:
log in, select a product, add it to the cart, check out, enter details,
finish, and confirm the purchase. A negative login test and a checkout
form-validation test are also included.
"""

from selenium.webdriver.remote.webdriver import WebDriver

from pages.login_page import LoginPage

STANDARD_USER: str = "standard_user"
LOCKED_OUT_USER: str = "locked_out_user"
STANDARD_PASSWORD: str = "secret_sauce"
PRODUCT_SLUG: str = "sauce-labs-backpack"
PRODUCT_NAME: str = "Sauce Labs Backpack"


def test_successful_purchase_journey(driver: WebDriver) -> None:
    """Happy path: a standard user can complete a single-item purchase.

    Steps mirror the partial journey from the brief:
      1. log in
      2. add a product to the cart
      3. open the cart and verify the product is present
      4. proceed through checkout, supplying customer details
      5. finish the order and verify the confirmation message
    """
    login_page = LoginPage(driver).load()
    inventory_page = login_page.login(STANDARD_USER, STANDARD_PASSWORD)

    inventory_page.add_product_to_cart(PRODUCT_SLUG)
    assert inventory_page.cart_item_count() == 1, (
        "Cart badge should show exactly one item after adding the backpack."
    )

    cart_page = inventory_page.open_cart()
    assert PRODUCT_NAME in cart_page.item_names(), (
        f"Expected '{PRODUCT_NAME}' to be in the cart, "
        f"found {cart_page.item_names()!r}."
    )

    checkout_page = cart_page.proceed_to_checkout()
    overview_page = checkout_page.fill_information(
        first_name="Inside",
        last_name="Data",
        postal_code="2196",
    ).submit_information()

    complete_page = overview_page.finish()
    assert complete_page.is_order_confirmed(), (
        "Expected the confirmation header to read "
        f"{complete_page.EXPECTED_HEADER_TEXT!r}, "
        f"got {complete_page.confirmation_header()!r}."
    )


def test_locked_out_user_cannot_log_in(driver: WebDriver) -> None:
    """Negative case: the locked-out account surfaces a clear error banner.

    This is also our canary for shared-account contention: if this test
    starts to fail, it likely means another team has locked or freed the
    account, not that the application has regressed.
    """
    login_page = LoginPage(driver).load()
    login_page.attempt_login(LOCKED_OUT_USER, STANDARD_PASSWORD)

    expected = "Epic sadface: Sorry, this user has been locked out."
    assert login_page.error_message() == expected, (
        f"Expected the locked-out banner {expected!r}, "
        f"got {login_page.error_message()!r}."
    )


def test_checkout_requires_postal_code(driver: WebDriver) -> None:
    """Negative case: the checkout form must reject a missing postal code.

    Proves that form validation is wired through to the user, which is the
    only thing standing between a real customer and a failed delivery.
    """
    login_page = LoginPage(driver).load()
    inventory_page = login_page.login(STANDARD_USER, STANDARD_PASSWORD)
    inventory_page.add_product_to_cart(PRODUCT_SLUG)

    checkout_page = inventory_page.open_cart().proceed_to_checkout()
    checkout_page.fill_information(
        first_name="Inside",
        last_name="Data",
        postal_code="",
    ).click_continue_expecting_error()

    expected = "Error: Postal Code is required"
    assert checkout_page.error_message() == expected, (
        f"Expected the validation banner {expected!r}, "
        f"got {checkout_page.error_message()!r}."
    )
