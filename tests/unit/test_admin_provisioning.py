import pytest

from app.extensions import db
from app.models.user import User
from app.services.admin_provisioning_service import (
    AdminProvisioningError,
    provision_existing_admin,
)


def create_user(email, role="user"):
    user = User(email=email, role=role)
    user.set_password("StrongPass123!")
    db.session.add(user)
    db.session.commit()
    return user


def test_provisions_existing_user_as_admin(app):
    with app.app_context():
        user = create_user("customer@example.com", "user")

        result = provision_existing_admin(
            "customer@example.com",
            "customer@example.com",
            "Approved initial administrator",
        )

        assert result["status"] == "promoted"
        assert result["user_id"] == user.id
        assert result["previous_role"] == "user"
        assert user.role == "admin"


def test_provisions_existing_seller_as_admin(app):
    with app.app_context():
        user = create_user("seller@example.com", "seller")

        result = provision_existing_admin(
            "seller@example.com",
            "seller@example.com",
            "Approved seller administrator",
        )

        assert result["status"] == "promoted"
        assert result["previous_role"] == "seller"
        assert user.role == "admin"


def test_existing_admin_provisioning_is_idempotent(app):
    with app.app_context():
        user = create_user("admin@example.com", "admin")

        result = provision_existing_admin(
            "admin@example.com",
            "admin@example.com",
            "Repeat-safe verification",
        )

        assert result["status"] == "already_admin"
        assert user.role == "admin"


@pytest.mark.parametrize(
    ("email", "confirmation", "reason"),
    [
        ("", "", "valid reason"),
        ("not-an-email", "not-an-email", "valid reason"),
        ("user@example.com", "other@example.com", "valid reason"),
        ("user@example.com", "user@example.com", "short"),
    ],
)
def test_rejects_invalid_provisioning_input(app, email, confirmation, reason):
    with app.app_context():
        with pytest.raises(AdminProvisioningError):
            provision_existing_admin(email, confirmation, reason)


def test_does_not_create_missing_account(app):
    with app.app_context():
        with pytest.raises(AdminProvisioningError, match="No existing account"):
            provision_existing_admin(
                "missing@example.com",
                "missing@example.com",
                "Approved initial administrator",
            )
        assert User.query.filter_by(email="missing@example.com").first() is None


def test_rejects_unsupported_existing_role(app):
    with app.app_context():
        user = create_user("blocked@example.com", "service")

        with pytest.raises(AdminProvisioningError, match="unsupported current role"):
            provision_existing_admin(
                "blocked@example.com",
                "blocked@example.com",
                "Approved initial administrator",
            )

        assert user.role == "service"


def test_provisioning_cli_help_works_without_pythonpath(tmp_path):
    """Smoke-test the documented direct CLI invocation without PYTHONPATH."""
    import os
    import subprocess
    import sys
    from pathlib import Path

    repository_root = Path(__file__).resolve().parents[2]
    script = repository_root / "scripts" / "provision_admin.py"
    environment = os.environ.copy()
    environment.pop("PYTHONPATH", None)

    completed = subprocess.run(
        [sys.executable, str(script), "--help"],
        cwd=tmp_path,
        env=environment,
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )

    assert completed.returncode == 0, completed.stderr
    assert "--confirm-email" in completed.stdout
    assert "--reason" in completed.stdout
