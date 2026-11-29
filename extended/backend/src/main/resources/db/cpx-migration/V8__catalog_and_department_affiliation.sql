ALTER TABLE membership
    ADD COLUMN primary_department_id BIGINT NULL,
    ADD KEY ix_membership_home_department (primary_department_id, org_id),
    ADD CONSTRAINT fk_membership_home_department
        FOREIGN KEY (primary_department_id, org_id)
        REFERENCES department (id, organization_id) ON DELETE RESTRICT;

ALTER TABLE resource
    ADD COLUMN steward_department_id BIGINT NULL,
    ADD COLUMN unit_label VARCHAR(32) NULL,
    ADD COLUMN category VARCHAR(80) NULL,
    ADD COLUMN location_label VARCHAR(120) NULL,
    ADD COLUMN description VARCHAR(500) NULL,
    ADD COLUMN archived_at DATETIME(6) NULL,
    ADD KEY ix_resource_steward_department (steward_department_id, organization_id),
    ADD KEY ix_resource_catalog (organization_id, archived_at, id),
    ADD CONSTRAINT fk_resource_steward_department
        FOREIGN KEY (steward_department_id, organization_id)
        REFERENCES department (id, organization_id) ON DELETE RESTRICT;

CREATE TABLE project_request_member (
    org_id BIGINT NOT NULL,
    project_id BIGINT NOT NULL,
    membership_id BIGINT NOT NULL,
    PRIMARY KEY (org_id, project_id, membership_id),
    KEY ix_project_request_membership (org_id, membership_id, project_id),
    KEY ix_project_request_project (project_id, org_id),
    CONSTRAINT fk_project_request_project FOREIGN KEY (project_id, org_id)
        REFERENCES project (id, organization_id) ON DELETE RESTRICT,
    CONSTRAINT fk_project_request_membership FOREIGN KEY (org_id, membership_id)
        REFERENCES membership (org_id, id) ON DELETE RESTRICT
) ENGINE=InnoDB;
