# SSO and SAML Setup

## Availability
SAML SSO is available on Enterprise workspaces. Only Workspace Owners can enable or disable SSO.

## Setup steps
1. Open **Admin Console > Security > Single Sign-On**.
2. Select **SAML 2.0**.
3. Copy the CloudDesk Pro Assertion Consumer Service URL and Entity ID.
4. Add these values to the identity provider application.
5. Upload the identity provider metadata XML to CloudDesk Pro.
6. Map the email attribute to the user email address.
7. Test with a non-owner account before enforcing SSO.

## Common SAML errors
- `invalid_audience`: Entity ID mismatch.
- `invalid_signature`: Certificate mismatch or expired certificate.
- `missing_email`: Email attribute is not mapped.
- `clock_skew`: Identity provider and CloudDesk Pro timestamps differ by more than 5 minutes.

## Rollback plan
Keep at least one Owner account with password login enabled until SSO is verified. If all users are locked out, escalate to human support for identity verification.

## Escalation criteria
Escalate emergency lockout, expired certificates affecting all users, domain ownership disputes, or any request to bypass identity verification.
