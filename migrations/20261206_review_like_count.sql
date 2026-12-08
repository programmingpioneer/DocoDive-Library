-- DATABASE CHANGE — NOT READY TO EXECUTE ON STAGING.
-- Owner-run after review_likes and recovery verification, with review writers paused.
-- The operator sets @docodive_review_count_target to the independently verified schema.

SET @docodive_review_count_missing = NOT EXISTS (
    SELECT 1 FROM information_schema.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'reviews' AND COLUMN_NAME = 'like_count'
);

SET @docodive_review_count_ready = COALESCE(
    BINARY DATABASE() = BINARY @docodive_review_count_target
    AND @@SESSION.autocommit = 1
    AND @@SESSION.foreign_key_checks = 1 AND @@GLOBAL.foreign_key_checks = 1
    AND 3 = (SELECT COUNT(*) FROM information_schema.TABLES
             WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME IN ('reviews','review_likes','users')
               AND TABLE_TYPE = 'BASE TABLE' AND ENGINE = 'InnoDB')
    AND 2 = (SELECT COUNT(*) FROM information_schema.STATISTICS
             WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'review_likes'
               AND INDEX_NAME = 'review_likes_voter_review' AND NON_UNIQUE = 0
               AND SUB_PART IS NULL AND ((SEQ_IN_INDEX = 1 AND COLUMN_NAME = 'user_id')
                                        OR (SEQ_IN_INDEX = 2 AND COLUMN_NAME = 'review_id')))
    AND 2 = (SELECT COUNT(*) FROM information_schema.STATISTICS
             WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'review_likes'
               AND INDEX_NAME = 'review_likes_voter_review')
    AND NOT EXISTS (SELECT 1 FROM review_likes l LEFT JOIN reviews r ON r.id = l.review_id
                    LEFT JOIN users u ON u.id = l.user_id WHERE r.id IS NULL OR u.id IS NULL)
    AND NOT EXISTS (SELECT 1 FROM review_likes GROUP BY review_id HAVING COUNT(*) > 2147483647)
    AND NOT EXISTS (SELECT 1 FROM information_schema.TRIGGERS
                    WHERE TRIGGER_SCHEMA = DATABASE() AND EVENT_OBJECT_TABLE = 'reviews')
    AND (@docodive_review_count_missing OR EXISTS (
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'reviews' AND COLUMN_NAME = 'like_count'
          AND DATA_TYPE = 'int' AND LOWER(COLUMN_TYPE) REGEXP '^int([(][0-9]+[)])?$'
          AND IS_NULLABLE = 'NO' AND COLUMN_DEFAULT = '0' AND EXTRA = ''
    )), 0
);

SET @docodive_review_count_ddl = CASE
    WHEN NOT @docodive_review_count_ready THEN 'DOCODIVE_REVIEW_COUNT_PRECONDITION_FAILED'
    WHEN @docodive_review_count_missing THEN 'ALTER TABLE reviews ADD COLUMN like_count INT NOT NULL DEFAULT 0'
    ELSE 'SELECT ''Existing compatible column preserved'' AS review_count_status'
END;
PREPARE docodive_review_count_statement FROM @docodive_review_count_ddl;
EXECUTE docodive_review_count_statement;
DEALLOCATE PREPARE docodive_review_count_statement;

-- The update initializes only a new, still-zero column from actual vote rows.
-- An existing column is never rewritten. A partial run needs an explicit forward repair.
SET @docodive_review_count_seed = CASE
    WHEN NOT @docodive_review_count_ready THEN 'DOCODIVE_REVIEW_COUNT_PRECONDITION_FAILED'
    WHEN NOT @docodive_review_count_missing THEN 'SELECT ''Existing counters preserved'' AS review_count_status'
    WHEN EXISTS (SELECT 1 FROM reviews WHERE like_count <> 0) THEN 'DOCODIVE_REVIEW_COUNT_COLUMN_NOT_PRISTINE'
    ELSE 'UPDATE reviews r JOIN (SELECT review_id, COUNT(*) AS vote_count FROM review_likes GROUP BY review_id) v
          ON v.review_id = r.id SET r.like_count = v.vote_count WHERE r.like_count = 0'
END;
PREPARE docodive_review_count_statement FROM @docodive_review_count_seed;
EXECUTE docodive_review_count_statement;
DEALLOCATE PREPARE docodive_review_count_statement;

SET @docodive_review_count_mismatches = (
    SELECT COUNT(*) FROM reviews r
    LEFT JOIN (SELECT review_id, COUNT(*) AS vote_count FROM review_likes GROUP BY review_id) v
      ON v.review_id = r.id
    WHERE r.like_count <> COALESCE(v.vote_count, 0)
);
SELECT @docodive_review_count_mismatches AS review_count_mismatches;

SET @docodive_review_count_verify = IF(
    @docodive_review_count_ready AND @docodive_review_count_mismatches = 0,
    'SELECT ''Review count preservation verified'' AS review_count_status',
    'DOCODIVE_REVIEW_COUNT_MISMATCH_REQUIRES_FORWARD_REPAIR'
);
PREPARE docodive_review_count_statement FROM @docodive_review_count_verify;
EXECUTE docodive_review_count_statement;
DEALLOCATE PREPARE docodive_review_count_statement;
