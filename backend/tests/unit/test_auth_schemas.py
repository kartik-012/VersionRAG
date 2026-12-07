import pytest
from pydantic import ValidationError
from app.schemas.auth import UserCreate
from app.schemas.document import sanitize_version_tag, DocumentVersionBase

def test_user_create_validation_success():
    data = {
        "email": "engineer@company.com",
        "full_name": "Senior Engineer",
        "password": "ValidPassword123"
    }
    user = UserCreate(**data)
    assert user.email == "engineer@company.com"

def test_user_create_password_too_short():
    with pytest.raises(ValidationError):
        UserCreate(
            email="engineer@company.com",
            full_name="Senior Engineer",
            password="Short1"  # < 10 chars
        )

def test_user_create_password_missing_uppercase():
    with pytest.raises(ValidationError):
        UserCreate(
            email="engineer@company.com",
            full_name="Senior Engineer",
            password="nouppercase12345"
        )

def test_user_create_password_missing_digit():
    with pytest.raises(ValidationError):
        UserCreate(
            email="engineer@company.com",
            full_name="Senior Engineer",
            password="NoDigitPasswordHere"
        )


def test_document_version_tag_sanitization():
    """Validates sanitize_version_tag prefixing, trimming, and default fallbacks."""
    assert sanitize_version_tag("15.14.0") == "v15.14.0"
    assert sanitize_version_tag("v16.0.0") == "v16.0.0"
    assert sanitize_version_tag("   2.4.1   ") == "v2.4.1"
    assert sanitize_version_tag("") == "v1.0.0"


def test_document_version_base_validation():
    """Validates DocumentVersionBase automatic version_tag sanitation."""
    ver = DocumentVersionBase(version_tag="18.2.0")
    assert ver.version_tag == "v18.2.0"

    ver2 = DocumentVersionBase(version_tag="  v20.0.1  ")
    assert ver2.version_tag == "v20.0.1"


def test_slugify_project_name():
    """Validates slugify_project_name generates clean URL-safe slugs."""
    from app.schemas.project import slugify_project_name

    assert slugify_project_name("Node.js Documentation") == "nodejs-documentation"
    assert slugify_project_name("FastAPI & Python 3.12") == "fastapi-python-312"
    assert slugify_project_name("   Spaces   &   Tabs   ") == "spaces-tabs"
    assert slugify_project_name("") == "project"


def test_password_reset_confirm_policy():
    """Validates PasswordResetConfirm enforces shared uppercase and digit password rules."""
    from app.schemas.auth import PasswordResetConfirm

    valid = PasswordResetConfirm(token="tok-abc", new_password="ResetPassword123")
    assert valid.token == "tok-abc"

    with pytest.raises(ValidationError):
        PasswordResetConfirm(token="tok-abc", new_password="alllowercase123")

    with pytest.raises(ValidationError):
        PasswordResetConfirm(token="tok-abc", new_password="NoDigitsPassword")


