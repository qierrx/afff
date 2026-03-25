"""
config.py — Affiliate Bot Ayarları
Tüm niş tanımları, sabitler ve ortam değişkeni yükleyici burada.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── Telegram ──────────────────────────────────────────────────────────────────
TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")

# ── Video Kaynakları ──────────────────────────────────────────────────────────
YOUTUBE_API_KEY: str = os.getenv("YOUTUBE_API_KEY", "")
RAPIDAPI_KEY: str = os.getenv("RAPIDAPI_KEY", "")

# ── AI Ürün Çıkarıcı ─────────────────────────────────────────────────────────
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

# ── Amazon PA-API ─────────────────────────────────────────────────────────────
AMAZON_ACCESS_KEY: str = os.getenv("AMAZON_ACCESS_KEY", "")
AMAZON_SECRET_KEY: str = os.getenv("AMAZON_SECRET_KEY", "")
AMAZON_ASSOCIATE_TAG: str = os.getenv("AMAZON_ASSOCIATE_TAG", "your-tag-20")
AMAZON_REGION: str = "eu-west-1"
AMAZON_MARKETPLACE: str = "www.amazon.com.tr"

# ── Varsayılan Ayarlar ────────────────────────────────────────────────────────
DEFAULT_NICHE: str = os.getenv("DEFAULT_NICHE", "viral")

# ── Niş Tanımları ─────────────────────────────────────────────────────────────
# Her niş: (Görüntü Adı, YouTube/TikTok arama sorgusu, emoji)
NICHES: dict = {
    "viral": {
        "label": "🔥 Viral Finds",
        "query": "viral satisfying product aesthetic finds",
        "amazon_category": "All",
    },
    "home": {
        "label": "🏠 Home & Gadgets",
        "query": "home improvement aesthetic finds satisfying",
        "amazon_category": "HomeGarden",
    },
    "kitchen": {
        "label": "🍳 Kitchen Finds",
        "query": "aesthetic kitchen gadget finds satisfying",
        "amazon_category": "Kitchen",
    },
    "beauty": {
        "label": "💄 Beauty Finds",
        "query": "aesthetic beauty product satisfying finds",
        "amazon_category": "Beauty",
    },
    "room": {
        "label": "🛋️ Room Aesthetic",
        "query": "aesthetic room decor satisfying finds",
        "amazon_category": "HomeGarden",
    },
    "pet": {
        "label": "🐾 Pet Finds",
        "query": "aesthetic pet supply satisfying finds",
        "amazon_category": "PetSupplies",
    },
    "fitness": {
        "label": "💪 Fitness Finds",
        "query": "satisfying fitness equipment aesthetic finds",
        "amazon_category": "SportingGoods",
    },
    "tech": {
        "label": "📱 Tech Finds",
        "query": "aesthetic tech gadget satisfying finds",
        "amazon_category": "Electronics",
    },
}

# ── Doğrulama ─────────────────────────────────────────────────────────────────
def validate_config() -> list[str]:
    """Eksik zorunlu/önerilen anahtarları listeler."""
    warnings = []
    if not TELEGRAM_BOT_TOKEN:
        warnings.append("❌ TELEGRAM_BOT_TOKEN eksik — bot başlatılamaz!")
    if not YOUTUBE_API_KEY and not RAPIDAPI_KEY:
        warnings.append("⚠️  YOUTUBE_API_KEY veya RAPIDAPI_KEY olmadan video bulunamaz.")
    if not AMAZON_ASSOCIATE_TAG or AMAZON_ASSOCIATE_TAG == "your-tag-20":
        warnings.append("⚠️  AMAZON_ASSOCIATE_TAG ayarlanmamış — affiliate link çalışmaz.")
    return warnings
