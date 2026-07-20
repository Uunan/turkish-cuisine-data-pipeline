import json
import re
import os

# ---------------------------------------------------------
# 2. Aşama: Veri Temizleme ve Düzenleme (Data Cleaning)
# Amaç: Ham JSON verisini temizlemek, standartlaştırmak,
# eksik ve hatalı (tautology vs.) içerikleri silmek ve 
# eğitim için temiz bir format oluşturmak.
# ---------------------------------------------------------

INPUT_FILE = "data/raw_dataset.json"
OUTPUT_FILE = "data/cleaned_dataset.json"

ALLOWED_MEAL_TYPES = {
    "ana yemek", "çorba", "meze", "salata", "pilav", "tatlı", "hamur işi",
    "börek", "kebap", "içecek", "kahvaltılık", "zeytinyağlı", "turşu", "sos"
}

# Çok daha agresif bir 'eksik bilgi' tespit filtresi:
BAD_PATTERNS = re.compile(
    r"(bilgi|veri|detay|yapılış|aşama|süre|ölçü).{0,30}(mevcut değil|yoktur|bulunmamaktadır|bulunmuyor|yer almamaktadır|yer almıyor|verilmemiştir|sağlanmamıştır|belirtilmemiştir|bahsedilmemiştir|ulaşılamamıştır)"
    r"|(belirtilmemiştir|bahsedilmemiştir|kapsamında değildir|dair bir bilgi|kapsamında bilgi|detaylı bilgi)", 
    re.IGNORECASE
)

def map_meal_type(kat):
    if not kat: return "ana yemek"
    kat_low = kat.lower().strip()
    if "çorba" in kat_low: return "çorba"
    if "tatlı" in kat_low or "helva" in kat_low or "hoşaf" in kat_low: return "tatlı"
    if "salata" in kat_low: return "salata"
    if "pilav" in kat_low: return "pilav"
    if "börek" in kat_low: return "börek"
    if "kebap" in kat_low: return "kebap"
    if "meze" in kat_low: return "meze"
    if "içecek" in kat_low or "şerbet" in kat_low: return "içecek"
    if "zeytinyağlı" in kat_low: return "zeytinyağlı"
    if "turşu" in kat_low: return "turşu"
    if "sos" in kat_low: return "sos"
    if "hamur" in kat_low: return "hamur işi"
    if "kahvalt" in kat_low: return "kahvaltılık"
    
    for amt in ALLOWED_MEAL_TYPES:
        if amt in kat_low: return amt
    return "ana yemek"

def clean_ingredient_string(m):
    m_low = m.lower()
    stop_words = ["su bardağı", "çay kaşığı", "yemek kaşığı", "tatlı kaşığı", "gram", "gr ", " kg", "paket", "tutam", "adet", "dilim", "fincan", "demet", "diş", "yarım", "çeyrek", "bardak", "kaşık", "ölçü", "göz kararı", "alabildiği kadar", "üzeri için", "sosu için", "içi için", "hamuru için", "haşlanmış", "kıyılmış", "rendelenmiş", "ezilmiş", "kavrulmuş", "doğranmış", "ılık", "sıcak", "soğuk", "taze", "kuru", "bir tutam", "birkaç", "kg."]
    for sw in stop_words:
        m_low = m_low.replace(sw, "")
    m_low = re.sub(r'[\d\.,\(\)\-\/]', ' ', m_low)
    m_low = re.sub(r'\s+', ' ', m_low).strip()
    return m_low

def clean_text(text):
    if not isinstance(text, str):
        return ""
    text = text.strip()
    # Eğer cümlede veri yok itirafı varsa None dön
    if BAD_PATTERNS.search(text):
        return None
    return text

def process_data():
    if not os.path.exists(INPUT_FILE):
        print(f"Uyarı: {INPUT_FILE} bulunamadı.")
        return

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    cleaned_data = []
    seen_names = set()

    for item in raw_data:
        isim = item.get("isim", "").strip().title()
        
        # Basit Duplicate Kontrolü
        if isim in seen_names:
            continue
        seen_names.add(isim)

        # Kategori haritalama
        kategori_raw = item.get("kategori", "")
        meal_type = map_meal_type(kategori_raw)

        # Malzemeleri temizleme
        raw_malzemeler = item.get("malzemeler", [])
        cleaned_malzemeler = []
        for m in raw_malzemeler:
            if isinstance(m, str):
                c_m = clean_ingredient_string(m)
                if c_m and len(c_m) > 2:
                    cleaned_malzemeler.append(m.strip()) # Orijinali koruyup listeye alıyoruz
        
        # Yapılış metnini temizleme
        raw_yapilis = item.get("yapilis", [])
        cleaned_yapilis = []
        if isinstance(raw_yapilis, list):
            for y in raw_yapilis:
                c_y = clean_text(y)
                if c_y:
                    cleaned_yapilis.append(c_y)
        elif isinstance(raw_yapilis, str):
            c_y = clean_text(raw_yapilis)
            if c_y:
                cleaned_yapilis.append(c_y)

        # Eğer temizlikten sonra geçerli bir tarif kalmadıysa atla
        if not cleaned_malzemeler and not cleaned_yapilis:
            continue

        obj = {
            "isim": isim,
            "meal_type": meal_type,
            "yore": item.get("yore", ""),
            "malzemeler": cleaned_malzemeler,
            "yapilis": cleaned_yapilis,
            "kaynak": item.get("kaynak", ""),
            "url": item.get("url", "")
        }
        cleaned_data.append(obj)

    os.makedirs("data", exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(cleaned_data, f, ensure_ascii=False, indent=4)

    print(f"Temizleme tamamlandı. {len(cleaned_data)} temiz kayıt {OUTPUT_FILE} konumuna kaydedildi.")

if __name__ == "__main__":
    process_data()
