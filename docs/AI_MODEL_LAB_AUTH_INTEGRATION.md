# AI Model Lab — Authentication Integration

**Status:** Integration contract only. No auth routes, token formats or database changes are made here.

## Reuse existing authentication
The AI Model Lab must require the existing ecommerce login. It must not introduce a second username/password system or issue a separate ML Lab token.

Expected flow:
1. Guest opens the AI Model Lab route.
2. Angular redirects the guest to existing login.
3. Existing Auth Service authenticates the user and issues the established token/session.
4. Angular uses existing authentication interceptor/guard conventions.
5. Assistant-Service validates the token/session and derives identity from trusted claims or established profile validation.
6. Logout follows the existing Auth Service contract and notifies the ML Lab lifecycle so temporary resources can be cleaned.

## Security rules
- Never accept an owner ID from an Angular request body as proof of identity.
- Do not persist credentials or tokens in ML project records.
- Do not expose tokens to training workers or object-storage keys.
- Do not broaden token scopes/claims without a separate security review.
- A logout request may fail to reach the ML backend; abandoned temporary sessions therefore require server-side expiry cleanup.
- Do not invalidate unrelated active sessions unless the existing auth product explicitly defines account-wide logout.

## Compatibility and tests
Before implementation, re-check current token claims, refresh behaviour, blocklist/revocation behaviour, profile validation and logout endpoint contract.

Required regression coverage:
- Existing login, refresh, profile and logout tests continue to pass.
- Guest access to the ML Lab is blocked by frontend route guard and backend authorization.
- Expired/revoked tokens cannot access project, upload, training or prediction resources.
- User identity is derived server-side.
