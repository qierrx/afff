"""
ai_extractor.py — Video başlığından ürün adı çıkarır.

Önce OpenAI GPT-4o-mini kullanır (hızlı + ucuz).
OpenAI yoksa regex + kelime temizleme ile çalışır.
"""

import re
import logging
from config import OPENAI_API_KEY

logger = logging.getLogger(__name__)


# ── OpenAI bağlantısı ─────────────────────────────────────────────────────────
_openai_client = None
if OPENAI_API_KEY:
    try:
        from openai import OpenAI
        _openai_client = OpenAI(api_key=OPENAI_API_KEY)
        logger.info("OpenAI client initialized.")
    except ImportError:
        logger.warning("openai package not installed, using regex fallback.")


# ── Temizlenecek / Çıkarılacak Kelimeler ─────────────────────────────────────
_NOISE_WORDS = {
    "finds", "find", "amazon", "this", "the", "a", "an", "is", "for",
    "viral", "trending", "gadget", "gadgets", "product", "products",
    "must", "have", "i", "you", "my", "your", "get", "buy", "shop",
    "cool", "amazing", "best", "top", "new", "try", "tried", "got",
    "literally", "omg", "wow", "obsessed", "love", "need", "using",
    "kitchen", "home", "beauty", "room", "pet", "fitness", "tech",
    "check", "out", "link", "bio", "shorts", "tiktok", "reel",
    "review", "unboxing", "inceleme", "test", "testing", "video"
}

_HASHTAG_RE = re.compile(r"#\w+")
_EMOJI_RE = re.compile(
    "["
    "\U0001F600-\U0001F64F"
    "\U0001F300-\U0001F5FF"
    "\U0001F680-\U0001F6FF"
    "\U0001F1E0-\U0001F1FF"
    "\U00002700-\U000027BF"
    "\U0001F900-\U0001F9FF"
    "]+",
    flags=re.UNICODE,
)


def extract_product_name(title: str, description: str = "") -> str:
    """
    Ürün adını video başlığından çıkarır.

    Args:
        title: Video başlığı
        description: Video açıklaması (opsiyonel)

    Returns:
        Temizlenmiş ürün adı (örn. "Portable Mini Blender")
    """
    combined = f"{title} {description}".strip()

    if _openai_client:
        return _extract_with_openai(combined)
    else:
        return _extract_with_regex(title)


def _extract_with_openai(text: str) -> str:
    """GPT-4o-mini ile ürün adı çıkarır."""
    try:
        # Metni kısalt (token tasarrufu)
        truncated = text[:500]

        response = _openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert at identifying physical products for Amazon search queries based on TikTok captions. "
                        "The video is an 'aesthetic' or 'satisfying' product showcase, NOT a vlog or unboxing. "
                        "Read the social media video title/description/hashtags and figure out the SINGLE MAIN physical product being showcased. "
                        "Return ONLY the clean Amazon search term for that product (1 to 4 words max). "
                        "DO NOT include words like: 'aesthetic', 'satisfying', 'tiktok', 'finds', 'must haves', 'gadget', 'link', 'amazon', 'home', 'decor'. "
                        "DO NOT include punctuation or emojis. DO NOT output sentences. "
                        "Example Input: 'literally so satisfying 😍 link in bio #kitchenhacks #garlicpress' -> Example Output: 'garlic press'. "
                        "Example Input: 'aesthetic room update with this sunset lamp' -> Example Output: 'sunset lamp'."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Extract ONLY the precise Amazon search term for the showcased product here: {truncated}",
                },
            ],
            max_tokens=30,
            temperature=0.1,
        )
        result = response.choices[0].message.content.strip().strip('"').strip("'")
        logger.info(f"OpenAI extracted: '{result}' from '{text[:80]}...'")
        return result if result else _extract_with_regex(text)

    except Exception as e:
        logger.warning(f"OpenAI extraction failed: {e}. Using regex fallback.")
        return _extract_with_regex(text)


def _extract_with_regex(title: str) -> str:
    """Regex ile ürün adı çıkarır (API'siz fallback)."""
    # Emoji ve hashtag temizle
    clean = _EMOJI_RE.sub(" ", title)
    clean = _HASHTAG_RE.sub(" ", clean)

    # Özel karakterleri temizle
    clean = re.sub(r"[^\w\s]", " ", clean)

    # Kelimeleri filtrele
    words = []
    for word in clean.split():
        if (
            len(word) > 2
            and word.lower() not in _NOISE_WORDS
            and not word.isdigit()
        ):
            words.append(word)

    if not words:
        return "trending gadget"

    # İlk 3-4 anlamlı kelimeyi al
    product_name = " ".join(words[:4])
    logger.info(f"Regex extracted: '{product_name}' from '{title}'")
    return product_name
