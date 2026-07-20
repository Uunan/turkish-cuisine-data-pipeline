import json
import re
import os
import requests
import time
import concurrent.futures

# ---------------------------------------------------------
# 3. Aşama: Model İle "Thinking" (Akıl Yürütme) Ekleme
# Amaç: Temizlenmiş formattaki veriyi alıp, sisteme bir 
# LLM (Large Language Model) aracılığıyla "CoT" (Chain of Thought) 
# iç ses / düşünce zinciri eklemek.
# ---------------------------------------------------------

# API Ayarları (GÜVENLİK İÇİN KEY'LERİ ÇEVRE DEĞİŞKENİNDEN ALIYORUZ)
API_KEY = os.getenv("LLM_API_KEY", "YOUR_API_KEY_HERE")
URL = os.getenv("LLM_API_URL", "https://api.openai.com/v1/chat/completions") # veya kullanılan model servisi URL'si
MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

INPUT_FILE = "data/cleaned_dataset.json"
OUTPUT_FILE = "data/dataset_with_thinking.jsonl"
BATCH_SIZE = 5

BANNED_PATTERNS = [
    r"\bbilgi dağarcığım\w*", r"\bbilgi taban\w*", r"\bbilgi kayna\w*", 
    r"\bveri kayna\w*", r"\bhafızam\w*", r"\beğitim veri\w*", r"\btarad\w*", 
    r"\byapay zeka\w*", r"\bdil modeli\w*", r"\bgpt\w*"
]
BANNED_REGEX = re.compile("|".join(BANNED_PATTERNS), re.IGNORECASE)

def find_banned_phrase(text: str):
    match = BANNED_REGEX.search(text)
    return match.group(0) if match else None

def get_thinking_for_batch(items):
    system_prompt = (
        "Sen, kullanıcı sorularına cevap vermeden önce sessizce düşünen bir insan gibi "
        "akıl yürütme (reasoning) metni yazan bir yardımcısın. Asla yapay zeka, model, "
        "veri tabanı, hafıza taraması, eğitim verisi gibi kavramlardan bahsetme. "
        "Doğrudan mantığını izleyen kısa (2-4 cümlelik) bir iç düşünce yaz."
    )

    prompt = "Aşağıdaki diyaloglar için asistanın cevabı vermeden önceki İÇ DÜŞÜNCE SÜRECİNİ JSON array olarak yaz.\n\n"
    
    for i, item in enumerate(items):
        # Basit bir soru cevap ikilisi oluşturuyoruz (Örnek amaçlıdır, asıl yapıya göre uyarlanabilir)
        soru = f"{item['isim']} tarifinin malzemeleri nelerdir?"
        cevap = f"{item['isim']} için malzemeler: " + ", ".join(item['malzemeler'])
        prompt += f"Diyalog {i+1}:\nKullanıcı: {soru}\nAsistan: {cevap}\n\n"

    prompt += f"\nSADECE {len(items)} elemanlı bir JSON dizisi (array) döndür."

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.5
    }

    try:
        # Gerçek bir API key olmadan çalıştırıldığında simüle ediyoruz (Github'a yükleneceği için)
        if API_KEY == "YOUR_API_KEY_HERE":
            print("API Key tanımlanmadı, simülasyon düşünce zinciri döndürülüyor...")
            return [f"Kullanıcı {item['isim']} yemeğinin malzemelerini soruyor. Hemen malzemeleri listelemeliyim." for item in items]
            
        response = requests.post(url=URL, headers=headers, json=payload, timeout=60)
        if response.status_code == 200:
            content = response.json()["choices"][0]["message"]["content"].strip()
            # Markdown temizliği
            if content.startswith("```json"): content = content[7:]
            if content.endswith("```"): content = content[:-3]
            thoughts = json.loads(content.strip())
            return thoughts
        else:
            print(f"API Hatası: {response.text}")
            return None
    except Exception as e:
        print(f"İstek başarısız oldu: {e}")
        return None

def process_batch(batch_items):
    thoughts = get_thinking_for_batch(batch_items)
    results = []
    
    if thoughts and len(thoughts) == len(batch_items):
        for item, thought in zip(batch_items, thoughts):
            # Yasaklı kelime kontrolü
            if find_banned_phrase(thought):
                thought = "Kullanıcının sorusunu doğrudan yanıtlayacağım."
                
            soru = f"{item['isim']} tarifinin malzemeleri nelerdir?"
            cevap = f"{item['isim']} için malzemeler: " + ", ".join(item['malzemeler'])
            
            output_data = [
                {"role": "user", "content": soru},
                {"role": "assistant", "content": cevap, "thinking": thought}
            ]
            results.append(output_data)
    return results

def chunked_iterable(iterable, size):
    for i in range(0, len(iterable), size):
        yield iterable[i:i + size]

def main():
    if not os.path.exists(INPUT_FILE):
        print(f"Uyarı: {INPUT_FILE} bulunamadı.")
        return

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"Toplam {len(data)} kayıt işlenecek.")
    
    os.makedirs("data", exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as out_f:
        # Örnek olması açısından sadece ilk 10 kaydı işleyelim
        batches = list(chunked_iterable(data[:10], BATCH_SIZE)) 
        
        for batch in batches:
            results = process_batch(batch)
            for res in results:
                out_f.write(json.dumps(res, ensure_ascii=False) + "\n")
            time.sleep(1)

    print(f"İşlem tamamlandı. Sonuçlar {OUTPUT_FILE} dosyasına kaydedildi.")

if __name__ == "__main__":
    main()
