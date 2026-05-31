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


class TestPhotoDetail(unittest.TestCase):
    """Test suite untuk memverifikasi halaman detail foto di Unsplash.
    Mencakup pengujian tampilan detail foto, informasi fotografer,
    dan navigasi ke profil fotografer."""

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

    def _navigate_to_search_results(self, keyword='nature'):
        """Helper: Navigasi ke halaman hasil pencarian dan tunggu foto dimuat.
        Args:
            keyword: kata kunci pencarian (default: 'nature')
        """
        driver = self.driver
        search_url = config.SEARCH_URL_TEMPLATE.format(keyword=keyword)
        driver.get(search_url)
        print(f"[INFO] Navigasi ke: {search_url}")

        # Tunggu halaman selesai dimuat
        WebDriverWait(driver, config.PAGE_LOAD_TIMEOUT).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )
        time.sleep(3)  # Tunggu React render hasil pencarian

    def _click_first_photo(self):
        """Helper: Klik foto pertama dari hasil pencarian.
        Menggunakan beberapa strategi untuk menemukan dan mengklik foto.
        Returns: True jika berhasil klik foto"""
        driver = self.driver

        # Strategi 1: Klik figure pertama
        try:
            first_photo = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "figure a"))
            )
            first_photo.click()
            print("[INFO] Foto diklik via: figure a")
            time.sleep(2)
            return True
        except Exception:
            pass

        # Strategi 2: Klik link yang menuju halaman foto
        try:
            first_photo = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href*='/photos/']"))
            )
            first_photo.click()
            print("[INFO] Foto diklik via: a[href*='/photos/']")
            time.sleep(2)
            return True
        except Exception:
            pass

        # Strategi 3: Klik img dari images.unsplash.com
        try:
            first_photo = driver.find_element(
                By.CSS_SELECTOR, "img[src*='images.unsplash']")
            first_photo.click()
            print("[INFO] Foto diklik via: img[src*='images.unsplash']")
            time.sleep(2)
            return True
        except Exception:
            pass

        # Strategi 4: Klik elemen dengan itemprop='image' atau data-test
        try:
            first_photo = driver.find_element(
                By.CSS_SELECTOR, "[data-test*='photo'] a, [itemprop='image']")
            first_photo.click()
            print("[INFO] Foto diklik via: data-test/itemprop")
            time.sleep(2)
            return True
        except Exception:
            pass

        # Strategi 5: Cari gambar besar dan klik parent anchor-nya
        try:
            imgs = driver.find_elements(By.CSS_SELECTOR, "img[src*='unsplash']")
            for img in imgs:
                try:
                    parent = img.find_element(By.XPATH, "./ancestor::a")
                    if parent.is_displayed():
                        parent.click()
                        print("[INFO] Foto diklik via: parent anchor dari img unsplash")
                        time.sleep(2)
                        return True
                except Exception:
                    continue
        except Exception:
            pass

        print("[WARN] Tidak bisa mengklik foto dengan semua strategi")
        return False

    def _find_photographer_element(self):
        """Helper: Mencari elemen informasi fotografer di halaman detail foto.
        Returns: elemen fotografer atau None"""
        driver = self.driver

        # Strategi 1: Link ke profil fotografer (/@username)
        try:
            photographer = driver.find_element(
                By.CSS_SELECTOR, "a[href*='/@']")
            if photographer.is_displayed() and photographer.text.strip():
                print(f"[INFO] Fotografer ditemukan via: a[href*='/@'] -> {photographer.text}")
                return photographer
        except Exception:
            pass

        # Strategi 2: XPath untuk link profil dengan teks
        try:
            photographers = driver.find_elements(
                By.XPATH, "//a[contains(@href, '/@') and string-length(text()) > 0]")
            for p in photographers:
                if p.is_displayed():
                    print(f"[INFO] Fotografer ditemukan via: XPath /@+text -> {p.text}")
                    return p
        except Exception:
            pass

        # Strategi 3: Elemen dengan itemprop='author' atau data-test mengandung 'user'
        try:
            photographer = driver.find_element(
                By.CSS_SELECTOR, "[itemprop='author'], [data-test*='user']")
            print(f"[INFO] Fotografer ditemukan via: itemprop/data-test")
            return photographer
        except Exception:
            pass

        # Strategi 4: Link di header/top area yang menuju profil
        try:
            photographer_links = driver.find_elements(By.CSS_SELECTOR, "a[href*='/@']")
            for link in photographer_links:
                if link.is_displayed():
                    print(f"[INFO] Fotografer ditemukan via: displayed a[href*='/@'] -> {link.text}")
                    return link
        except Exception:
            pass

        print("[WARN] Elemen fotografer tidak ditemukan")
        return None

    def test_tc07_view_photo_detail(self):
        """TC07: Memverifikasi detail foto dapat dilihat setelah mengklik foto.
        Langkah:
        1. Navigasi ke halaman pencarian 'nature'
        2. Tunggu foto dimuat
        3. Klik foto pertama
        4. Verifikasi konten detail foto muncul (modal/halaman baru)
        5. Pastikan ada elemen img yang terlihat
        """
        driver = self.driver
        try:
            # Navigasi ke hasil pencarian
            self._navigate_to_search_results('nature')

            # Klik foto pertama
            clicked = self._click_first_photo()
            self.assertTrue(clicked, "Gagal mengklik foto pertama")

            # Tunggu detail foto muncul - cari img yang besar/visible
            detail_img = None

            # Strategi 1: Cari img besar di modal/halaman detail
            try:
                detail_img = WebDriverWait(driver, 10).until(
                    EC.visibility_of_element_located(
                        (By.CSS_SELECTOR, "img[src*='images.unsplash']"))
                )
                print("[INFO] Detail foto ditemukan via: img[src*='images.unsplash']")
            except TimeoutException:
                pass

            # Strategi 2: Cari img dengan itemprop='image'
            if detail_img is None:
                try:
                    detail_img = driver.find_element(
                        By.CSS_SELECTOR, "[itemprop='image'], img[alt]")
                    print("[INFO] Detail foto ditemukan via: itemprop/img[alt]")
                except Exception:
                    pass

            # Strategi 3: Verifikasi URL berubah ke halaman foto
            if detail_img is None:
                try:
                    # Jika URL berubah ke /photos/, berarti detail terbuka
                    WebDriverWait(driver, 5).until(
                        lambda d: '/photos/' in d.current_url
                    )
                    # Cari img apapun yang visible
                    detail_img = driver.find_element(By.TAG_NAME, "img")
                    print("[INFO] Detail foto ditemukan via: URL /photos/ + img tag")
                except Exception:
                    pass

            self.assertIsNotNone(detail_img, "Detail foto tidak ditemukan")
            self.assertTrue(detail_img.is_displayed(),
                            "Elemen foto detail tidak terlihat")
            print("[PASS] Detail foto berhasil ditampilkan")
        finally:
            self._take_screenshot('TC07_photo_detail')

    def test_tc08_photographer_info_visible(self):
        """TC08: Memverifikasi informasi fotografer terlihat di halaman detail foto.
        Langkah:
        1. Navigasi ke hasil pencarian
        2. Klik foto pertama
        3. Cari elemen informasi fotografer (nama/link profil)
        4. Pastikan elemen fotografer terlihat
        """
        driver = self.driver
        try:
            # Navigasi ke hasil pencarian dan klik foto
            self._navigate_to_search_results('nature')
            clicked = self._click_first_photo()
            self.assertTrue(clicked, "Gagal mengklik foto pertama")

            # Tunggu modal/halaman detail dimuat
            time.sleep(2)

            # Cari elemen fotografer
            photographer = self._find_photographer_element()
            self.assertIsNotNone(photographer,
                                 "Informasi fotografer tidak ditemukan di halaman detail")
            self.assertTrue(photographer.is_displayed(),
                            "Elemen fotografer ditemukan tapi tidak terlihat")
            print(f"[PASS] Informasi fotografer terlihat: {photographer.text}")
        finally:
            self._take_screenshot('TC08_photographer_info')

    def test_tc09_view_photographer_profile(self):
        """TC09: Memverifikasi navigasi ke halaman profil fotografer.
        Langkah:
        1. Navigasi ke hasil pencarian
        2. Klik foto pertama
        3. Cari dan klik link nama fotografer
        4. Tunggu halaman profil dimuat
        5. Verifikasi URL mengandung '/@' (format profil Unsplash)
        """
        driver = self.driver
        try:
            # Navigasi ke hasil pencarian dan klik foto
            self._navigate_to_search_results('nature')
            clicked = self._click_first_photo()
            self.assertTrue(clicked, "Gagal mengklik foto pertama")

            # Tunggu detail dimuat
            time.sleep(2)

            # Cari elemen fotografer
            photographer = self._find_photographer_element()
            self.assertIsNotNone(photographer,
                                 "Link fotografer tidak ditemukan di halaman detail")

            # Ambil href dari link fotografer
            photographer_href = photographer.get_attribute("href")
            print(f"[INFO] Link profil fotografer: {photographer_href}")

            # Klik link fotografer
            try:
                photographer.click()
            except Exception:
                # Fallback to JS click if element not interactable
                driver.execute_script("arguments[0].click();", photographer)
            print("[INFO] Link fotografer diklik")

            # Tunggu halaman profil dimuat
            WebDriverWait(driver, config.PAGE_LOAD_TIMEOUT).until(
                lambda d: '/@' in d.current_url
            )
            time.sleep(2)

            # Verifikasi URL profil
            self.assertIn('/@', driver.current_url,
                          f"URL tidak mengandung '/@'. URL aktual: {driver.current_url}")
            print(f"[PASS] Halaman profil fotografer dimuat: {driver.current_url}")
        finally:
            self._take_screenshot('TC09_photographer_profile')


if __name__ == "__main__":
    unittest.main()
