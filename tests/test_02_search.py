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


class TestSearch(unittest.TestCase):
    """Test suite untuk memverifikasi fitur pencarian di Unsplash.
    Mencakup pengujian pencarian dengan berbagai kata kunci dan
    verifikasi perubahan URL setelah pencarian."""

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

    def _find_photo_results(self):
        """Helper: Mencari elemen hasil foto dengan beberapa strategi selector.
        Returns: list elemen foto yang ditemukan, atau list kosong."""
        driver = self.driver
        results = []

        # Strategi 1: Cari elemen figure (kontainer foto standar Unsplash)
        try:
            results = driver.find_elements(By.TAG_NAME, "figure")
            if len(results) > 0:
                print(f"[INFO] Foto ditemukan via: figure ({len(results)} hasil)")
                return results
        except Exception:
            pass

        # Strategi 2: Cari img dengan src dari images.unsplash.com
        try:
            results = driver.find_elements(
                By.CSS_SELECTOR, "img[src*='images.unsplash']")
            if len(results) > 0:
                print(f"[INFO] Foto ditemukan via: img[src*='images.unsplash'] ({len(results)} hasil)")
                return results
        except Exception:
            pass

        # Strategi 3: Cari elemen dengan data-test mengandung 'photo'
        try:
            results = driver.find_elements(
                By.CSS_SELECTOR, "[data-test*='photo']")
            if len(results) > 0:
                print(f"[INFO] Foto ditemukan via: [data-test*='photo'] ({len(results)} hasil)")
                return results
        except Exception:
            pass

        # Strategi 4: Cari img di dalam anchor link yang menuju foto
        try:
            results = driver.find_elements(
                By.CSS_SELECTOR, "a[href*='/photos/'] img")
            if len(results) > 0:
                print(f"[INFO] Foto ditemukan via: a[href*='/photos/'] img ({len(results)} hasil)")
                return results
        except Exception:
            pass

        # Strategi 5: Cari gambar berukuran besar (biasanya foto, bukan icon)
        try:
            all_imgs = driver.find_elements(By.TAG_NAME, "img")
            results = [img for img in all_imgs
                       if img.get_attribute("width") and int(img.get_attribute("width") or 0) > 100]
            if len(results) > 0:
                print(f"[INFO] Foto ditemukan via: img width>100 ({len(results)} hasil)")
                return results
        except Exception:
            pass

        print("[WARN] Tidak ada foto yang ditemukan dengan semua strategi")
        return results

    def _search_and_verify(self, keyword, screenshot_name):
        """Helper: Navigasi ke halaman pencarian dan verifikasi hasil foto.
        Args:
            keyword: kata kunci pencarian
            screenshot_name: nama file screenshot
        """
        driver = self.driver
        try:
            # Navigasi langsung ke URL pencarian
            search_url = config.SEARCH_URL_TEMPLATE.format(keyword=keyword)
            driver.get(search_url)
            print(f"[INFO] Navigasi ke: {search_url}")

            # Tunggu halaman selesai dimuat
            WebDriverWait(driver, config.PAGE_LOAD_TIMEOUT).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            time.sleep(3)  # Tunggu React selesai render hasil

            # Cari hasil foto
            results = self._find_photo_results()
            self.assertGreater(len(results), 0,
                               f"Tidak ada hasil foto untuk pencarian '{keyword}'")
            print(f"[PASS] Ditemukan {len(results)} foto untuk pencarian '{keyword}'")
        finally:
            self._take_screenshot(screenshot_name)

    def test_tc03_search_nature(self):
        """TC03: Memverifikasi pencarian 'nature' menampilkan hasil foto.
        Langkah:
        1. Navigasi langsung ke URL pencarian 'nature'
        2. Tunggu halaman dimuat
        3. Verifikasi ada hasil foto yang ditampilkan
        """
        self._search_and_verify('nature', 'TC03_search_nature')

    def test_tc04_search_city(self):
        """TC04: Memverifikasi pencarian 'city' menampilkan hasil foto.
        Langkah:
        1. Navigasi langsung ke URL pencarian 'city'
        2. Tunggu halaman dimuat
        3. Verifikasi ada hasil foto yang ditampilkan
        """
        self._search_and_verify('city', 'TC04_search_city')

    def test_tc05_search_food(self):
        """TC05: Memverifikasi pencarian 'food' menampilkan hasil foto.
        Langkah:
        1. Navigasi langsung ke URL pencarian 'food'
        2. Tunggu halaman dimuat
        3. Verifikasi ada hasil foto yang ditampilkan
        """
        self._search_and_verify('food', 'TC05_search_food')

    def test_tc06_search_url_changes(self):
        """TC06: Memverifikasi URL berubah setelah melakukan pencarian via search bar.
        Langkah:
        1. Navigasi ke halaman utama
        2. Cari input pencarian dan ketik 'mountain'
        3. Tekan ENTER
        4. Verifikasi URL berubah mengandung 'mountain'
        """
        driver = self.driver
        try:
            # Navigasi ke halaman utama
            driver.get(config.BASE_URL)
            time.sleep(2)

            # Cari search input dengan beberapa strategi
            search_input = None

            # Strategi 1: input type='search'
            try:
                search_input = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='search']"))
                )
                print("[INFO] Search input ditemukan via: input[type='search']")
            except Exception:
                pass

            # Strategi 2: input dengan placeholder 'Search'
            if search_input is None:
                try:
                    search_input = WebDriverWait(driver, 5).until(
                        EC.element_to_be_clickable(
                            (By.XPATH,
                             "//input[contains(@placeholder, 'Search') or contains(@placeholder, 'search')]"))
                    )
                    print("[INFO] Search input ditemukan via: placeholder Search")
                except Exception:
                    pass

            # Strategi 3: input dengan name 'searchKeyword'
            if search_input is None:
                try:
                    search_input = driver.find_element(By.NAME, "searchKeyword")
                    print("[INFO] Search input ditemukan via: name='searchKeyword'")
                except Exception:
                    pass

            # Strategi 4: form[action*='search'] input
            if search_input is None:
                try:
                    search_input = driver.find_element(
                        By.CSS_SELECTOR, "form[action*='search'] input")
                    print("[INFO] Search input ditemukan via: form[action*='search'] input")
                except Exception:
                    pass

            # Strategi 5: [role='search'] input
            if search_input is None:
                try:
                    search_input = driver.find_element(
                        By.CSS_SELECTOR, "[role='search'] input")
                    print("[INFO] Search input ditemukan via: [role='search'] input")
                except Exception:
                    pass

            self.assertIsNotNone(search_input,
                                 "Search input tidak ditemukan dengan semua strategi")

            # Ketik kata kunci dan tekan ENTER
            search_input.clear()
            search_input.send_keys('mountain')
            time.sleep(1)
            search_input.send_keys(Keys.ENTER)
            print("[INFO] Mengetik 'mountain' dan menekan ENTER")

            # Tunggu URL berubah
            WebDriverWait(driver, config.PAGE_LOAD_TIMEOUT).until(
                lambda d: 'mountain' in d.current_url.lower()
            )
            time.sleep(2)

            # Verifikasi URL mengandung 'mountain'
            current_url = driver.current_url.lower()
            url_valid = ('mountain' in current_url or
                         '/s/photos/mountain' in current_url)
            self.assertTrue(url_valid,
                            f"URL tidak mengandung 'mountain'. URL aktual: {driver.current_url}")
            print(f"[PASS] URL berubah ke: {driver.current_url}")
        finally:
            self._take_screenshot('TC06_search_url')


if __name__ == "__main__":
    unittest.main()
