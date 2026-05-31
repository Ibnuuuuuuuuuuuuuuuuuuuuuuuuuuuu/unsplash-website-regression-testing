"""
conftest.py - Konfigurasi pytest dan fixture untuk Unsplash Regression Test
"""

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


BASE_URL = "https://www.unsplash.com"


def pytest_configure(config):
    """Konfigurasi metadata laporan HTML."""
    config._metadata = {
        "Project": "Unsplash Regression Test",
        "URL": BASE_URL,
        "Tools": "Python, Selenium, pytest",
    }


@pytest.fixture(scope="function")
def driver():
    """
    Fixture: Inisialisasi dan teardown WebDriver Chrome.
    Setiap fungsi test mendapatkan instance browser yang bersih.
    """
    chrome_options = Options()
    # Jalankan dalam mode headless (tanpa GUI) - hapus baris berikut jika ingin melihat browser
    # chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-notifications")
    chrome_options.add_argument("--disable-popup-blocking")
    chrome_options.page_load_strategy = 'eager'

    driver = webdriver.Chrome(options=chrome_options)
    driver.implicitly_wait(10)
    driver.maximize_window()

    yield driver  # Berikan driver ke fungsi test

    driver.quit()  # Tutup browser setelah test selesai
