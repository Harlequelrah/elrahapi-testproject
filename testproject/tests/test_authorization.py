from app.main import app
from app.settings.config.auth_config import authentication
from app.todo.cruds import todo_crud
from elrahapi.router.router_provider import CustomRouterProvider
from elrahapi.router.router_routes_name import DefaultRoutesName
from elrahapi.router.router_namespace import TypeRoute

role_router_provider = CustomRouterProvider(
    prefix="/authorization-tests/role-todos",
    tags=["authorization tests"],
    crud=todo_crud,
    roles=["TODO_READER"],
    authentication=authentication,
)
role_router = role_router_provider.get_custom_router(
    routes_name=[DefaultRoutesName.READ_ALL],
    type_route=TypeRoute.PROTECTED,
)

privilege_router_provider = CustomRouterProvider(
    prefix="/authorization-tests/privilege-todos",
    tags=["authorization tests"],
    crud=todo_crud,
    privileges=["READ_TODOS"],
    authentication=authentication,
)
privilege_router = privilege_router_provider.get_custom_router(
    routes_name=[DefaultRoutesName.READ_ALL],
    type_route=TypeRoute.PROTECTED,
)

app.include_router(role_router)
app.include_router(privilege_router)


def login_headers(client, credentials):
    response = client.post("/auth/login", json=credentials)
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_role_protected_route_denies_then_allows_user(
    client, fake_test_user, credentials
):
    headers = login_headers(client, credentials)

    denied = client.get("/authorization-tests/role-todos", headers=headers)
    assert denied.status_code == 403

    role = client.post(
        "/roles",
        json={"name": "TODO_READER", "description": "May read todos"},
        headers=headers,
    )
    assert role.status_code == 201, role.text
    assignment = client.post(
        "/user_roles",
        json={
            "user_id": fake_test_user["id"],
            "role_id": role.json()["id"],
        },
        headers=headers,
    )
    assert assignment.status_code == 201, assignment.text

    allowed = client.get("/authorization-tests/role-todos", headers=headers)
    assert allowed.status_code == 200, allowed.text


def test_privilege_protected_route_denies_then_allows_user(
    client, fake_test_user, credentials
):
    headers = login_headers(client, credentials)

    denied = client.get("/authorization-tests/privilege-todos", headers=headers)
    assert denied.status_code == 403

    privilege = client.post(
        "/privileges",
        json={"name": "READ_TODOS", "description": "May read todos"},
        headers=headers,
    )
    assert privilege.status_code == 201, privilege.text
    assignment = client.post(
        "/user_privileges",
        json={
            "user_id": fake_test_user["id"],
            "privilege_id": privilege.json()["id"],
        },
        headers=headers,
    )
    assert assignment.status_code == 201, assignment.text

    allowed = client.get("/authorization-tests/privilege-todos", headers=headers)
    assert allowed.status_code == 200, allowed.text
