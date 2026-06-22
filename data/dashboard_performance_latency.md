# Dashboard Performance and Latency

## Symptoms
Customers may report slow dashboard loading, delayed ticket counts, frozen charts, or report widgets that do not refresh.

## Expected behavior
Standard dashboards usually load within 5 seconds. Large reporting workspaces can take up to 30 seconds when filters span more than 12 months of data.

## Quick checks
1. Ask the customer to refresh the page and try an incognito/private browser window.
2. Ask whether the issue affects one user or the whole workspace.
3. Reduce the report date range to the last 30 days.
4. Disable browser extensions that block scripts.
5. Check whether the dashboard contains more than 20 widgets.
6. Ask the customer to test from a different network.

## Admin actions
Admins can clone a slow dashboard and remove high-cardinality widgets such as user-level SLA breakdowns, long date ranges, and unrestricted text filters.

## Escalation criteria
Escalate when the issue affects all users in a workspace, dashboard load time exceeds 60 seconds after filtering, or reports show incorrect counts compared with ticket search.
