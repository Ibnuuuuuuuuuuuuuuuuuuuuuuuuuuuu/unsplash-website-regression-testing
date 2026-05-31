"""
Test Suite 07: Negative Login Tests
====================================
Menguji penanganan error pada proses login di Unsplash.
Memverifikasi bahwa sistem menampilkan pesan error yang sesuai
untuk kredensial yang salah, kosong, atau format tidak valid.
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


class TestNegativeLogin(unittest.TestCase):
    """Test suite untuk skenario login negatif di Unsplash."""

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

    def _find_email_input(self):
        """
        Mencari input field email/username dengan beberapa strategi selector.
        Menggunakan try/except untuk ketahanan terhadap perubahan DOM.
        """
        selectors = [
            (By.CSS_SELECTOR, "input#user_email"),
            (By.CSS_SELECTOR, "input[name='user[email]']"),
            (By.CSS_SELECTOR, "input[type='email']"),
            (By.CSS_SELECTOR, "input[autocomplete='username']"),
            (By.XPATH, "//input[contains(@placeholder, 'Email') or contains(@placeholder, 'email')]"),
            (By.XPATH, "//input[contains(@placeholder, 'Username') or contains(@placeholder, 'username')]"),
            (By.XPATH, "//label[contains(text(), 'Email') or contains(text(), 'Username')]/following::input[1]"),
        ]

        for by, selector in selectors:
            try:
                element = WebDriverWait(self.driver, 5).until(
                    EC.presence_of_element_located((by, selector))
                )
                if element.is_displayed():
                    return element
            except Exception:
                continue

        # Fallback: cari semua input text dan ambil yang pertama terlihat
        try:
            inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[type='text'], input[type='email'], input:not([type])")
            for inp in inputs:
                if inp.is_displayed():
                    return inp
        except Exception:
            pass

        self.fail("Tidak dapat menemukan input field email/username pada halaman login")

    def _find_password_input(self):
        """
        Mencari input field password dengan beberapa strategi selector.
        """
        selectors = [
            (By.CSS_SELECTOR, "input#user_password"),
            (By.CSS_SELECTOR, "input[name='user[password]']"),
            (By.CSS_SELECTOR, "input[type='password']"),
            (By.XPATH, "//input[contains(@placeholder, 'Password') or contains(@placeholder, 'password')]"),
            (By.XPATH, "//label[contains(text(), 'Password') or contains(text(), 'password')]/following::input[1]"),
        ]

        for by, selector in selectors:
            try:
                element = WebDriverWait(self.driver, 5).until(
                    EC.presence_of_element_located((by, selector))
                )
                if element.is_displayed():
                    return element
            except Exception:
                continue

        self.fail("Tidak dapat menemukan input field password pada halaman login")

    def _find_and_click_submit(self):
        """
        Mencari dan mengklik tombol submit login.
        """
        selectors = [
            (By.CSS_SELECTOR, "input[type='submit']"),
            (By.CSS_SELECTOR, "button[type='submit']"),
            (By.CSS_SELECTOR, "input[name='commit']"),
            (By.XPATH, "//button[contains(text(), 'Login') or contains(text(), 'Log in')]"),
            (By.XPATH, "//input[@value='Login' or @value='Log in']"),
            (By.XPATH, "//button[contains(@class, 'login') or contains(@class, 'submit')]"),
        ]

        for by, selector in selectors:
            try:
                element = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((by, selector))
                )
                if element.is_displayed():
                    element.click()
                    return True
            except Exception:
                continue

        # Fallback: tekan ENTER pada password field
        try:
            pwd = self.driver.find_element(By.CSS_SELECTOR, "input[type='password']")
            pwd.send_keys(Keys.RETURN)
            return True
        except Exception:
            pass

        self.fail("Tidak dapat menemukan tombol submit pada halaman login")

    def _perform_login(self, email, password):
        """
        Helper method untuk melakukan percobaan login.
        Digunakan oleh semua test case negatif untuk menghindari duplikasi kode.
        
        Args:
            email (str): Email/username yang akan dimasukkan
            password (str): Password yang akan dimasukkan
        """
        # Navigasi ke halaman login
        self.driver.get(config.LOGIN_URL)

        # Tunggu halaman login selesai dimuat
        WebDriverWait(self.driver, config.IMPLICIT_WAIT).until(
            lambda d: d.execute_script("return document.readyState") in ("complete", "interactive")
        )
        time.sleep(2)  # Tunggu React render selesai

        # Masukkan email/username (jika tidak kosong)
        email_input = self._find_email_input()
        email_input.clear()
        if email:
            email_input.send_keys(email)

        # Masukkan password (jika tidak kosong)
        password_input = self._find_password_input()
        password_input.clear()
        if password:
            password_input.send_keys(password)

        # Klik tombol submit
        self._find_and_click_submit()

        # Tunggu respons dari server
        time.sleep(2)

    def _check_still_on_login_page(self):
        """
        Verifikasi bahwa user masih berada di halaman login.
        Mengembalikan True jika masih di halaman login.
        """
        current_url = self.driver.current_url
        return 'login' in current_url.lower() or 'join' in current_url.lower()

    def _check_error_message_visible(self):
        """
        Memeriksa apakah pesan error ditampilkan di halaman.
        Unsplash menampilkan flash message atau inline error saat login gagal.
        """
        error_selectors = [
            # Flash message / alert
            (By.CSS_SELECTOR, ".flash-message"),
            (By.CSS_SELECTOR, ".alert"),
            (By.CSS_SELECTOR, ".alert-danger"),
            (By.CSS_SELECTOR, ".alert-error"),
            (By.CSS_SELECTOR, ".error-message"),
            (By.CSS_SELECTOR, "[role='alert']"),
            # Inline form errors
            (By.CSS_SELECTOR, ".field_with_errors"),
            (By.CSS_SELECTOR, ".form-error"),
            (By.CSS_SELECTOR, ".invalid-feedback"),
            # Generic error text
            (By.XPATH, "//*[contains(@class, 'error') or contains(@class, 'Error')]"),
            (By.XPATH, "//*[contains(@class, 'flash') or contains(@class, 'Flash')]"),
            (By.XPATH, "//*[contains(text(), 'Invalid') or contains(text(), 'invalid')]"),
            (By.XPATH, "//*[contains(text(), 'incorrect') or contains(text(), 'Incorrect')]"),
            (By.XPATH, "//*[contains(text(), 'wrong') or contains(text(), 'Wrong')]"),
        ]

        for by, selector in error_selectors:
            try:
                elements = self.driver.find_elements(by, selector)
                for elem in elements:
                    if elem.is_displayed():
                        print(f"Pesan error ditemukan: '{elem.text}' (selector: {selector})")
                        return True
            except Exception:
                continue

        return False

    def test_tc17_login_wrong_password(self):
        """
        TC17: Verifikasi login gagal ketika password salah.
        
        Langkah:
        1. Navigasi ke halaman login
        2. Masukkan username valid dengan password yang salah
        3. Klik tombol login
        4. Verifikasi tetap di halaman login atau pesan error muncul
        
        Expected: Login gagal, tetap di halaman login, pesan error ditampilkan.
        """
        try:
            self._perform_login(config.VALID_USERNAME, config.INVALID_PASSWORD)

            # Verifikasi: masih di halaman login ATAU pesan error muncul
            still_on_login = self._check_still_on_login_page()
            error_visible = self._check_error_message_visible()

            self.assertTrue(
                still_on_login or error_visible,
                f"Seharusnya login gagal dengan password salah. "
                f"URL saat ini: {self.driver.current_url}, "
                f"Error visible: {error_visible}"
            )

            if still_on_login:
                print("PASS: User masih berada di halaman login setelah memasukkan password salah")
            if error_visible:
                print("PASS: Pesan error ditampilkan untuk password salah")

        finally:
            self._take_screenshot('TC17_wrong_password')

    def test_tc18_login_unregistered_email(self):
        """
        TC18: Verifikasi login gagal dengan email yang tidak terdaftar.
        
        Langkah:
        1. Navigasi ke halaman login
        2. Masukkan email yang tidak terdaftar dengan password sembarang
        3. Klik tombol login
        4. Verifikasi tetap di halaman login atau pesan error muncul
        
        Expected: Login gagal, tetap di halaman login, pesan error ditampilkan.
        """
        try:
            self._perform_login(config.INVALID_EMAIL, config.INVALID_PASSWORD)

            # Verifikasi: masih di halaman login ATAU pesan error muncul
            still_on_login = self._check_still_on_login_page()
            error_visible = self._check_error_message_visible()

            self.assertTrue(
                still_on_login or error_visible,
                f"Seharusnya login gagal dengan email tidak terdaftar. "
                f"URL saat ini: {self.driver.current_url}, "
                f"Error visible: {error_visible}"
            )

            if still_on_login:
                print("PASS: User masih berada di halaman login setelah memasukkan email tidak terdaftar")
            if error_visible:
                print("PASS: Pesan error ditampilkan untuk email tidak terdaftar")

        finally:
            self._take_screenshot('TC18_unregistered_email')

    def test_tc19_login_empty_email(self):
        """
        TC19: Verifikasi login gagal ketika field email dikosongkan.
        
        Langkah:
        1. Navigasi ke halaman login
        2. Biarkan field email kosong, masukkan password
        3. Klik tombol login
        4. Verifikasi tetap di halaman login (validasi form mencegah pengiriman)
        
        Expected: Form tidak terkirim, tetap di halaman login.
        """
        try:
            self._perform_login('', config.VALID_PASSWORD)

            # Verifikasi: masih di halaman login (validasi HTML5 atau server-side)
            still_on_login = self._check_still_on_login_page()

            self.assertTrue(
                still_on_login,
                f"Seharusnya tetap di halaman login saat email kosong. "
                f"URL saat ini: {self.driver.current_url}"
            )

            print("PASS: User masih berada di halaman login setelah submit dengan email kosong")

        finally:
            self._take_screenshot('TC19_empty_email')

    def test_tc20_login_empty_password(self):
        """
        TC20: Verifikasi login gagal ketika field password dikosongkan.
        
        Langkah:
        1. Navigasi ke halaman login
        2. Masukkan email/username valid, biarkan password kosong
        3. Klik tombol login
        4. Verifikasi tetap di halaman login
        
        Expected: Form tidak terkirim, tetap di halaman login.
        """
        try:
            self._perform_login(config.VALID_USERNAME, '')

            # Verifikasi: masih di halaman login
            still_on_login = self._check_still_on_login_page()

            self.assertTrue(
                still_on_login,
                f"Seharusnya tetap di halaman login saat password kosong. "
                f"URL saat ini: {self.driver.current_url}"
            )

            print("PASS: User masih berada di halaman login setelah submit dengan password kosong")

        finally:
            self._take_screenshot('TC20_empty_password')

    def test_tc21_login_invalid_email_format(self):
        """
        TC21: Verifikasi login gagal dengan format email yang tidak valid.
        
        Langkah:
        1. Navigasi ke halaman login
        2. Masukkan string yang bukan format email valid
        3. Masukkan password
        4. Klik tombol login
        5. Verifikasi tetap di halaman login atau validasi error muncul
        
        Expected: Form tidak terkirim atau error validasi ditampilkan.
        """
        try:
            self._perform_login(config.INVALID_EMAIL_FORMAT, config.VALID_PASSWORD)

            # Verifikasi: masih di halaman login ATAU error validasi muncul
            still_on_login = self._check_still_on_login_page()
            error_visible = self._check_error_message_visible()

            # Cek juga validasi HTML5 pada input field
            html5_validation = False
            try:
                email_input = self.driver.find_element(By.CSS_SELECTOR, "input[type='email']")
                # Jika input type='email', browser akan menolak format tidak valid
                validation_message = self.driver.execute_script(
                    "return arguments[0].validationMessage;", email_input
                )
                if validation_message:
                    html5_validation = True
                    print(f"Validasi HTML5 aktif: {validation_message}")
            except Exception:
                pass

            self.assertTrue(
                still_on_login or error_visible or html5_validation,
                f"Seharusnya login gagal dengan format email tidak valid. "
                f"URL saat ini: {self.driver.current_url}, "
                f"Error visible: {error_visible}, "
                f"HTML5 validation: {html5_validation}"
            )

            if still_on_login:
                print("PASS: User masih berada di halaman login setelah submit dengan format email tidak valid")
            if error_visible:
                print("PASS: Pesan error validasi ditampilkan untuk format email tidak valid")

        finally:
            self._take_screenshot('TC21_invalid_email_format')


if __name__ == "__main__":
    unittest.main()
