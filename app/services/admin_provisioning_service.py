"""Operator-only Admin role provisioning.

This service deliberately promotes an existing account; it never creates users,
sets passwords, or exposes an HTTP endpoint.
"""

from flask import current_app
from sqlalchemy import func

from app.extensions import db
from app.models.user import User


class AdminProvisioningError(ValueError):
    """Raised when an Admin promotion request is unsafe or invalid."""


def provision_existing_admin(email: str, confirmation_email: str, reason: str) -> dict:
    """Promote an existing user/seller account after an explicit CLI confirmation.

    The confirmation value must match the normalized target email. Re-running
    the operation for an existing Admin is safe and returns an idempotent result.
    """
    normalized_email = (email or "").strip().lower()
    normalized_confirmation = (confirmation_email or "").strip().lower()
    normalized_reason = (reason or "").strip()

    if not normalized_email or "@" not in normalized_email:
        raise AdminProvisioningError("A valid target email is required.")
    if normalized_confirmation != normalized_email:
        raise AdminProvisioningError("Confirmation email does not match target email.")
    if len(normalized_reason) < 8:
        raise AdminProvisioningError("A provisioning reason of at least 8 characters is required.")

    user = User.query.filter(func.lower(User.email) == normalized_email).with_for_update().first()
    if user is None:
        raise AdminProvisioningError(
            "No existing account was found. Create the account through the normal registration flow first."
        )

    current_role = (user.role or "user").strip().lower()
    if current_role == "admin":
        return {
            "status": "already_admin",
            "user_id": user.id,
            "email": user.email,
            "role": "admin",
        }

    if current_role not in {"user", "seller"}:
        raise AdminProvisioningError(
            f"Cannot promote an account with unsupported current role: {current_role!r}."
        )

    previous_role = current_role
    user.role = "admin"
    db.session.commit()

    current_app.logger.warning(
        "ADMIN_PROVISIONED user_id=%s target_email=%s previous_role=%s reason=%s",
        user.id,
        user.email,
        previous_role,
        normalized_reason,
    )

    return {
        "status": "promoted",
        "user_id": user.id,
        "email": user.email,
        "previous_role": previous_role,
        "role": "admin",
    }
