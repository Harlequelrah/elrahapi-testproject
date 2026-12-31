from fastapi.testclient import TestClient

from app.main import app


def test_one_to_one_relationship_routes():
    with TestClient(app) as client:
        todo_a_response = client.post("/todo_as", json={"content": "Parent A"})
        assert todo_a_response.status_code == 201
        todo_a_id = todo_a_response.json()["id"]

        profile_response = client.post(
            f"/todo_as/{todo_a_id}/todo_profile",
            json={"content": "Profile content"},
        )
        assert profile_response.status_code == 201
        profile = profile_response.json()

        read_profile = client.get(f"/todo_as/{todo_a_id}/todo_profile")
        assert read_profile.status_code == 200
        assert read_profile.json() == profile

        patched_profile = client.patch(
            f"/todo_as/{todo_a_id}/todo_profile",
            json={"content": "Updated profile"},
        )
        assert patched_profile.status_code == 200
        assert patched_profile.json()["content"] == "Updated profile"

        deleted_relation = client.delete(f"/todo_as/{todo_a_id}/todo_profiles")
        assert deleted_relation.status_code == 204


def test_read_routes_include_configured_relationships():
    with TestClient(app) as client:
        parent_response = client.post("/todo_as", json={"content": "Parent"})
        assert parent_response.status_code == 201
        parent = parent_response.json()

        profile_response = client.post(
            f"/todo_as/{parent['id']}/todo_profile",
            json={"content": "Profile content"},
        )
        assert profile_response.status_code == 201
        profile = profile_response.json()

        child_response = client.post(
            f"/todo_as/{parent['id']}/todo_b",
            json={"content": "Child"},
        )
        assert child_response.status_code == 201
        child = child_response.json()

        read_all = client.get("/todo_as")
        assert read_all.status_code == 200
        item = next(item for item in read_all.json() if item["id"] == parent["id"])
        assert item["profile"] == {
            "id": profile["id"],
            "content": profile["content"],
        }
        assert item["todos"] == [
            {
                "id": child["id"],
                "content": child["content"],
                "todo_a_id": parent["id"],
            }
        ]
        assert item["profile"]["id"] == profile["id"]
        assert item["todos"][0]["id"] == child["id"]


def test_route_uses_its_configured_response_model():
    with TestClient(app) as client:
        parent = client.post("/todo_as", json={"content": "Custom response"})
        assert parent.status_code == 201

        response = client.get(f"/todo_as/{parent.json()['id']}")

        assert response.status_code == 200
        assert response.json()["response_kind"] == "custom-todo-a-response"


def test_one_to_many_and_many_to_one_relationship_routes():
    with TestClient(app) as client:
        parent_response = client.post("/todo_as", json={"content": "Parent"})
        assert parent_response.status_code == 201
        parent_id = parent_response.json()["id"]

        child_response = client.post(
            f"/todo_as/{parent_id}/todo_b",
            json={"content": "Child"},
        )
        assert child_response.status_code == 201
        child = child_response.json()
        assert child["todo_a_id"] == parent_id

        children_response = client.get(f"/todo_as/{parent_id}/todo_bs")
        assert children_response.status_code == 200
        assert child in children_response.json()

        parent_from_child = client.get(f"/todo_bs/{child['id']}/todo_a")
        assert parent_from_child.status_code == 200
        assert parent_from_child.json()["id"] == parent_id

        new_parent_response = client.post(
            "/todo_as",
            json={"content": "New parent"},
        )
        assert new_parent_response.status_code == 201
        new_parent_id = new_parent_response.json()["id"]

        link_response = client.post(
            f"/todo_as/{new_parent_id}/todo_bs/{child['id']}",
        )
        assert link_response.status_code == 201
        moved_children = client.get(f"/todo_as/{new_parent_id}/todo_bs")
        assert moved_children.status_code == 200
        assert child["id"] in [item["id"] for item in moved_children.json()]

        unlink_response = client.delete(
            f"/todo_as/{new_parent_id}/todo_bs/{child['id']}",
        )
        assert unlink_response.status_code == 204
        unlinked_children = client.get(f"/todo_as/{new_parent_id}/todo_bs")
        assert unlinked_children.status_code == 200
        assert child["id"] not in [item["id"] for item in unlinked_children.json()]


def test_many_to_many_table_relationship_routes():
    with TestClient(app) as client:
        todo_b_response = client.post("/todo_bs", json={"content": "Todo B"})
        assert todo_b_response.status_code == 201
        todo_b_id = todo_b_response.json()["id"]

        todo_c_response = client.post("/todo_cs", json={"content": "Existing C"})
        assert todo_c_response.status_code == 201
        todo_c = todo_c_response.json()

        link_response = client.post(f"/todo_bs/{todo_b_id}/todo_cs/{todo_c['id']}")
        assert link_response.status_code == 201

        linked_items = client.get(f"/todo_bs/{todo_b_id}/todo_cs")
        assert linked_items.status_code == 200
        assert todo_c in linked_items.json()

        unlink_response = client.delete(
            f"/todo_bs/{todo_b_id}/todo_cs/{todo_c['id']}"
        )
        assert unlink_response.status_code == 204

        created_by_relation = client.post(
            f"/todo_bs/{todo_b_id}/todo_c",
            json={"content": "Created by relation"},
        )
        assert created_by_relation.status_code == 201
        linked_after_create = client.get(f"/todo_bs/{todo_b_id}/todo_cs")
        assert linked_after_create.status_code == 200
        assert created_by_relation.json() in linked_after_create.json()


def test_many_to_many_class_relationship_routes():
    with TestClient(app) as client:
        todo_a_response = client.post("/todo_as", json={"content": "Parent A"})
        assert todo_a_response.status_code == 201
        todo_a_id = todo_a_response.json()["id"]

        todo_c_response = client.post("/todo_cs", json={"content": "Related C"})
        assert todo_c_response.status_code == 201
        todo_c = todo_c_response.json()

        link_response = client.post(
            "/todo_a_cs",
            json={"todo_a_id": todo_a_id, "todo_c_id": todo_c["id"]},
        )
        assert link_response.status_code == 201
        link = link_response.json()

        linked_items = client.get(f"/todo_as/{todo_a_id}/todo_cs")
        assert linked_items.status_code == 200
        assert todo_c in linked_items.json()

        read_link = client.get(f"/todo_as/{todo_a_id}/todo_cs/{todo_c['id']}")
        assert read_link.status_code == 200
        assert read_link.json() == link

        unlink_response = client.delete(
            f"/todo_as/{todo_a_id}/todo_cs/{todo_c['id']}"
        )
        assert unlink_response.status_code == 204
        remaining_links = client.get(f"/todo_as/{todo_a_id}/todo_cs")
        assert remaining_links.status_code == 200
        assert todo_c not in remaining_links.json()
