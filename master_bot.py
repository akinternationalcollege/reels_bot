# master_bot.py
import os
import time
import traceback

from config import DOWNLOAD_DIR
import yt_trending_scraper
import poster

# ⏱ how often to run in a loop (hours)
INTERVAL_HOURS = 3


def has_stock_files():
    """
    Check if there is ANY .mp4 file in downloads/.
    Raw or converted, doesn't matter – this is our 'stock'.
    """
    files = [
        f for f in os.listdir(DOWNLOAD_DIR)
        if f.lower().endswith(".mp4")
    ]
    return len(files) > 0


def run_cycle():
    print("\n" + "=" * 60)
    print("🚀 Starting bot cycle (scrape → download → convert → post → delete)")
    print("=" * 60)

    # 1) Only scrape/download if absolutely no videos in stock
    if has_stock_files():
        print("📦 Stock already in downloads/ → skipping YouTube scraping.")
    else:
        try:
            print("\n[STEP 1] No videos in stock. Running yt_trending_scraper to fetch new shorts...")
            yt_trending_scraper.main()
        except Exception as e:
            print("❌ Error in yt_trending_scraper:")
            print(e)
            traceback.print_exc()

    # 2) Convert + post + delete (poster handles this)
    try:
        print("\n[STEP 2] Running poster to post next reel...")
        poster.main()
    except Exception as e:
        print("❌ Error in poster:")
        print(e)
        traceback.print_exc()

    print("\n✅ Cycle finished.")


def main():
    while True:
        run_cycle()
        print(f"\n⏱ Sleeping for {INTERVAL_HOURS} hours before next cycle...")
        time.sleep(INTERVAL_HOURS * 60 * 60)


if __name__ == "__main__":
    main()
