# Integrations Troubleshooting

## Supported integrations
CloudDesk Pro supports Slack, Microsoft Teams, Jira, GitHub, Salesforce, HubSpot, and Zapier integrations.

## Common integration symptoms
- Tickets are not posted to Slack or Teams.
- Jira issue creation fails.
- Salesforce contact sync is delayed.
- GitHub issue links are missing.
- Zapier trigger does not fire.

## General troubleshooting steps
1. Confirm the integration is enabled in **Admin Console > Integrations**.
2. Confirm the connected account still has permission.
3. Reconnect the integration if the token is expired.
4. Check field mappings for required fields.
5. Review the integration activity log for error codes.
6. Run a test sync after fixing permissions or mappings.

## GitHub integration notes
The GitHub integration requires repository read access and issue write access. If a repository was transferred to another organization, reconnect the integration.

## Salesforce integration notes
Salesforce sync can take up to 30 minutes for large contact lists. Required fields must be mapped before records can sync.

## Escalation criteria
Escalate if activity logs show no attempt, if multiple integrations fail at the same time, or if OAuth permissions appear correct but token refresh repeatedly fails.
