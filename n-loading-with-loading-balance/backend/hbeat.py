import os

# 1. Instalar dependências novas
os.system("pip install flask-socketio eventlet pymongo")

# 2. Criar ou substituir backend/app.py com suporte a heartbeat
backend_code = """
from flask import Flask, request, jsonify
from flask_socketio import SocketIO, emit
from pymongo import MongoClient
from datetime import datetime, timedelta
import threading, time

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# Conexão MongoDB
client = MongoClient("mongodb://mongo:27017/")
db = client['monitoring']
nodes = db['nodes']

# Endpoint heartbeat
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
    return jsonify({"msg": "heartbeat recebido"}), 200

# Worker de verificação
def check_nodes():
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

threading.Thread(target=check_nodes, daemon=True).start()

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000)
"""

with open("app.py", "w") as f:
    f.write(backend_code)

print("✅ Backend modificado com sucesso: agora suporta heartbeat + WebSocket + monitoramento!")
