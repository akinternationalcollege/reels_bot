# scraper.py

from instagrapi import Client
import config
import os
import json


def load_queue():
    """Load download/posting queue from JSON file."""
    if not os.path.exists(config.QUEUE_FILE):
        return []
    try:
        with open(config.QUEUE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save_queue(queue):
    """Save queue back to JSON file."""
    folder = os.path.dirname(config.QUEUE_FILE)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(config.QUEUE_FILE, "w", encoding="utf-8") as f:
        json.dump(queue, f, ensure_ascii=False, indent=2)


def scrape_reels():
    print("🔐 Logging into Instagram...")
    cl = Client()
    cl.login(config.IG_USERNAME, config.IG_PASSWORD)
    print("✅ Logged in.")

    # Ensure folders exist
    os.makedirs(config.DOWNLOAD_DIR, exist_ok=True)
    queue = load_queue()
    already_ids = {item["id"] for item in queue}

    for username in config.SOURCE_ACCOUNTS:
        print(f"\n📥 Scraping from: {username}")
        try:
            user_id = cl.user_id_from_username(username)
        except Exception as e:
            print("  ❌ Could not find user:", e)
            continue

        try:
            medias = cl.user_medias(user_id, config.FETCH_LIMIT)
        except Exception as e:
            print("  ❌ Failed to fetch medias:", e)
            continue

        for media in medias:
            # Must have a video URL (reel/clip)
            if not getattr(media, "video_url", None):
                continue

            likes = getattr(media, "like_count", 0)
            if likes < config.MIN_LIKES:
                print(f"  ⚪ Skipping {media.pk} ({likes} likes < {config.MIN_LIKES})")
                continue

            if media.pk in already_ids:
                print(f"  ⚪ Already in queue: {media.pk}")
                continue

            filename = f"{media.pk}.mp4"
            filepath = os.path.join(config.DOWNLOAD_DIR, filename)

            if os.path.exists(filepath):
                print(f"  📁 File already exists: {filename}")
            else:
                print(f"  ⬇️ Downloading {filename} from {username} ({likes} likes)")
                try:
                    cl.video_download(media.pk, folder=config.DOWNLOAD_DIR)
                except Exception as e:
                    print("   ❌ Download failed:", e)
                    continue

            item = {
                "id": str(media.pk),
                "file": filepath,
                "source": username,
                "likes": int(likes),
                "original_caption": getattr(media, "caption_text", "") or "",
            }
            queue.append(item)
            already_ids.add(media.pk)
            save_queue(queue)
            print(f"  ✅ Added to queue: {filename}")

    print("\n🎉 Scraping done. Queue updated.")


if __name__ == "__main__":
    scrape_reels()
