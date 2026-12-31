from fastapi.testclient import TestClient
from sqlalchemy import select

from app.main import app
from app.settings.config.database_config import session_manager
from app.settings.logger.model import LogModel


async def raise_middleware_test_error():
    raise RuntimeError("middleware test error")


app.add_api_route(
    "/_test/middleware-error",
    raise_middleware_test_error,
    methods=["GET"],
)


def get_logs_for_url(url: str):
    with session_manager.session_maker() as session:
        logs = session.scalars(select(LogModel).where(LogModel.url == url)).all()
        return [
            (log.status_code, log.method, log.error_message, log.process_time)
            for log in logs
        ]


def test_logger_middleware_persists_successful_request():
    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    logs = get_logs_for_url(str(response.request.url))
    assert logs
    assert any(
        status_code == 200 and method == "GET" and process_time >= 0
        for status_code, method, _, process_time in logs
    )


def test_error_middleware_returns_and_logs_unhandled_exception():
    with TestClient(app) as client:
        response = client.get("/_test/middleware-error")

    assert response.status_code == 500
    assert response.json() == {
        "error": "Unexpected error",
        "details": "middleware test error",
    }

    logs = get_logs_for_url(str(response.request.url))
    assert any(
        status_code == 500
        and error_message is not None
        and "middleware test error" in error_message
        for status_code, _, error_message, _ in logs
    )


def test_logs_router_requires_token_and_returns_saved_logs(fake_access_token):
    with TestClient(app) as client:
        root_response = client.get("/")
        unauthorized_response = client.get("/logs")
        logs_response = client.get(
            "/logs",
            headers={"Authorization": f"Bearer {fake_access_token['access_token']}"},
        )

    assert root_response.status_code == 200
    assert unauthorized_response.status_code == 401
    assert logs_response.status_code == 200
    assert any(
        log["url"] == str(root_response.request.url)
        for log in logs_response.json()
    )
