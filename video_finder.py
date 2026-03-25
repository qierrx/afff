"""
video_finder.py — Ürün tanıtım videosu bulucu.

Öncelik sırası:
  1. YouTube Data API v3 (ÜCRETSİZ, 10.000 istek/gün)
  2. TikTok via RapidAPI (ücretli, 500 istek/ay ücretsiz)
  3. Demo modu — API yoksa örnek video döner (geliştirme için)
"""

import random
import logging
import requests
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from config import YOUTUBE_API_KEY, RAPIDAPI_KEY

logger = logging.getLogger(__name__)


# ── Demo videoları (API yokken) ───────────────────────────────────────────────
_DEMO_VIDEOS = [
    {
        "platform": "youtube",
        "video_url": "https://www.youtube.com/shorts/3b7i08TUKC4",
        "title": "Amazing Mini Portable Blender Kitchen Gadget Finds",
        "description": "This portable blender is a must have kitchen gadget! #kitchenfinds #gadgets",
        "thumbnail": "https://i.ytimg.com/vi/3b7i08TUKC4/hqdefault.jpg",
    },
    {
        "platform": "youtube",
        "video_url": "https://www.youtube.com/shorts/F8oZoO3KXPI",
        "title": "Cool LED Strip Lights Room Aesthetic Finds",
        "description": "Transform your room with these LED lights! #roomfinds #aesthetic",
        "thumbnail": "https://i.ytimg.com/vi/F8oZoO3KXPI/hqdefault.jpg",
    },
    {
        "platform": "youtube",
        "video_url": "https://www.youtube.com/shorts/vhJRl4PB-xU",
        "title": "Viral Silicone Food Stretch Lids - Home Gadget Find",
        "description": "No more plastic wrap! These silicone lids are amazing #homefinds",
        "thumbnail": "https://i.ytimg.com/vi/vhJRl4PB-xU/hqdefault.jpg",
    },
]


def find_product_video(niche_query: str) -> dict:
    """
    Belirtilen nişte bir ürün tanıtım videosu bulur.

    Args:
        niche_query: Arama sorgusu (örn. "home gadget finds")

    Returns:
        {platform, video_url, title, description, thumbnail}
    """
    logger.info(f"Searching video for: '{niche_query}'")

    # Sadece TikTok -> Demo sıralaması
    if RAPIDAPI_KEY:
        result = _search_tiktok(niche_query)
        if result:
            return result
        else:
            raise ValueError("TikTok'ta uygun/estetik video bulunamadı. Lütfen tekrar deneyin.")

    # API yoksa demo modunda rastgele bir video döner
    logger.warning("No API keys found — returning demo video.")
    return random.choice(_DEMO_VIDEOS)


# ── YouTube Arama ─────────────────────────────────────────────────────────────

def _search_youtube(query: str) -> dict | None:
    """YouTube Shorts içinde ürün videosu arar."""
    try:
        youtube = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)

        # Shorts aramak için kısa video filtresi
        request = youtube.search().list(
            part="snippet",
            q=query + " shorts",
            type="video",
            videoDuration="short",       # 4 dakikadan kısa
            videoEmbeddable="true",
            order="relevance",
            maxResults=10,
            relevanceLanguage="en",
            safeSearch="moderate",
        )
        response = request.execute()
        items = response.get("items", [])

        if not items:
            logger.warning(f"YouTube returned no results for '{query}'")
            return None

        # Rastgele bir video seç (çeşitlilik için)
        item = random.choice(items[:5])
        video_id = item["id"]["videoId"]
        snippet = item["snippet"]

        return {
            "platform": "youtube",
            "video_url": f"https://www.youtube.com/shorts/{video_id}",
            "title": snippet.get("title", ""),
            "description": snippet.get("description", ""),
            "thumbnail": snippet.get("thumbnails", {}).get("high", {}).get("url", ""),
        }

    except HttpError as e:
        logger.error(f"YouTube API error: {e}")
        return None
    except Exception as e:
        logger.error(f"YouTube search failed: {e}")
        return None


# ── TikTok Arama (RapidAPI) ───────────────────────────────────────────────────

def _search_tiktok(query: str) -> dict | None:
    """
    RapidAPI üzerindeki TikTok Scraper API ile video arar.
    API: tiktok-scraper7.p.rapidapi.com
    """
    try:
        url = "https://tiktok-scraper7.p.rapidapi.com/feed/search"
        headers = {
            "X-RapidAPI-Key": RAPIDAPI_KEY,
            "X-RapidAPI-Host": "tiktok-scraper7.p.rapidapi.com",
        }
        params = {
            "keywords": query,
            "count": "10",
            "cursor": "0",
            "region": "US",
            "publish_time": "0",
        }

        resp = requests.get(url, headers=headers, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        videos = data.get("data", {}).get("videos", [])
        if not videos:
            logger.warning("TikTok returned no videos.")
            return None

        # Derleme (compilation), "ilk 10", vlog ve kutu açılımı videolarını filtrele
        banned_words = [
            "top 10", "top 5", "compilation", "best of", "my favorite", "my top",
            "vlog", "unboxing", "review", "haul", "testing", "rating"
        ]
        filtered_videos = []
        
        for v in videos:
            desc = (v.get("title", "") + " " + v.get("desc", "")).lower()
            if not any(bw in desc for bw in banned_words):
                filtered_videos.append(v)
        
        if not filtered_videos:
            logger.warning("No aesthetic videos found without banned words. Returning None.")
            return None

        video = random.choice(filtered_videos[:5])
        desc = video.get("title", video.get("desc", ""))

        return {
            "platform": "tiktok",
            "video_url": video.get("play", video.get("download_addr", "")),
            "title": desc,
            "description": desc,
            "thumbnail": video.get("cover", ""),
        }

    except requests.RequestException as e:
        logger.error(f"TikTok API request error: {e}")
        return None
    except Exception as e:
        logger.error(f"TikTok search failed: {e}")
        return None
