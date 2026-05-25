"""Base page providing shared explicit-wait helpers for all Page Objects."""

from typing import Optional, Tuple

from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

Locator = Tuple[str, str]  # (By strategy, selector value)


class BasePage:
    """Common interactions and explicit-wait helpers shared by all pages.

    Each concrete page object inherits from this class and defines its own
    locators as class-level constants. All interactions go through the
    helpers below so that no page object ever calls ``time.sleep`` or relies
    on implicit waits.
    """

    DEFAULT_TIMEOUT_SECONDS: int = 10

    def __init__(self, driver: WebDriver, timeout: int = DEFAULT_TIMEOUT_SECONDS):
        """Store the driver and configure a single shared WebDriverWait."""
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def find_visible(self, locator: Locator) -> WebElement:
        """Return the element once it is visible within the configured timeout."""
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_clickable(self, locator: Locator) -> WebElement:
        """Return the element once it is clickable within the configured timeout."""
        return self.wait.until(EC.element_to_be_clickable(locator))

    def click(self, locator: Locator) -> None:
        """Wait for the element to be clickable, then click it."""
        self.find_clickable(locator).click()

    _REACT_AWARE_SETTER_JS = """
        const el = arguments[0];
        const value = arguments[1];
        const tracker = el._valueTracker;
        if (tracker) { tracker.setValue(''); }
        const proto = el.tagName === 'TEXTAREA'
            ? window.HTMLTextAreaElement.prototype
            : window.HTMLInputElement.prototype;
        const setter = Object.getOwnPropertyDescriptor(proto, 'value').set;
        setter.call(el, value);
        el.dispatchEvent(new Event('input', { bubbles: true }));
        el.dispatchEvent(new Event('change', { bubbles: true }));
    """

    def type_text(self, locator: Locator, text: str) -> None:
        """Wait for the input to be visible, clear it, and type the given text.

        SauceDemo's checkout form uses React-controlled inputs whose
        ``_valueTracker`` causes ``send_keys`` to silently produce an
        empty value in headless Chrome a meaningful fraction of the
        time. This helper verifies the resulting value, and on
        mismatch falls back to a React-aware JavaScript setter that
        resets the value tracker and dispatches the ``input`` event
        React listens for. Plain ``send_keys`` is tried first so the
        test still exercises real keystrokes on the happy day.
        """
        element = self.find_visible(locator)
        element.clear()
        element.send_keys(text)
        if element.get_attribute("value") == text:
            return
        self.driver.execute_script(self._REACT_AWARE_SETTER_JS, element, text)
        if element.get_attribute("value") == text:
            return
        raise AssertionError(
            f"Could not type {text!r} into {locator!r}; "
            f"final value was {element.get_attribute('value')!r}."
        )

    def text_of(self, locator: Locator) -> str:
        """Return the visible text of an element once it has rendered."""
        return self.find_visible(locator).text

    def is_visible(self, locator: Locator) -> bool:
        """Return True if the element becomes visible within the timeout."""
        try:
            self.find_visible(locator)
            return True
        except Exception:
            return False

    SHORT_VERIFY_TIMEOUT_SECONDS: int = 3

    def click_and_wait_for_url_change(self, locator: Locator) -> None:
        """Click an element and verify the URL changes as a result.

        Headless Chrome occasionally drops the first standard click on a
        navigation button — the click is reported as successful by the
        driver but no event handler fires. This helper detects that case
        by waiting briefly for the URL to change and, if it doesn't,
        retrying via a JavaScript click which bypasses the bug.
        """
        url_before = self.driver.current_url
        self._click_with_js_fallback(
            locator,
            lambda d, before=url_before: d.current_url != before,
        )

    def click_and_wait_for_visible(
        self,
        click_locator: Locator,
        effect_locator: Locator,
    ) -> None:
        """Click an element and verify the effect element becomes visible.

        Used for negative cases where a click should reveal an error
        banner or other in-page element without changing the URL. Falls
        back to a JavaScript click if the plain click is silently
        dropped by headless Chrome.
        """
        self._click_with_js_fallback(
            click_locator,
            EC.visibility_of_element_located(effect_locator),
        )

    def _click_with_js_fallback(self, locator: Locator, effect) -> None:
        """Click, verify ``effect`` happens; if not, retry via JS click."""
        element = self.find_clickable(locator)
        element.click()
        try:
            WebDriverWait(self.driver, self.SHORT_VERIFY_TIMEOUT_SECONDS).until(effect)
            return
        except Exception:
            pass
        self.driver.execute_script("arguments[0].click();", element)
        WebDriverWait(self.driver, self.DEFAULT_TIMEOUT_SECONDS).until(effect)
