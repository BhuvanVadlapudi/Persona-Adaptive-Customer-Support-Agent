# Email Notifications Setup

## Notification types
CloudDesk Pro supports ticket assignment alerts, customer reply alerts, SLA warning alerts, weekly digest emails, and billing notifications.

## User notification settings
Users can update notification preferences from **Profile > Notifications**. They can choose email, in-app, or both.

## Admin notification settings
Admins can configure workspace-wide notification rules under **Admin Console > Automation > Notifications**.

## Missing notification emails
1. Confirm the user has not disabled that notification type.
2. Check spam, junk, promotions, and quarantine folders.
3. Confirm the email address is verified.
4. Ask the email administrator to allowlist `notifications@clouddeskpro.example`.
5. Review automation rules that may suppress duplicate notifications.

## Duplicate notifications
Duplicate notifications usually occur when both a personal rule and a workspace automation rule send alerts for the same ticket event.

## Escalation criteria
Escalate if notification logs show sent status but no email arrives across multiple users, or if billing/security notification delivery is impacted.
