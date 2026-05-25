"""Example test demonstrating Selenium best practices and persona loading."""

import os
from typing import Any, Dict

import pytest
import yaml
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def load_persona(persona_name: str) -> Dict[str, Any]:
    """Load a persona from a YAML file.

    Args:
        persona_name: The name of the persona file without the .yaml extension.

    Returns:
        A dictionary containing the persona data.
    """
    filepath = os.path.join("personas", f"{persona_name}.yaml")
    with open(filepath, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_headless_chrome_driver() -> webdriver.Chrome:
    """Initialize a headless Chrome WebDriver with optimized options.

    Returns:
        An instance of the Chrome WebDriver.
    """
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-gpu")
    options.add_argument("--log-level=3")
    return webdriver.Chrome(options=options)


def test_example_with_admin_persona():
    """Test example using the admin persona and Selenium."""
    # 1. Load the persona
    admin_data = load_persona("admin")
    assert admin_data["role"] == "admin"
    assert "create_users" in admin_data["permissions"]

    # 2. Initialize WebDriver
    driver = get_headless_chrome_driver()
    wait = WebDriverWait(driver, 10)

    try:
        # 3. Perform actions (example: go to a public site)
        driver.get("https://example.com")

        # 4. Use explicit waits and robust locators
        header = wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, "div > h1"))
        )
        assert header.text == "Example Domain"

        # In a real scenario, you would use admin_data["credentials"]["username"]
        # to log in to your application here using the Page Object Model.

    finally:
        # 5. Ensure teardown
        driver.quit()
