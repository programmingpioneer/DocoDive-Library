# Official Support workspace: local setup and TiDB migration

Updated 13 November 2026. The SQL has not been applied to any configured database by this change.

## Apply

1. Back up the selected database using your normal TiDB backup/export process. Keep the current application revision for rollback.
2. In TiDB SQL Editor select the intended database. Check it with `SELECT DATABASE();`. Your production database was previously named `docodive_db`; verify the selection rather than creating a second schema.
3. Run **all statements** in `migrations/20261112_team_workspace.sql`. It adds five tables. It does not alter existing users, books or account security tables. The earlier `20261029_studio_accounts.sql` migration is a prerequisite.
4. Verify:

```sql
SELECT table_name
FROM information_schema.tables
WHERE table_schema = DATABASE()
  AND table_name IN ('team_grants','team_invitations','team_sessions','team_events','team_reply_audit')
ORDER BY table_name;
```

Expect five names. `CREATE TABLE IF NOT EXISTS` does not repair an incompatible existing table; inspect an unexpected existing definition separately.

5. Restart the local application. Studio admins sign in at `/admin-studio/login`. Support teammates sign in at `/admin-studio/support-team/login`. Both use a verified personal account and email OTP. Owner identity comes from the existing `official_user_id` setting.
6. The owner manages Support invitations at `/admin-studio/support-team`. Invitations expire after 48 hours and must match the accepting account's verified email. A failed invitation email revokes the invitation and reports failure.

## Support tickets and Help content

If Support shows **Support tickets setup needed**, run every statement in `migrations/20261114_support_operations.sql` on the TiDB database used by the affected deployment. Staging and production may use different databases. The migration adds the tables for tickets, help articles, revisions and workflow history. A `1050 ... already exists` warning is expected for a table that is already present.

```sql
SELECT DATABASE();

SELECT table_name
FROM information_schema.tables
WHERE table_schema = DATABASE()
  AND table_name IN ('support_tickets', 'support_workflow_events',
                     'support_articles', 'support_article_revisions')
ORDER BY table_name;
```

Expect all four table names. Refresh the Support tickets page and submit again. If the message persists, compare the database selected in TiDB with the app's configured database and check the application log for `Support workflow table missing`.

## Permissions and public identity

- `/admin-studio/` requires the independent Studio grant and a valid Studio session.
- `/official-support/` requires an Official Support grant and a valid Support session.
- Existing `studio_admin_ids` remain Studio grants until explicitly revoked. Revoked rows override this legacy list. The team directory includes legacy administrators.
- Only the owner can invite, revoke invitations or revoke permissions. Re-invite a revoked teammate to grant access again; no shared Official password is required.
- The Official account has a dedicated operational menu. Personal history, favorites, points and streak activity are excluded or unavailable. Team members' ordinary reading activity outside workspaces remains personal reader activity.
- Official replies use the configured Official public identity. Private audit records retain the actual actor ID. Both legacy Studio reply endpoints and the new workspace use this service. Gold labels identify Studio admins; blue labels identify Support access.

## Activity and retention

Active workspace time is approximate, not a timesheet. It requires a visible, focused tab and recent trusted interaction. The server measures intervals, caps credit and rejects repeated sequence numbers. Idle/background gaps are excluded. Sessions expire after 30 minutes idle or eight hours total; password changes and revoked access are checked server-side. Abrupt browser exits are recorded as timeouts by maintenance, rather than invented logout events.

Run the existing maintenance command from the configured environment on a one-minute schedule:

```powershell
python -m flask --app app account-maintenance
```

This existing command also processes approved account deletion, account retention and queued mail. Do not run it against a database unless that operational work is intended. The local `python app.py` worker already invokes it. Production scheduling remains an operator action. Without scheduled maintenance, expired sessions are denied on access, but inactive audit rows are not physically pruned on schedule.

The same worker queues the private DocoDive operations emails for the verified workspace owner. Daily reports become due at 8:00 a.m. Pakistan time and cover the most recent completed UTC day. Weekly reports become due Monday at 8:00 a.m. Pakistan time and cover the previous UTC Monday through Sunday. Delivery uses the existing mail outbox and configured sender. Each period has one queue key. On restart, the worker checks the most recent due daily and weekly periods.

For a removal request, check `support_tickets` and `support_workflow_events` first if you see the setup message above. A temporary database error offers a retry with the original reason and request key.

Detailed team events, reply attribution, expired invitations and expired session rows are pruned after 90 days in bounded batches. Public reply bodies remain in their existing content tables. No email addresses, passwords, OTPs or IP addresses are stored in the team event/session/reply audit tables. Dashboard totals are explicitly labeled as all-time, last 30 days, or lifetime book counters; historical likes are not fabricated.

## Safe rollback

1. Stop new workspace activity. Export the five new tables and the `official_user_id` / `studio_admin_ids` settings through your normal backup process.
2. Revoke or end active workspace sessions and preserve the audit export. Review explicit `team_grants.active=0` revocations before reverting code: older code only understands `studio_admin_ids` and could otherwise restore a legacy administrator's access.
3. Revert this application revision. Leave the five additive tables in place; they do not affect older application code. This is the preferred rollback and does not delete users or content.
4. Drop new tables only after a separate reviewed backup/retention decision. No automatic DROP script is supplied or executed.

Database reachability, TiDB DDL execution, real invitation/OTP delivery and deployment have not been tested against your services. Local tests use disposable SQLite/fakes and do not import configured `app.py`.
