# Auth Service — Admin Authorization and Provisioning

## Current role model

The Auth Service stores a role on each user record. Current application roles are
`user`, `seller`, and `admin`. Login and refresh issue access tokens using
the role currently stored in the database. Public registration always creates a
`user` account and rejects attempts to request a privileged role.

## Provisioning policy

Admin promotion is an operator-only operation. There is intentionally no public
HTTP endpoint for creating or promoting Admin accounts.

The supported workflow promotes an **existing** account. It does not create an
account, generate or reset a password, or return authentication tokens.

Run the command only from an authorized operator environment with the intended
Auth Service database configuration:

```bash
python scripts/provision_admin.py \
  --email admin@example.com \
  --confirm-email admin@example.com \
  --reason "Initial platform administrator"
```

Safety checks:
- Both email arguments must match after trimming and lowercasing.
- The target account must already exist.
- The reason must contain at least eight characters.
- Only existing `user` and `seller` roles can be promoted.
- An account that is already Admin is treated as an idempotent success.
- The operation writes a warning-level audit log containing the target account,
  previous role, and operator-supplied reason.
- The command does not print passwords, JWTs, database URLs, or secret values.

Create an account through the normal registration process first if it does not
already exist. Verify the account identity out of band before running this command.

## Token and role-change behaviour

Access tokens carry a role claim at issuance. Refresh reads the current role
from the database and places that current role in the newly issued access token.
An already-issued access token can continue to carry its former role until it
expires or is revoked. The current configuration sets access-token expiry to
one minute; verify the deployed configuration before relying on that window.

The JWT blocklist checks revoked token IDs on protected Auth Service endpoints.
Other microservices independently validate tokens and enforce their own
authorization rules. Immediate cross-service role revocation is not guaranteed
by changing the Auth Service database alone; that requires a coordinated
authorization design across services and is outside this provisioning change.

## Database and deployment scope

This change reuses the existing `users.role` column. It does not add tables,
columns, migrations, routes, environment variables, or production accounts.
Do not run the command against production until the target account and
environment have been explicitly approved.

## Verification

Run the Auth Service test suite:

```bash
PYTHONPATH=. pytest -v
```

The focused tests cover existing user and seller promotion, repeat-safe
provisioning, invalid confirmation, missing accounts, and unsupported roles.
Existing role-claim tests continue to protect public registration and token
issuance behaviour.
