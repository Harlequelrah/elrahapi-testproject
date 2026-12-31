import re
from uuid import uuid4
from unittest.mock import MagicMock

import pytest

from app.main import app
from app.settings.config.otp_auth_setup import (
    otp_auth_router,
    otp_authentication,
    redis_client,
)
from elrahapi.authentication.token import TokenType
from elrahapi.otp_setup import otp_auth


class NamespacedRedis:
    def __init__(self, client):
        self.client = client
        self.namespace = f"elrahapi-otp-test:{uuid4().hex}"
        self.keys = set()

    def clear(self):
        if self.keys:
            self.client.delete(*self.keys)
            self.keys.clear()

    def close(self):
        self.client.close()

    def _key(self, key: str) -> str:
        return f"{self.namespace}:{key}"

    def get(self, key):
        return self.client.get(self._key(key))

    def set(self, key, value, ex=None, px=None):
        namespaced_key = self._key(key)
        self.keys.add(namespaced_key)
        return self.client.set(namespaced_key, value, ex=ex, px=px)

    def eval(self, script, numkeys, *keys_and_args):
        namespaced_key = self._key(keys_and_args[0])
        self.keys.add(namespaced_key)
        return self.client.eval(
            script,
            numkeys,
            namespaced_key,
            *keys_and_args[1:],
        )

    def ttl(self, key: str) -> int:
        return self.client.ttl(self._key(key))


otp_redis = NamespacedRedis(redis_client)
otp_authentication.redis = otp_redis


@pytest.fixture(scope="session", autouse=True)
def cleanup_otp_redis():
    yield
    otp_redis.clear()
    otp_redis.close()


def test_generate_otp_returns_six_digits():
    otp = otp_authentication.generate_otp()

    assert re.fullmatch(r"\d{6}", otp)


def test_otp_router_provider_returns_router():
    assert otp_auth_router is not None


def test_full_temp_token_uses_schema_field_name():
    token = otp_authentication.create_token(
        data={
            "sub": "otp-test",
            "status": "pending_2fa",
            "message": "OTP sent",
        },
        token_type=TokenType.FULL_TEMP_TOKEN,
    )

    token_fields = set(token)
    assert "full_temp_token" in token_fields, (
        f"Unexpected response fields: {sorted(token_fields)}"
    )


def test_send_otp_mail_builds_and_sends_message(monkeypatch):
    smtp_client = MagicMock()
    smtp_context = MagicMock()
    smtp_context.__enter__.return_value = smtp_client
    smtp_ssl = MagicMock(return_value=smtp_context)
    monkeypatch.setattr(otp_auth.smtplib, "SMTP_SSL", smtp_ssl)

    otp_authentication.send_otp_mail(
        user_email="recipient@example.com",
        otp="123456",
    )

    smtp_ssl.assert_called_once_with("smtp.gmail.com", 465)
    assert smtp_client.login.call_count == 1
    smtp_client.send_message.assert_called_once()
    message = smtp_client.send_message.call_args.args[0]
    assert message["Subject"] == "CODE OTP"
    assert message["To"] == "recipient@example.com"
    assert "123456" in message.get_content()


def test_otp_login_saves_code_sends_email_and_returns_temp_token(
    client,
    credentials,
    fake_test_user,
    monkeypatch,
):
    otp_redis.clear()
    sent_emails = []
    monkeypatch.setattr(
        otp_authentication,
        "send_otp_mail",
        lambda user_email, otp: sent_emails.append((user_email, otp)),
    )

    response = client.post("/auth/login", json=credentials)

    key = f"otp:{fake_test_user['id']}"
    saved_otp = otp_redis.get(key)

    assert re.fullmatch(r"\d{6}", saved_otp)
    assert sent_emails == [(fake_test_user["email"], saved_otp)]
    assert response.status_code == 200

    response_data = response.json()
    assert response_data["status"] == "pending_2fa"
    assert response_data["message"] == "OTP envoyé par email"
    assert response_data["token_type"] == "bearer"
    assert "full_temp_token" in response_data


def test_otp_verification_returns_login_tokens_and_prevents_replay(
    client,
    credentials,
    fake_test_user,
    monkeypatch,
):
    otp_redis.clear()
    sent_emails = []
    monkeypatch.setattr(
        otp_authentication,
        "send_otp_mail",
        lambda user_email, otp: sent_emails.append((user_email, otp)),
    )

    login_response = client.post("/auth/login", json=credentials)
    assert login_response.status_code == 200
    login_data = login_response.json()
    saved_otp = sent_emails[0][1]
    key = f"otp:{fake_test_user['id']}"

    invalid_response = client.post(
        "/auth/verify-otp",
        json={
            "otp": "000000",
            "temp_token": login_data["full_temp_token"],
        },
    )
    assert invalid_response.status_code == 401
    assert otp_redis.get(key) == saved_otp

    verification_response = client.post(
        "/auth/verify-otp",
        json={
            "otp": saved_otp,
            "temp_token": login_data["full_temp_token"],
        },
    )
    assert verification_response.status_code == 200
    assert {
        "access_token",
        "refresh_token",
        "token_type",
    }.issubset(verification_response.json())
    assert otp_redis.get(key) is None

    replay_response = client.post(
        "/auth/verify-otp",
        json={
            "otp": saved_otp,
            "temp_token": login_data["full_temp_token"],
        },
    )
    assert replay_response.status_code == 401


def test_otp_login_rejects_invalid_password_without_sending_email(
    client,
    fake_test_user,
    fake_user,
    monkeypatch,
):
    otp_redis.clear()
    sent_emails = []
    monkeypatch.setattr(
        otp_authentication,
        "send_otp_mail",
        lambda user_email, otp: sent_emails.append((user_email, otp)),
    )

    response = client.post(
        "/auth/login",
        json={
            "username": fake_user["username"],
            "password": "WrongPassword1!",
        },
    )

    assert response.status_code == 401
    assert sent_emails == []
    assert otp_redis.get(f"otp:{fake_test_user['id']}") is None


def test_otp_expiration_respects_millisecond_configuration(
    client,
    credentials,
    fake_test_user,
    monkeypatch,
):
    otp_redis.clear()
    monkeypatch.setattr(otp_authentication, "send_otp_mail", lambda **_: None)

    response = client.post("/auth/login", json=credentials)
    assert response.status_code == 200

    key = f"otp:{fake_test_user['id']}"
    ttl_seconds = otp_redis.ttl(key)
    expected_seconds = otp_authentication.otp_expire_time / 1000
    assert expected_seconds - 5 <= ttl_seconds <= expected_seconds
