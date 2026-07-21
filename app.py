from flask import Flask, render_template, jsonify
import os

app = Flask(__name__, 
            template_folder='templates',
            static_folder='static')

app.config['SECRET_KEY'] = 'dev-key-mobilepick-2026'

# ✅ Теперь корень сайта — приветственная страница
@app.route('/')
def welcome():
    return render_template('welcome.html')

@app.route('/index')
def index():
    return render_template('index.html')

@app.route('/tariffs')
def tariffs():
    return render_template('tariffs.html')

@app.route('/faq')
def faq():
    return render_template('faq.html')

@app.route('/collections')
def collections():
    return render_template('collections.html')

@app.route('/help')
def help():
    return render_template('help.html')

@app.route('/students')
def students():
    return render_template('student.html')

# Пока можно сделать заглушки для остальных категорий:
@app.route('/gamers')
def gamers():
    return render_template('gamers.html')   # потом создашь аналогично

@app.route('/max_internet')
def max_internet():
    return render_template('max_internet.html')

@app.route('/family')
def family():
    return render_template('family.html')

@app.route('/unlimited_calls')
def unlimited_calls():
    return render_template('unlimited_calls.html')

@app.route('/pensioners')
def pensioners():
    return render_template('pensioners.html')

# API для тарифов
@app.route('/api/tariffs')
def api_tariffs():
    try:
        import json
        with open('tariffs.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        return jsonify(data)
    except:
        return jsonify([])

from flask import request, jsonify
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ==================== GMAIL SMTP НАСТРОЙКИ ====================
SMTP_SERVER = "smtp.yandex.ru"
SMTP_PORT = 587
SMTP_EMAIL = "MobilePick@yandex.com"          # ← ВСТАВЬ СВОЙ GMAIL
SMTP_PASSWORD = "oozrarezrwcoqpag"          # ← 16-символьный App Password (не обычный пароль!)


def send_email(to_email, subject, message_text):
    try:
        msg = MIMEMultipart()
        msg['From'] = SMTP_EMAIL
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(message_text, 'plain', 'utf-8'))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_EMAIL, SMTP_PASSWORD)
        server.sendmail(SMTP_EMAIL, to_email, msg.as_string())
        server.quit()

        print(f"✅ Письмо успешно отправлено на {to_email}")
        return True

    except Exception as e:
        print("❌ Ошибка отправки email:", str(e))
        return False

# Маршрут для отправки выбранных тарифов
@app.route('/send-email', methods=['POST'])
def send_selected_tariffs():
    data = request.get_json()
    user_email = data.get('email')
    message = data.get('message')

    if not user_email or not message:
        return jsonify({"success": False, "error": "Нет email или сообщения"}), 400

    success = send_email(user_email, "Ваши выбранные тарифы с MobilePick", message)

    if success:
        return jsonify({"success": True})
    else:
        return jsonify({"success": False, "error": "Не удалось отправить письмо"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
