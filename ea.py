import os
import threading
import time
import uuid
from datetime import datetime, timedelta

from flask import Flask, request, jsonify
from flask_socketio import SocketIO
from pymongo import MongoClient
import requests
import socketio

# ============================================================
# BACKEND FLASK + WEBSOCKET
# ============================================================

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# Conexão MongoDB (pode trocar por "localhost" se não usar Docker)
client = MongoClient("mongodb://localhost:27017/")
db = client['monitoring']
nodes = db['nodes']

@app.route('/heartbeat', methods=['POST'])
def heartbeat():
    data = request.json
    node_id = data.get('node_id')
    now = datetime.utcnow()

    nodes.update_one(
        {"node_id": node_id},
        {"$set": {"last_seen": now, "status": "online"}},
        upsert=True
    )

    socketio.emit("status_update", {"node_id": node_id, "status": "online"})
    return jsonify({"msg": f"heartbeat recebido de {node_id}"}), 200


def check_nodes():
    """Verifica periodicamente nós inativos"""
    while True:
        now = datetime.utcnow()
        for node in nodes.find():
            last_seen = node.get("last_seen")
            if last_seen and now - last_seen > timedelta(seconds=10):
                if node.get("status") != "offline":
                    nodes.update_one(
                        {"node_id": node["node_id"]},
                        {"$set": {"status": "offline"}}
                    )
                    socketio.emit("status_update", {"node_id": node["node_id"], "status": "offline"})
        time.sleep(5)


# ============================================================
# SIMULADOR DE NÓS
# ============================================================

def simulate_node(node_id=None, interval=5):
    """Simula um nó enviando heartbeats a cada X segundos"""
    if node_id is None:
        node_id = str(uuid.uuid4())[:8]

    while True:
        try:
            r = requests.post("http://localhost:5000/heartbeat", json={"node_id": node_id})
            if r.status_code == 200:
                print(f"✅ Heartbeat enviado de {node_id}")
        except Exception as e:
            print(f"❌ Erro nó {node_id}: {e}")
        time.sleep(interval)


# ============================================================
# CLIENTE WEBSOCKET DE TESTE
# ============================================================

def websocket_client():
    """Cliente WS que recebe atualizações em tempo real"""
    sio = socketio.Client()

    @sio.on("status_update")
    def status_update(data):
        print(f"📡 Atualização recebida: {data}")

    print("🔵 Conectando ao backend via WebSocket...")
    sio.connect("http://localhost:5000")
    sio.wait()


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    # Worker de verificação de falhas
    threading.Thread(target=check_nodes, daemon=True).start()

    # Backend Flask rodando em thread separada
    threading.Thread(target=lambda: socketio.run(app, host="0.0.0.0", port=5000), daemon=True).start()

    time.sleep(2)  # espera backend iniciar

    # Sobe simuladores de nós
    for i in range(2):  # cria 2 nós de exemplo
        threading.Thread(target=simulate_node, daemon=True).start()

    # Cliente WebSocket para acompanhar
    websocket_client()
import os
import threading
import time
import uuid
from datetime import datetime, timedelta

from flask import Flask, request, jsonify
from flask_socketio import SocketIO
from pymongo import MongoClient
import requests
import socketio as socketio_client  # Evita conflito com Flask-SocketIO

# ============================================================
# BACKEND FLASK + WEBSOCKET
# ============================================================

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# Conexão MongoDB (ajuste se necessário)
client = MongoClient("mongodb://localhost:27017/")
db = client['monitoring']
nodes = db['nodes']

@app.route('/heartbeat', methods=['POST'])
def heartbeat():
    data = request.json
    node_id = data.get('node_id')
    now = datetime.utcnow()

    nodes.update_one(
        {"node_id": node_id},
        {"$set": {"last_seen": now, "status": "online"}},
        upsert=True
    )

    socketio.emit("status_update", {"node_id": node_id, "status": "online"})
    return jsonify({"msg": f"heartbeat recebido de {node_id}"}), 200


def check_nodes():
    """Verifica periodicamente nós inativos"""
    while True:
        now = datetime.utcnow()
        for node in nodes.find():
            last_seen = node.get("last_seen")
            if last_seen and now - last_seen > timedelta(seconds=10):
                if node.get("status") != "offline":
                    nodes.update_one(
                        {"node_id": node["node_id"]},
                        {"$set": {"status": "offline"}}
                    )
                    socketio.emit("status_update", {"node_id": node["node_id"], "status": "offline"})
        time.sleep(5)


# ============================================================
# SIMULADOR DE NÓS
# ============================================================

def simulate_node(node_id=None, interval=5):
    """Simula um nó enviando heartbeats a cada X segundos"""
    if node_id is None:
        node_id = str(uuid.uuid4())[:8]

    while True:
        try:
            r = requests.post("http://localhost:5000/heartbeat", json={"node_id": node_id})
            if r.status_code == 200:
                print(f"✅ Heartbeat enviado de {node_id}")
        except Exception as e:
            print(f"❌ Erro nó {node_id}: {e}")
        time.sleep(interval)


# ============================================================
# CLIENTE WEBSOCKET DE TESTE
# ============================================================

def websocket_client():
    """Cliente WS que recebe atualizações em tempo real"""
    sio = socketio_client.Client()

    @sio.on("status_update")
    def status_update(data):
        print(f"📡 Atualização recebida: {data}")

    print("🔵 Conectando ao backend via WebSocket...")
    sio.connect("http://localhost:5000")
    sio.wait()


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    # Worker de verificação de falhas
    threading.Thread(target=check_nodes, daemon=True).start()

    # Backend Flask rodando em thread separada
    threading.Thread(target=lambda: socketio.run(app, host="0.0.0.0", port=5000), daemon=True).start()

    time.sleep(2)  # espera backend iniciar

    # Sobe simuladores de nós
    for i in range(2):  # cria 2 nós de exemplo
        threading.Thread(target=simulate_node, daemon=True).start()

    # Cliente WebSocket para acompanhar
    websocket_client()
