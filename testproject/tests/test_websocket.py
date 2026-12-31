import asyncio
from unittest.mock import AsyncMock

from fastapi import WebSocketDisconnect
from fastapi.testclient import TestClient

from app.main import app
from app.settings.websocket.router import chat_manager, websocket_manager
from elrahapi.websocket.chat_manager import ChatConnectionManager
from elrahapi.websocket.connection_manager import ConnectionManager


async def raise_websocket_test_error():
    raise RuntimeError("websocket notification test error")


app.add_api_route(
    "/_test/websocket-error",
    raise_websocket_test_error,
    methods=["GET"],
)


def test_notification_websocket_broadcasts_and_disconnects():
    with TestClient(app) as client:
        with client.websocket_connect("/ws/notifications") as first:
            with client.websocket_connect("/ws/notifications") as second:
                first.send_text("broadcast test")
                assert first.receive_text() == "broadcast test"
                assert second.receive_text() == "broadcast test"

            assert len(websocket_manager.active_connections) == 1

        assert websocket_manager.active_connections == []


def test_peer_message_websocket_excludes_sender():
    with TestClient(app) as client:
        with client.websocket_connect("/ws/peer-messages") as first:
            with client.websocket_connect("/ws/peer-messages") as second:
                first.send_text("first to peers")
                assert second.receive_text() == "first to peers"

                second.send_text("reply to peers")
                assert first.receive_text() == "reply to peers"


def test_chat_websocket_manages_room_members_and_broadcasts():
    room_name = "websocket-test-room"

    with TestClient(app) as client:
        with client.websocket_connect(
            f"/ws/room/{room_name}?sub=alice"
        ) as alice:
            assert alice.receive_text() == "alice a rejoint le chat ."
            assert list(chat_manager.list_rooms_user(room_name)) == ["alice"]

            with client.websocket_connect(
                f"/ws/room/{room_name}?sub=bob"
            ) as bob:
                join_message = "bob a rejoint le chat ."
                assert alice.receive_text() == join_message
                assert bob.receive_text() == join_message
                assert chat_manager.get_room(room_name).is_user_connected("alice")

                alice.send_text("hello")
                chat_message = "alice a dit : hello"
                assert alice.receive_text() == chat_message
                assert bob.receive_text() == chat_message

            assert alice.receive_text() == "bob vient de quitter le chat"
            assert list(chat_manager.list_rooms_user(room_name)) == ["alice"]

    assert list(chat_manager.list_rooms_user(room_name)) == []


def test_chat_private_message_targets_the_requested_user():
    manager = ChatConnectionManager()
    manager.create_room(room_name="private-test-room")
    alice = AsyncMock()
    bob = AsyncMock()
    room = manager.get_room(room_name="private-test-room")
    room.add_user(sub="alice", websocket=alice)
    room.add_user(sub="bob", websocket=bob)

    asyncio.run(
        manager.send_private_message(
            room_name="private-test-room",
            to_sub="bob",
            message="private hello",
        )
    )

    alice.send_text.assert_not_awaited()
    bob.send_text.assert_awaited_once_with(data="private hello")


def test_send_message_removes_disconnected_recipient_and_continues():
    manager = ConnectionManager()
    sender = AsyncMock()
    disconnected = AsyncMock()
    recipient = AsyncMock()
    disconnected.send_text.side_effect = WebSocketDisconnect(code=1000)
    manager.active_connections = [sender, disconnected, recipient]

    asyncio.run(
        manager.send_message(
            sender_websocket=sender,
            message="peer message",
        )
    )

    assert manager.active_connections == [sender, recipient]
    recipient.send_text.assert_awaited_once_with("peer message")


def test_broadcast_removes_disconnected_recipient_and_continues():
    manager = ConnectionManager()
    disconnected = AsyncMock()
    recipient = AsyncMock()
    disconnected.send_text.side_effect = WebSocketDisconnect(code=1000)
    manager.active_connections = [disconnected, recipient]

    asyncio.run(manager.broadcast(message="broadcast message"))

    assert manager.active_connections == [recipient]
    recipient.send_text.assert_awaited_once_with("broadcast message")


def test_error_middleware_broadcasts_through_websocket_manager():
    with TestClient(app) as client:
        with client.websocket_connect("/ws/notifications") as websocket:
            response = client.get("/_test/websocket-error")
            notification = websocket.receive_text()

    assert response.status_code == 500
    assert notification.startswith(
        "An error occurred during the request with the status code 500"
    )
