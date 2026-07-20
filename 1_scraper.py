import json
import requests
from bs4 import BeautifulSoup
import time
import random
import os

# ---------------------------------------------------------
# 1. Aşama: Web Scraping (Veri Toplama)
# Amaç: kulturportali.gov.tr ve yemek.com üzerinden yemek 
# verilerini toplayarak ham bir JSON oluşturmak.
# ---------------------------------------------------------

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
}

def scrape_kulturportali(url):
    """
    Kültür Portalı sitesinden tarif detaylarını çeker.
    Bu fonksiyon örnek amaçlıdır, HTML yapısına göre güncellenmelidir.
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Örnek seçiciler (Gerçek HTML yapısına göre ayarlanmalıdır)
        isim = soup.find("h1").text.strip() if soup.find("h1") else ""
        malzemeler_div = soup.find("div", class_="malzemeler")
        yapilis_div = soup.find("div", class_="yapilis")
        yore = soup.find("div", class_="sehir").text.strip() if soup.find("div", class_="sehir") else ""
        
        malzemeler = [li.text.strip() for li in malzemeler_div.find_all("li")] if malzemeler_div else []
        yapilis = yapilis_div.text.strip() if yapilis_div else ""
        
        return {
            "isim": isim,
            "yore": yore,
            "malzemeler": malzemeler,
            "yapilis": yapilis,
            "kaynak": "kulturportali",
            "url": url
        }
    except Exception as e:
        print(f"Hata - {url}: {e}")
        return None

def scrape_yemekcom(url):
    """
    Yemek.com sitesinden tarif detaylarını çeker.
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        
        isim = soup.find("h1", class_="recipe-title").text.strip() if soup.find("h1", class_="recipe-title") else ""
        malzemeler = [li.text.strip() for li in soup.find_all("li", class_="recipe-ingredient")]
        yapilis = [p.text.strip() for p in soup.find_all("p", class_="recipe-instruction")]
        kategori = soup.find("a", class_="recipe-category").text.strip() if soup.find("a", class_="recipe-category") else ""
        
        return {
            "isim": isim,
            "kategori": kategori,
            "malzemeler": malzemeler,
            "yapilis": yapilis,
            "kaynak": "yemek.com",
            "url": url
        }
    except Exception as e:
        print(f"Hata - {url}: {e}")
        return None

def main():
    print("Scraping işlemi başlıyor...")
    
    # Gerçek senaryoda bu URL'ler bir dosyadan veya ana sayfadan toplanır.
    urls = [
        {"url": "https://www.kulturportali.gov.tr/turkiye/afyonkarahisar/neyenir/sulu-kofte--sulu-kottu", "kaynak": "kulturportali"},
        {"url": "https://yemek.com/tarif/sulu-kofte/", "kaynak": "yemek.com"}
    ]
    
    raw_data = []
    
    for item in urls:
        print(f"İşleniyor: {item['url']}")
        if item["kaynak"] == "kulturportali":
            data = scrape_kulturportali(item["url"])
        else:
            data = scrape_yemekcom(item["url"])
            
        if data:
            raw_data.append(data)
            
        # Sunucuyu yormamak için bekleme süresi
        time.sleep(random.uniform(1.0, 3.0))
        
    os.makedirs("data", exist_ok=True)
    with open("data/raw_dataset.json", "w", encoding="utf-8") as f:
        json.dump(raw_data, f, ensure_ascii=False, indent=4)
        
    print(f"Scraping tamamlandı. Toplam {len(raw_data)} veri data/raw_dataset.json konumuna kaydedildi.")

if __name__ == "__main__":
    main()
