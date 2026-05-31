# ============================================================
# Konfigurasi untuk Automation Test Unsplash
# ============================================================

# URL Utama
BASE_URL = "https://unsplash.com"
LOGIN_URL = "https://unsplash.com/login"
COLLECTIONS_URL = "https://unsplash.com/collections"
EXPLORE_URL = "https://unsplash.com/explore"

# URL Topik
TOPIC_WALLPAPERS_URL = "https://unsplash.com/t/wallpapers"
TOPIC_NATURE_URL = "https://unsplash.com/t/nature"

# URL Search
SEARCH_URL_TEMPLATE = "https://unsplash.com/s/photos/{keyword}"

# URL yang tidak ada (untuk test 404)
NOT_FOUND_URL = "https://unsplash.com/photos/this-photo-does-not-exist-xyz123"

# Kredensial Login (Valid)
VALID_USERNAME = "@anis_05"
VALID_PASSWORD = "UNibnuSPLASHanis0508"

# Kredensial Login (Invalid - untuk test negatif)
INVALID_PASSWORD = "passwordsalah123"
INVALID_EMAIL = "tidakterdaftar@email.com"
INVALID_EMAIL_FORMAT = "bukan-email-valid"

# Pengaturan Browser
IMPLICIT_WAIT = 10       # detik
PAGE_LOAD_TIMEOUT = 30   # detik

# Folder Screenshot
SCREENSHOT_DIR = "screenshots"
