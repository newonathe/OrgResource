ALTER TABLE allocation
    ADD COLUMN self_request_operation_id BINARY(16) NULL,
    ADD UNIQUE KEY uk_self_request_operation (organization_id, self_request_operation_id),
    ADD KEY ix_self_request_owner (organization_id, requested_by_membership_id, id);
