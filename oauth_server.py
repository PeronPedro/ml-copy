import os
import threading
import hmac

from flask import Flask, request, jsonify

app = Flask(__name__)

last_code = None
code_lock = threading.Lock()

POLLING_SECRET = os.environ.get("ML_COPY_POLLING_SECRET")


@app.route("/")
def home():
    return "ML COPY OAuth Server Online"


@app.route("/callback", methods=["GET"])
def callback():
    global last_code

    code = request.args.get("code")

    if not code:
        return "Nenhum código recebido.", 400

    with code_lock:
        last_code = code

    return """
    <h2>Conta conectada com sucesso</h2>
    <p>Pode fechar esta janela.</p>
    """


@app.route("/take_code", methods=["GET"])
def take_code():
    global last_code

    if not POLLING_SECRET:
        return jsonify({"error": "Servidor sem chave configurada."}), 503

    received_secret = request.headers.get("X-ML-COPY-SECRET", "")

    if not received_secret or not hmac.compare_digest(
        received_secret, POLLING_SECRET
    ):
        return jsonify({"error": "Acesso não autorizado."}), 401

    with code_lock:
        code = last_code
        last_code = None

    if not code:
        return jsonify({"code": None}), 200

    return jsonify({"code": code}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
