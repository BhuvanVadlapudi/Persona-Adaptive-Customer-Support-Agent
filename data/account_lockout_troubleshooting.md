# Account Lockout Troubleshooting

## Symptoms
Customers may report that they see “Your account is temporarily locked,” repeated multi-factor authentication prompts, or an invalid login error even after entering the correct password.

## Common causes
- Five incorrect password attempts within 10 minutes.
- Password reset link was opened after expiration.
- Multi-factor authentication code was entered incorrectly several times.
- Corporate SSO policy is denying access.
- The user was deactivated by an organization admin.

## Resolution steps
1. Confirm whether the customer signs in with password login or SSO.
2. If password login is used, ask the user to wait 15 minutes and retry once.
3. Ask the user to request a fresh password reset link.
4. Ask the organization admin to check **Admin Console > Users > Status**.
5. For MFA problems, ask the user to use a backup code or recovery method.
6. For SSO users, verify that the identity provider assignment includes CloudDesk Pro.

## Admin unlock path
Admins can unlock a user from **Admin Console > Users > Select User > Security > Unlock Account**. The unlock action is available only to Owner and Admin roles.

## Human escalation triggers
Escalate if the user cannot complete identity verification, if the account has suspicious activity, if admin privileges are disputed, or if a deactivated user needs access to company data.
