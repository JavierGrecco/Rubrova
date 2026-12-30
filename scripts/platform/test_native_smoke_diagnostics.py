#!/usr/bin/env python3
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from native_smoke_diagnostics import (
    CATEGORY_ORDER,
    analyze_diagnostic_file,
    classify_sql_statement,
    main,
    normalize_sql_template,
    summarize_diagnostic_text,
)


class NativeSmokeDiagnosticsTests(unittest.TestCase):

    def test_sql_categories_are_exclusive_and_cover_every_timeout(self) -> None:
        content = "\n".join(
            [
                "SQLTimeoutException: TIMEOUT TIMEOUTSELECT * FROM _auto_Invoicing_OutgoingPayment t0 WHERE t0.k0=123",
                "SQLTimeoutException: TIMEOUT TIMEOUTSELECT ts_rank(t1.Icon_searchLabel_Icon, t0.k1) FROM t_41 t0",
                "SQLTimeoutException: TIMEOUT TIMEOUTSELECT * FROM Reflection_action",
                "SQLTimeoutException: TIMEOUT TIMEOUTSELECT * FROM Inventory_receipt",
                "SQLTimeoutException: TIMEOUT TIMEOUTSELECT * FROM Authentication_CustomUser",
                "SQLTimeoutException: TIMEOUT TIMEOUTSELECT 1",
            ]
        )
        summary = summarize_diagnostic_text(content)
        self.assertEqual(summary["counts"]["sqlTimeoutExceptions"], 6)
        self.assertEqual(sum(summary["sqlTimeoutsByCategory"].values()), 6)
        self.assertEqual(
            summary["sqlTimeoutsByCategory"],
            {
                "outgoing_payment": 1,
                "icon_search": 1,
                "inventory_cost": 1,
                "reflection_metadata": 1,
                "authentication_session_security": 1,
                "invoicing_other": 0,
                "other": 1,
            },
        )
        self.assertEqual(tuple(summary["sqlTimeoutsByCategory"]), CATEGORY_ORDER)

    def test_generated_table_numbers_and_literals_share_a_fingerprint(self) -> None:
        first = "SELECT * FROM t_41 WHERE id=123 AND t_41.note='expense A'"
        second = "SELECT * FROM t_99 WHERE id=987 AND t_99.note='expense B'"
        self.assertEqual(normalize_sql_template(first), normalize_sql_template(second))

    def test_outgoing_payment_category_wins_over_overlapping_security_fields(self) -> None:
        statement = (
            "SELECT t0.Invoicing_company_OutgoingPayment, "
            "t1.Security_has_User_UserRole, t2.Retail_company_Pos "
            "FROM _auto_Invoicing_OutgoingPayment t0"
        )
        self.assertEqual(classify_sql_statement(statement), "outgoing_payment")


    def test_outgoing_payment_fixture_timeouts_are_separated_and_role_refs_count_full_sql(self) -> None:
        fixture_sql = (
            "SELECT * FROM _auto_Invoicing_OutgoingPayment "
            "WHERE note='Gasto de prueba Rubrova CI - limpieza' "
            + " AND " + " AND ".join(
                f"Security_has_User_UserRole IS NOT NULL /* {index} */"
                for index in range(7)
            )
        )
        other_sql = (
            "SELECT * FROM _auto_Invoicing_OutgoingPayment "
            + " AND " * 180
            + "Security_has_User_UserRole IS NOT NULL"
        )
        summary = summarize_diagnostic_text("\n".join([
            f"SQLTimeoutException: TIMEOUT TIMEOUT{fixture_sql}",
            f"SQLTimeoutException: TIMEOUT TIMEOUT{other_sql}",
        ]))
        self.assertEqual(
            summary["outgoingPaymentTimeoutsByContext"],
            {
                "native_smoke_fixture": 1,
                "unattributed_outgoing_payment": 1,
            },
        )
        fixture_signature = next(
            item for item in summary["topSqlSignatures"]
            if item["observedInNativeSmokeFixture"]
        )
        self.assertEqual(fixture_signature["securityHasUserRoleReferences"], 7)
        self.assertNotIn("Gasto de prueba Rubrova CI", fixture_signature["normalizedSqlTemplate"])
        other_signature = next(
            item for item in summary["topSqlSignatures"]
            if not item["observedInNativeSmokeFixture"]
        )
        self.assertEqual(other_signature["securityHasUserRoleReferences"], 1)

    def test_ci_login_context_classifies_unmarked_sql_as_native_smoke_fixture(self) -> None:
        sql = (
            "SELECT * FROM _auto_Invoicing_OutgoingPayment "
            "WHERE key0 = 5149 AND Security_has_User_UserRole IS NOT NULL"
        )
        ci_line = (
            "19 Dec 2026 08:00:14,042 CI Owner - 127.0.0.1 - 127.0.0.1 "
            "INFO SQLHandLogger - SQLTimeoutException: TIMEOUT TIMEOUT" + sql
        )
        summary = summarize_diagnostic_text(ci_line)
        self.assertEqual(
            summary["outgoingPaymentTimeoutsByContext"],
            {
                "native_smoke_fixture": 1,
                "unattributed_outgoing_payment": 0,
            },
        )
        signature = summary["topSqlSignatures"][0]
        self.assertTrue(signature["observedInNativeSmokeFixture"])
        self.assertEqual(signature["securityHasUserRoleReferences"], 1)
        self.assertNotIn("5149", signature["normalizedSqlTemplate"])

    def test_runtime_conflicts_and_startup_diagnostics_are_counted(self) -> None:
        content = "\n".join(
            [
                "SQLTimeoutException: TIMEOUT TIMEOUTSELECT * FROM t_1",
                "UPDATE_CONFLICT retry exhausted",
                "UPDATE_CONFLICT optimistic update",
                "ERROR: could not serialize access due to concurrent update",
                'ERROR: database "rubrova_dev" already exists',
                'ERROR: relation "dumb" does not exist at character 33',
                "ERROR: canceling statement due to user request",
            ]
        )
        counts = summarize_diagnostic_text(content)["counts"]
        self.assertEqual(counts["sqlTimeoutExceptions"], 1)
        self.assertEqual(counts["updateConflicts"], 2)
        self.assertEqual(counts["serializationConflicts"], 1)
        self.assertEqual(counts["databaseAlreadyExists"], 1)
        self.assertEqual(counts["missingDumbRelation"], 1)
        self.assertEqual(counts["cancelledStatements"], 1)

    def test_missing_log_is_reported_without_failing_the_smoke(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            result = analyze_diagnostic_file(Path(temporary) / "missing.log")
        self.assertFalse(result["available"])
        self.assertEqual(result["counts"]["sqlTimeoutExceptions"], 0)
        self.assertEqual(
            result["outgoingPaymentTimeoutsByContext"],
            {
                "native_smoke_fixture": 0,
                "unattributed_outgoing_payment": 0,
            },
        )

    def test_cli_writes_a_machine_readable_summary(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "native-diagnostics.log"
            output = root / "summary.json"
            source.write_text(
                "SQLTimeoutException: TIMEOUT TIMEOUTSELECT * FROM Reflection_action\n",
                encoding="utf-8",
            )
            self.assertEqual(main([str(source), "--output", str(output)]), 0)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertTrue(payload["available"])
            self.assertEqual(payload["counts"]["sqlTimeoutExceptions"], 1)
            self.assertEqual(payload["sqlTimeoutsByCategory"]["reflection_metadata"], 1)


if __name__ == "__main__":
    unittest.main()
