from datetime import timedelta
from app.core.security import (
    get_password_hash, verify_password,
    create_token, decode_token, is_token_expired,
    get_token_remaining_seconds,
    create_access_token, create_refresh_token
)

def test_password_hashing_and_verification():
    raw = "MySuperSecretPassword123!"
    hashed = get_password_hash(raw)
    assert hashed != raw
    assert verify_password(raw, hashed) is True
    assert verify_password("WrongPassword123!", hashed) is False

def test_token_type_safety():
    access_tok = create_access_token("user_123", "user@example.com")
    refresh_tok = create_refresh_token("user_123")

    # Access token cannot be decoded as refresh
    assert decode_token(access_tok, expected_type="access") is not None
    assert decode_token(access_tok, expected_type="refresh") is None

    # Refresh token cannot be decoded as access
    assert decode_token(refresh_tok, expected_type="refresh") is not None
    assert decode_token(refresh_tok, expected_type="access") is None

def test_expired_token():
    valid_tok = create_token(subject="user_123", token_type="access", expires_delta=timedelta(minutes=10))
    expired_tok = create_token(
        subject="user_123",
        token_type="access",
        expires_delta=timedelta(seconds=-10)
    )
    assert decode_token(expired_tok, expected_type="access") is None
    assert is_token_expired(expired_tok, expected_type="access") is True
    assert is_token_expired(valid_tok, expected_type="access") is False


def test_rate_limiter_redis_fallback_and_sliding_window():
    from app.core.rate_limit import RateLimiter

    # Even if an unreachable Redis URL is supplied, RateLimiter falls back to in-memory with zero downtime
    limiter = RateLimiter(redis_url="redis://127.0.0.1:6399/0")
    assert limiter.active_backend == "in_memory_sliding_window"

    key = "login:test@example.com"
    limiter.reset(key)
    assert limiter.is_rate_limited(key, max_attempts=3, window_seconds=60) is False

    limiter.record_attempt(key)
    limiter.record_attempt(key)
    assert limiter.is_rate_limited(key, max_attempts=3, window_seconds=60) is False

    limiter.record_attempt(key)
    assert limiter.is_rate_limited(key, max_attempts=3, window_seconds=60) is True

    limiter.reset(key)
    assert limiter.is_rate_limited(key, max_attempts=3, window_seconds=60) is False


def test_access_token_payload_claims():
    user_id = "user_demo_789"
    email = "demo@versionrag.dev"
    token = create_access_token(subject=user_id, email=email)
    payload = decode_token(token, expected_type="access")

    assert payload is not None
    assert payload.get("sub") == user_id
    assert payload.get("email") == email
    assert payload.get("type") == "access"
    assert "exp" in payload
    assert "iat" in payload


def test_get_token_remaining_seconds():
    """Validates remaining lifetime calculation for active, expired, and mismatched tokens."""
    valid_tok = create_token(subject="user_123", token_type="access", expires_delta=timedelta(minutes=5))
    remaining = get_token_remaining_seconds(valid_tok, expected_type="access")
    assert 250 <= remaining <= 300

    # Wrong token type returns 0
    assert get_token_remaining_seconds(valid_tok, expected_type="refresh") == 0

    # Expired token returns 0
    expired_tok = create_token(subject="user_123", token_type="access", expires_delta=timedelta(seconds=-5))
    assert get_token_remaining_seconds(expired_tok, expected_type="access") == 0
    assert get_token_remaining_seconds("not.a.valid.jwt") == 0


def test_rate_limiter_remaining_attempts():
    """Validates remaining attempt tracking and floor-at-zero clamping."""
    from app.core.rate_limit import RateLimiter

    limiter = RateLimiter(redis_url=None)
    key = "otp:test@versionrag.dev"
    limiter.reset(key)

    assert limiter.get_remaining_attempts(key, max_attempts=3, window_seconds=60) == 3
    limiter.record_attempt(key)
    assert limiter.get_remaining_attempts(key, max_attempts=3, window_seconds=60) == 2
    limiter.record_attempt(key)
    limiter.record_attempt(key)
    limiter.record_attempt(key)
    assert limiter.get_remaining_attempts(key, max_attempts=3, window_seconds=60) == 0


def test_email_service_otp_and_synthetic_domains():
    """Validates numeric OTP generation and synthetic test domain classification."""
    from app.services.email_service import EmailService

    otp = EmailService.generate_otp(length=6)
    assert len(otp) == 6
    assert otp.isdigit()

    assert EmailService.is_synthetic_address("demo@versionrag.dev") is True
    assert EmailService.is_synthetic_address("user@example.com") is True
    assert EmailService.is_synthetic_address("realuser@gmail.com") is False


def test_email_service_mask_email():
    """Validates EmailService.mask_email hides local-part characters safely."""
    from app.services.email_service import EmailService

    assert EmailService.mask_email("engineer@versionrag.dev") == "e******r@versionrag.dev"
    assert EmailService.mask_email("ab@example.com") == "**@example.com"
    assert EmailService.mask_email("invalid-address") == "***"

