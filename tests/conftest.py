"""Pytest fixtures and configuration for the SauceDemo automation suite.

The fixture in this module gives every test a fresh Chrome WebDriver,
defaults to headless for CI-friendly runs, and guarantees ``driver.quit()``
on teardown so no browser process is ever left running.
"""

import os
import sys
from typing import Iterator

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.remote.webdriver import WebDriver

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register custom CLI flags for the suite."""
    parser.addoption(
        "--headed",
        action="store_true",
        default=False,
        help="Run Chrome with a visible UI (default: headless).",
    )


def _build_chrome_driver(headless: bool) -> WebDriver:
    """Construct a Chrome WebDriver with CI-friendly options."""
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-gpu")
    options.add_argument("--log-level=3")
    options.add_experimental_option(
        "excludeSwitches", ["enable-automation", "enable-logging"]
    )
    return webdriver.Chrome(options=options)


SCREENSHOT_DIR = os.path.join(PROJECT_ROOT, "screenshots")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """Attach the call result to the test item for the driver fixture.

    Required so the ``driver`` fixture can detect a failure during teardown
    and emit a screenshot before quitting the browser.
    """
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


@pytest.fixture
def driver(request: pytest.FixtureRequest) -> Iterator[WebDriver]:
    """Yield a fresh Chrome WebDriver and guarantee teardown.

    On test failure, a PNG screenshot is written to ``screenshots/`` so the
    failure can be triaged later. ``driver.quit()`` is always called.
    """
    headed: bool = request.config.getoption("--headed")
    driver = _build_chrome_driver(headless=not headed)
    driver.implicitly_wait(0)
    try:
        yield driver
    finally:
        rep_call = getattr(request.node, "rep_call", None)
        if rep_call is not None and rep_call.failed:
            os.makedirs(SCREENSHOT_DIR, exist_ok=True)
            screenshot_path = os.path.join(
                SCREENSHOT_DIR, f"{request.node.name}.png"
            )
            try:
                driver.save_screenshot(screenshot_path)
            except Exception:
                pass
        driver.quit()
