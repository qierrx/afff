# 🤖 Affiliate Marketing Otomasyon Botu

Telegram üzerinden tek tuşla ürün videosu + Amazon affiliate linki bulan otomasyon sistemi.

---

## 📋 Özellikler

- 🔍 YouTube/TikTok'tan otomatik ürün tanıtım videosu bulur
- 🤖 AI ile videodaki ürünü tanımlar
- 🛒 Amazon'da aynı ürünü arayıp affiliate linki oluşturur
- 🎯 8 farklı niş kategorisi (Home, Kitchen, Beauty, Tech, vs.)
- 📱 Telegram'dan kolay yönetim

---

## 🚀 Kurulum (Adım Adım)

### 1. Python Kurulumu
Python 3.11 veya üstü gerekli.  
İndir: https://www.python.org/downloads/

Kurulumdan sonra terminalde test et:
```bash
python --version
```

### 2. Bot Klasörüne Git
```bash
cd C:\Users\kullanıcı\Desktop\affiliate
```

### 3. Bağımlılıkları Kur
```bash
pip install -r requirements.txt
```

### 4. `.env` Dosyasını Oluştur
```bash
copy .env.example .env
```
Ardından `.env` dosyasını bir metin editörüyle aç ve API anahtarlarını doldur.

---

## 🔑 API Anahtarları Nasıl Alınır

### [ZORUNLU] Telegram Bot Token

1. Telegram'da **@BotFather**'ı bul ve yaz: `/newbot`
2. Bot adını gir (örn. `HarikaBotum`)
3. Bot kullanıcı adını gir (örn. `harika_affiliate_bot`)
4. BotFather sana şu formatta bir token verecek:  
   `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`
5. Bu tokeni `.env` dosyasındaki `TELEGRAM_BOT_TOKEN=` satırına yapıştır.

---

### [ÖNERİLEN] YouTube Data API v3 — ÜCRETSİZ

1. https://console.cloud.google.com adresine git
2. Google hesabınla giriş yap
3. Yeni proje oluştur: **"Affiliate Bot"**
4. Sol menüden **APIs & Services > Library** seç
5. **"YouTube Data API v3"** ara ve **Enable** tıkla
6. **APIs & Services > Credentials** > **Create Credentials** > **API Key**
7. Oluşturulan anahtarı `.env` içindeki `YOUTUBE_API_KEY=` satırına yapıştır.

**Limit:** Günde 10.000 istek — günlük yüzlerce arama için fazlasıyla yeterli.

---

### [ÖNERİLEN] RapidAPI Key — TikTok Araması

1. https://rapidapi.com adresine git ve hesap oluştur
2. Arama kutusuna **"TikTok Scraper"** yaz
3. **TikTok Scraper7** API'yi seç → **Subscribe to Test** (ücretsiz plan)
4. **Apps** sekmesinden API Key'ini kopyala
5. `.env` içindeki `RAPIDAPI_KEY=` satırına yapıştır.

**Not:** YouTube API'n varsa TikTok opsiyonel. Bot YouTube'u önce dener.

---

### [İSTEĞE BAĞLI] OpenAI API — Daha İyi Ürün Tanıma

1. https://platform.openai.com adresine git
2. Hesap oluştur → **API Keys** > **Create new secret key**
3. Anahtarı `.env` içindeki `OPENAI_API_KEY=` satırına yapıştır.

**Maliyet:** GPT-4o-mini ile 1000 istek ≈ $0.02 (çok ucuz)  
**OpenAI yoksa:** Bot regex ile çalışır, fakat ürün tanıma biraz daha kaba olur.

---

### [İSTEĞE BAĞLI] Amazon Associate Hesabı

1. https://affiliate-program.amazon.com adresine git
2. Hesabınla giriş yap (ya da yeni oluştur)
3. **Hesap Ayarları** > **Kullanıcı Kimliği** bölümünde **Associate Tag**ini bul  
   (Örnek: `senadinbenimsitesi-20`)
4. `.env` içindeki `AMAZON_ASSOCIATE_TAG=` satırına yapıştır.

**PA-API için** (detaylı ürün verisi):
- Amazon Associate hesabında en az 3 satış geçmişi gerekli
- Hesabın aktife alındıktan sonra: https://affiliate-program.amazon.com/gp/advertising/api/detail/main.html
- Access Key ve Secret Key al, `.env`'ye ekle

**PA-API yoksa:** Bot otomatik olarak affiliate arama URL'si oluşturur.  
Bu da tamamen çalışır — kullanıcı o URL'den 24 saat içinde alışveriş yaparsa komisyon kazanırsın.

---

## ▶️ Botu Başlat

```bash
python bot.py
```

Çıktı şöyle görünmeli:
```
🚀 Affiliate Bot başlatılıyor...
✅ Bot başarıyla başlatıldı!
📱 Telegram'da botunu bulup /start yaz.
```

Ardından Telegram'da botunu bul ve `/start` yaz!

---

## 🤖 Bot Kullanımı

| Buton | İşlev |
|-------|-------|
| 🔍 Ürün Bul | Otomatik pipeline başlatır |
| ⚙️ Niş Değiştir | 8 niş arasından seçim yapar |
| ℹ️ Hakkında | Botun nasıl çalıştığını açıklar |

---

## 📁 Dosya Yapısı

```
C:\Users\kullanıcı\Desktop\affiliate\
├── bot.py            # Ana Telegram botu
├── config.py         # Ayarlar ve niş tanımları
├── video_finder.py   # YouTube/TikTok video bulуcу
├── ai_extractor.py   # AI ürün adı çıkarıcı
├── amazon_finder.py  # Amazon affiliate link üretici
├── .env              # API anahtarların (bunu paylaşma!)
├── .env.example      # Örnek env şablonu
└── requirements.txt  # Python bağımlılıkları
```

---

## 🔮 Gelecek Özellikler

- [ ] Instagram Reels entegrasyonu
- [ ] Otomatik sosyal medya paylaşımı
- [ ] En iyi performans gösteren ürünleri raporlama
- [ ] Çoklu hesap yönetimi
- [ ] Zamanlama ile otomatik günlük rapor

---

## ❓ Sorun Giderme

**Bot başlamıyor:**
- `TELEGRAM_BOT_TOKEN` doğru girildi mi kontrol et
- Terminalde `pip install -r requirements.txt` tekrar çalıştır

**Video bulunamıyor:**
- `YOUTUBE_API_KEY` veya `RAPIDAPI_KEY` girildi mi?
- API kotasını kontrol et (YouTube: 10k/gün)

**Amazon linki çalışmıyor:**
- `AMAZON_ASSOCIATE_TAG` doğru girildi mi?
- Linki tarayıcıda test et
