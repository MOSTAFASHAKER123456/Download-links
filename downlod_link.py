#!/usr/bin/env python3
"""
TikTok Channel Video Links Scraper
====================================
يجيب روابط كل فيديوهات قناة تيك توك

المتطلبات:
    pip install yt-dlp

الاستخدام:
    python tiktok_scraper.py
    python tiktok_scraper.py --url https://www.tiktok.com/@username
    python tiktok_scraper.py --url https://www.tiktok.com/@username --output links.txt
"""
import os
import subprocess
import sys
import json
import argparse
from datetime import datetime


def install_ytdlp():
    """تثبيت yt-dlp لو مش موجود"""
    try:
        import yt_dlp
    except ImportError:
        print("📦 جاري تثبيت yt-dlp ...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "yt-dlp"])
        print("✅ تم التثبيت بنجاح!\n")


def get_tiktok_videos(channel_url: str) -> list[dict]:
    """
    يجيب معلومات كل فيديوهات القناة

    Args:
        channel_url: رابط القناة مثلاً https://www.tiktok.com/@username

    Returns:
        list of dicts with video info
    """
    import yt_dlp

    # تنظيف الـ URL
    url = channel_url.strip().rstrip("/")
    
    # لو دخل اسم المستخدم بس بدون رابط كامل
    if not url.startswith("http"):
        username = url.lstrip("@")
        url = f"https://www.tiktok.com/@{username}"

    print(f"\n🔍 جاري جلب فيديوهات: {url}")
    print("⏳ ممكن ياخد وقت حسب عدد الفيديوهات...\n")

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": True,       # بياخد معلومات بس من غير تحميل
        "force_generic_extractor": False,
        "ignoreerrors": True,
    }

    videos = []

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            info = ydl.extract_info(url, download=False)
        except Exception as e:
            print(f"❌ خطأ: {e}")
            return []

        if not info:
            print("❌ مفيش بيانات اتجابت. تأكد من الرابط.")
            return []

        entries = info.get("entries", [])

        if not entries:
            # ممكن يكون الـ info نفسه فيديو واحد
            if info.get("webpage_url"):
                entries = [info]

        for entry in entries:
            if not entry:
                continue

            video_id = entry.get("id", "")
            title = entry.get("title", "بدون عنوان")
            webpage_url = entry.get("webpage_url") or entry.get("url", "")

            # بناء الـ URL لو مش موجود
            if video_id and not webpage_url:
                username = url.split("@")[-1].split("/")[0]
                webpage_url = f"https://www.tiktok.com/@{username}/video/{video_id}"

            if webpage_url:
                videos.append({
                    "id": video_id,
                    "title": title,
                    "url": webpage_url,
                    "upload_date": entry.get("upload_date", ""),
                    "duration": entry.get("duration", 0),
                    "view_count": entry.get("view_count", 0),
                    "like_count": entry.get("like_count", 0),
                })

    return videos


def save_links(videos: list[dict], output_file: str, format: str = "txt"):
    """حفظ الروابط فقط"""

    with open(output_file, "w", encoding="utf-8") as f:
        for video in videos:
            f.write(video["url"] + "\n")

    print(f"💾 تم الحفظ في: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="جلب روابط فيديوهات قناة TikTok",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
أمثلة:
  python tiktok_scraper.py
  python tiktok_scraper.py --url https://www.tiktok.com/@username
  python tiktok_scraper.py --url @username --output my_links.txt
  python tiktok_scraper.py --url @username --format json
  python tiktok_scraper.py --url @username --format csv
        """
    )
    parser.add_argument("--url", "-u", help="رابط قناة TikTok أو اسم المستخدم")
    parser.add_argument("--output", "-o", help="اسم ملف الحفظ (اختياري)")
    parser.add_argument(
        "--format", "-f",
        choices=["txt", "json", "csv"],
        default="txt",
        help="صيغة ملف الحفظ: txt (افتراضي)، json، csv"
    )
    parser.add_argument(
        "--print-only", "-p",
        action="store_true",
        help="اطبع الروابط على الشاشة بس من غير حفظ"
    )

    args = parser.parse_args()

    # تثبيت yt-dlp لو مش موجود
    install_ytdlp()

    print("=" * 50)
    print("   🎵 TikTok Channel Video Scraper")
    print("=" * 50)

    # لو مفيش URL في الـ arguments، اسأل المستخدم
    channel_url = args.url
    if not channel_url:
        channel_url = input("\n🔗 ادخل رابط القناة أو اسم المستخدم: ").strip()

    if not channel_url:
        print("❌ لازم تدخل رابط القناة!")
        sys.exit(1)

    # جلب الفيديوهات
    videos = get_tiktok_videos(channel_url)

    if not videos:
        print("\n⚠️ مفيش فيديوهات اتلقت.")
        print("تأكد من:")
        print("  - الرابط صح")
        print("  - القناة مش private")
        print("  - عندك اتصال بالإنترنت")
        sys.exit(1)

    print(f"\n✅ تم جلب {len(videos)} فيديو!\n")
    print("-" * 50)

    # عرض أول 10 فيديوهات في الـ terminal
    preview_count = min(10, len(videos))
    print(f"📋 أول {preview_count} روابط:")
    for i, video in enumerate(videos[:preview_count], 1):
        print(f"  {i}. {video['url']}")
        if video.get("title") and video["title"] != "بدون عنوان":
            print(f"     └─ {video['title'][:60]}")

    if len(videos) > preview_count:
        print(f"\n  ... و {len(videos) - preview_count} فيديو تاني")

    print("-" * 50)

    # حفظ أو طباعة
    if args.print_only:
        print("\n📝 كل الروابط:")
        for video in videos:
            print(video["url"])
    else:
        # تحديد اسم ملف الحفظ
        if args.output:
            output_file = args.output
        else:
            username = channel_url.strip("/").split("@")[-1].split("/")[0]
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            

            base_path = os.path.dirname(os.path.abspath(__file__))
            output_file = os.path.join(base_path, f"tiktok_{username}_{timestamp}.{args.format}")

        save_links(videos, output_file, args.format)
        print(f"\n🎉 خلصنا! {len(videos)} رابط اتحفظوا في '{output_file}'")


if __name__ == "__main__":
    main()