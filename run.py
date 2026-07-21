from app import app

if __name__ == '__main__':
    print("🚀 Запуск MobilePick на Flask...")
    print("Открывай в браузере: http://127.0.0.1:5001")
    print("С телефона: http://172.20.10.4:5001")   # ← твой IP
    app.run(host='0.0.0.0', debug=True, port=5001)  # ←←← ИЗМЕНИЛИ host
    