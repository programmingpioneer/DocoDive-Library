-- Apply to the selected DocoDive database after the existing team workspace migration.
-- This adds the moderation audit table and changes no existing records.
CREATE TABLE IF NOT EXISTS community_removals (
    reference CHAR(24) NOT NULL PRIMARY KEY,
    actor_id BIGINT NOT NULL,
    author_id BIGINT,
    target_kind VARCHAR(24) NOT NULL,
    target_id BIGINT NOT NULL,
    reason VARCHAR(1000) NOT NULL,
    mail_key VARCHAR(100),
    created_at DATETIME(6) NOT NULL,
    INDEX community_removals_created (created_at, reference),
    INDEX community_removals_actor (actor_id, created_at, reference)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
