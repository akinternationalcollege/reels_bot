# config.py
import os

# ===== Instagram credentials (from environment for cloud safety) =====
# Locally, if ENV is not set, it will use the default values below.

IG_USERNAME = os.getenv("IG_USERNAME", "revengers_pro2")
IG_PASSWORD = os.getenv("IG_PASSWORD", "JANMEjay1$")

# ===== Other bot settings =====

SOURCE_ACCOUNTS = [
    "totalgaming_official",
    "carryminati",
    "techno_gamerz",
]

DOWNLOAD_DIR = "downloads/"
QUEUE_FILE = "data/queue.json"

FETCH_LIMIT = 10
MIN_LIKES = 5000
POST_INTERVAL_MIN = 30  # not used in cloud yet, but fine

BASE_CAPTION = "🔥 Daily gaming reels! Follow for more.\n"
HASHTAGS = "#reels #reelsindia #gaming #viral #trending #explorepage"
