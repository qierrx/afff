"""
amazon_finder.py — Amazon ürün araması ve affiliate link üretici.

İki katmanlı yaklaşım:
  Katman 1: Amazon PA-API 5.0 (detaylı ürün verisi — hesap gerekmez)
  Katman 2: Affiliate arama URL'si (her zaman çalışır, API gerekmez)
"""

import logging
import urllib.parse
from config import (
    AMAZON_ACCESS_KEY,
    AMAZON_SECRET_KEY,
    AMAZON_ASSOCIATE_TAG,
    AMAZON_MARKETPLACE,
    AMAZON_REGION,
)

logger = logging.getLogger(__name__)

# PA-API opsiyonel import
_paapi_available = False
if AMAZON_ACCESS_KEY and AMAZON_SECRET_KEY:
    try:
        from paapi5_python_sdk.api.default_api import DefaultApi
        from paapi5_python_sdk.models.search_items_request import SearchItemsRequest
        from paapi5_python_sdk.models.search_items_resource import SearchItemsResource
        from paapi5_python_sdk.models.partner_type import PartnerType
        from paapi5_python_sdk import ApiClient, Configuration
        _paapi_available = True
        logger.info("Amazon PA-API SDK available.")
    except ImportError:
        logger.warning("paapi5-python-sdk not installed. Using URL fallback.")


def find_amazon_product(product_name: str, category: str = "All") -> dict:
    """
    Ürün adına göre Amazon'da arama yapar ve affiliate link döner.

    Args:
        product_name: Aranacak ürün adı (örn. "Portable Mini Blender")
        category:     Amazon kategorisi (örn. "Kitchen", "HomeGarden")

    Returns:
        {title, asin, affiliate_url, image_url, price, source}
    """
    logger.info(f"Searching Amazon for: '{product_name}' in '{category}'")

    # PA-API varsa kullan, yoksa URL fallback
    if _paapi_available:
        result = _search_paapi(product_name, category)
        if result:
            return result

    return _build_search_url(product_name)


# ── PA-API Katmanı ────────────────────────────────────────────────────────────

def _search_paapi(product_name: str, category: str) -> dict | None:
    """Amazon PA-API 5.0 ile ürün arar."""
    try:
        config = Configuration()
        api_client = ApiClient(
            access_key=AMAZON_ACCESS_KEY,
            secret_key=AMAZON_SECRET_KEY,
            host="webservices.amazon.com.tr",
            region=AMAZON_REGION,
        )
        api_instance = DefaultApi(api_client)

        resources = [
            SearchItemsResource.ITEMINFO_TITLE,
            SearchItemsResource.OFFERS_LISTINGS_PRICE,
            SearchItemsResource.IMAGES_PRIMARY_MEDIUM,
        ]

        request = SearchItemsRequest(
            partner_tag=AMAZON_ASSOCIATE_TAG,
            partner_type=PartnerType.ASSOCIATES,
            keywords=product_name,
            search_index=category if category != "All" else "All",
            item_count=5,
            resources=resources,
        )

        response = api_instance.search_items(request)
        items = response.search_result.items if response.search_result else []

        if not items:
            logger.warning("PA-API returned no items.")
            return None

        item = items[0]
        asin = item.asin
        title = item.item_info.title.display_value if item.item_info else product_name

        # Fiyat
        price = "N/A"
        try:
            price = item.offers.listings[0].price.display_amount
        except Exception:
            pass

        # Resim
        image_url = ""
        try:
            image_url = item.images.primary.medium.url
        except Exception:
            pass

        affiliate_url = f"https://www.amazon.com.tr/dp/{asin}?tag={AMAZON_ASSOCIATE_TAG}"

        logger.info(f"PA-API found: {title} ({asin})")
        return {
            "title": title,
            "asin": asin,
            "affiliate_url": affiliate_url,
            "image_url": image_url,
            "price": price,
            "source": "PA-API",
        }

    except Exception as e:
        logger.error(f"PA-API search failed: {e}")
        return None


# ── URL Fallback Katmanı ──────────────────────────────────────────────────────

def _build_search_url(product_name: str) -> dict:
    """
    Affiliate tag içeren Amazon arama URL'si oluşturur.
    PA-API gerekmez, her zaman çalışır.
    Kullanıcı bu linke tıklayıp 24 saat içinde alışveriş yaparsa komisyon kazanılır.
    """
    encoded = urllib.parse.quote_plus(product_name)
    affiliate_url = (
        f"https://www.amazon.com.tr/s?k={encoded}&tag={AMAZON_ASSOCIATE_TAG}"
    )

    logger.info(f"Built fallback URL for: '{product_name}'")
    return {
        "title": product_name,
        "asin": None,
        "affiliate_url": affiliate_url,
        "image_url": "",
        "price": "Amazon'da kontrol et",
        "source": "search-url",
    }
