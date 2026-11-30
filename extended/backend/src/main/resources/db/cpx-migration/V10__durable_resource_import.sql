CREATE TABLE cpx_resource_import (
    org_id BIGINT NOT NULL,
    operation_public_id BINARY(16) NOT NULL,
    actor_user_id BIGINT NOT NULL,
    key_hash BINARY(32) NOT NULL,
    normalized_digest BINARY(32) NOT NULL,
    format_version SMALLINT NOT NULL,
    created_count SMALLINT NOT NULL,
    resource_public_ids JSON NOT NULL,
    created_at DATETIME(6) NOT NULL,
    PRIMARY KEY (org_id, operation_public_id),
    UNIQUE KEY uk_cpx_import_actor_key (org_id, actor_user_id, key_hash),
    CONSTRAINT fk_cpx_import_actor FOREIGN KEY (org_id, actor_user_id)
        REFERENCES membership (org_id, user_id) ON DELETE RESTRICT,
    CONSTRAINT ck_cpx_import_count CHECK (created_count BETWEEN 1 AND 1000),
    CONSTRAINT ck_cpx_import_format CHECK (format_version = 1),
    CONSTRAINT ck_cpx_import_ids CHECK
        (JSON_TYPE(resource_public_ids) = 'ARRAY' AND JSON_LENGTH(resource_public_ids) = created_count)
) ENGINE=InnoDB;
