# poster.py
import os
import json
from instagrapi import Client
from datetime import datetime
from converter import auto_convert
from config import (
    IG_USERNAME,
    IG_PASSWORD,
    DOWNLOAD_DIR,
    QUEUE_FILE,
    BASE_CAPTION,
    HASHTAGS,
)

# Make sure folders exist
os.makedirs(DOWNLOAD_DIR, exist_ok=True)
os.makedirs(os.path.dirname(QUEUE_FILE), exist_ok=True)


def load_queue():
    if not os.path.exists(QUEUE_FILE):
        return {"posted_files": []}
    with open(QUEUE_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except:
            return {"posted_files": []}


def save_queue(queue):
    with open(QUEUE_FILE, "w", encoding="utf-8") as f:
        json.dump(queue, f, indent=2)


def login():
    print("🔐 Logging into Instagram...")
    cl = Client()
    cl.login(IG_USERNAME, IG_PASSWORD)
    print("✅ Logged in.")
    return cl


def pick_next_video(queue):
    posted = set(queue.get("posted_files", []))

    # 👉 only use converted_*.mp4 as stock
    all_files = sorted(
        f for f in os.listdir(DOWNLOAD_DIR)
        if f.lower().endswith(".mp4") and f.startswith("converted_")
    )

    for f in all_files:
        if f not in posted:
            return f
    return None


def main():
    # 1️⃣ Auto convert raw videos first
    auto_convert()

    # 2️⃣ Load queue
    queue = load_queue()
    next_file = pick_next_video(queue)

    if not next_file:
        print("⚠️ No new converted_*.mp4 found in downloads/. Nothing to post.")
        return

    video_path = os.path.join(DOWNLOAD_DIR, next_file)
    caption = BASE_CAPTION + "\n\n" + HASHTAGS

    print(f"📤 About to post: {video_path}")
    print("📝 Caption:")
    print(caption)

    cl = login()

    try:
        print("🚀 Uploading reel (forced method)...")

        # using your existing video_upload style
        cl.video_upload(
            video_path,
            caption=caption,
            extra_data={
                "clips_media_type": "CLIPS",    # FORCE reel mode
                "poster_frame_index": 0,
                "source_type": "library",
                "media_type": 2,
            }
        )

        print("✅ Uploaded successfully!")

        # 3️⃣ update queue
        queue.setdefault("posted_files", []).append(next_file)
        queue["last_post_time"] = datetime.now().isoformat(timespec="seconds")
        save_queue(queue)
        print(f"🧾 Updated queue.json, marked {next_file} as posted.")

        # 4️⃣ delete from stock after successful post
        try:
            if os.path.exists(video_path):
                os.remove(video_path)
                print(f"🗑 Deleted posted file from stock: {next_file}")

            thumb_path = video_path + ".jpg"
            if os.path.exists(thumb_path):
                os.remove(thumb_path)
                print(f"🗑 Deleted generated thumbnail: {os.path.basename(thumb_path)}")
        except Exception as e:
            print("⚠️ Could not delete file(s) from stock:", e)

    except Exception as e:
        print("❌ Error while posting:", e)


if __name__ == "__main__":
    main()
