import time
import re
import sqlite3
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

from database import init_db, save_to_db, export_to_json


def parse_megafon_tariffs(city="Новосибирск"):
    init_db()

    conn = sqlite3.connect("tariffs.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tariffs WHERE operator = 'МегаФон' AND city = ?", (city,))
    conn.commit()
    conn.close()
    print(f"🗑️ Старые данные МегаФон для {city} удалены")

    tariff_urls = [
        "https://nsk.megafon.ru/tariffs/all/semejnyj_plus.html",
        "https://nsk.megafon.ru/tariffs/all/mf_premium.html",
        "https://nsk.megafon.ru/tariffs/all/mf_maksimum.html",
        "https://nsk.megafon.ru/tariffs/all/mf_minimum.html",
        "https://nsk.megafon.ru/tariffs/all/mf_megatarif.html",
        "https://nsk.megafon.ru/tariffs/all/mf_vip.html",
        "https://nsk.megafon.ru/tariffs/all/bezlimit_plus.html",
    ]

    print(f"🚀 Парсим {len(tariff_urls)} тарифов МегаФон для {city}\n")

    chrome_options = Options()
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

    tariffs_data = []

    try:
        for idx, url in enumerate(tariff_urls, 1):
            print(f"[{idx}/{len(tariff_urls)}] Открываем → {url.split('/')[-1]}")
            driver.get(url)
            time.sleep(6)

            soup = BeautifulSoup(driver.page_source, "html.parser")
            page_text = soup.get_text()

            # Название
            name_tag = soup.select_one("h1, .tariff-title, .title, .header__title")
            name = name_tag.get_text(strip=True) if name_tag else "Без названия"

            # ==================== ТОЧНЫЙ ПОИСК ЦЕНЫ ИЗ ЗЕЛЁНОЙ ПЛАШКИ ====================
            price_clean = "0"

            # Ищем любое число перед "₽ за 30 дней" (даже если нет пробела)
            match = re.search(r'(\d{1,})\s*₽\s*за\s*30\s*дней', page_text)
            if match:
                price_clean = match.group(1)
                print(f"   🔍 Зелёная плашка: {match.group(0)} → {price_clean} ₽")
            else:
                # Запасной вариант
                price_tag = soup.select_one(".price, .cost, .tariff-price, .payment-amount, .value, .big-price")
                if price_tag:
                    price_text = price_tag.get_text(strip=True)
                    price_clean = re.sub(r'[^\d]', '', price_text) or "0"
                    print(f"   🔍 Обычный блок цены: {price_text} → {price_clean} ₽")

            period = "₽/мес"

            # Интернет и минуты
            internet = "Безлимит" if "безлимит" in page_text.lower() else "не указано"
            if "ГБ" in page_text and internet == "не указано":
                m = re.search(r'(\d+)\s*ГБ', page_text)
                if m:
                    internet = m.group(1) + " ГБ"

            minutes = "не указано"
            m = re.search(r'(\d+)\s*минут', page_text)
            if m:
                minutes = m.group(1) + " мин"

            tariffs_data.append({
                "operator": "МегаФон",
                "city": city,
                "name": name,
                "price": f"{price_clean} {period}",
                "internet": internet,
                "minutes": minutes,
                "source_url": url
            })

            print(f"  ✅ {name} — {price_clean} {period} | {internet} | {minutes}\n")

        if tariffs_data:
            save_to_db(tariffs_data)
            export_to_json()
            print(f"🎉 Успешно сохранено {len(tariffs_data)} тарифов МегаФон для {city}")
        else:
            print("⚠️ Тарифы не найдены")

    finally:
        driver.quit()


if __name__ == "__main__":
    parse_megafon_tariffs("Новосибирск")