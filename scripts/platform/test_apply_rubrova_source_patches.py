#!/usr/bin/env python3
"""Regression tests for the MyCompany POS refund source patch state machine."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
PATCHER_PATH = ROOT / "scripts/platform/apply-rubrova-source-patches.py"
SPEC = importlib.util.spec_from_file_location("rubrova_source_patches", PATCHER_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError(f"No se pudo cargar el patcher: {PATCHER_PATH}")
PATCHER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PATCHER)


def upstream_dialog_source() -> str:
    """Return the exact upstream anchors expected by a clean MyCompany 6.2 source."""
    return "\n".join(
        (
            "MODULE PosDashboardReturnPayment;",
            PATCHER.RETURN_PAYMENT_REQUIRE_BEFORE,
            PATCHER.RETURN_PAYMENT_INVALID_BEFORE,
            PATCHER.RETURN_PAYMENT_FORM_BEFORE,
            PATCHER.RETURN_PAYMENT_DESIGN_BEFORE,
            PATCHER.RETURN_PAYMENT_APPLY_BEFORE,
            "            " + PATCHER.RETURN_PAYMENT_CLEANUP_BEFORE,
            "        }",
            "",
        )
    )


def legacy_guard_dialog_source() -> str:
    """Return a previous Rubrova build: four guard edits, but old cleanup retained."""
    source = upstream_dialog_source()
    replacements = (
        (PATCHER.RETURN_PAYMENT_REQUIRE_BEFORE, PATCHER.RETURN_PAYMENT_REQUIRE_AFTER),
        (PATCHER.RETURN_PAYMENT_INVALID_BEFORE, PATCHER.RETURN_PAYMENT_INVALID_AFTER),
        (PATCHER.RETURN_PAYMENT_FORM_BEFORE, PATCHER.RETURN_PAYMENT_FORM_AFTER),
        (PATCHER.RETURN_PAYMENT_DESIGN_BEFORE, PATCHER.RETURN_PAYMENT_DESIGN_AFTER),
        (PATCHER.RETURN_PAYMENT_APPLY_BEFORE, PATCHER.RETURN_PAYMENT_APPLY_AFTER),
    )
    for before, after in replacements:
        if source.count(before) != 1:
            raise AssertionError(f"Fixture legacy inválida: falta ancla {before!r}")
        source = source.replace(before, after, 1)
    return source


def broad_cleanup_guard_dialog_source() -> str:
    """Return the broad-cleanup revision so the patcher must narrow its scope."""
    source = legacy_guard_dialog_source()
    if source.count(PATCHER.RETURN_PAYMENT_CLEANUP_BEFORE) != 1:
        raise AssertionError("Fixture legacy inválida: falta la limpieza IncomingPayment")
    return source.replace(
        PATCHER.RETURN_PAYMENT_CLEANUP_BEFORE,
        PATCHER.RETURN_PAYMENT_CLEANUP_LEGACY_BROAD,
        1,
    )


class CumulativeRefundPatchTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory(prefix="rubrova-refund-patch-")
        self.target = Path(self.temp_dir.name) / "PosDashboardReturnPayment.lsf"

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def write_source(self, source: str) -> None:
        self.target.write_text(source, encoding="utf-8")

    def apply_patch(self) -> tuple[bool, str, str]:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with patch.object(PATCHER, "RETURN_PAYMENT_TARGET", self.target):
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                result = PATCHER.apply_cumulative_refund_guard()
        return result, stdout.getvalue(), stderr.getvalue()

    def assert_patched_once(self, source: str) -> None:
        for marker in (
            PATCHER.RETURN_PAYMENT_REQUIRE_AFTER,
            PATCHER.RETURN_PAYMENT_INVALID_AFTER,
            PATCHER.RETURN_PAYMENT_FORM_AFTER,
            PATCHER.RETURN_PAYMENT_DESIGN_AFTER,
            PATCHER.RETURN_PAYMENT_APPLY_AFTER,
            PATCHER.RETURN_PAYMENT_CLEANUP_AFTER,
        ):
            self.assertEqual(source.count(marker), 1, marker)
        for marker in (
            PATCHER.RETURN_PAYMENT_REQUIRE_BEFORE,
            PATCHER.RETURN_PAYMENT_INVALID_BEFORE,
            PATCHER.RETURN_PAYMENT_FORM_BEFORE,
            PATCHER.RETURN_PAYMENT_DESIGN_BEFORE,
            PATCHER.RETURN_PAYMENT_APPLY_BEFORE,
            PATCHER.RETURN_PAYMENT_CLEANUP_BEFORE,
        ):
            self.assertNotIn(marker, source)

    def test_clean_upstream_source_receives_all_refund_guard_changes(self) -> None:
        self.write_source(upstream_dialog_source())

        result, output, error = self.apply_patch()

        self.assertTrue(result, error)
        patched = self.target.read_text(encoding="utf-8")
        self.assert_patched_once(patched)
        self.assertIn("Reintegros POS protegidos", output)

    def test_legacy_four_change_state_upgrades_only_rejected_apply_cleanup(self) -> None:
        legacy = legacy_guard_dialog_source()
        self.write_source(legacy)

        result, output, error = self.apply_patch()

        self.assertTrue(result, error)
        patched = self.target.read_text(encoding="utf-8")
        self.assert_patched_once(patched)
        self.assertIn("Guard acumulado actualizado", output)
        self.assertEqual(
            patched.replace(PATCHER.RETURN_PAYMENT_CLEANUP_AFTER, PATCHER.RETURN_PAYMENT_CLEANUP_BEFORE),
            legacy,
            "La migración debe cambiar únicamente la limpieza del pago rechazado.",
        )

    def test_legacy_broad_cleanup_is_narrowed_to_the_current_refund_bill(self) -> None:
        legacy = broad_cleanup_guard_dialog_source()
        self.write_source(legacy)

        result, output, error = self.apply_patch()

        self.assertTrue(result, error)
        patched = self.target.read_text(encoding="utf-8")
        self.assert_patched_once(patched)
        self.assertIn("Guard acumulado actualizado", output)
        self.assertEqual(
            patched.replace(
                PATCHER.RETURN_PAYMENT_CLEANUP_AFTER,
                PATCHER.RETURN_PAYMENT_CLEANUP_LEGACY_BROAD,
            ),
            legacy,
            "La migración debe acotar únicamente el DELETE de egresos rechazados.",
        )
        self.assertIn("AND paymentMethod(b, p)", PATCHER.RETURN_PAYMENT_CLEANUP_AFTER)

    def test_running_the_patch_twice_is_idempotent(self) -> None:
        self.write_source(upstream_dialog_source())
        first_result, _, first_error = self.apply_patch()
        self.assertTrue(first_result, first_error)
        first_content = self.target.read_text(encoding="utf-8")

        second_result, second_output, second_error = self.apply_patch()

        self.assertTrue(second_result, second_error)
        self.assertEqual(self.target.read_text(encoding="utf-8"), first_content)
        self.assertIn("ya aplicados", second_output)

    def test_partially_applied_guard_fails_without_mutating_source(self) -> None:
        partial = upstream_dialog_source().replace(
            PATCHER.RETURN_PAYMENT_REQUIRE_BEFORE,
            PATCHER.RETURN_PAYMENT_REQUIRE_AFTER,
            1,
        ).replace(
            PATCHER.RETURN_PAYMENT_INVALID_BEFORE,
            PATCHER.RETURN_PAYMENT_INVALID_AFTER,
            1,
        )
        self.write_source(partial)

        result, _, error = self.apply_patch()

        self.assertFalse(result)
        self.assertIn("parcialmente aplicado", error)
        self.assertEqual(self.target.read_text(encoding="utf-8"), partial)

    def test_source_drift_fails_closed_without_writing(self) -> None:
        drifted = upstream_dialog_source().replace(
            PATCHER.RETURN_PAYMENT_DESIGN_BEFORE,
            "PROPERTY(unexpectedLegacyProperty(b, pm)) { fontSize = 24; }",
            1,
        )
        self.write_source(drifted)

        result, _, error = self.apply_patch()

        self.assertFalse(result)
        self.assertIn("exactamente una coincidencia", error)
        self.assertEqual(self.target.read_text(encoding="utf-8"), drifted)

    def test_missing_target_fails_without_creating_a_file(self) -> None:
        result, _, error = self.apply_patch()

        self.assertFalse(result)
        self.assertIn("No se encontró el flujo nativo", error)
        self.assertFalse(self.target.exists())




def upstream_receipt_res_source() -> str:
    return "\n".join(
        (
            "MODULE ReceiptRes;",
            "",
            PATCHER.RECEIPT_RES_REQUIRE_BEFORE,
            "",
            "NAMESPACE Inventory;",
            "",
            "CLASS ReceiptResLedger 'Receipt' : ResLedger;",
            PATCHER.RECEIPT_RES_FILTER_BEFORE,
            "",
        )
    )


class ReceiptCancellationReservationPatchTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory(prefix="rubrova-receipt-res-patch-")
        self.target = Path(self.temp_dir.name) / "ReceiptRes.lsf"

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def apply_patch(self) -> tuple[bool, str, str]:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with patch.object(PATCHER, "RECEIPT_RES_TARGET", self.target):
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                result = PATCHER.apply_receipt_cancellation_reservation_guard()
        return result, stdout.getvalue(), stderr.getvalue()

    def test_clean_upstream_receipt_res_excludes_canceled_reservations(self) -> None:
        original = upstream_receipt_res_source()
        self.target.write_text(original, encoding="utf-8")

        result, output, error = self.apply_patch()

        self.assertTrue(result, error)
        updated = self.target.read_text(encoding="utf-8")
        self.assertIn(PATCHER.RECEIPT_RES_REQUIRE_AFTER, updated)
        self.assertIn(PATCHER.RECEIPT_RES_FILTER_AFTER, updated)
        self.assertNotIn(PATCHER.RECEIPT_RES_REQUIRE_BEFORE, updated)
        self.assertNotIn(PATCHER.RECEIPT_RES_FILTER_BEFORE, updated)
        self.assertIn("ReceiptRes ahora excluye", output)
        self.assertEqual(
            updated.replace(PATCHER.RECEIPT_RES_REQUIRE_AFTER, PATCHER.RECEIPT_RES_REQUIRE_BEFORE)
                  .replace(PATCHER.RECEIPT_RES_FILTER_AFTER, PATCHER.RECEIPT_RES_FILTER_BEFORE),
            original,
            "El parche debe limitarse al REQUIRE y al filtro del ledger.",
        )

    def test_running_receipt_res_patch_twice_is_idempotent(self) -> None:
        self.target.write_text(upstream_receipt_res_source(), encoding="utf-8")
        first_result, _, first_error = self.apply_patch()
        self.assertTrue(first_result, first_error)
        first_content = self.target.read_text(encoding="utf-8")

        second_result, output, second_error = self.apply_patch()

        self.assertTrue(second_result, second_error)
        self.assertEqual(self.target.read_text(encoding="utf-8"), first_content)
        self.assertIn("excluye recepciones canceladas", output)

    def test_partially_applied_receipt_res_patch_fails_without_mutating(self) -> None:
        partial = upstream_receipt_res_source().replace(
            PATCHER.RECEIPT_RES_REQUIRE_BEFORE,
            PATCHER.RECEIPT_RES_REQUIRE_AFTER,
            1,
        )
        self.target.write_text(partial, encoding="utf-8")

        result, _, error = self.apply_patch()

        self.assertFalse(result)
        self.assertIn("parcialmente modificado", error)
        self.assertEqual(self.target.read_text(encoding="utf-8"), partial)

    def test_receipt_res_source_drift_fails_closed(self) -> None:
        drifted = upstream_receipt_res_source().replace(
            PATCHER.RECEIPT_RES_FILTER_BEFORE,
            "resLedger = AGGR ReceiptResLedger WHERE ready(receipt(line));",
            1,
        )
        self.target.write_text(drifted, encoding="utf-8")

        result, _, error = self.apply_patch()

        self.assertFalse(result)
        self.assertIn("difiere del snapshot esperado", error)
        self.assertEqual(self.target.read_text(encoding="utf-8"), drifted)

    def test_missing_receipt_res_target_fails_without_creating_a_file(self) -> None:
        result, _, error = self.apply_patch()

        self.assertFalse(result)
        self.assertIn("No se encontró el ledger", error)
        self.assertFalse(self.target.exists())


def upstream_inventory_report_source() -> str:
    """Return the exact upstream InventoryReport filter around both ledgers."""
    return "\n".join(
        (
            "MODULE InventoryReport;",
            "OBJECTS il = InvLedger",
            "FILTERS product(il) = p,",
            "            dateTime(il) <= dt OR NOT dt",
            "OBJECTS rl = ResLedger",
            PATCHER.INVENTORY_REPORT_FILTER_BEFORE,
            "",
        )
    )


class InventoryReportReservationDatePatchTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory(prefix="rubrova-inventory-report-patch-")
        self.target = Path(self.temp_dir.name) / "InventoryReport.lsf"

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def apply_patch(self) -> tuple[bool, str, str]:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with patch.object(PATCHER, "INVENTORY_REPORT_TARGET", self.target):
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                result = PATCHER.apply_inventory_report_reservation_date_filter()
        return result, stdout.getvalue(), stderr.getvalue()

    def test_clean_upstream_inventory_report_filters_reservations_by_their_own_date(self) -> None:
        original = upstream_inventory_report_source()
        self.target.write_text(original, encoding="utf-8")

        result, output, error = self.apply_patch()

        self.assertTrue(result, error)
        updated = self.target.read_text(encoding="utf-8")
        self.assertEqual(updated.count(PATCHER.INVENTORY_REPORT_FILTER_AFTER), 1)
        self.assertNotIn(PATCHER.INVENTORY_REPORT_FILTER_BEFORE, updated)
        self.assertIn("dateTime(il) <= dt OR NOT dt", updated)
        self.assertIn("InventoryReport ahora filtra cada reserva", output)
        self.assertEqual(
            updated.replace(
                PATCHER.INVENTORY_REPORT_FILTER_AFTER,
                PATCHER.INVENTORY_REPORT_FILTER_BEFORE,
                1,
            ),
            original,
            "El backport sólo debe cambiar la referencia de fecha del filtro ResLedger.",
        )

    def test_inventory_report_reservation_date_patch_is_idempotent(self) -> None:
        self.target.write_text(upstream_inventory_report_source(), encoding="utf-8")
        first_result, _, first_error = self.apply_patch()
        self.assertTrue(first_result, first_error)
        first_content = self.target.read_text(encoding="utf-8")

        second_result, output, second_error = self.apply_patch()

        self.assertTrue(second_result, second_error)
        self.assertEqual(self.target.read_text(encoding="utf-8"), first_content)
        self.assertIn("filtra las reservas por la fecha", output)

    def test_inventory_report_partial_patch_fails_without_mutating_source(self) -> None:
        partial = upstream_inventory_report_source() + "\n" + PATCHER.INVENTORY_REPORT_FILTER_AFTER
        self.target.write_text(partial, encoding="utf-8")

        result, _, error = self.apply_patch()

        self.assertFalse(result)
        self.assertIn("parcialmente modificado", error)
        self.assertEqual(self.target.read_text(encoding="utf-8"), partial)

    def test_inventory_report_upstream_drift_fails_closed(self) -> None:
        drifted = upstream_inventory_report_source().replace(
            PATCHER.INVENTORY_REPORT_FILTER_BEFORE,
            "FILTERS product(rl) = p, dateTime(rl) < dt OR NOT dt",
            1,
        )
        self.target.write_text(drifted, encoding="utf-8")

        result, _, error = self.apply_patch()

        self.assertFalse(result)
        self.assertIn("difiere del snapshot esperado", error)
        self.assertEqual(self.target.read_text(encoding="utf-8"), drifted)

    def test_missing_inventory_report_target_fails_without_creating_a_file(self) -> None:
        result, _, error = self.apply_patch()

        self.assertFalse(result)
        self.assertIn("No se encontró InventoryReport", error)
        self.assertFalse(self.target.exists())


def upstream_inventory_report_historical_aggregate_source() -> str:
    """Return the exact upstream properties, filters and pivot measure guarded for historical cuts."""
    return "\n".join(
        (
            "MODULE InventoryReport;",
            *[before for before, _ in PATCHER.INVENTORY_REPORT_HISTORICAL_AGGREGATE_REPLACEMENTS],
            "",
        )
    )


class InventoryReportHistoricalAggregateGuardTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory(prefix="rubrova-inventory-report-history-")
        self.target = Path(self.temp_dir.name) / "InventoryReport.lsf"

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def apply_patch(self) -> tuple[bool, str, str]:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with patch.object(PATCHER, "INVENTORY_REPORT_TARGET", self.target):
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                result = PATCHER.apply_inventory_report_historical_aggregate_guard()
        return result, stdout.getvalue(), stderr.getvalue()

    def test_historical_guard_hides_current_aggregates_and_neutralizes_filters(self) -> None:
        original = upstream_inventory_report_historical_aggregate_source()
        self.target.write_text(original, encoding="utf-8")

        result, output, error = self.apply_patch()

        self.assertTrue(result, error)
        updated = self.target.read_text(encoding="utf-8")
        for before, after in PATCHER.INVENTORY_REPORT_HISTORICAL_AGGREGATE_REPLACEMENTS:
            self.assertEqual(updated.count(after), 1)
            self.assertNotIn(before, updated)
        self.assertIn("onHand 'On hand' = IF dt IS DATETIME THEN onHandA(ll, rp, dt)", updated)
        self.assertIn("FILTER 'Expected' IF dt IS DATETIME THEN TRUE ELSE expected(l, p)", updated)
        self.assertIn("InventoryReport oculta expected/reserved/available", output)

    def test_historical_guard_is_idempotent(self) -> None:
        self.target.write_text(upstream_inventory_report_historical_aggregate_source(), encoding="utf-8")
        first_result, _, first_error = self.apply_patch()
        self.assertTrue(first_result, first_error)
        first_content = self.target.read_text(encoding="utf-8")

        second_result, output, second_error = self.apply_patch()

        self.assertTrue(second_result, second_error)
        self.assertEqual(self.target.read_text(encoding="utf-8"), first_content)
        self.assertIn("ya protege los agregados", output)

    def test_partial_historical_guard_patch_fails_without_mutating_source(self) -> None:
        original = upstream_inventory_report_historical_aggregate_source()
        partial = original.replace(
            PATCHER.INVENTORY_REPORT_HISTORICAL_AGGREGATE_REPLACEMENTS[0][0],
            PATCHER.INVENTORY_REPORT_HISTORICAL_AGGREGATE_REPLACEMENTS[0][1],
            1,
        )
        self.target.write_text(partial, encoding="utf-8")

        result, _, error = self.apply_patch()

        self.assertFalse(result)
        self.assertIn("parcialmente modificado", error)
        self.assertEqual(self.target.read_text(encoding="utf-8"), partial)

    def test_historical_guard_upstream_drift_fails_closed(self) -> None:
        original = upstream_inventory_report_historical_aggregate_source()
        before = PATCHER.INVENTORY_REPORT_HISTORICAL_AGGREGATE_REPLACEMENTS[2][0]
        drifted = original.replace(before, "FILTER 'Expected' expected(l, p) > 0", 1)
        self.target.write_text(drifted, encoding="utf-8")

        result, _, error = self.apply_patch()

        self.assertFalse(result)
        self.assertIn("difiere del snapshot esperado", error)
        self.assertEqual(self.target.read_text(encoding="utf-8"), drifted)

    def test_missing_historical_guard_target_fails_without_creating_a_file(self) -> None:
        result, _, error = self.apply_patch()

        self.assertFalse(result)
        self.assertIn("No se encontró InventoryReport", error)
        self.assertFalse(self.target.exists())


def upstream_reservation_date_sources() -> dict[str, str]:
    """Return the exact MyCompany 6.2 date assignments for pending reservations."""
    return {
        "receipt": "\n".join(
            (
                "MODULE ReceiptRes;",
                PATCHER.RECEIPT_RESERVATION_DATE_BEFORE,
                "",
            )
        ),
        "shipment": "\n".join(
            (
                "MODULE ShipmentRes;",
                PATCHER.SHIPMENT_RESERVATION_DATE_BEFORE,
                "",
            )
        ),
    }


class ReservationLedgerScheduledDatePatchTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory(prefix="rubrova-res-ledger-date-patch-")
        root = Path(self.temp_dir.name)
        self.receipt_target = root / "ReceiptRes.lsf"
        self.shipment_target = root / "ShipmentRes.lsf"

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def write_upstream_sources(self) -> dict[str, str]:
        originals = upstream_reservation_date_sources()
        self.receipt_target.write_text(originals["receipt"], encoding="utf-8")
        self.shipment_target.write_text(originals["shipment"], encoding="utf-8")
        return originals

    def apply_patch(self) -> tuple[bool, str, str]:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with (
            patch.object(PATCHER, "RECEIPT_RESERVATION_DATE_TARGET", self.receipt_target),
            patch.object(PATCHER, "SHIPMENT_RESERVATION_DATE_TARGET", self.shipment_target),
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            result = PATCHER.apply_reservation_ledger_scheduled_dates()
        return result, stdout.getvalue(), stderr.getvalue()

    def test_clean_upstream_sources_use_scheduled_dates_for_pending_reservations(self) -> None:
        originals = self.write_upstream_sources()

        result, output, error = self.apply_patch()

        self.assertTrue(result, error)
        receipt = self.receipt_target.read_text(encoding="utf-8")
        shipment = self.shipment_target.read_text(encoding="utf-8")
        self.assertIn(PATCHER.RECEIPT_RESERVATION_DATE_AFTER, receipt)
        self.assertNotIn(PATCHER.RECEIPT_RESERVATION_DATE_BEFORE, receipt)
        self.assertIn(PATCHER.SHIPMENT_RESERVATION_DATE_AFTER, shipment)
        self.assertNotIn(PATCHER.SHIPMENT_RESERVATION_DATE_BEFORE, shipment)
        self.assertIn("ReceiptRes y ShipmentRes usan scheduledDateTime", output)
        self.assertEqual(
            receipt.replace(PATCHER.RECEIPT_RESERVATION_DATE_AFTER, PATCHER.RECEIPT_RESERVATION_DATE_BEFORE, 1),
            originals["receipt"],
        )
        self.assertEqual(
            shipment.replace(PATCHER.SHIPMENT_RESERVATION_DATE_AFTER, PATCHER.SHIPMENT_RESERVATION_DATE_BEFORE, 1),
            originals["shipment"],
        )

    def test_scheduled_reservation_date_patch_is_idempotent(self) -> None:
        self.write_upstream_sources()
        first_result, _, first_error = self.apply_patch()
        self.assertTrue(first_result, first_error)
        first_receipt = self.receipt_target.read_text(encoding="utf-8")
        first_shipment = self.shipment_target.read_text(encoding="utf-8")

        second_result, output, second_error = self.apply_patch()

        self.assertTrue(second_result, second_error)
        self.assertEqual(self.receipt_target.read_text(encoding="utf-8"), first_receipt)
        self.assertEqual(self.shipment_target.read_text(encoding="utf-8"), first_shipment)
        self.assertIn("ya usan scheduledDateTime", output)

    def test_mixed_receipt_shipment_patch_state_fails_without_mutating_either_file(self) -> None:
        originals = self.write_upstream_sources()
        self.receipt_target.write_text(
            originals["receipt"].replace(
                PATCHER.RECEIPT_RESERVATION_DATE_BEFORE,
                PATCHER.RECEIPT_RESERVATION_DATE_AFTER,
                1,
            ),
            encoding="utf-8",
        )
        mixed_receipt = self.receipt_target.read_text(encoding="utf-8")

        result, _, error = self.apply_patch()

        self.assertFalse(result)
        self.assertIn("estado mixto", error)
        self.assertEqual(self.receipt_target.read_text(encoding="utf-8"), mixed_receipt)
        self.assertEqual(self.shipment_target.read_text(encoding="utf-8"), originals["shipment"])

    def test_upstream_drift_fails_closed_without_mutating_either_file(self) -> None:
        originals = self.write_upstream_sources()
        drifted = originals["shipment"].replace(
            PATCHER.SHIPMENT_RESERVATION_DATE_BEFORE,
            "dateTime(ShipmentResLedger r) += currentDateTime();",
            1,
        )
        self.shipment_target.write_text(drifted, encoding="utf-8")

        result, _, error = self.apply_patch()

        self.assertFalse(result)
        self.assertIn("ShipmentRes difiere del snapshot esperado", error)
        self.assertEqual(self.receipt_target.read_text(encoding="utf-8"), originals["receipt"])
        self.assertEqual(self.shipment_target.read_text(encoding="utf-8"), drifted)

    def test_missing_target_fails_without_modifying_the_other_file(self) -> None:
        originals = self.write_upstream_sources()
        self.shipment_target.unlink()

        result, _, error = self.apply_patch()

        self.assertFalse(result)
        self.assertIn("No se encontró el productor nativo", error)
        self.assertEqual(self.receipt_target.read_text(encoding="utf-8"), originals["receipt"])
        self.assertFalse(self.shipment_target.exists())


class ShadedSourcesPackagingGuardTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory(prefix="rubrova-shaded-sources-")
        root = Path(self.temp_dir.name)
        self.targets = (
            root / "assemble" / "pom.xml",
            root / "platform-assemble" / "pom.xml",
        )
        for target in self.targets:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(
                "<project><build><plugins><plugin><artifactId>maven-shade-plugin</artifactId>"
                "<configuration>" + PATCHER.SHADED_SOURCE_JAR_ENABLED
                + "</configuration></plugin></plugins></build></project>",
                encoding="utf-8",
            )

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def apply_patch(self) -> tuple[bool, str, str]:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with patch.object(PATCHER, "SHADED_SOURCE_POM_TARGETS", self.targets):
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                result = PATCHER.apply_optional_shaded_sources_guard()
        return result, stdout.getvalue(), stderr.getvalue()

    def test_clean_upstream_poms_disable_only_optional_sources_jars(self) -> None:
        originals = [target.read_text(encoding="utf-8") for target in self.targets]
        result, output, error = self.apply_patch()

        self.assertTrue(result, error)
        self.assertIn("se omiten sólo los JAR de fuentes", output)
        for target, original in zip(self.targets, originals, strict=True):
            updated = target.read_text(encoding="utf-8")
            self.assertEqual(updated.count(PATCHER.SHADED_SOURCE_JAR_DISABLED), 1)
            self.assertNotIn(PATCHER.SHADED_SOURCE_JAR_ENABLED, updated)
            self.assertEqual(
                updated.replace(PATCHER.SHADED_SOURCE_JAR_DISABLED, PATCHER.SHADED_SOURCE_JAR_ENABLED, 1),
                original,
                "El ajuste no debe modificar el sombreado del binario ni otros parámetros.",
            )

    def test_running_shaded_sources_guard_twice_is_idempotent(self) -> None:
        first, _, first_error = self.apply_patch()
        self.assertTrue(first, first_error)
        contents = [target.read_text(encoding="utf-8") for target in self.targets]

        second, output, second_error = self.apply_patch()

        self.assertTrue(second, second_error)
        self.assertEqual([target.read_text(encoding="utf-8") for target in self.targets], contents)
        self.assertIn("ya están desactivados", output)

    def test_upstream_drift_fails_without_mutating_either_pom(self) -> None:
        originals = [target.read_text(encoding="utf-8") for target in self.targets]
        self.targets[1].write_text("<project><configuration/></project>", encoding="utf-8")
        originals[1] = self.targets[1].read_text(encoding="utf-8")

        result, _, error = self.apply_patch()

        self.assertFalse(result)
        self.assertIn("Se esperaba exactamente una configuración habilitada", error)
        self.assertEqual(
            [target.read_text(encoding="utf-8") for target in self.targets],
            originals,
            "La validación de ambos POM debe completarse antes de escribir cambios.",
        )

    def test_missing_target_fails_without_creating_or_modifying_files(self) -> None:
        original = self.targets[0].read_text(encoding="utf-8")
        self.targets[1].unlink()

        result, _, error = self.apply_patch()

        self.assertFalse(result)
        self.assertIn("No se encontró el POM upstream de sombreado", error)
        self.assertEqual(self.targets[0].read_text(encoding="utf-8"), original)
        self.assertFalse(self.targets[1].exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
