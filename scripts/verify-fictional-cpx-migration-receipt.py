"""Compare sanitized V7 and V11 receipts from the same owned fictional fixture.

This verifier never connects to MySQL or performs migrations. An external
collector must obtain consistent, ordered diagnostics from a verified target.
Projection digests must use the same private key, canonical row ordering and
original column list in both receipts. A comparison does not attest to who
captured the input or qualify a live target.
"""

import argparse
import json
import re
from pathlib import Path
from uuid import UUID


# Exact packaged versioned SQL inventory at OrgResource product 2ea228ab (Report260).
MIGRATIONS = (
    ("extended_c1_baseline", 487101009),
    ("spring_session_jdbc_mysql", 1612800101),
    ("atomic_inventory_ledger", 333923465),
    ("c3_contact_images_and_reminders", -624773265),
    ("c4_reminder_dispatch_boundary", -1988611187),
    ("c8_project_leads_and_linked_borrowers", 1805794784),
    ("c8_local_demo_provenance", -437190484),
    ("catalog_and_department_affiliation", -95515825),
    ("self_request_identity", -2087600430),
    ("durable_resource_import", 290369751),
    ("repeatable_stock_settlements", -23050668),
)
ORIGINAL_PROJECTIONS = frozenset(
    "account_recovery_code allocation audit_event department idempotency_key invitation "
    "local_credential membership organization ownership_transfer project resource "
    "resource_requirement stock_movement user_account".split()
)
V7_TABLES = ORIGINAL_PROJECTIONS | {"flyway_schema_history", "SPRING_SESSION", "SPRING_SESSION_ATTRIBUTES"}
V11_TABLES = V7_TABLES | {"project_request_member", "cpx_resource_import"}
SHA256 = re.compile(r"[a-f0-9]{64}")
FICTIONAL_SCHEMA = re.compile(r"orgresource_cpx_[a-f0-9]{12}")
TABLE_IDENTIFIER = re.compile(r"[a-zA-Z0-9_]+")
RECEIPT_KEYS = {
    "server_uuid", "schema", "mysql_version", "lower_case_table_names", "jar_sha256",
    "tables", "history", "original_projections", "foreign_key_groups", "orphan_groups",
}


class Refusal(ValueError):
    """A fixed diagnostic code safe to emit without echoing fixture data."""


class ReceiptArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "FICTIONAL_RECEIPT_REFUSED:COMMAND_ARGUMENTS\n")


def require(condition, code):
    if not condition:
        raise Refusal(code)


def exact_integer(value, expected):
    return type(value) is int and value == expected


def canonical_uuid(value):
    try:
        return str(UUID(value)) == value
    except (ValueError, TypeError, AttributeError):
        return False


def verify_snapshot(receipt, *, server_uuid, schema, jar_sha256, version):
    require(isinstance(receipt, dict) and receipt.keys() == RECEIPT_KEYS, "RECEIPT_FIELDS")
    require(receipt["server_uuid"] == server_uuid and receipt["schema"] == schema
            and receipt["mysql_version"] == "8.0.46", "FIXTURE_IDENTITY")
    require(receipt["jar_sha256"] == jar_sha256, "ARTIFACT_IDENTITY")
    case_mode = receipt["lower_case_table_names"]
    require(type(case_mode) is int and case_mode in (0, 1, 2), "TABLE_CASE_MODE")
    actual = receipt["tables"]
    expected = V7_TABLES if version == 7 else V11_TABLES
    require(isinstance(actual, list)
            and all(isinstance(name, str) and TABLE_IDENTIFIER.fullmatch(name) for name in actual),
            "TABLE_FORMAT")
    if case_mode == 1:
        require(all(name == name.lower() for name in actual), "TABLE_CASE_MODE")
    if case_mode != 0:
        actual = [name.lower() for name in actual]
        expected = {name.lower() for name in expected}
    require(len(actual) == len(expected) and set(actual) == expected, "TABLE_INVENTORY")

    history = receipt["history"]
    require(isinstance(history, list) and len(history) == version, "HISTORY_LENGTH")
    for rank, ((script, checksum), row) in enumerate(zip(MIGRATIONS, history), start=1):
        require(isinstance(row, list) and len(row) == 6, "HISTORY_FORMAT")
        require(exact_integer(row[0], rank) and row[1:4] == [str(rank), "SQL", f"V{rank}__{script}.sql"]
                and exact_integer(row[4], checksum) and exact_integer(row[5], 1), "HISTORY_ROW")
    require(exact_integer(receipt["foreign_key_groups"], 30 if version == 7 else 35)
            and exact_integer(receipt["orphan_groups"], 0), "REFERENTIAL_INTEGRITY")

    projections = receipt["original_projections"]
    require(isinstance(projections, dict) and projections.keys() == ORIGINAL_PROJECTIONS, "PROJECTION_INVENTORY")
    for row in projections.values():
        require(isinstance(row, list) and len(row) == 2 and type(row[0]) is int and row[0] >= 0
                and isinstance(row[1], str) and SHA256.fullmatch(row[1]), "PROJECTION_FORMAT")
    return case_mode, projections


def verify(before, after, *, server_uuid, schema, jar_sha256):
    require(canonical_uuid(server_uuid), "EXPECTED_UUID")
    require(isinstance(schema, str) and FICTIONAL_SCHEMA.fullmatch(schema), "EXPECTED_FICTIONAL_SCHEMA")
    require(isinstance(jar_sha256, str) and SHA256.fullmatch(jar_sha256), "EXPECTED_ARTIFACT")
    old_case, old_rows = verify_snapshot(before, server_uuid=server_uuid, schema=schema,
                                         jar_sha256=jar_sha256, version=7)
    new_case, new_rows = verify_snapshot(after, server_uuid=server_uuid, schema=schema,
                                         jar_sha256=jar_sha256, version=11)
    require(old_case == new_case, "TABLE_CASE_MODE_CHANGED")
    require(old_rows == new_rows, "ORIGINAL_PROJECTION_CHANGED")


def unique_object(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "DUPLICATE_RECEIPT_KEY")
    return result


def read_receipt(path):
    with path.open("rb") as stream:
        document = stream.read(65537)
    require(len(document) <= 65536, "RECEIPT_TOO_LARGE")
    return json.loads(document, object_pairs_hook=unique_object)


def main():
    parser = ReceiptArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--before", required=True, type=Path)
    parser.add_argument("--after", required=True, type=Path)
    parser.add_argument("--expected-server-uuid", required=True)
    parser.add_argument("--expected-schema", required=True)
    parser.add_argument("--expected-jar-sha256", required=True)
    args = parser.parse_args()
    try:
        verify(read_receipt(args.before), read_receipt(args.after), server_uuid=args.expected_server_uuid,
               schema=args.expected_schema, jar_sha256=args.expected_jar_sha256)
    except Refusal as error:
        parser.exit(1, f"FICTIONAL_RECEIPT_REFUSED:{error}\n")
    except (OSError, ValueError, RecursionError):
        parser.exit(1, "FICTIONAL_RECEIPT_REFUSED:UNREADABLE_RECEIPT\n")
    print("FICTIONAL_CPX_RECEIPT_VERIFIED_COMPARISON_ONLY:18_TO_20_TABLES;11_HISTORY_ROWS;15_ORIGINAL_PROJECTIONS")


if __name__ == "__main__":
    main()
