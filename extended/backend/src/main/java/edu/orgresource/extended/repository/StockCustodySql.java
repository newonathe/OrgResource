package edu.orgresource.extended.repository;

/** Shared native SQL projection. The caller supplies the scoped allocation alias a. */
public final class StockCustodySql {
    private StockCustodySql() { }

    public static final String PARTIAL_MOVEMENTS = "('RETURN_USABLE','WRITE_OFF_DAMAGED','WRITE_OFF_LOST')";
    public static final String OUTSTANDING = "(a.quantity - COALESCE((SELECT SUM(s.quantity) FROM stock_movement s"
            + " WHERE s.organization_id=a.organization_id AND s.allocation_id=a.id AND s.resource_id=a.resource_id"
            + " AND s.kind IN " + PARTIAL_MOVEMENTS + "),0))";
}
