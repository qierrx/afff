"""
bot.py — Affiliate Marketing Telegram Botu

Kullanım:
    python bot.py

Akış:
    /start → Ana Menü
    ├── 🔍 Ürün Bul  → pipeline (video + amazon affiliate link)
    ├── ⚙️ Niş Seç   → 8 niş arasından seçim
    └── ℹ️ Hakkında
"""

import logging
import asyncio
import sys
import io
import html
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)
from telegram.constants import ParseMode

import config
from config import NICHES, TELEGRAM_BOT_TOKEN, validate_config
from video_finder import find_product_video
from ai_extractor import extract_product_name
from amazon_finder import find_amazon_product
from keep_alive import keep_alive

# ── Loglama ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
#  YARDIMCI: Klavye oluşturucular
# ─────────────────────────────────────────────────────────────────────────────

def _main_menu_keyboard(current_niche: str) -> InlineKeyboardMarkup:
    niche_label = NICHES.get(current_niche, NICHES["viral"])["label"]
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔍 Ürün Bul", callback_data="find_product")],
        [
            InlineKeyboardButton("⚙️ Niş Değiştir", callback_data="show_niches"),
            InlineKeyboardButton("ℹ️ Hakkında", callback_data="about"),
        ],
        [InlineKeyboardButton(f"Aktif Niş: {niche_label}", callback_data="noop")],
    ])


def _niche_keyboard() -> InlineKeyboardMarkup:
    buttons = []
    for key, data in NICHES.items():
        buttons.append([InlineKeyboardButton(data["label"], callback_data=f"niche_{key}")])
    buttons.append([InlineKeyboardButton("« Geri", callback_data="main_menu")])
    return InlineKeyboardMarkup(buttons)


def _get_user_niche(context: ContextTypes.DEFAULT_TYPE) -> str:
    """Kullanıcının seçili nişini döner, varsayılan: config."""
    return context.user_data.get("niche", config.DEFAULT_NICHE)


# ─────────────────────────────────────────────────────────────────────────────
#  ANA MENÜ
# ─────────────────────────────────────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """'/start' komutu — Ana menüyü gösterir."""
    niche = _get_user_niche(context)
    text = (
        "👋 <b>Affiliate Otomasyon Botuna Hoş Geldin!</b>\n\n"
        "Bu bot senin için;\n"
        "• 📹 Ürün tanıtım videosu bulur\n"
        "• 🛒 Amazon affiliate linki oluşturur\n"
        "• 💰 Her düğmeye basışta yeni ürün getirir\n\n"
        "Bir niş seç ve <b>🔍 Ürün Bul</b> butonuna bas!"
    )
    await update.message.reply_text(
        text,
        reply_markup=_main_menu_keyboard(niche),
        parse_mode=ParseMode.HTML,
    )


# ─────────────────────────────────────────────────────────────────────────────
#  CALLBACK HANDLER
# ─────────────────────────────────────────────────────────────────────────────

async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Tüm inline buton tıklamalarını yönetir."""
    query = update.callback_query
    await query.answer()
    data = query.data

    # ── Noop (sadece bilgi butonu) ─────────────────────────────────────────
    if data == "noop":
        return

    # ── Ana Menü ───────────────────────────────────────────────────────────
    elif data == "main_menu":
        niche = _get_user_niche(context)
        await query.edit_message_text(
            "🏠 <b>Ana Menü</b>\n\nAşağıdan işlemini seç:",
            reply_markup=_main_menu_keyboard(niche),
            parse_mode=ParseMode.HTML,
        )

    # ── Niş Seçimi ─────────────────────────────────────────────────────────
    elif data == "show_niches":
        await query.edit_message_text(
            "⚙️ <b>Niş Seç</b>\n\nHangi kategoride ürün aramak istersin?",
            reply_markup=_niche_keyboard(),
            parse_mode=ParseMode.HTML,
        )

    elif data.startswith("niche_"):
        niche_key = data.replace("niche_", "")
        if niche_key in NICHES:
            context.user_data["niche"] = niche_key
            label = NICHES[niche_key]["label"]
            await query.edit_message_text(
                f"✅ Niş değiştirildi: <b>{html.escape(label)}</b>\n\n"
                "🔍 Ürün Bul butonuna basarak başlayabilirsin!",
                reply_markup=_main_menu_keyboard(niche_key),
                parse_mode=ParseMode.HTML,
            )

    # ── Hakkında ───────────────────────────────────────────────────────────
    elif data == "about":
        await query.edit_message_text(
            "ℹ️ <b>Hakkında</b>\n\n"
            "Bu bot affiliate marketing otomasyonu için geliştirilmiştir.\n\n"
            "🔄 <b>Nasıl Çalışır:</b>\n"
            "1. Seçili nişte YouTube/TikTok'ta video arar\n"
            "2. Videodaki ürünü AI ile tanımlar\n"
            "3. Amazon'da aynı ürünü bulur\n"
            "4. Affiliate linki oluşturur\n\n"
            "<b>Her buton basışında yeni ürün gelir!</b> 🎯",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("« Geri", callback_data="main_menu")]
            ]),
            parse_mode=ParseMode.HTML,
        )

    # ── ANA İŞLEM: Ürün Bul ───────────────────────────────────────────────
    elif data == "find_product":
        await _run_product_pipeline(query, context)


# ─────────────────────────────────────────────────────────────────────────────
#  ÜRÜN BULMA PIPELINE
# ─────────────────────────────────────────────────────────────────────────────

async def _run_product_pipeline(
    query, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """
    Ana pipeline:
    1. Video bul → 2. Ürün adı çıkar → 3. Amazon linki oluştur → 4. Gönder
    """
    niche_key = _get_user_niche(context)
    niche_data = NICHES.get(niche_key, NICHES["viral"])
    niche_label = niche_data["label"]
    niche_query = niche_data["query"]
    amazon_category = niche_data["amazon_category"]

    # Yükleniyor mesajı
    await query.edit_message_text(
        f"🔄 <b>{html.escape(niche_label)}</b> için ürün aranıyor...\n\n"
        "⏳ Video bulunuyor, lütfen bekle...",
        parse_mode=ParseMode.HTML,
    )

    try:
        # ── ADIM 1: Video bul ──────────────────────────────────────────────
        video = await asyncio.to_thread(find_product_video, niche_query)

        if not video or not video.get("video_url"):
            raise ValueError("Video bulunamadı.")

        await query.edit_message_text(
            f"🔄 <b>{html.escape(niche_label)}</b> için ürün aranıyor...\n\n"
            "✅ Video bulundu!\n"
            "🤖 Ürün ismi tespit ediliyor...",
            parse_mode=ParseMode.HTML,
        )

        # ── ADIM 2: Ürün adı çıkar ────────────────────────────────────────
        product_name = await asyncio.to_thread(
            extract_product_name,
            video.get("title", ""),
            video.get("description", ""),
        )

        await query.edit_message_text(
            f"🔄 <b>{html.escape(niche_label)}</b> için ürün aranıyor...\n\n"
            "✅ Video bulundu!\n"
            f"✅ Ürün tespit edildi: <b>{html.escape(product_name)}</b>\n"
            "🛒 Amazon'da aranıyor...",
            parse_mode=ParseMode.HTML,
        )

        # ── ADIM 3: Amazon affiliate link ─────────────────────────────────
        amazon = await asyncio.to_thread(
            find_amazon_product, product_name, amazon_category
        )

        # ── ADIM 4: Sonucu Gönder ─────────────────────────────────────────
        platform_emoji = "📱" if video["platform"] == "tiktok" else "▶️"
        platform_name = "TikTok" if video["platform"] == "tiktok" else "YouTube"

        result_text = (
            f"🎯 <b>Ürün Bulundu!</b>\n"
            f"{'─' * 28}\n\n"
            f"🏷️ <b>Ürün:</b> {html.escape(amazon['title'])}\n"
            f"📂 <b>Niş:</b> {html.escape(niche_label)}\n"
            f"💲 <b>Fiyat:</b> {html.escape(amazon.get('price', 'Kontrol et'))}\n\n"
            f"{platform_emoji} <b>{platform_name} Videosu:</b>\n"
            f"{html.escape(video['video_url'])}\n\n"
            f"🛒 <b>Amazon Affiliate Linki:</b>\n"
            f"{html.escape(amazon['affiliate_url'])}\n\n"
            f"💡 <i>Bu linki paylaşırsan, 24 saat içindeki alışverişten komisyon kazanırsın!</i>"
        )

        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🔍 Başka Ürün Bul", callback_data="find_product")],
            [
                InlineKeyboardButton("⚙️ Niş Değiştir", callback_data="show_niches"),
                InlineKeyboardButton("🏠 Ana Menü", callback_data="main_menu"),
            ],
        ])

        await query.edit_message_text(
            result_text,
            reply_markup=keyboard,
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=False,
        )

    except Exception as e:
        logger.error(f"Pipeline error: {e}")
        error_keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🔄 Tekrar Dene", callback_data="find_product")],
            [InlineKeyboardButton("🏠 Ana Menü", callback_data="main_menu")],
        ])
        await query.edit_message_text(
            "❌ <b>Bir hata oluştu.</b>\n\n"
            f"Hata: <code>{html.escape(str(e)[:100])}</code>\n\n"
            "<code>.env</code> dosyasındaki API anahtarlarını kontrol et ve tekrar dene.",
            reply_markup=error_keyboard,
            parse_mode=ParseMode.HTML,
        )


# ─────────────────────────────────────────────────────────────────────────────
#  BOT BAŞLATICI
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    """Botu başlatır."""
    # Windows konsolu için UTF-8 zorlaması
    if sys.stdout.encoding.lower() != 'utf-8':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

    # Konfigürasyon doğrulaması
    warnings = validate_config()
    if warnings:
        print("\n" + "=" * 50)
        print("⚠️  Konfigürasyon Uyarıları:")
        for w in warnings:
            print(f"  {w}")
        print("=" * 50 + "\n")

    if not TELEGRAM_BOT_TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN eksik! .env dosyasını kontrol et.")
        return

    print("🚀 Affiliate Bot başlatılıyor...")

    app = (
        Application.builder()
        .token(TELEGRAM_BOT_TOKEN)
        .build()
    )

    # Handler'ları kaydet
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(callback_handler))

    print("✅ Bot başarıyla başlatıldı!")
    print("📱 Telegram'da botunu bulup /start yaz.")
    print("🛑 Durdurmak için CTRL+C\n")

    # Botu çalıştır (polling modu)
    keep_alive()  # Sahte web sitemizi başlatır
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
