import sqlite3
import json
from datetime import datetime

DB_PATH = "tariffs.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tariffs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            operator TEXT,
            city TEXT DEFAULT 'Новосибирск',   -- ← Добавили
            name TEXT,
            price TEXT,
            internet TEXT,
            minutes TEXT,
            collected_at TEXT,
            source_url TEXT,
            UNIQUE(operator, city, name)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Таблица обновлена с полем city")

def save_to_db(tariffs):
    """Сохраняет или обновляет тарифы в базе"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    for t in tariffs:
        cursor.execute('''
            INSERT INTO tariffs (operator, name, price, internet, minutes, collected_at, source_url)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(operator, name) 
            DO UPDATE SET 
                price = excluded.price,
                internet = excluded.internet,
                minutes = excluded.minutes,
                collected_at = ?
        ''', (
            t['operator'],
            t['name'],
            t['price'],
            t['internet'],
            t['minutes'],
            current_time,
            t['source_url'],
            current_time
        ))
    
    conn.commit()
    conn.close()
    print(f"✅ В базу сохранено/обновлено {len(tariffs)} тарифов")


def get_all_tariffs():
    """Возвращает все тарифы из базы в виде списка словарей"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM tariffs ORDER BY operator, name")
    rows = cursor.fetchall()
    
    tariffs = [dict(row) for row in rows]
    conn.close()
    return tariffs


def export_to_json():
    """Экспортирует текущие данные из БД в tariffs.json (для фронтенда)"""
    tariffs = get_all_tariffs()
    with open("tariffs.json", "w", encoding="utf-8") as f:
        json.dump(tariffs, f, ensure_ascii=False, indent=2)
    print(f"✅ Данные экспортированы в tariffs.json ({len(tariffs)} тарифов)")
    