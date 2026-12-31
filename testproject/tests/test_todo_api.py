import os
import sqlite3
from contextlib import closing
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


def read_todo_database_row(todo_id: int):
    database_path = Path.cwd() / f"{os.environ['DATABASE_NAME']}.db"
    with closing(sqlite3.connect(database_path)) as connection:
        return connection.execute(
            """
            SELECT id, content, is_done, is_deleted, date_deleted
            FROM todos
            WHERE id = ?
            """,
            (todo_id,),
        ).fetchone()


def test_todo_crud_lifecycle():
    with TestClient(app) as client:
        created = client.post("/todos", json={"content": "Tester le CRUD"})

        assert created.status_code == 201
        todo = created.json()
        assert isinstance(todo["id"], int)
        assert todo["content"] == "Tester le CRUD"
        assert todo["is_done"] is False

        listed = client.get("/todos")
        assert listed.status_code == 200
        assert todo in listed.json()

        read = client.get(f"/todos/{todo['id']}")
        assert read.status_code == 200
        assert read.json() == todo

        patched = client.patch(f"/todos/{todo['id']}", json={"is_done": True})
        assert patched.status_code == 200
        assert patched.json()["is_done"] is True

        updated = client.put(
            f"/todos/{todo['id']}",
            json={"content": "Terminer le CRUD", "is_done": False},
        )
        assert updated.status_code == 200
        assert updated.json()["content"] == "Terminer le CRUD"
        assert updated.json()["is_done"] is False

        deleted = client.delete(f"/todos/{todo['id']}")
        assert deleted.status_code == 204

        missing = client.get(f"/todos/{todo['id']}")
        assert missing.status_code == 404


def test_todo_list_filters_by_boolean_field():
    with TestClient(app) as client:
        not_done = client.post(
            "/todos", json={"content": "A faire", "is_done": False}
        ).json()
        done = client.post(
            "/todos", json={"content": "Fait", "is_done": True}
        ).json()

        response = client.get("/todos?is_done=true")

        assert response.status_code == 200
        assert [todo["id"] for todo in response.json()] == [done["id"]]
        assert not_done["id"] != done["id"]


def test_todo_count_route_reports_counts():
    with TestClient(app) as client:
        client.post("/todos", json={"content": "A faire"})
        client.post("/todos", json={"content": "Fait", "is_done": True})
        soft_deleted = client.post(
            "/todos", json={"content": "Supprime logiquement"}
        ).json()
        assert (
            client.delete(
                f"/todos/{soft_deleted['id']}?soft_delete=true"
            ).status_code
            == 204
        )

        response = client.get("/todos/count")

        assert response.status_code == 200, response.text
        counts = response.json()
        assert counts["total_count"] == 2
        assert counts["daily_total_count"] == 2
        assert counts["seven_previous_day_total_count"] == 2
        assert counts["monthly_total_count"] == 2

        with_deleted = client.get("/todos/count?with_deleted=true")

        assert with_deleted.status_code == 200, with_deleted.text
        assert with_deleted.json()["total_count"] == 3


def test_todo_bulk_create_and_delete_update_database():
    with TestClient(app) as client:
        created = client.post(
            "/todos/bulk",
            json=[
                {"content": "Bulk 1", "is_done": False},
                {"content": "Bulk 2", "is_done": True},
            ],
        )

        assert created.status_code == 201, created.text
        todos = created.json()
        todo_ids = [todo["id"] for todo in todos]
        persisted = [read_todo_database_row(todo_id) for todo_id in todo_ids]
        assert [(row[1], bool(row[2])) for row in persisted] == [
            ("Bulk 1", False),
            ("Bulk 2", True),
        ]

        deleted = client.request(
            "DELETE", "/todos/bulk", json={"delete_list": todo_ids}
        )

        assert deleted.status_code == 204
        assert [read_todo_database_row(todo_id) for todo_id in todo_ids] == [
            None,
            None,
        ]


def test_todo_soft_delete_keeps_database_row_and_hides_default_read():
    with TestClient(app) as client:
        created = client.post("/todos", json={"content": "Soft delete"})
        todo_id = created.json()["id"]

        deleted = client.delete(f"/todos/{todo_id}?soft_delete=true")

        assert deleted.status_code == 204
        persisted = read_todo_database_row(todo_id)
        assert persisted is not None
        assert persisted[3] == 1
        assert persisted[4] is not None
        assert client.get(f"/todos/{todo_id}").status_code == 404
        assert client.get(f"/todos/{todo_id}?with_deleted=true").status_code == 200


def test_todo_bulk_soft_delete_marks_rows_in_database():
    with TestClient(app) as client:
        created = client.post(
            "/todos/bulk",
            json=[
                {"content": "Soft bulk 1"},
                {"content": "Soft bulk 2"},
            ],
        )
        assert created.status_code == 201, created.text
        todo_ids = [todo["id"] for todo in created.json()]

        deleted = client.request(
            "DELETE",
            "/todos/bulk?soft_delete=true",
            json={"delete_list": todo_ids},
        )

        assert deleted.status_code == 204
        persisted = [read_todo_database_row(todo_id) for todo_id in todo_ids]
        assert all(row is not None and row[3] == 1 and row[4] for row in persisted)
        assert all(
            client.get(f"/todos/{todo_id}").status_code == 404
            for todo_id in todo_ids
        )
