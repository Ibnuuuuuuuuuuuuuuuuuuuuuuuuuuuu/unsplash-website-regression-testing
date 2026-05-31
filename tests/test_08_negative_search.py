"""
Test Suite 08: Negative Search Tests
=====================================
Menguji penanganan error dan edge case pada fitur pencarian
dan navigasi di Unsplash, termasuk pencarian kosong,
karakter spesial, dan halaman yang tidak ada (404).
"""

import unittest
import sys
import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Menambahkan path parent agar bisa import config
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import config


class TestNegativeSearch(unittest.TestCase):
    """Test suite untuk skenario pencarian dan navigasi negatif di Unsplash."""

    def setUp(self):
        """Inisialisasi WebDriver Chrome sebelum setiap test case."""
        options = webdriver.ChromeOptions()
        options.page_load_strategy = 'eager'
        self.driver = webdriver.Chrome(options=options)
        self.driver.maximize_window()
        self.driver.implicitly_wait(config.IMPLICIT_WAIT)
        self.driver.set_page_load_timeout(config.PAGE_LOAD_TIMEOUT)
        os.makedirs(config.SCREENSHOT_DIR, exist_ok=True)

    def tearDown(self):
        """Menutup browser setelah setiap test case selesai."""
        self.driver.quit()

    def _take_screenshot(self, name):
        """Mengambil screenshot dan menyimpannya ke direktori screenshot."""
        filepath = os.path.join(config.SCREENSHOT_DIR, f"{name}.png")
        self.driver.save_screenshot(filepath)
        print(f"Screenshot saved: {filepath}")

    def _find_search_input(self):
        """
        Mencari input field pencarian dengan beberapa strategi selector.
        Unsplash sebagai React SPA mungkin memiliki selector yang berubah.
        """
        selectors = [
            (By.CSS_SELECTOR, "input[type='search']"),
            (By.CSS_SELECTOR, "input[data-test='header-search-input']"),
            (By.CSS_SELECTOR, "input[name='searchKeyword']"),
            (By.CSS_SELECTOR, "input[placeholder*='Search']"),
            (By.CSS_SELECTOR, "input[placeholder*='search']"),
            (By.XPATH, "//input[contains(@placeholder, 'Search')]"),
            (By.XPATH, "//input[contains(@class, 'search') or contains(@class, 'Search')]"),
            (By.XPATH, "//form[contains(@action, 'search')]//input"),
            (By.CSS_SELECTOR, "header input"),
        ]

        for by, selector in selectors:
            try:
                element = WebDriverWait(self.driver, 5).until(
                    EC.presence_of_element_located((by, selector))
                )
                if element.is_displayed():
                    print(f"Input pencarian ditemukan dengan selector: {selector}")
                    return element
            except Exception:
                continue

        # Fallback: klik tombol search terlebih dahulu untuk memunculkan input
        try:
            search_buttons = self.driver.find_elements(
                By.XPATH, "//button[contains(@aria-label, 'Search') or contains(@title, 'Search')]"
            )
            for btn in search_buttons:
                if btn.is_displayed():
                    btn.click()
                    time.sleep(1)
                    # Coba lagi mencari input setelah klik
                    for by, selector in selectors:
                        try:
                            element = WebDriverWait(self.driver, 3).until(
                                EC.presence_of_element_located((by, selector))
                            )
                            if element.is_displayed():
                                print(f"Input pencarian ditemukan setelah klik tombol search: {selector}")
                                return element
                        except Exception:
                            continue
        except Exception:
            pass

        self.fail("Tidak dapat menemukan input field pencarian pada halaman")

    def test_tc22_search_empty_query(self):
        """
        TC22: Verifikasi aplikasi menangani pencarian kosong dengan baik.
        
        Langkah:
        1. Navigasi ke halaman utama Unsplash
        2. Temukan input pencarian
        3. Kosongkan input dan tekan ENTER tanpa mengetik apapun
        4. Verifikasi halaman tidak error/crash
        
        Expected: Halaman tetap responsif, tidak ada error atau crash.
        """
        try:
            # Navigasi ke halaman utama
            self.driver.get(config.BASE_URL)
            WebDriverWait(self.driver, config.IMPLICIT_WAIT).until(
                lambda d: d.execute_script("return document.readyState") in ("complete", "interactive")
            )
            time.sleep(2)

            # Temukan dan kosongkan input pencarian
            search_input = self._find_search_input()
            search_input.clear()

            # Simpan URL sebelum submit
            url_before = self.driver.current_url

            # Tekan ENTER tanpa mengetik apapun
            search_input.send_keys(Keys.RETURN)
            time.sleep(2)

            # Verifikasi: halaman tidak crash
            # Cek 1: Title tidak mengandung kata "error"
            page_title = self.driver.title.lower()
            self.assertNotIn("error", page_title,
                "Halaman menampilkan error setelah pencarian kosong")

            # Cek 2: Halaman masih responsif (bisa mengeksekusi JavaScript)
            try:
                is_responsive = self.driver.execute_script("return document.body !== null;")
                self.assertTrue(is_responsive, "Halaman tidak responsif setelah pencarian kosong")
                print("PASS: Halaman tetap responsif setelah pencarian kosong")
            except Exception as e:
                self.fail(f"Halaman crash setelah pencarian kosong: {e}")

            # Cek 3: Tidak ada error JavaScript di console (opsional)
            try:
                logs = self.driver.get_log('browser')
                severe_errors = [log for log in logs if log.get('level') == 'SEVERE']
                if severe_errors:
                    print(f"Peringatan: Ditemukan {len(severe_errors)} error JavaScript (tidak fatal)")
                else:
                    print("PASS: Tidak ada error JavaScript yang parah")
            except Exception:
                # get_log mungkin tidak didukung di semua konfigurasi
                pass

            print(f"URL sebelum: {url_before}")
            print(f"URL sesudah: {self.driver.current_url}")

        finally:
            self._take_screenshot('TC22_empty_search')

    def test_tc23_search_special_characters(self):
        """
        TC23: Verifikasi aplikasi menangani karakter spesial dalam pencarian.
        
        Langkah:
        1. Navigasi ke halaman utama Unsplash
        2. Temukan input pencarian
        3. Ketik karakter spesial '!@#$%^&*()' dan tekan ENTER
        4. Verifikasi halaman menangani dengan baik (tidak crash)
        
        Expected: Halaman memuat hasil pencarian atau menampilkan
                  pesan 'no results' tanpa error.
        """
        special_chars = '!@#$%^&*()'

        try:
            # Navigasi ke halaman utama
            self.driver.get(config.BASE_URL)
            WebDriverWait(self.driver, config.IMPLICIT_WAIT).until(
                lambda d: d.execute_script("return document.readyState") in ("complete", "interactive")
            )
            time.sleep(2)

            # Temukan input pencarian dan ketik karakter spesial
            search_input = self._find_search_input()
            search_input.clear()
            search_input.send_keys(special_chars)
            search_input.send_keys(Keys.RETURN)

            # Tunggu halaman memuat hasil
            time.sleep(3)

            # Verifikasi: halaman menangani karakter spesial dengan baik
            # Cek 1: Halaman masih responsif
            try:
                is_responsive = self.driver.execute_script("return document.body !== null;")
                self.assertTrue(is_responsive,
                    "Halaman tidak responsif setelah pencarian karakter spesial")
            except Exception as e:
                self.fail(f"Halaman crash setelah pencarian karakter spesial: {e}")

            # Cek 2: Title tidak mengandung error
            page_title = self.driver.title.lower()
            self.assertNotIn("500", page_title,
                "Halaman menampilkan error 500 setelah pencarian karakter spesial")
            self.assertNotIn("server error", page_title,
                "Halaman menampilkan server error setelah pencarian karakter spesial")

            # Cek 3: Halaman menampilkan hasil pencarian atau pesan no results
            current_url = self.driver.current_url
            page_loaded = False

            # Cek apakah URL berubah ke halaman pencarian
            if '/s/' in current_url or 'search' in current_url.lower():
                page_loaded = True
                print(f"PASS: Halaman pencarian dimuat untuk karakter spesial. URL: {current_url}")

            # Atau halaman masih menampilkan konten (tidak blank/error)
            if not page_loaded:
                body_text = self.driver.find_element(By.TAG_NAME, "body").text
                if len(body_text) > 0:
                    page_loaded = True
                    print("PASS: Halaman tetap menampilkan konten setelah pencarian karakter spesial")

            self.assertTrue(page_loaded,
                "Halaman tidak memuat konten apapun setelah pencarian karakter spesial")

            print(f"Pencarian dengan karakter: '{special_chars}' berhasil ditangani")

        finally:
            self._take_screenshot('TC23_special_characters')

    def test_tc24_access_nonexistent_page(self):
        """
        TC24: Verifikasi halaman 404 ditampilkan untuk URL yang tidak ada.
        
        Langkah:
        1. Navigasi ke URL foto yang tidak ada (config.NOT_FOUND_URL)
        2. Tunggu halaman dimuat
        3. Verifikasi halaman menampilkan konten 404 atau 'not found'
        
        Expected: Halaman menampilkan pesan 404, 'not found', atau
                  pesan error yang informatif.
        """
        try:
            # Navigasi ke URL yang tidak ada
            self.driver.get(config.NOT_FOUND_URL)

            # Tunggu halaman dimuat
            WebDriverWait(self.driver, config.IMPLICIT_WAIT).until(
                lambda d: d.execute_script("return document.readyState") in ("complete", "interactive")
            )
            time.sleep(2)

            # Verifikasi: halaman menampilkan indikasi 404/not found
            page_source_lower = self.driver.page_source.lower()
            page_title_lower = self.driver.title.lower()

            # Daftar indikator 404 yang mungkin
            not_found_indicators = [
                '404',
                'not found',
                'page not found',
                'photo not found',
                'doesn\'t exist',
                'does not exist',
                'couldn\'t find',
                'could not find',
                'no longer available',
                'been removed',
                'unavailable',
            ]

            found_indicator = False
            for indicator in not_found_indicators:
                if indicator in page_source_lower or indicator in page_title_lower:
                    found_indicator = True
                    print(f"PASS: Indikator 404 ditemukan: '{indicator}'")
                    break

            # Cek tambahan: apakah ada elemen visual 404
            if not found_indicator:
                error_selectors = [
                    (By.XPATH, "//*[contains(text(), '404')]"),
                    (By.XPATH, "//*[contains(text(), 'Not Found')]"),
                    (By.XPATH, "//*[contains(text(), 'not found')]"),
                    (By.XPATH, "//*[contains(text(), 'Page not found')]"),
                    (By.CSS_SELECTOR, ".error-page"),
                    (By.CSS_SELECTOR, ".not-found"),
                    (By.CSS_SELECTOR, "[class*='notFound']"),
                    (By.CSS_SELECTOR, "[class*='error']"),
                ]

                for by, selector in error_selectors:
                    try:
                        elements = self.driver.find_elements(by, selector)
                        for elem in elements:
                            if elem.is_displayed():
                                found_indicator = True
                                print(f"PASS: Elemen 404 ditemukan - selector: {selector}, teks: '{elem.text[:100]}'")
                                break
                    except Exception:
                        continue
                    if found_indicator:
                        break

            # Cek apakah URL dialihkan (beberapa situs mengalihkan 404 ke homepage)
            if not found_indicator:
                current_url = self.driver.current_url
                if current_url != config.NOT_FOUND_URL:
                    print(f"URL dialihkan dari {config.NOT_FOUND_URL} ke {current_url}")
                    # Jika dialihkan, ini juga bisa dianggap sebagai penanganan yang valid
                    found_indicator = True
                    print("PASS: Halaman tidak ada dialihkan ke URL lain (penanganan 404 via redirect)")

            self.assertTrue(found_indicator,
                f"Halaman tidak menampilkan indikasi 404/not found. "
                f"URL: {self.driver.current_url}, "
                f"Title: {self.driver.title}")

        finally:
            self._take_screenshot('TC24_page_not_found')


if __name__ == "__main__":
    unittest.main()
