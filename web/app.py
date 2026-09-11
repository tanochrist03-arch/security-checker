import os
from flask import Flask, render_template, request, jsonify
import sys
import threading

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from core.password_checker import PasswordChecker
from core.breach_checker import BreachChecker

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/check-password', methods=['POST'])
def api_check_password():
    data = request.get_json() or {}
    password = data.get('password', '')
    result = PasswordChecker.evaluate(password)
    return jsonify(result)

@app.route('/api/check-email', methods=['POST'])
def api_check_email():
    data = request.get_json() or {}
    email = data.get('email', '').strip().lower()
    result = BreachChecker.check_email(email)
    return jsonify(result)

def start_telegram_bot():
    # Importe et lance le bot Telegram en arrière-plan
    try:
        from bot.telegram_bot import main as bot_main
        bot_main()
    except Exception as e:
        print(f"Erreur lors du lancement du bot Telegram : {e}")

if __name__ == '__main__':
    # Lance le bot dans un thread séparé pour ne pas bloquer Flask
    bot_thread = threading.Thread(target=start_telegram_bot, daemon=True)
    bot_thread.start()

    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)