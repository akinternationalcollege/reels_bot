# converter.py
import os
import subprocess
from config import DOWNLOAD_DIR

def is_instagram_ready(path):
    """Quick check — approve only .mp4 files larger than 200KB"""
    if not path.lower().endswith(".mp4"):
        return False
    if os.path.getsize(path) < 200_000:
        return False
    return True

def convert_video(input_path, output_path):
    """Convert video to Instagram-compatible format using FFmpeg."""
    cmd = [
        "ffmpeg",
        "-i", input_path,
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-c:a", "aac",
        "-b:a", "128k",
        "-movflags", "+faststart",
        output_path,
        "-y"
    ]

    try:
        print(f"🎬 Converting {input_path} → {output_path}")
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        print("✅ Conversion complete.")
        return True
    except Exception as e:
        print("❌ Conversion failed:", e)
        return False


def auto_convert():
    """Automatically converts all non-Instagram-ready videos into safe format."""
    print("\n🔍 Checking videos for conversion...")
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)

    for filename in os.listdir(DOWNLOAD_DIR):
        input_path = os.path.join(DOWNLOAD_DIR, filename)
        
        if not filename.lower().endswith(".mp4"):
            continue
        
        # Already converted?
        if filename.startswith("converted_"):
            print(f"✔ Already converted: {filename}")
            continue

        output_path = os.path.join(DOWNLOAD_DIR, f"converted_{filename}")

        print(f"➡ Processing: {filename}")
        success = convert_video(input_path, output_path)

        if success:
            os.remove(input_path)
            print(f"🗑 Deleted old file: {filename}")
        else:
            print(f"⚠ Skipped {filename} (conversion failed)")

    print("\n✨ Conversion cycle complete.\n")


if __name__ == "__main__":
    auto_convert()
