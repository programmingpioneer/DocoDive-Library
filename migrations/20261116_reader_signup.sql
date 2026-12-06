-- Temporary reader signup requests. Apply before enabling the reader signup flow.
CREATE TABLE IF NOT EXISTS pending_signup (
    binding_hash CHAR(64) PRIMARY KEY,
    email VARCHAR(254) NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    code_hash CHAR(64) NOT NULL,
    code_expires_at DATETIME(6) NOT NULL,
    expires_at DATETIME(6) NOT NULL,
    resend_at DATETIME(6) NOT NULL,
    attempts INT NOT NULL DEFAULT 0,
    sent TINYINT NOT NULL DEFAULT 0,
    INDEX pending_signup_expiry (expires_at)
) ENGINE=InnoDB;
