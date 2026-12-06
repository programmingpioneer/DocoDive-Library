-- Additive review voting dependency. Run through the versioned runner.
-- The freshly selected target must be acknowledged in @docodive_review_target.
-- Existing tables are preserved. The runner validates them before recording success.

SET @docodive_review_user_type = (
    SELECT COLUMN_TYPE FROM information_schema.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'users' AND COLUMN_NAME = 'id'
);
SET @docodive_review_id_type = (
    SELECT COLUMN_TYPE FROM information_schema.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'reviews' AND COLUMN_NAME = 'id'
);
SET @docodive_review_ready = COALESCE(
    BINARY DATABASE() = BINARY @docodive_review_target
    AND @@SESSION.foreign_key_checks = 1 AND @@GLOBAL.foreign_key_checks = 1
    AND LOWER(@docodive_review_user_type) REGEXP '^(tinyint|smallint|mediumint|int|bigint)([(][0-9]+[)])?( unsigned)?$'
    AND LOWER(@docodive_review_id_type) REGEXP '^(tinyint|smallint|mediumint|int|bigint)([(][0-9]+[)])?( unsigned)?$'
    AND 2 = (SELECT COUNT(*) FROM information_schema.TABLES
             WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME IN ('users','reviews')
               AND TABLE_TYPE='BASE TABLE' AND ENGINE='InnoDB')
    AND 2 = (SELECT COUNT(*) FROM information_schema.STATISTICS
             WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME IN ('users','reviews') AND INDEX_NAME='PRIMARY')
    AND 2 = (SELECT COUNT(*) FROM information_schema.COLUMNS
             WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME IN ('users','reviews')
               AND COLUMN_NAME='id' AND COLUMN_KEY='PRI' AND IS_NULLABLE='NO'), 0
);
SET @docodive_review_sql = IF(@docodive_review_ready, CONCAT(
    'CREATE TABLE IF NOT EXISTS review_likes (
        id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
        user_id ', @docodive_review_user_type, ' NOT NULL,
        review_id ', @docodive_review_id_type, ' NOT NULL,
        PRIMARY KEY (id),
        UNIQUE KEY review_likes_voter_review (user_id,review_id),
        KEY review_likes_review_voter (review_id,user_id),
        CONSTRAINT review_likes_voter_fk FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        CONSTRAINT review_likes_review_fk FOREIGN KEY (review_id) REFERENCES reviews(id) ON DELETE CASCADE
    ) ENGINE=InnoDB'
), 'DOCODIVE_REVIEW_LIKES_PRECONDITION_FAILED');
PREPARE docodive_review_statement FROM @docodive_review_sql;
EXECUTE docodive_review_statement;
DEALLOCATE PREPARE docodive_review_statement;
