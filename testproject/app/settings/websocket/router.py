from elrahapi.websocket.chat_manager import ChatConnectionManager
from elrahapi.websocket.connection_manager import ConnectionManager
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

websocket_router = APIRouter()
websocket_manager = ConnectionManager()
chat_manager = ChatConnectionManager()


@websocket_router.websocket("/ws/notifications")
async def websocket_notifications(websocket: WebSocket):
    await websocket_manager.connect(websocket)
    try:
        while True:
            message = await websocket.receive_text()
            await websocket_manager.broadcast(message=message)
    except WebSocketDisconnect:
        await websocket_manager.disconnect(websocket)


@websocket_router.websocket("/ws/peer-messages")
async def websocket_peer_messages(websocket: WebSocket):
    await websocket_manager.connect(websocket)
    try:
        while True:
            message = await websocket.receive_text()
            await websocket_manager.send_message(
                sender_websocket=websocket,
                message=message,
            )
    except WebSocketDisconnect:
        await websocket_manager.disconnect(websocket)


@websocket_router.websocket("/ws/room/{room_name}")
async def websocket_chat_room(
    websocket: WebSocket,
    room_name: str,
    sub: str,
):
    chat_manager.create_room(room_name=room_name)
    await chat_manager.connect(
        websocket=websocket,
        room_name=room_name,
        sub=sub,
    )
    try:
        while True:
            message = await websocket.receive_text()
            await chat_manager.broadcast(
                room_name=room_name,
                message=f"{sub} a dit : {message}",
            )
    except WebSocketDisconnect:
        await chat_manager.disconnect(websocket=websocket, room_name=room_name)
