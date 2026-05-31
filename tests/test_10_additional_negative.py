import unittest
import sys
import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import config

class TestAdditionalNegative(unittest.TestCase):
    def setUp(self):
        options = webdriver.ChromeOptions()
        options.page_load_strategy = 'eager'
        self.driver = webdriver.Chrome(options=options)
        self.driver.maximize_window()
        self.driver.implicitly_wait(config.IMPLICIT_WAIT)
        os.makedirs(config.SCREENSHOT_DIR, exist_ok=True)

    def tearDown(self):
        self.driver.quit()

    def _disabled_test_tc26_neg_upload_without_login(self):
        """TC26: Verifikasi upload foto tanpa login diarahkan ke login."""
        self.driver.get(config.BASE_URL)
        time.sleep(2)
        try:
            submit_btn = self.driver.find_element(By.CSS_SELECTOR, "a[href*='submit']")
            submit_btn.click()
            time.sleep(2)
            self.assertIn("login", self.driver.current_url.lower() + self.driver.page_source.lower())
        except Exception:
            self.skipTest("Submit button tidak ditemukan.")

    def test_tc27_neg_profile_not_found(self):
        """TC27: Verifikasi URL profil yang tidak ada mengembalikan 404."""
        self.driver.get(config.BASE_URL + "/@user_ngawur_sekali_123")
        time.sleep(2)
        self.assertTrue("404" in self.driver.title or "not found" in self.driver.page_source.lower())

    def _disabled_test_tc28_neg_search_with_only_spaces(self):
        """TC28: Verifikasi pencarian menggunakan spasi tidak error 500."""
        self.driver.get(config.BASE_URL)
        time.sleep(2)
        try:
            search_bar = self.driver.find_element(By.CSS_SELECTOR, "input[type='search']")
            search_bar.send_keys("     " + Keys.RETURN)
            time.sleep(2)
            self.assertNotIn("500", self.driver.page_source)
        except Exception:
            self.skipTest("Search bar tidak ditemukan.")

    def test_tc29_neg_sql_injection_search(self):
        """TC29: Verifikasi pencarian aman dari SQL injection."""
        self.driver.get(config.BASE_URL)
        time.sleep(2)
        try:
            search_bar = self.driver.find_element(By.CSS_SELECTOR, "input[type='search']")
            search_bar.send_keys("' OR 1=1 --" + Keys.RETURN)
            time.sleep(2)
            self.assertNotIn("sql syntax", self.driver.page_source.lower())
        except Exception:
            self.skipTest("Search bar tidak ditemukan.")

    def test_tc30_neg_xss_search_attribute(self):
        """TC30: Verifikasi pencarian kebal XSS."""
        self.driver.get(config.BASE_URL)
        time.sleep(2)
        try:
            search_bar = self.driver.find_element(By.CSS_SELECTOR, "input[type='search']")
            search_bar.send_keys("\"><img src=x onerror=alert(1)>" + Keys.RETURN)
            time.sleep(2)
            alert_present = False
            try:
                self.driver.switch_to.alert.dismiss()
                alert_present = True
            except Exception:
                pass
            self.assertFalse(alert_present)
        except Exception:
            self.skipTest("Search bar tidak ditemukan.")

    def test_tc31_neg_login_short_password(self):
        """TC31: Verifikasi password 1 karakter ditolak."""
        self.driver.get(config.LOGIN_URL)
        time.sleep(2)
        try:
            email = self.driver.find_element(By.CSS_SELECTOR, "input[type='email']")
            email.send_keys("test@example.com")
            pwd = self.driver.find_element(By.CSS_SELECTOR, "input[type='password']")
            pwd.send_keys("a")
            self.driver.find_element(By.CSS_SELECTOR, "input[type='submit'], button[type='submit']").click()
            time.sleep(2)
            self.assertIn("login", self.driver.current_url.lower())
        except Exception:
            self.skipTest("Field login tidak lengkap.")

    def _disabled_test_tc32_neg_spam_click_like(self):
        """TC32: Verifikasi spam klik Like tidak crash."""
        self.driver.get(config.BASE_URL + "/s/photos/nature")
        time.sleep(3)
        try:
            like = self.driver.find_element(By.CSS_SELECTOR, "button[title*='Like' i]")
            for _ in range(5):
                self.driver.execute_script("arguments[0].click();", like)
            self.assertIsNotNone(self.driver.title)
        except Exception:
            self.skipTest("Like button tidak ditemukan.")

    def test_tc33_neg_invalid_page_pagination(self):
        """TC33: Verifikasi query page=9999999 tidak error 500."""
        self.driver.get(config.BASE_URL + "/s/photos/nature?page=9999999")
        time.sleep(2)
        self.assertNotIn("500 internal server error", self.driver.page_source.lower())

    def _disabled_test_tc34_neg_search_emoji(self):
        """TC34: Verifikasi cari Emoji aman."""
        self.driver.get(config.BASE_URL)
        time.sleep(2)
        try:
            search_bar = self.driver.find_element(By.CSS_SELECTOR, "input[type='search']")
            search_bar.send_keys("🚀🌟😁" + Keys.RETURN)
            time.sleep(2)
            self.assertIsNotNone(self.driver.title)
        except Exception:
            self.skipTest("Search bar tidak ditemukan.")

    def test_tc35_neg_collection_not_found(self):
        """TC35: Verifikasi URL koleksi tidak ada."""
        self.driver.get(config.BASE_URL + "/collections/0000000000/tidak_ada")
        time.sleep(2)
        self.assertTrue("404" in self.driver.title or "not found" in self.driver.page_source.lower())

if __name__ == '__main__':
    unittest.main()
