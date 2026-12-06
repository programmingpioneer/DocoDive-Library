-- Additive TiDB / MySQL tables. Apply manually to one reviewed database.
-- Requires the existing users, site settings and 20261029_studio_accounts tables.
-- Does not alter or delete users, content, legacy roles, or owner settings.
-- All timestamps are UTC. Explicit active=0 rows override legacy Studio grants.
CREATE TABLE IF NOT EXISTS team_grants (
 user_id BIGINT NOT NULL, role VARCHAR(16) NOT NULL, active TINYINT NOT NULL DEFAULT 1,
 granted_by BIGINT NOT NULL, updated_at DATETIME(6) NOT NULL,
 PRIMARY KEY(user_id,role), INDEX team_grants_updated(updated_at), INDEX team_grants_active(role,active)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS team_invitations (
 token_hash CHAR(64) PRIMARY KEY, email VARCHAR(254) NOT NULL, roles VARCHAR(64) NOT NULL,
 invited_by BIGINT NOT NULL, created_at DATETIME(6) NOT NULL, expires_at DATETIME(6) NOT NULL,
 accepted_at DATETIME(6), accepted_by BIGINT, revoked_at DATETIME(6),
 INDEX team_invite_email(email,expires_at), INDEX team_invite_expiry(expires_at), INDEX team_invite_created(created_at)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS team_sessions (
 token_hash CHAR(64) PRIMARY KEY, user_id BIGINT NOT NULL, workspace VARCHAR(16) NOT NULL,
 pw_fingerprint CHAR(64) NOT NULL, created_at DATETIME(6) NOT NULL, expires_at DATETIME(6) NOT NULL,
 last_seen DATETIME(6) NOT NULL, last_activity DATETIME(6) NOT NULL,
 active_seconds BIGINT NOT NULL DEFAULT 0, last_seq BIGINT NOT NULL DEFAULT 0,
 was_active TINYINT NOT NULL DEFAULT 0, ended_at DATETIME(6), end_reason VARCHAR(32),
 INDEX team_session_user(user_id,workspace), INDEX team_session_activity(ended_at,last_activity),
 INDEX team_session_expiry(expires_at), INDEX team_session_created(created_at)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS team_events (
 id BIGINT AUTO_INCREMENT PRIMARY KEY, event VARCHAR(40) NOT NULL,
 actor_id BIGINT, subject_id BIGINT, created_at DATETIME(6) NOT NULL,
 INDEX team_event_created(created_at), INDEX team_event_actor(actor_id,created_at)
) ENGINE=InnoDB;
-- Durable private responder attribution contains no reply body, email, IP or token.
-- Public content continues to use the existing Official identity / columns.
CREATE TABLE IF NOT EXISTS team_reply_audit (
 id BIGINT AUTO_INCREMENT PRIMARY KEY, actor_id BIGINT NOT NULL, public_user_id BIGINT NOT NULL,
 target_kind VARCHAR(16) NOT NULL, target_id BIGINT NOT NULL, reply_id BIGINT NOT NULL,
 request_key VARCHAR(100) NOT NULL UNIQUE, created_at DATETIME(6) NOT NULL,
 INDEX team_reply_target(target_kind,target_id), INDEX team_reply_created(created_at),
 INDEX team_reply_actor(actor_id,created_at)
) ENGINE=InnoDB;
