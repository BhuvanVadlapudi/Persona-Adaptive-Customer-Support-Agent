# Webhook Delivery Troubleshooting

## Webhook delivery behavior
CloudDesk Pro sends event webhooks for ticket creation, ticket updates, customer replies, and SLA breach events. Delivery is attempted for up to 24 hours.

## Retry schedule
If the endpoint does not return a 2xx response, CloudDesk Pro retries after approximately 1 minute, 5 minutes, 30 minutes, 2 hours, and 8 hours. After repeated failures, the webhook is marked inactive.

## Common causes of webhook failure
- Endpoint returns 401, 403, 404, or 500.
- TLS certificate is expired or invalid.
- Endpoint response takes longer than 10 seconds.
- Customer firewall blocks CloudDesk Pro IP ranges.
- Signature verification secret does not match.

## Troubleshooting steps
1. Open **Developer Console > Webhooks** and check the last delivery status.
2. Verify the endpoint URL is publicly reachable over HTTPS.
3. Confirm the endpoint responds with HTTP 200 within 10 seconds.
4. Validate the `X-CloudDesk-Signature` header using the active webhook secret.
5. Re-enable the webhook if it was disabled after repeated failures.
6. Replay a failed event from the delivery log.

## Source of truth
Webhook delivery logs in the Developer Console are the source of truth for status code, response time, attempt count, and payload ID.

## Escalation criteria
Escalate if delivery logs show no outbound attempt, if all customer endpoints fail at the same time, or if event payloads are missing required fields.
