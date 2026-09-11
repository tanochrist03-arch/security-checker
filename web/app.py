from flask import Flask, render_template, request, jsonify
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from core.password_checker import PasswordChecker
from core.breach_checker import BreachChecker

app = Flask(__name__)

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/api/check-password", methods=["POST"])
def api_check_password():
    data = request.get_json() or {}
    password = data.get("password", "")
    result = PasswordChecker.evaluate(password)
    return jsonify(result)

@app.route("/api/check-email", methods=["POST"])
def api_check_email():
    data = request.get_json() or {}
    email = data.get("email", "")
    result = BreachChecker.check_email(email)
    return jsonify(result)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)