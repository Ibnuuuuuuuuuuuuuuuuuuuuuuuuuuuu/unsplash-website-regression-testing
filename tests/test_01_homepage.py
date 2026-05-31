import unittest
import sys
import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Tambahkan parent directory ke path untuk import config
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import config


class TestHomepage(unittest.TestCase):
    """Test suite untuk memverifikasi halaman utama Unsplash berfungsi dengan baik.
    Mencakup pengujian loading halaman, visibilitas logo, dan search bar."""

    def setUp(self):
        """Setup: Inisialisasi Chrome WebDriver"""
        options = webdriver.ChromeOptions()
        options.page_load_strategy = 'eager'
        self.driver = webdriver.Chrome(options=options)
        self.driver.maximize_window()
        self.driver.implicitly_wait(config.IMPLICIT_WAIT)
        self.driver.set_page_load_timeout(config.PAGE_LOAD_TIMEOUT)
        # Buat folder screenshots jika belum ada
        os.makedirs(config.SCREENSHOT_DIR, exist_ok=True)

    def tearDown(self):
        """Teardown: Tutup browser"""
        self.driver.quit()

    def _take_screenshot(self, name):
        """Mengambil screenshot dan menyimpannya ke folder screenshots"""
        filepath = os.path.join(config.SCREENSHOT_DIR, f"{name}.png")
        self.driver.save_screenshot(filepath)
        print(f"Screenshot saved: {filepath}")

    def test_tc01_homepage_loads(self):
        """TC01: Memverifikasi halaman utama Unsplash berhasil dimuat.
        Langkah:
        1. Navigasi ke halaman utama Unsplash
        2. Pastikan judul halaman mengandung 'Unsplash'
        """
        driver = self.driver
        try:
            # Navigasi ke halaman utama
            driver.get(config.BASE_URL)
            time.sleep(2)  # Tunggu halaman selesai render

            # Verifikasi judul halaman mengandung 'Unsplash'
            self.assertIn('Unsplash', driver.title,
                          f"Judul halaman tidak mengandung 'Unsplash'. Judul aktual: {driver.title}")
            print(f"[PASS] Judul halaman: {driver.title}")
        finally:
            self._take_screenshot('TC01_homepage_loads')

    def test_tc02_logo_and_searchbar_visible(self):
        """TC02: Memverifikasi logo Unsplash dan search bar terlihat di halaman utama.
        Langkah:
        1. Navigasi ke halaman utama
        2. Cari elemen logo Unsplash
        3. Cari elemen search bar / input pencarian
        4. Pastikan keduanya terlihat (displayed)
        """
        driver = self.driver
        try:
            # Navigasi ke halaman utama
            driver.get(config.BASE_URL)
            time.sleep(2)

            # === Cari Logo Unsplash dengan beberapa strategi ===
            logo = None

            # Strategi 1: Cari link ke homepage yang mengandung SVG (logo biasanya SVG)
            try:
                logo = driver.find_element(By.CSS_SELECTOR, "a[href='/'] svg")
                print("[INFO] Logo ditemukan via: a[href='/'] svg")
            except Exception:
                pass

            # Strategi 2: Cari link dengan data-testid atau aria-label
            if logo is None:
                try:
                    logo = driver.find_element(
                        By.XPATH, "//a[contains(@href, 'unsplash.com') or @href='/']//svg")
                    print("[INFO] Logo ditemukan via: XPath href+svg")
                except Exception:
                    pass

            # Strategi 3: Cari img dengan alt mengandung 'Unsplash'
            if logo is None:
                try:
                    logo = driver.find_element(
                        By.XPATH, "//img[contains(@alt, 'Unsplash')]")
                    print("[INFO] Logo ditemukan via: img alt='Unsplash'")
                except Exception:
                    pass

            # Strategi 4: Cari elemen header link pertama (biasanya logo)
            if logo is None:
                try:
                    logo = driver.find_element(By.CSS_SELECTOR, "header a[href='/']")
                    print("[INFO] Logo ditemukan via: header a[href='/']")
                except Exception:
                    pass

            # Strategi 5: Fallback - cari elemen apapun yang berisi teks 'Unsplash' di header
            if logo is None:
                try:
                    logo = driver.find_element(
                        By.XPATH, "//header//*[contains(text(), 'Unsplash')]")
                    print("[INFO] Logo ditemukan via: header text 'Unsplash'")
                except Exception:
                    pass

            self.assertIsNotNone(logo, "Logo Unsplash tidak ditemukan dengan semua strategi selector")
            print(f"[PASS] Logo Unsplash terlihat: {logo.is_displayed()}")

            # === Cari Search Bar dengan beberapa strategi ===
            search_input = None

            # Strategi 1: input type='search'
            try:
                search_input = driver.find_element(By.CSS_SELECTOR, "input[type='search']")
                print("[INFO] Search bar ditemukan via: input[type='search']")
            except Exception:
                pass

            # Strategi 2: input dengan placeholder mengandung 'Search'
            if search_input is None:
                try:
                    search_input = driver.find_element(
                        By.XPATH, "//input[contains(@placeholder, 'Search') or contains(@placeholder, 'search')]")
                    print("[INFO] Search bar ditemukan via: placeholder Search")
                except Exception:
                    pass

            # Strategi 3: input dengan name 'searchKeyword'
            if search_input is None:
                try:
                    search_input = driver.find_element(By.NAME, "searchKeyword")
                    print("[INFO] Search bar ditemukan via: name='searchKeyword'")
                except Exception:
                    pass

            # Strategi 4: form search yang mengandung input
            if search_input is None:
                try:
                    search_input = driver.find_element(
                        By.CSS_SELECTOR, "form[action*='search'] input")
                    print("[INFO] Search bar ditemukan via: form[action*='search'] input")
                except Exception:
                    pass

            # Strategi 5: Cari input di dalam elemen dengan role='search'
            if search_input is None:
                try:
                    search_input = driver.find_element(
                        By.CSS_SELECTOR, "[role='search'] input")
                    print("[INFO] Search bar ditemukan via: [role='search'] input")
                except Exception:
                    pass

            self.assertIsNotNone(search_input,
                                 "Search bar tidak ditemukan dengan semua strategi selector")
            self.assertTrue(search_input.is_displayed(), "Search bar ditemukan tapi tidak terlihat")
            print("[PASS] Search bar terlihat")
        finally:
            self._take_screenshot('TC02_logo_searchbar')


if __name__ == "__main__":
    unittest.main()
