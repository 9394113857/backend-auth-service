"""Promote an existing account to Admin from an authorized operator shell.

Example:
python scripts/provision_admin.py \\
  --email admin@example.com \\
  --confirm-email admin@example.com \\
  --reason "Initial platform administrator"
"""

import argparse
from pathlib import Path
import sys

# Make the repository root importable when this file is executed directly.
# This keeps the documented command working without requiring PYTHONPATH=.
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from app import create_app
from app.services.admin_provisioning_service import (
    AdminProvisioningError,
    provision_existing_admin,
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Promote an existing Auth Service account to Admin."
    )
    parser.add_argument("--email", required=True, help="Existing account email to promote.")
    parser.add_argument(
        "--confirm-email",
        required=True,
        help="Repeat the exact target email to prevent accidental promotion.",
    )
    parser.add_argument(
        "--reason",
        required=True,
        help="Operator reason for the promotion (minimum 8 characters).",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    app = create_app()

    try:
        with app.app_context():
            result = provision_existing_admin(
                email=args.email,
                confirmation_email=args.confirm_email,
                reason=args.reason,
            )
    except AdminProvisioningError as exc:
        print(f"Admin provisioning rejected: {exc}", file=sys.stderr)
        return 1
    except Exception:
        # Avoid printing database URLs, credentials, or internal exception data.
        print(
            "Admin provisioning failed. Check the Auth Service operator logs.",
            file=sys.stderr,
        )
        return 1

    print(f"Status: {result['status']}")
    print(f"User ID: {result['user_id']}")
    print(f"Email: {result['email']}")
    print(f"Role: {result['role']}")
    if result["status"] == "promoted":
        print(f"Previous role: {result['previous_role']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
