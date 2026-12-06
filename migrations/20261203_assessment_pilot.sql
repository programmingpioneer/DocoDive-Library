-- Manual additive change. Review against the owner-authorized target first.
-- In the same connection, set @docodive_assessment_target to the exact approved
-- schema name after selecting it. Run with stop-on-error. No data is backfilled.
-- Requires effective FOREIGN KEY and CHECK enforcement. See README-ASSESSMENT-PILOT.md.

SET @docodive_assessment_check_sql = IF(LOWER(VERSION()) LIKE '%tidb%',
    'SELECT @@GLOBAL.tidb_enable_check_constraint INTO @docodive_assessment_checks',
    'SET @docodive_assessment_checks = 1');
PREPARE docodive_assessment_check FROM @docodive_assessment_check_sql;
EXECUTE docodive_assessment_check;
DEALLOCATE PREPARE docodive_assessment_check;

SET @docodive_assessment_user_type = (
    SELECT c.COLUMN_TYPE
    FROM information_schema.COLUMNS c
    JOIN information_schema.TABLES t
      ON t.TABLE_SCHEMA = c.TABLE_SCHEMA AND t.TABLE_NAME = c.TABLE_NAME
    WHERE c.TABLE_SCHEMA = DATABASE() AND c.TABLE_NAME = 'users' AND c.COLUMN_NAME = 'id'
      AND c.IS_NULLABLE = 'NO' AND c.COLUMN_KEY = 'PRI'
      AND t.TABLE_TYPE = 'BASE TABLE' AND t.ENGINE = 'InnoDB'
      AND LOWER(c.COLUMN_TYPE) REGEXP '^(tinyint|smallint|mediumint|int|bigint)([(][0-9]+[)])?( unsigned)?$'
      AND (SELECT COUNT(*) FROM information_schema.STATISTICS s
           WHERE s.TABLE_SCHEMA = c.TABLE_SCHEMA AND s.TABLE_NAME = c.TABLE_NAME
             AND s.INDEX_NAME = 'PRIMARY') = 1
);

SET @docodive_assessment_ready = COALESCE(
    BINARY DATABASE() = BINARY @docodive_assessment_target
    AND @docodive_assessment_user_type IS NOT NULL
    AND @docodive_assessment_checks = 1
    AND @@SESSION.foreign_key_checks = 1
    AND @@GLOBAL.foreign_key_checks = 1
    AND NOT EXISTS (
        SELECT 1 FROM information_schema.TABLES
        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME IN ('assessment_attempts', 'verified_activity')
    ), 0
);

SELECT DATABASE() AS selected_schema, @docodive_assessment_user_type AS parent_id_type,
       IF(@docodive_assessment_ready, 'READY', 'STOP: verify target, parent key, tables and constraint enforcement') AS preflight;

SET @docodive_assessment_sql = IF(@docodive_assessment_ready, CONCAT(
    'CREATE TABLE assessment_attempts (
        id CHAR(32) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
        user_id ', @docodive_assessment_user_type, ' NOT NULL,
        start_key CHAR(32) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
        blueprint_key VARCHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
        blueprint_revision INT UNSIGNED NOT NULL,
        snapshot TEXT NOT NULL,
        answers TEXT NOT NULL,
        edit_version INT UNSIGNED NOT NULL,
        result TEXT NULL,
        submitted_at DATETIME(6) NULL,
        created_at DATETIME(6) NOT NULL,
        PRIMARY KEY (id),
        UNIQUE KEY assessment_start_once (user_id, start_key),
        KEY assessment_owner_submission (user_id, submitted_at, id),
        CONSTRAINT assessment_reader_fk FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        CONSTRAINT assessment_snapshot_size CHECK (OCTET_LENGTH(snapshot) BETWEEN 1 AND 8192),
        CONSTRAINT assessment_answers_size CHECK (OCTET_LENGTH(answers) BETWEEN 1 AND 1024),
        CONSTRAINT assessment_result_size CHECK (result IS NULL OR OCTET_LENGTH(result) BETWEEN 1 AND 8192),
        CONSTRAINT assessment_terminal_state CHECK ((result IS NULL) = (submitted_at IS NULL))
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4'
), 'DOCODIVE_ASSESSMENT_SCHEMA_PRECONDITION_FAILED');
PREPARE docodive_assessment_statement FROM @docodive_assessment_sql;
EXECUTE docodive_assessment_statement;
DEALLOCATE PREPARE docodive_assessment_statement;

SET @docodive_assessment_sql = IF(@docodive_assessment_ready, CONCAT(
    'CREATE TABLE verified_activity (
        user_id ', @docodive_assessment_user_type, ' NOT NULL,
        source_kind VARCHAR(32) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
        source_id CHAR(32) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
        source_revision INT UNSIGNED NOT NULL,
        occurred_at DATETIME(6) NOT NULL,
        PRIMARY KEY (user_id, source_kind, source_id),
        KEY activity_owner_kind_time (user_id, source_kind, occurred_at, source_id),
        CONSTRAINT verified_activity_reader_fk FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4'
), 'DOCODIVE_ASSESSMENT_SCHEMA_PRECONDITION_FAILED');
PREPARE docodive_assessment_statement FROM @docodive_assessment_sql;
EXECUTE docodive_assessment_statement;
DEALLOCATE PREPARE docodive_assessment_statement;

SHOW CREATE TABLE assessment_attempts;
SHOW CREATE TABLE verified_activity;
SET @docodive_assessment_sql = NULL;
SET @docodive_assessment_ready = NULL;
SET @docodive_assessment_user_type = NULL;
SET @docodive_assessment_target = NULL;
SET @docodive_assessment_check_sql = NULL;
SET @docodive_assessment_checks = NULL;
