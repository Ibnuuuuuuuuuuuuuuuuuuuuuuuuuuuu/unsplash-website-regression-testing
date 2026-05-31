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


class TestNavigation(unittest.TestCase):
    """Test suite untuk memverifikasi navigasi antar halaman di Unsplash.
    Mencakup pengujian halaman topik (Wallpapers, Nature),
    halaman Explore, dan halaman Collections."""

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

    def _find_photo_elements(self):
        """Helper: Mencari elemen foto di halaman dengan beberapa strategi.
        Returns: list elemen foto yang ditemukan"""
        driver = self.driver
        results = []

        # Strategi 1: Elemen figure
        try:
            results = driver.find_elements(By.TAG_NAME, "figure")
            if len(results) > 0:
                print(f"[INFO] Foto ditemukan via: figure ({len(results)} elemen)")
                return results
        except Exception:
            pass

        # Strategi 2: img dari images.unsplash.com
        try:
            results = driver.find_elements(
                By.CSS_SELECTOR, "img[src*='images.unsplash']")
            if len(results) > 0:
                print(f"[INFO] Foto ditemukan via: img unsplash ({len(results)} elemen)")
                return results
        except Exception:
            pass

        # Strategi 3: Link ke halaman foto
        try:
            results = driver.find_elements(
                By.CSS_SELECTOR, "a[href*='/photos/']")
            if len(results) > 0:
                print(f"[INFO] Foto ditemukan via: a[href*='/photos/'] ({len(results)} elemen)")
                return results
        except Exception:
            pass

        # Strategi 4: Elemen dengan data-test
        try:
            results = driver.find_elements(
                By.CSS_SELECTOR, "[data-test*='photo']")
            if len(results) > 0:
                print(f"[INFO] Foto ditemukan via: data-test photo ({len(results)} elemen)")
                return results
        except Exception:
            pass

        # Strategi 5: Gambar besar (bukan icon/avatar)
        try:
            all_imgs = driver.find_elements(By.TAG_NAME, "img")
            results = [img for img in all_imgs
                       if img.size.get('width', 0) > 200 and img.size.get('height', 0) > 200]
            if len(results) > 0:
                print(f"[INFO] Foto ditemukan via: img besar ({len(results)} elemen)")
                return results
        except Exception:
            pass

        print("[WARN] Tidak ada foto yang ditemukan")
        return results

    def test_tc10_browse_topic_wallpapers(self):
        """TC10: Memverifikasi halaman topik Wallpapers dapat diakses dan menampilkan foto.
        Langkah:
        1. Navigasi langsung ke URL topik Wallpapers
        2. Tunggu halaman dimuat
        3. Verifikasi URL mengandung 'wallpapers'
        4. Verifikasi ada foto yang ditampilkan
        """
        driver = self.driver
        try:
            # Navigasi ke halaman topik Wallpapers
            driver.get(config.TOPIC_WALLPAPERS_URL)
            print(f"[INFO] Navigasi ke: {config.TOPIC_WALLPAPERS_URL}")

            # Tunggu halaman selesai dimuat
            WebDriverWait(driver, config.PAGE_LOAD_TIMEOUT).until(
                lambda d: d.execute_script("return document.readyState") in ("complete", "interactive")
            )
            time.sleep(3)  # Tunggu React render konten

            # Verifikasi URL mengandung 'wallpapers'
            self.assertIn('wallpapers', driver.current_url.lower(),
                          f"URL tidak mengandung 'wallpapers'. URL aktual: {driver.current_url}")
            print(f"[PASS] URL mengandung 'wallpapers': {driver.current_url}")

            # Verifikasi ada foto yang ditampilkan
            photos = self._find_photo_elements()
            self.assertGreater(len(photos), 0,
                               "Tidak ada foto yang ditemukan di halaman Wallpapers")
            print(f"[PASS] Ditemukan {len(photos)} foto di halaman Wallpapers")
        finally:
            self._take_screenshot('TC10_topic_wallpapers')

    def test_tc11_browse_topic_nature(self):
        """TC11: Memverifikasi halaman topik Nature dapat diakses dan menampilkan foto.
        Langkah:
        1. Navigasi langsung ke URL topik Nature
        2. Verifikasi URL mengandung 'nature'
        3. Verifikasi ada foto yang ditampilkan
        """
        driver = self.driver
        try:
            # Navigasi ke halaman topik Nature
            driver.get(config.TOPIC_NATURE_URL)
            print(f"[INFO] Navigasi ke: {config.TOPIC_NATURE_URL}")

            # Tunggu halaman selesai dimuat
            WebDriverWait(driver, config.PAGE_LOAD_TIMEOUT).until(
                lambda d: d.execute_script("return document.readyState") in ("complete", "interactive")
            )
            time.sleep(3)

            # Verifikasi URL mengandung 'nature'
            self.assertIn('nature', driver.current_url.lower(),
                          f"URL tidak mengandung 'nature'. URL aktual: {driver.current_url}")
            print(f"[PASS] URL mengandung 'nature': {driver.current_url}")

            # Verifikasi ada foto yang ditampilkan
            photos = self._find_photo_elements()
            self.assertGreater(len(photos), 0,
                               "Tidak ada foto yang ditemukan di halaman Nature")
            print(f"[PASS] Ditemukan {len(photos)} foto di halaman Nature")
        finally:
            self._take_screenshot('TC11_topic_nature')

    def test_tc12_explore_page_loads(self):
        """TC12: Memverifikasi halaman Explore dapat dimuat dengan benar.
        Langkah:
        1. Navigasi ke halaman Explore
        2. Tunggu halaman dimuat
        3. Verifikasi halaman dimuat (judul tidak kosong, tidak ada error)
        """
        driver = self.driver
        try:
            # Navigasi ke halaman Explore
            driver.get(config.EXPLORE_URL)
            print(f"[INFO] Navigasi ke: {config.EXPLORE_URL}")

            # Tunggu halaman selesai dimuat
            WebDriverWait(driver, config.PAGE_LOAD_TIMEOUT).until(
                lambda d: d.execute_script("return document.readyState") in ("complete", "interactive")
            )
            time.sleep(3)

            # Verifikasi judul halaman tidak kosong
            self.assertTrue(len(driver.title) > 0,
                            "Judul halaman Explore kosong")
            print(f"[INFO] Judul halaman: {driver.title}")

            # Verifikasi tidak ada pesan error di halaman
            page_source = driver.page_source.lower()
            error_indicators = ['500 internal server error', '503 service unavailable',
                                'page not found', 'something went wrong']
            for error in error_indicators:
                self.assertNotIn(error, page_source,
                                 f"Halaman mengandung indikasi error: {error}")

            print("[PASS] Halaman Explore berhasil dimuat tanpa error")
        finally:
            self._take_screenshot('TC12_explore_page')

    def test_tc13_collections_page_loads(self):
        """TC13: Memverifikasi halaman Collections dapat dimuat dengan benar.
        Langkah:
        1. Navigasi ke halaman Collections
        2. Tunggu halaman dimuat
        3. Verifikasi halaman dimuat (judul tidak kosong, tidak ada error)
        """
        driver = self.driver
        try:
            # Navigasi ke halaman Collections
            driver.get(config.COLLECTIONS_URL)
            print(f"[INFO] Navigasi ke: {config.COLLECTIONS_URL}")

            # Tunggu halaman selesai dimuat
            WebDriverWait(driver, config.PAGE_LOAD_TIMEOUT).until(
                lambda d: d.execute_script("return document.readyState") in ("complete", "interactive")
            )
            time.sleep(3)

            # Verifikasi judul halaman tidak kosong
            self.assertTrue(len(driver.title) > 0,
                            "Judul halaman Collections kosong")
            print(f"[INFO] Judul halaman: {driver.title}")

            # Verifikasi tidak ada pesan error di halaman
            page_source = driver.page_source.lower()
            error_indicators = ['500 internal server error', '503 service unavailable',
                                'something went wrong']
            for error in error_indicators:
                self.assertNotIn(error, page_source,
                                 f"Halaman mengandung indikasi error: {error}")

            # Verifikasi ada konten di halaman (bukan halaman kosong)
            body = driver.find_element(By.TAG_NAME, "body")
            self.assertTrue(len(body.text.strip()) > 0,
                            "Halaman Collections tidak memiliki konten teks")

            print("[PASS] Halaman Collections berhasil dimuat tanpa error")
        finally:
            self._take_screenshot('TC13_collections_page')


if __name__ == "__main__":
    unittest.main()
