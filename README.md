# Türk Mutfağı Veri Seti - Veri İşleme Boru Hattı (Pipeline)

Bu dizin, Türk mutfağına ait yemek tariflerinin toplanmasından, temizlenmesine ve nihayetinde yapay zeka (LLM) eğitiminde kullanılmak üzere "CoT (Chain of Thought - Akıl Yürütme)" düşünce zincirlerinin eklenmesine kadar olan veri hazırlama aşamalarını içerir. 

Kodlar tamamen açık kaynak ve temiz bir biçimde (API key'lerden ve sistem bağımlılıklarından arındırılmış) düzenlenmiştir.

## Kullanılan Araçlar (Tools & Libraries)

- **Python 3.8+**
- **Veri Toplama (Web Scraping):** `requests`, `BeautifulSoup` (bs4)
- **Veri Temizleme:** `re`, `json`
- **Dil Modeli API Entegrasyonu:** `requests`, `concurrent.futures` (hızlı ve paralel işlem için)

## Dosyalar ve İşlevleri

### 1. `1_scraper.py`
Bu script, belirlenen hedeflerden (kulturportali.gov.tr ve yemek.com gibi) ham yemek tariflerini çeker.
- Tarifin ismi, yöresi, kategorisi, malzemeleri ve yapılış adımlarını yapılandırılmamış HTML içeriklerinden kazıyarak yapılandırılmış (JSON) formata dönüştürür.
- **Çıktı:** `data/raw_dataset.json`

### 2. `2_cleaner.py`
Bu script, ham verilerdeki gürültüyü temizler ve eğitim (fine-tuning) için veriyi uygun standart bir hale getirir.
- Malzeme listelerindeki gereksiz kelimeleri ("su bardağı", "gram", "bir tutam" vb.) ayıklar.
- Eksik içerik ihtiva eden cümleleri Regex kuralları ile yakalayarak veri setinden çıkarır.
- Tekrarlayan verileri (Duplicates) tespit edip siler.
- **Çıktı:** `data/cleaned_dataset.json`

### 3. `3_add_thinking.py`
Temizlenmiş verilerin yapay zeka modeline öğretilmesi için "düşünce zinciri (Reasoning/Thinking)" ekler. 
- Modele (örneğin GPT-4o, Gemini vb.) sistem promptları göndererek asistanın cevabı oluşturmadan önceki iç sesini üretmesini sağlar.
- Modelin "yapay zeka", "veri tabanı", "eğitim seti" gibi istenmeyen kelimeleri kullanmasını engellemek için **Banned Patterns** filtresi içerir.
- Güvenlik sebebiyle API keyleri `os.getenv()` fonksiyonu kullanılarak ortam değişkenleri (Environment Variables) üzerinden okunacak şekilde ayarlanmıştır.
- **Çıktı:** `data/dataset_with_thinking.jsonl` (Chat formatına uyarlanmış LLM verisi)

## Nasıl Çalıştırılır?

Gerekli paketleri kurun:
```bash
pip install requests beautifulsoup4
```

Sırasıyla scriptleri çalıştırın:
```bash
python 1_scraper.py
python 2_cleaner.py

# 3. adımı çalıştırmadan önce kendi API bilgilerinizi ortama ekleyin
export LLM_API_KEY="api-key-buraya"
python 3_add_thinking.py
```
