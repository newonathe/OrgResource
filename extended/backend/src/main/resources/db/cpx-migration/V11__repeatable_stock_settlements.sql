-- Preserve original singleton movement kinds and extend the append-only ledger.
ALTER TABLE stock_movement
    MODIFY COLUMN kind VARCHAR(24) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
    DROP INDEX uk_stock_movement_allocation_kind,
    ADD COLUMN singleton_kind VARCHAR(24) CHARACTER SET ascii COLLATE ascii_bin
        GENERATED ALWAYS AS (CASE WHEN kind IN ('INITIAL','RECEIPT','ADJUST','ISSUE','RETURN','CONSUME')
                                  THEN kind ELSE NULL END) STORED,
    ADD UNIQUE KEY uk_stock_movement_singleton_kind (organization_id, allocation_id, singleton_kind),
    DROP CHECK ck_stock_movement_kind,
    ADD CONSTRAINT ck_stock_movement_kind CHECK (
        kind IN ('INITIAL','RECEIPT','ADJUST','ISSUE','RETURN','CONSUME','RETURN_USABLE','WRITE_OFF_DAMAGED','WRITE_OFF_LOST')),
    DROP CHECK ck_stock_movement_deltas,
    ADD CONSTRAINT ck_stock_movement_deltas CHECK (
        (kind IN ('INITIAL','RECEIPT') AND allocation_id IS NULL AND delta_total=quantity AND delta_issued=0)
        OR (kind='ADJUST' AND allocation_id IS NULL AND delta_total<>0 AND ABS(delta_total)=quantity AND delta_issued=0)
        OR (kind='ISSUE' AND allocation_id IS NOT NULL AND delta_total=0 AND delta_issued=quantity)
        OR (kind IN ('RETURN','RETURN_USABLE') AND allocation_id IS NOT NULL AND delta_total=0 AND delta_issued=-quantity)
        OR (kind='CONSUME' AND allocation_id IS NOT NULL AND delta_total=-quantity AND delta_issued=0)
        OR (kind IN ('WRITE_OFF_DAMAGED','WRITE_OFF_LOST') AND allocation_id IS NOT NULL
            AND delta_total=-quantity AND delta_issued=-quantity)
    );

ALTER TABLE allocation
    DROP CHECK ck_allocation_status,
    ADD CONSTRAINT ck_allocation_status CHECK (
        status IN ('PENDING','APPROVED','ISSUED','RETURNED','CONSUMED','CANCELLED','SETTLED_WITH_LOSS'));
