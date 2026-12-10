
import os
import time
import uuid
import pytest

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


APP_URL = os.getenv("APP_URL", "http://localhost:5000")
SELENIUM_URL = os.getenv(
    "SELENIUM_URL", "http://localhost:4444"
)


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    browser = None

    for attempt in range(30):
        try:
            browser = webdriver.Remote(
                command_executor=SELENIUM_URL,
                options=options
            )
            break
        except Exception:
            if attempt == 29:
                raise
            time.sleep(2)

    yield browser
    browser.quit()


def test_homepage_loads(driver):
    driver.get(APP_URL)

    assert "Student Management System" in driver.title
    assert "Add New Student" in driver.page_source


def test_add_student(driver):
    driver.get(APP_URL)

    name = "Test Student"
    email = f"test-{uuid.uuid4().hex[:8]}@example.com"

    driver.find_element(By.NAME, "name").send_keys(name)
    driver.find_element(By.NAME, "email").send_keys(email)
    driver.find_element(
        By.XPATH, "//button[@type='submit']"
    ).click()

    WebDriverWait(driver, 15).until(
        EC.text_to_be_present_in_element(
            (By.TAG_NAME, "body"), name
        )
    )

    assert email in driver.page_source
