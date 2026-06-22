# API Authentication Errors

## Overview
This article helps developers troubleshoot API authentication failures for CloudDesk Pro REST APIs.

## Supported authentication
CloudDesk Pro uses bearer tokens in the `Authorization` header.

```http
Authorization: Bearer <api_token>
```

API tokens are created in **Developer Console > API Tokens**. Tokens inherit the permissions of the user who created them unless a service account token is used.

## Common error codes
| Status | Error code | Meaning | Action |
|---|---|---|---|
| 401 | `missing_token` | Authorization header is missing | Add a bearer token header |
| 401 | `invalid_token` | Token is expired, revoked, or malformed | Generate a new token |
| 403 | `insufficient_scope` | Token lacks required permission | Add scope or use correct service account |
| 429 | `rate_limited` | Too many requests | Use exponential backoff |

## Step-by-step debugging
1. Confirm the header uses `Bearer` and not `Token`, `Basic`, or a raw token.
2. Confirm there are no extra spaces or line breaks in the token.
3. Confirm the token belongs to the same workspace as the resource being requested.
4. Check the required scopes in the endpoint documentation.
5. Rotate the token if it was exposed in logs or code.
6. Retry with a minimal request using `curl`.

## Example curl test
```bash
curl -H "Authorization: Bearer $CLOUDDESK_TOKEN" \
  https://api.clouddeskpro.example/v1/tickets
```

## Escalation guidance
Escalate if multiple valid tokens fail across the same workspace, if the API returns inconsistent status codes, or if the customer reports possible token compromise.
