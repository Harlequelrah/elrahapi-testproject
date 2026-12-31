from datetime import timedelta

from app.settings.config.auth_config import authentication
from elrahapi.authentication.token import TokenType
from elrahapi.testclass.elrahtest import ElrahTest


class TestAuthentication(ElrahTest):

    def test_should_login_user(self, client, fake_test_user, credentials):
        response = client.post("/auth/login", json=credentials)
        assert response.status_code == 200, response.text

    def test_should_reject_invalid_login(self, client, credentials):
        response = client.post(
            "/auth/login",
            json={
                "username": credentials["username"],
                "password": "incorrect-password",
            },
        )
        assert response.status_code == 401

    def test_should_reject_current_user_without_token(self, client):
        response = client.get("/auth/read-current-user")
        assert response.status_code == 401

    def test_should_reject_current_user_with_invalid_token(self, client):
        response = client.get(
            "/auth/read-current-user",
            headers={"Authorization": "Bearer invalid.token.value"},
        )
        assert response.status_code == 401

    def test_should_reject_current_user_with_expired_token(
        self, client, fake_test_user
    ):
        token = authentication.create_token(
            data={"sub": str(fake_test_user["id"])},
            token_type=TokenType.ACCESS_TOKEN,
            expires_delta=timedelta(seconds=-1),
        )
        response = client.get(
            "/auth/read-current-user",
            headers={"Authorization": f"Bearer {token['access_token']}"},
        )
        assert response.status_code == 401

    def test_should_login_user_by_swagger(self, client, fake_test_user, credentials):
        response = client.post("/auth/tokenUrl", data=credentials)
        assert response.status_code == 200

    def test_should_not_create_user_with_existing_email(
        self, client, fake_test_user, fake_user
    ):
        response_duplicate = client.post("/users", json=fake_user)
        assert response_duplicate.status_code == 400

    def test_should_read_current_user(
        self,
        client,
        auth_response,
        expected_user_value: dict,
    ):
        login_response = auth_response["login_response"]
        headers = {"Authorization": f"Bearer {login_response['access_token']}"}
        response_current_user = client.get("/auth/read-current-user", headers=headers)
        response_current_user_json = response_current_user.json()
        response_current_user_json["user_roles"] = []
        response_current_user_json["user_privileges"] = []
        assert response_current_user.status_code == 200
        assert self.exclude_dates_from_dict(
            response_current_user_json
        ) == self.exclude_dates_from_dict(expected_user_value)

    def test_should_read_user_by_sub(
        self,
        client,
        fake_test_user,
        fake_access_token,
        expected_user_value: dict,
    ):
        headers = self._add_token_to_headers(
            token=fake_access_token, token_type="access_token"
        )
        response_current_user = client.get(
            f"/auth/read-one-user/{fake_test_user["email"]}", headers=headers
        )
        response_user = response_current_user.json()
        response_user["user_roles"] = []
        response_user["user_privileges"] = []
        assert response_current_user.status_code == 200
        assert self.exclude_dates_from_dict(response_user) == self.exclude_dates_from_dict(
            expected_user_value
        )

    def test_should_change_user_state(
        self,
        client,
        auth_response,
    ):
        fake_test_user = auth_response["fake_test_user"]
        login_response = auth_response["login_response"]
        headers = {"Authorization": f"Bearer {login_response['access_token']}"}
        response_change_state = client.put(
            f"/auth/change-user-state/{fake_test_user['id']}", headers=headers
        )
        assert response_change_state.status_code == 204
        response_get_user = client.get(
            f"/users/{fake_test_user['id']}", headers=headers
        )
        assert response_get_user.status_code == 200
        response_get_user_json = response_get_user.json()
        assert response_get_user_json["is_active"] is False

    def test_inactive_user_cannot_login_and_can_be_reactivated(
        self, client, fake_test_user, credentials
    ):
        login = client.post("/auth/login", json=credentials)
        assert login.status_code == 200, login.text
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        deactivated = client.put(
            f"/auth/change-user-state/{fake_test_user['id']}", headers=headers
        )
        assert deactivated.status_code == 204
        inactive_login = client.post("/auth/login", json=credentials)
        assert inactive_login.status_code == 403

        reactivated = client.put(
            f"/auth/change-user-state/{fake_test_user['id']}", headers=headers
        )
        assert reactivated.status_code == 204
        active_login = client.post("/auth/login", json=credentials)
        assert active_login.status_code == 200, active_login.text

    def test_should_refresh_token(
        self,
        client,
        auth_response,
    ):
        login_response = auth_response["login_response"]
        headers = {
            "Authorization": f"Bearer {login_response['access_token']}",
        }
        response_refresh = client.post(
            "/auth/refresh-token",
            json={
                "refresh_token": login_response["refresh_token"],
                "token_type": "refresh_token",
            },
            headers=headers,
        )
        assert response_refresh.status_code == 200
        response_refresh_json = response_refresh.json()
        assert "access_token" in response_refresh_json
        assert response_refresh_json["token_type"] == "bearer"

    def test_should_change_password(
        self,
        client,
        auth_response,
        credentials,
    ):
        fake_test_user = auth_response["fake_test_user"]
        login_response = auth_response["login_response"]
        headers = {
            "Authorization": f"Bearer {login_response['access_token']}",
        }
        new_password = "NewStrongPassword1!"
        response_change_password = client.post(
            "/auth/change-password",
            json={
                "username": fake_test_user["username"],
                "current_password": credentials["password"],
                "new_password": new_password,
            },
            headers=headers,
        )
        assert response_change_password.status_code == 204
        response_login_new = client.post(
            "/auth/login",
            json={
                "username": fake_test_user["username"],
                "password": new_password,
            },
        )
        assert response_login_new.status_code == 200
