# url_downloader.py
import os
import sys
import subprocess
from config import DOWNLOAD_DIR

URL_FILE = "urls.txt"

# 🔧 SETTINGS
# 1) If yt_cookies.txt exists, we use that.
# 2) Otherwise, we can fall back to --cookies-from-browser if enabled.

COOKIES_FILE = "yt_cookies.txt"   # cookies exported from browser
USE_BROWSER_COOKIES = False       # set True ONLY if you want to retry cookies-from-browser
BROWSER_NAME = "chrome"           # chrome / edge / brave


def ensure_setup():
    """Make sure downloads folder and urls.txt exist."""
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)

    if not os.path.exists(URL_FILE):
        with open(URL_FILE, "w", encoding="utf-8") as f:
            f.write("# Put one URL per line (YouTube / Shorts / Instagram Reels)\n")
        print(f"📄 Created {URL_FILE}. Add some links inside and run again.")
        sys.exit(0)


def download_with_ytdlp(url: str):
    """Download a single video using yt-dlp into DOWNLOAD_DIR."""
    print(f"\n➡ Downloading: {url}")

    output_template = os.path.join(DOWNLOAD_DIR, "%(title).80s [%(id)s].%(ext)s")

    cmd = [
        "yt-dlp",
        "-f", "mp4",
        "--no-playlist",
        "-o", output_template,
        "--extractor-args", "youtube:player_client=android",
    ]

    # 👉 Prefer cookies file if it exists
    if os.path.exists(COOKIES_FILE):
        print(f"🍪 Using cookies file: {COOKIES_FILE}")
        cmd.extend(["--cookies", COOKIES_FILE])
    elif USE_BROWSER_COOKIES:
        print(f"🍪 Using browser cookies from: {BROWSER_NAME}")
        cmd.extend(["--cookies-from-browser", BROWSER_NAME])

    cmd.append(url)

    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            shell=False
        )
        print(result.stdout)

        if result.returncode == 0:
            print(f"✅ Finished: {url}")
        else:
            print(f"❌ Failed to download: {url} (exit code {result.returncode})")

    except FileNotFoundError:
        print("❌ ERROR: yt-dlp not found.")
        print("   Install it with:  python -m pip install yt-dlp")
    except Exception as e:
        print("❌ Unexpected error while downloading:", e)


def main():
    ensure_setup()

    with open(URL_FILE, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f.readlines()]

    urls = [line for line in lines if line and not line.startswith("#")]

    if not urls:
        print("⚠️ No URLs found in urls.txt (or they are commented out).")
        print("   Add one URL per line and run again.")
        return

    print(f"📥 Found {len(urls)} URL(s) to download.")

    for url in urls:
        download_with_ytdlp(url)

    print("\n🎉 All downloads complete.")
    print(f"   Check your videos in: {DOWNLOAD_DIR}")


if __name__ == "__main__":
    main()
