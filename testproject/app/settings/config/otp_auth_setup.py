from elrahapi.authentication.token import Token
from elrahapi.exception.auth_exception import INACTIVE_USER_CUSTOM_HTTP_EXCEPTION
from elrahapi.exception.exceptions_utils import raise_custom_http_exception
from elrahapi.otp_setup.otp_auth import OTPAuthManager, OTPAuthRouterProvider
from elrahapi.otp_setup.schemas import OTPVerification
from elrahapi.utility.types import ElrahSession
from fastapi import Depends, status
from redis import Redis

from app.settings.auth.cruds import user_crud_models
from app.settings.config.auth_config import auth_handler
from app.settings.config.database_config import session_manager
from app.settings.config.env_config import settings


if not settings.redis_url:
    raise ValueError("REDIS_URL must be configured to use OTP authentication")

redis_client = Redis.from_url(settings.redis_url, decode_responses=True)

otp_authentication = OTPAuthManager(
    session_manager=session_manager,
    authentication_models=user_crud_models,
    redis=redis_client,
    auth_handler=auth_handler,
)

otp_auth_router = OTPAuthRouterProvider(
    otp_authentication=otp_authentication,
).get_auth_router()

_CONSUME_OTP_SCRIPT = """
local stored_otp = redis.call("GET", KEYS[1])
if stored_otp and stored_otp == ARGV[1] then
    return redis.call("DEL", KEYS[1])
end
return 0
"""


@otp_auth_router.post("/verify-otp", response_model=Token)
async def verify_otp(
    verification: OTPVerification,
    session: ElrahSession = Depends(session_manager.yield_session),
):
    payload = otp_authentication.auth_handler.validate_token(
        verification.temp_token
    )
    sub = payload.get("sub")
    if not sub or payload.get("status") != "pending_2fa":
        raise_custom_http_exception(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid OTP verification token",
        )

    user = await otp_authentication.get_user_by_sub(sub=sub, session=session)
    if not user.is_active:
        raise INACTIVE_USER_CUSTOM_HTTP_EXCEPTION

    otp_consumed = otp_authentication.redis.eval(
        _CONSUME_OTP_SCRIPT,
        1,
        f"otp:{sub}",
        verification.otp,
    )
    if not otp_consumed:
        raise_custom_http_exception(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired OTP",
        )

    return otp_authentication.build_login_token(
        access_token_data=user.build_access_token_data(
            authentication=otp_authentication
        ),
        refresh_token_data=user.build_refresh_token_data(
            authentication=otp_authentication
        ),
    )
