# websocket_server.py
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import json
from typing import List

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class WSManager:
    def __init__(self):
        self.active: List[WebSocket] = []
        self.last_state = None   # store last broadcast for new clients

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active.append(ws)

    def disconnect(self, ws: WebSocket):
        if ws in self.active:
            self.active.remove(ws)

    async def broadcast(self, message: dict):
        dead = []
        encoded = json.dumps(message)
        for ws in self.active:
            try:
                await ws.send_text(encoded)
            except:
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws)

manager = WSManager()

@app.websocket("/ws")
async def socket_handler(ws: WebSocket):
    await manager.connect(ws)

    # send snapshot if available
    if manager.last_state:
        await ws.send_text(json.dumps({"type": "snapshot", "payload": manager.last_state}))

    try:
        while True:
            raw = await ws.receive_text()

            try:
                msg = json.loads(raw)
            except:
                continue

            mtype = msg.get("type")
            payload = msg.get("payload")

            if mtype == "actions":
                manager.last_state = payload
                await manager.broadcast({"type": "actions_broadcast", "payload": payload})

            elif mtype == "sensors":
                manager.last_state = payload
                await manager.broadcast({"type": "sensors_broadcast", "payload": payload})

            elif mtype == "request_snapshot":
                if manager.last_state:
                    await ws.send_text(json.dumps({"type": "snapshot", "payload": manager.last_state}))

    except WebSocketDisconnect:
        manager.disconnect(ws)
    except Exception:
        manager.disconnect(ws)
