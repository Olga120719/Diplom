import asyncio
import sqlite3
import json
import re
from datetime import datetime
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright


async def parse_mts_tariffs():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        
        print("🌐 Загружаем страницу тарифов МТС Новосибирск...")
        await page.goto(
            "https://nsk.mts.ru/personal/mobilnaya-svyaz/tarifi/vse-tarifi/mobile",
            wait_until="domcontentloaded",
            timeout=90000
        )
        
        await page.wait_for_selector("a[href*='tarifi']", timeout=40000)
        await page.wait_for_timeout(8000)  
        
        html = await page.content()
        await browser.close()

    soup = BeautifulSoup(html, "lxml")
    
    # Ищем все ссылки на тарифы (расширенный фильтр)
    cards = soup.find_all("a", href=re.compile(r"tarifi|uslugi/mobilnaya-svyaz"))
    print(f"🔍 Найдено карточек на странице: {len(cards)}")
    
    tariffs = []
    seen = set()

    for i, card in enumerate(cards):
        
        container = card.find_parent("div")
        for _ in range(5): 
            if container and len(container.get_text(strip=True)) < 400:
                container = container.parent
            else:
                break
        
        full_text = container.get_text(separator=" | ", strip=True) if container else card.get_text(strip=True)
        
        
        name_match = re.search(
            r"(МТС Проще|RED|РИИЛ|МТС Супер|МТС ТОП|МТС Junior|МТС Мудрый|МТС Больше|Membrana|Персональный)",
            full_text, re.I
        )
        if not name_match:
            continue
        name = name_match.group(1)

        if name in seen:
            continue
        seen.add(name)

        
        print(f"\n--- ТАРИФ {i+1}: {name} ---")
        print("Текст карточки:", full_text[:900] + "..." if len(full_text) > 900 else full_text)
        
        price_match = re.search(r'(\d{2,4})\s*₽', full_text)
        price = int(price_match.group(1)) if price_match else None

        min_match = re.search(r'(\d{2,4})\s*минут', full_text, re.I)
        minutes = int(min_match.group(1)) if min_match else None

        sms_match = re.search(r'(\d{2,4})\s*(?:SMS|СМС|смс)', full_text, re.I)
        sms = int(sms_match.group(1)) if sms_match else None

        tariffs.append({
            "name": name,
            "price": price,
            "minutes": minutes,
            "sms": sms,
            "parsed_at": datetime.now().isoformat()
        })

        print(f"✅ Извлечено → Цена: {price} ₽ | Минуты: {minutes} | SMS: {sms}")

    print(f"\n🎯 Итого уникальных тарифов: {len(tariffs)}")
    return tariffs


def save_to_db(tariffs):
    conn = sqlite3.connect("tariffs.bd")
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tariffs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price INTEGER,
            minutes INTEGER,
            sms INTEGER,
            parsed_at TEXT
        )
    ''')
    
    cursor.execute("DELETE FROM tariffs")  # очищаем перед новой загрузкой
    
    for t in tariffs:
        cursor.execute('''
            INSERT INTO tariffs (name, price, minutes, sms, parsed_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (t["name"], t["price"], t["minutes"], t["sms"], t["parsed_at"]))
    
    conn.commit()
    conn.close()
    print(f"💾 Сохранено в БД: {len(tariffs)} тарифов")


def export_to_json():
    conn = sqlite3.connect("tariffs.bd")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT name, price, minutes, sms, parsed_at FROM tariffs ORDER BY price")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    with open("tariffs.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    
    print("📤 Данные экспортированы в tariffs.json")


async def main():
    print("🚀 Запускаем обновлённый парсер МТС Новосибирск...")
    tariffs = await parse_mts_tariffs()
    
    if not tariffs:
        print("⚠️ Тарифы не найдены. Возможно, сайт снова изменился.")
        return
    
    save_to_db(tariffs)
    export_to_json()
    print("🎉 Всё готово! Проверь tariffs.json")


if __name__ == "__main__":
    asyncio.run(main())