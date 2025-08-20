from flask import Flask, jsonify, send_from_directory, request
import qrcode
import base64
from io import BytesIO
import sqlite3
import requests
import datetime

# Configuração PagBank
PIX_KEY = "SEU_PIX_KEY_PAGBANK"
PAGBANK_API = "https://api.pagbank.com.br/v1/pix"  # exemplo fictício, ajuste conforme API real
HEADERS = {"Authorization": "Bearer SEU_TOKEN_PAGBANK", "Content-Type": "application/json"}

app = Flask(__name__, static_folder=".", static_url_path="")

# Inicializa banco SQLite
conn = sqlite3.connect('database.db', check_same_thread=False)
c = conn.cursor()
c.execute('''
CREATE TABLE IF NOT EXISTS pedidos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    produto TEXT,
    valor REAL,
    status TEXT,
    data_hora TEXT,
    qr_payload TEXT
)
''')
conn.commit()

@app.route("/")
def home():
    return send_from_directory(".", "index.html")

@app.route("/checkout", methods=["POST"])
def checkout():
    produto = "Camiseta Oversized Premium"
    valor = 129.90

    # Criar payload Pix (exemplo simples, substitua conforme API real PagBank)
    payload = f"00020126360014BR.GOV.BCB.PIX0114{PIX_KEY}520400005303986540{valor:.2f}5802BR5910{produto}6009Sao Paulo62070503***6304"

    # Gerar QR Code
    qr_img = qrcode.make(payload)
    buffer = BytesIO()
    qr_img.save(buffer, format="PNG")
    qr_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")

    # Salvar pedido no banco
    data_hora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO pedidos (produto, valor, status, data_hora, qr_payload) VALUES (?, ?, ?, ?, ?)",
              (produto, valor, "Pendente", data_hora, payload))
    conn.commit()

    return jsonify({"qr": qr_base64, "payload": payload})

@app.route("/pedidos", methods=["GET"])
def listar_pedidos():
    c.execute("SELECT * FROM pedidos ORDER BY id DESC")
    pedidos = c.fetchall()
    return jsonify([{"id": p[0], "produto": p[1], "valor": p[2], "status": p[3], "data_hora": p[4], "qr_payload": p[5]} for p in pedidos])

if __name__ == "__main__":
    app.run(debug=True)
