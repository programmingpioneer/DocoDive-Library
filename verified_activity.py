"""Record server-verified source outcomes inside their existing SQL transaction."""


def record_assessment_submission(cursor, *, user_id, attempt_id, revision, occurred_at):
    """Record one owned, immutable submission. The caller also commits the result."""
    cursor.execute(
        "INSERT INTO verified_activity (user_id,source_kind,source_id,source_revision,occurred_at) "
        "VALUES (%s,%s,%s,%s,%s)",
        (user_id, "assessment_submitted", attempt_id, revision, occurred_at),
    )
