-- Additive MySQL/TiDB schema. Apply only to the reviewed database.
CREATE TABLE IF NOT EXISTS support_articles (
 id CHAR(32) PRIMARY KEY,
 author_id BIGINT NOT NULL,
 current_revision INT NOT NULL,
 published_revision INT NULL,
 created_at DATETIME(6) NOT NULL,
 updated_at DATETIME(6) NOT NULL,
 INDEX support_articles_author (author_id, updated_at)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS support_article_revisions (
 article_id CHAR(32) NOT NULL,
 revision INT NOT NULL,
 title VARCHAR(160) NOT NULL,
 body TEXT NOT NULL,
 kind VARCHAR(24) NOT NULL,
 state VARCHAR(24) NOT NULL,
 author_id BIGINT NOT NULL,
 reviewed_by BIGINT NULL,
 reviewed_at DATETIME(6) NULL,
 published_by BIGINT NULL,
 published_at DATETIME(6) NULL,
 created_at DATETIME(6) NOT NULL,
 PRIMARY KEY (article_id, revision),
 INDEX support_revision_queue (state, created_at)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS support_tickets (
 id CHAR(32) PRIMARY KEY,
 title VARCHAR(160) NOT NULL,
 body TEXT NOT NULL,
 kind VARCHAR(24) NOT NULL,
 priority VARCHAR(12) NOT NULL,
 state VARCHAR(24) NOT NULL,
 created_by BIGINT NOT NULL,
 assignee_id BIGINT NULL,
 book_id BIGINT NULL,
 inbox_kind VARCHAR(12) NULL,
 inbox_id BIGINT NULL,
 created_at DATETIME(6) NOT NULL,
 updated_at DATETIME(6) NOT NULL,
 INDEX support_ticket_queue (state, updated_at)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS support_workflow_events (
 id CHAR(32) PRIMARY KEY,
 subject_kind VARCHAR(12) NOT NULL,
 subject_id CHAR(32) NOT NULL,
 revision INT NULL,
 action VARCHAR(24) NOT NULL,
 actor_id BIGINT NOT NULL,
 note TEXT NOT NULL,
 created_at DATETIME(6) NOT NULL,
 INDEX support_event_history (subject_kind, subject_id, created_at),
 INDEX support_event_activity (subject_kind, created_at)
) ENGINE=InnoDB;
