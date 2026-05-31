import unittest
import sys
import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Tambahkan parent directory ke path untuk import config
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import config


class TestDownload(unittest.TestCase):
    """Test suite untuk memverifikasi fitur download foto di Unsplash.
    Mencakup pengujian ketersediaan tombol download di halaman detail foto."""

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

    def _navigate_to_search_and_click_photo(self, keyword='nature'):
        """Helper: Navigasi ke pencarian, tunggu hasil, dan klik foto pertama.
        Args:
            keyword: kata kunci pencarian
        Returns: True jika berhasil mengklik foto
        """
        driver = self.driver

        # Navigasi ke halaman pencarian
        search_url = config.SEARCH_URL_TEMPLATE.format(keyword=keyword)
        driver.get(search_url)
        print(f"[INFO] Navigasi ke: {search_url}")

        # Tunggu halaman selesai dimuat
        WebDriverWait(driver, config.PAGE_LOAD_TIMEOUT).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )
        time.sleep(3)  # Tunggu React render

        # Klik foto pertama dengan beberapa strategi
        # Strategi 1: figure a
        try:
            first_photo = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "figure a"))
            )
            first_photo.click()
            print("[INFO] Foto diklik via: figure a")
            time.sleep(3)
            return True
        except Exception:
            pass

        # Strategi 2: a[href*='/photos/']
        try:
            first_photo = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href*='/photos/']"))
            )
            first_photo.click()
            print("[INFO] Foto diklik via: a[href*='/photos/']")
            time.sleep(3)
            return True
        except Exception:
            pass

        # Strategi 3: img[src*='images.unsplash']
        try:
            first_photo = driver.find_element(
                By.CSS_SELECTOR, "img[src*='images.unsplash']")
            first_photo.click()
            print("[INFO] Foto diklik via: img unsplash")
            time.sleep(3)
            return True
        except Exception:
            pass

        # Strategi 4: Cari img dan klik parent anchor
        try:
            imgs = driver.find_elements(By.CSS_SELECTOR, "img[src*='unsplash']")
            for img in imgs:
                try:
                    parent = img.find_element(By.XPATH, "./ancestor::a")
                    if parent.is_displayed():
                        parent.click()
                        print("[INFO] Foto diklik via: parent anchor dari img")
                        time.sleep(3)
                        return True
                except Exception:
                    continue
        except Exception:
            pass

        print("[WARN] Tidak bisa mengklik foto")
        return False

    def test_tc14_download_button_available(self):
        """TC14: Memverifikasi tombol download tersedia di halaman detail foto.
        Langkah:
        1. Navigasi ke halaman pencarian 'nature'
        2. Klik foto pertama untuk membuka detail
        3. Cari tombol/link download
        4. Verifikasi elemen download terlihat
        """
        driver = self.driver
        try:
            # Navigasi ke pencarian dan klik foto
            clicked = self._navigate_to_search_and_click_photo('nature')
            self.assertTrue(clicked, "Gagal mengklik foto pertama")

            # Tunggu detail foto dimuat
            time.sleep(2)

            # Cari tombol download dengan beberapa strategi
            download_element = None

            # Strategi 1: Link dengan title 'Download'
            try:
                download_element = WebDriverWait(driver, 10).until(
                    EC.visibility_of_element_located(
                        (By.CSS_SELECTOR, "a[title='Download']"))
                )
                print("[INFO] Tombol download ditemukan via: a[title='Download']")
            except (TimeoutException, NoSuchElementException):
                pass

            # Strategi 2: Tombol/link yang mengandung teks 'Download'
            if download_element is None:
                try:
                    download_element = driver.find_element(
                        By.XPATH,
                        "//a[contains(text(), 'Download')] | "
                        "//button[contains(text(), 'Download')] | "
                        "//span[contains(text(), 'Download')]/ancestor::a | "
                        "//span[contains(text(), 'Download')]/ancestor::button"
                    )
                    if download_element.is_displayed():
                        print(f"[INFO] Tombol download ditemukan via: XPath text 'Download'")
                    else:
                        download_element = None
                except NoSuchElementException:
                    pass

            # Strategi 3: Link dengan atribut download
            if download_element is None:
                try:
                    download_element = driver.find_element(
                        By.CSS_SELECTOR, "a[download]")
                    if download_element.is_displayed():
                        print("[INFO] Tombol download ditemukan via: a[download]")
                    else:
                        download_element = None
                except NoSuchElementException:
                    pass

            # Strategi 4: Link ke unsplash download endpoint
            if download_element is None:
                try:
                    download_element = driver.find_element(
                        By.CSS_SELECTOR, "a[href*='download']")
                    if download_element.is_displayed():
                        print("[INFO] Tombol download ditemukan via: a[href*='download']")
                    else:
                        download_element = None
                except NoSuchElementException:
                    pass

            # Strategi 5: Elemen dengan aria-label mengandung 'download'
            if download_element is None:
                try:
                    download_element = driver.find_element(
                        By.XPATH,
                        "//*[contains(@aria-label, 'Download') or "
                        "contains(@aria-label, 'download')]"
                    )
                    if download_element.is_displayed():
                        print("[INFO] Tombol download ditemukan via: aria-label 'download'")
                    else:
                        download_element = None
                except NoSuchElementException:
                    pass

            # Strategi 6: SVG icon download di dalam button/link
            if download_element is None:
                try:
                    download_element = driver.find_element(
                        By.XPATH,
                        "//button[.//svg[contains(@class, 'download')]] | "
                        "//a[.//svg[contains(@class, 'download')]]"
                    )
                    print("[INFO] Tombol download ditemukan via: SVG icon download")
                except NoSuchElementException:
                    pass

            # Strategi 7: Cari semua button/link yang terlihat dan filter yang terkait download
            if download_element is None:
                try:
                    all_buttons = driver.find_elements(By.CSS_SELECTOR, "button, a")
                    for btn in all_buttons:
                        btn_text = btn.text.strip().lower()
                        btn_title = (btn.get_attribute("title") or "").lower()
                        btn_aria = (btn.get_attribute("aria-label") or "").lower()
                        if ('download' in btn_text or 'download' in btn_title
                                or 'download' in btn_aria):
                            if btn.is_displayed():
                                download_element = btn
                                print(f"[INFO] Tombol download ditemukan via: iterasi buttons "
                                      f"(text='{btn.text}', title='{btn_title}')")
                                break
                except Exception:
                    pass

            self.assertIsNotNone(download_element,
                                 "Tombol download tidak ditemukan dengan semua strategi selector")
            self.assertTrue(download_element.is_displayed(),
                            "Tombol download ditemukan tetapi tidak terlihat")
            print("[PASS] Tombol download tersedia dan terlihat di halaman detail foto")
        finally:
            self._take_screenshot('TC14_download_button')


if __name__ == "__main__":
    unittest.main()
