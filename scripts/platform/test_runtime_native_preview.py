#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import io
import subprocess
import tempfile
import unittest
import zipfile
from xml.etree import ElementTree as ET
from pathlib import Path
from unittest.mock import patch
from security_reflection_catalog import (
    normalize_security_permission_name,
    resolve_native_security_membership_properties,
)


SCRIPT = Path(__file__).with_name("run-local-native-preview.py")
SPEC = importlib.util.spec_from_file_location("rubrova_native_preview", SCRIPT)
assert SPEC and SPEC.loader
native = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(native)


class FakeProcess:
    returncode = None

    def poll(self):
        return self.returncode


class NativePreviewTests(unittest.TestCase):

    def test_security_membership_catalog_uses_exact_native_reflection_signatures(self) -> None:
        properties = {
            "Security.in[Authentication.CustomUser,Security.UserRole]": {
                "caption": "Membresía directa",
                "parent": "",
            },
            "Security.mainRole[Authentication.User]": {
                "caption": "Rol principal",
                "parent": "",
            },
            # This overload delegates from CustomUser to User. It is not a substitute
            # for the underlying DATA property required by the security audit.
            "Security.mainRole[Authentication.CustomUser]": {
                "caption": "Rol principal (sobrecarga)",
                "parent": "",
            },
        }

        resolved = resolve_native_security_membership_properties(properties)

        self.assertEqual(
            resolved,
            [
                {
                    "canonicalName": "Security.in[Authentication.CustomUser,Security.UserRole]",
                    "caption": "Membresía directa",
                },
                {
                    "canonicalName": "Security.mainRole[Authentication.User]",
                    "caption": "Rol principal",
                },
            ],
        )

    def test_native_permission_static_names_are_normalized_strictly(self) -> None:
        self.assertEqual(normalize_security_permission_name("Security_Permission.permit"), "permit")
        self.assertEqual(normalize_security_permission_name("Security_Permission.forbid"), "forbid")
        self.assertEqual(normalize_security_permission_name("Security_Permission.default"), "default")
        self.assertEqual(normalize_security_permission_name("PERMIT"), "permit")
        self.assertIsNone(normalize_security_permission_name("", allow_empty=True))
        with self.assertRaisesRegex(ValueError, "no puede estar vacío"):
            normalize_security_permission_name("")
        with self.assertRaisesRegex(ValueError, "Nombre cualificado inesperado"):
            normalize_security_permission_name("OtherEnum.permit")
        with self.assertRaisesRegex(ValueError, "Valor desconocido"):
            normalize_security_permission_name("Security_Permission.unknown")

    def test_navigator_policy_rows_allow_the_uncaptioned_native_root(self) -> None:
        inspector = Path(__file__).with_name("inspect-mycompany-ui.py").read_text(encoding="utf-8")
        start = inspector.index("for row in role_navigator_policy_rows:")
        end = inspector.index("missing_role_navigator_pairs", start)
        parser = inspector[start:end]
        self.assertIn(
            "if len(parts) != 6 or not parts[0] or not parts[1]:",
            parser,
        )
        self.assertNotIn("or not parts[2]", parser)
        self.assertIn("normalize_security_permission_name(direct_raw, allow_empty=True)", parser)
        self.assertIn("normalize_security_permission_name(effective_raw)", parser)

    def test_security_membership_catalog_rejects_missing_native_signatures(self) -> None:
        properties = {
            # A similarly named overload must not make the native User DATA property
            # appear present.
            "Security.mainRole[Authentication.CustomUser]": {
                "caption": "Rol principal (sobrecarga)",
                "parent": "",
            },
        }

        with self.assertRaisesRegex(ValueError, "Security\\.in\\[Authentication\\.CustomUser,Security\\.UserRole\\]"):
            resolve_native_security_membership_properties(properties)

    def _write_validation_api_war(self, war_path: Path, api_classes: tuple[str, ...]) -> None:
        api_bytes = io.BytesIO()
        with zipfile.ZipFile(api_bytes, "w") as validation_api:
            for class_name in api_classes:
                validation_api.writestr(class_name, b"test-class")
        with zipfile.ZipFile(war_path, "w") as war:
            war.writestr(
                "WEB-INF/lib/validation-api-1.1.0.Final.jar",
                api_bytes.getvalue(),
            )

    def test_client_war_accepts_bean_validation_1_1_api(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            war = Path(temporary) / "client.war"
            self._write_validation_api_war(
                war,
                (
                    "javax/validation/Path.class",
                    "javax/validation/ParameterNameProvider.class",
                ),
            )
            native.validate_client_validation_api(war)

    def test_client_war_rejects_validation_api_1_0_without_parameter_name_provider(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            war = Path(temporary) / "client.war"
            self._write_validation_api_war(war, ("javax/validation/Path.class",))
            with self.assertRaisesRegex(
                native.RuntimeErrorRubrova,
                "javax/validation/ParameterNameProvider[.]class",
            ):
                native.validate_client_validation_api(war)

    def test_client_war_requires_exactly_one_validation_api_jar(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            war = Path(temporary) / "client.war"
            with zipfile.ZipFile(war, "w") as archive:
                archive.writestr("WEB-INF/web.xml", "<web-app/>")
            with self.assertRaisesRegex(native.RuntimeErrorRubrova, "exactamente un JAR validation-api"):
                native.validate_client_validation_api(war)

    def test_server_readiness_reads_server_console_log_outside_log_dir(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            log_dir = root / "runtime" / "lsfusion" / "logs"
            log_dir.mkdir(parents=True)
            console_log = root / "logs" / "server-console.log"
            console_log.parent.mkdir(parents=True)
            console_log.write_text(
                "Server has successfully started in 120 ms\n"
                "Executing onStarted action finished\n",
                encoding="utf-8",
            )
            with patch.object(native, "port_is_open", return_value=True):
                native.wait_for_server_ready(
                    FakeProcess(),
                    log_dir,
                    17652,
                    timeout=1,
                    console_log=console_log,
                )

    def test_server_readiness_ignores_stale_console_markers_from_previous_run(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            log_dir = root / "runtime-logs"
            log_dir.mkdir()
            console_log = root / "server-console.log"
            console_log.write_text(
                "Server has successfully started in a previous run\n"
                "Executing onStarted action finished\n",
                encoding="utf-8",
            )
            previous_run_offset = console_log.stat().st_size
            with (
                patch.object(native, "port_is_open", return_value=True),
                patch.object(native.time, "monotonic", side_effect=[0.0, 0.0, 0.0, 2.0]),
                patch.object(native.time, "sleep", return_value=None),
                self.assertRaisesRegex(native.RuntimeErrorRubrova, "onStarted"),
            ):
                native.wait_for_server_ready(
                    FakeProcess(),
                    log_dir,
                    17652,
                    timeout=1,
                    console_log=console_log,
                    console_log_start_offset=previous_run_offset,
                )

    def test_server_readiness_heartbeat_reports_state_and_redacts_secrets(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            log_dir = root / "runtime-logs"
            log_dir.mkdir()
            console_log = root / "server-console.log"
            console_log.write_text(
                "Booting Rubrova\npassword=do-not-print-this\n",
                encoding="utf-8",
            )
            output = io.StringIO()
            with (
                patch.object(native, "port_is_open", return_value=False),
                patch.object(native.time, "monotonic", side_effect=[0.0, 0.0, 31.0, 61.0]),
                patch.object(native.time, "sleep", return_value=None),
                patch("sys.stdout", output),
                self.assertRaisesRegex(native.RuntimeErrorRubrova, "dentro de 60 segundos"),
            ):
                native.wait_for_server_ready(
                    FakeProcess(),
                    log_dir,
                    17652,
                    timeout=60,
                    console_log=console_log,
                    heartbeat_interval=30,
                )

            self.assertIn("RUBROVA_NATIVE_SERVER_BOOTSTRAP=waiting", output.getvalue())
            self.assertIn("rmi_ready=false", output.getvalue())
            self.assertIn("onstarted=false", output.getvalue())
            self.assertIn("[redactado]", output.getvalue())
            self.assertNotIn("do-not-print-this", output.getvalue())

    def test_native_preview_passes_server_console_log_to_readiness_monitor(self) -> None:
        preview_source = SCRIPT.read_text(encoding="utf-8")
        self.assertIn("console_log=server_log", preview_source)
        self.assertIn("console_log_start_offset=server_log_offset", preview_source)
        self.assertIn("server_log_offset = server_log.stat().st_size", preview_source)
        self.assertIn('server_log = log_dir / "server-console.log"', preview_source)

    def test_server_readiness_requires_rmi_and_onstarted(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            log_dir = Path(temporary)
            (log_dir / "start.log").write_text(
                "Server has successfully started in 120 ms\n"
                "Executing onStarted action finished\n",
                encoding="utf-8",
            )
            with patch.object(native, "port_is_open", return_value=True):
                native.wait_for_server_ready(FakeProcess(), log_dir, 17652, timeout=1)

    def test_server_readiness_does_not_accept_early_start_marker(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            log_dir = Path(temporary)
            (log_dir / "start.log").write_text(
                "Server has successfully started in 120 ms\n",
                encoding="utf-8",
            )
            with (
                patch.object(native, "port_is_open", return_value=True),
                patch.object(native.time, "monotonic", side_effect=[0.0, 0.0, 0.0, 2.0]),
                patch.object(native.time, "sleep", return_value=None),
            ):
                with self.assertRaisesRegex(native.RuntimeErrorRubrova, "onStarted"):
                    native.wait_for_server_ready(FakeProcess(), log_dir, 17652, timeout=1)

    def test_server_exit_during_startup_reports_exit_code(self) -> None:
        process = FakeProcess()
        process.returncode = 17
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(native.RuntimeErrorRubrova, "código 17"):
                native.wait_for_server_ready(process, Path(temporary), 7652, timeout=5)

    def test_configured_tomcat_home_is_used_and_version_is_checked(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            tomcat_home = root / "configured-tomcat"
            (tomcat_home / "bin").mkdir(parents=True)
            (tomcat_home / "lib").mkdir(parents=True)
            (tomcat_home / "bin" / "catalina.sh").write_text("#!/bin/sh\n", encoding="utf-8")
            with zipfile.ZipFile(tomcat_home / "lib" / "catalina.jar", "w") as archive:
                archive.writestr("META-INF/MANIFEST.MF", "Manifest-Version: 1.0\nImplementation-Version: 9.0.124\n")
            selected = native.download_tomcat(
                root / "empty-cache",
                allow_download=False,
                configured_home=str(tomcat_home),
            )
            self.assertEqual(selected, tomcat_home.resolve())

    def test_offline_tomcat_preflight_fails_fast_when_cache_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(native.RuntimeErrorRubrova, "No se encontró Tomcat 9"):
                native.download_tomcat(Path(temporary) / "empty-cache", allow_download=False)

    def test_native_smoke_prepares_tomcat_before_offline_server_start(self) -> None:
        smoke = Path(__file__).with_name("test-runtime-native-smoke.sh").read_text(encoding="utf-8")
        self.assertIn("RUBROVA_NATIVE_TOMCAT_PREFLIGHT_START=true", smoke)
        self.assertIn("timeout=210", smoke)
        self.assertIn("RUBROVA_NATIVE_TOMCAT_PREFLIGHT_PASSED=true", smoke)
        self.assertIn('run-local-native-preview.py" --offline --no-open start', smoke)
        self.assertIn("RUBROVA_NATIVE_STARTUP_TIMEOUT_SECONDS:-600", smoke)
        self.assertLess(smoke.index("RUBROVA_NATIVE_TOMCAT_PREFLIGHT_PASSED=true"), smoke.index("--offline --no-open start"))

    def test_configured_tomcat_with_wrong_version_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            tomcat_home = root / "wrong-tomcat"
            (tomcat_home / "bin").mkdir(parents=True)
            (tomcat_home / "lib").mkdir(parents=True)
            (tomcat_home / "bin" / "catalina.sh").write_text("#!/bin/sh\n", encoding="utf-8")
            with zipfile.ZipFile(tomcat_home / "lib" / "catalina.jar", "w") as archive:
                archive.writestr("META-INF/MANIFEST.MF", "Manifest-Version: 1.0\nImplementation-Version: 10.1.0\n")
            with self.assertRaisesRegex(native.RuntimeErrorRubrova, "requiere Apache Tomcat 9.0.124"):
                native.download_tomcat(
                    root / "empty-cache",
                    allow_download=False,
                    configured_home=str(tomcat_home),
                )

    def test_retail_returns_extension_is_staged_with_native_runtime(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            logics_dir = Path(temporary)
            native.ensure_extension_files(logics_dir)
            staged_module = logics_dir / "RubrovaRetailReturns.lsf"
            self.assertTrue(staged_module.is_file())
            self.assertIn("rubrovaRemainingReturnQuantity", staged_module.read_text(encoding="utf-8"))
            staged_refund_limits = logics_dir / "RubrovaRetailRefundLimits.lsf"
            self.assertTrue(staged_refund_limits.is_file())
            self.assertIn("CONSTRAINT SET(rubrovaRefundedByMethod", staged_refund_limits.read_text(encoding="utf-8"))
            staged_cash_expenses = logics_dir / "RubrovaRetailCashExpenses.lsf"
            self.assertTrue(staged_cash_expenses.is_file())
            self.assertIn("rubrovaPendingCashExpenseCount", staged_cash_expenses.read_text(encoding="utf-8"))
            staged_count = logics_dir / "RubrovaRetailCashReconciliation.lsf"
            self.assertTrue(staged_count.is_file())
            self.assertIn("rubrovaNewCashControlCount", staged_count.read_text(encoding="utf-8"))
            staged_audit = logics_dir / "RubrovaAuditTrail.lsf"
            self.assertTrue(staged_audit.is_file())
            self.assertIn("rubrovaAppendAuditEvent", staged_audit.read_text(encoding="utf-8"))
            staged_ticket = logics_dir / "RubrovaCustomerTicket.lsf"
            self.assertTrue(staged_ticket.is_file())
            staged_roles = logics_dir / "RubrovaRetailRoles.lsf"
            self.assertTrue(staged_roles.is_file())
            self.assertIn("rubrovaCanApproveCredit", staged_roles.read_text(encoding="utf-8"))
            staged_locks = logics_dir / "RubrovaRetailDocumentLocks.lsf"
            self.assertTrue(staged_locks.is_file())
            self.assertIn("CONSTRAINT CHANGED(receipt(ReceiptFile f))", staged_locks.read_text(encoding="utf-8"))
            self.assertIn("rubrovaPrintCustomerTicket", staged_ticket.read_text(encoding="utf-8"))
            staged_ticket_report = logics_dir / "Retail_printRubrovaCustomerTicket.jrxml"
            self.assertTrue(staged_ticket_report.is_file())
            self.assertIn("TICKET COMERCIAL", staged_ticket_report.read_text(encoding="utf-8"))


    def test_ci_sales_fixture_is_added_to_a_temporary_runtime_only(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            logics_dir = Path(temporary)
            entrypoint = logics_dir / "RubrovaCustom.lsf"
            entrypoint.write_text(
                "MODULE RubrovaCustom;\\n"
                "REQUIRE MyCompany, RubrovaPOSLocalization, RubrovaIntegrationResilience, RubrovaPaymentTerminals, RubrovaReplenishmentExport, RubrovaRetailReturns, RubrovaRetailRefundLimits, RubrovaAuditTrail, RubrovaCustomerTicket, RubrovaRetailRoles, RubrovaRetailDocumentLocks;\\n",
                encoding="utf-8",
            )
            previous_port = native.os.environ.get("RUBROVA_CI_MOCK_PROVIDER_PORT")
            native.os.environ["RUBROVA_CI_MOCK_PROVIDER_PORT"] = "18766"
            try:
                native.ensure_ci_sales_fixture(logics_dir)
                native.ensure_ci_sales_fixture(logics_dir)
            finally:
                if previous_port is None:
                    native.os.environ.pop("RUBROVA_CI_MOCK_PROVIDER_PORT", None)
                else:
                    native.os.environ["RUBROVA_CI_MOCK_PROVIDER_PORT"] = previous_port

            updated_entrypoint = entrypoint.read_text(encoding="utf-8")
            self.assertEqual(updated_entrypoint.count("RubrovaCISalesFixture"), 1)
            self.assertIn("RubrovaCIRetailFixture", updated_entrypoint)
            self.assertEqual(updated_entrypoint.count("RubrovaRetailReturns"), 1)
            self.assertEqual(updated_entrypoint.count("RubrovaRetailRefundLimits"), 1)
            self.assertEqual(updated_entrypoint.count("RubrovaAuditTrail"), 1)
            self.assertEqual(updated_entrypoint.count("RubrovaCustomerTicket"), 1)
            self.assertEqual(updated_entrypoint.count("RubrovaRetailRoles"), 1)
            self.assertEqual(updated_entrypoint.count("RubrovaRetailDocumentLocks"), 1)
            self.assertIn("RubrovaCIIntegrationFixture", updated_entrypoint)
            self.assertIn("RubrovaCICostLedgerFixture", updated_entrypoint)
            cost_fixture = (logics_dir / "RubrovaCICostLedgerFixture.lsf").read_text(encoding="utf-8")
            sales_fixture = (logics_dir / "RubrovaCISalesFixture.lsf").read_text(encoding="utf-8")
            retail_fixture = (logics_dir / "RubrovaCIRetailFixture.lsf").read_text(encoding="utf-8")
            integration_fixture = (logics_dir / "RubrovaCIIntegrationFixture.lsf").read_text(encoding="utf-8")
            self.assertIn("REQUIRE MyCompany, Reflection, RubrovaPOSLocalization, RubrovaCIRetailFixture, RubrovaCustomerTicket, RubrovaRetailRoles;", sales_fixture)
            self.assertIn("rubrovaTestSalesReconciliationApi", sales_fixture)
            self.assertIn("rubrovaTestSessionCloseApi", sales_fixture)
            self.assertIn("Caja de prueba Rubrova", retail_fixture)
            self.assertIn("canBeSold(item('rubrova-ci-product')) <- TRUE;", retail_fixture)
            self.assertIn("archived(item('rubrova-ci-product')) <- NULL;", retail_fixture)
            self.assertIn("rubrovaTestPosCatalogProductApi", sales_fixture)
            self.assertIn("rubrovaPrepareFifoCostLedgerApi", cost_fixture)
            self.assertIn("rubrovaCleanupFifoCostLedgerApi", cost_fixture)
            self.assertIn("Inventory.adjustmentLedger(", cost_fixture)
            self.assertIn("Inventory.adjustmentInLedger(", cost_fixture)
            self.assertIn("http://127.0.0.1:18766/slow?delay=5", integration_fixture)

    def test_ci_sales_fixture_rejects_invalid_mock_provider_port(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            logics_dir = Path(temporary)
            (logics_dir / "RubrovaCustom.lsf").write_text(
                "MODULE RubrovaCustom;\\n"
                "REQUIRE MyCompany, RubrovaPOSLocalization, RubrovaIntegrationResilience, RubrovaPaymentTerminals, RubrovaReplenishmentExport, RubrovaRetailReturns, RubrovaRetailRefundLimits, RubrovaAuditTrail, RubrovaCustomerTicket, RubrovaRetailRoles, RubrovaRetailDocumentLocks;\\n",
                encoding="utf-8",
            )
            previous_port = native.os.environ.get("RUBROVA_CI_MOCK_PROVIDER_PORT")
            native.os.environ["RUBROVA_CI_MOCK_PROVIDER_PORT"] = "80"
            try:
                with self.assertRaisesRegex(native.RuntimeErrorRubrova, "entre 1024 y 65535"):
                    native.ensure_ci_sales_fixture(logics_dir)
            finally:
                if previous_port is None:
                    native.os.environ.pop("RUBROVA_CI_MOCK_PROVIDER_PORT", None)
                else:
                    native.os.environ["RUBROVA_CI_MOCK_PROVIDER_PORT"] = previous_port

    def test_local_demo_fixture_is_added_to_temporary_runtime_only(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            logics_dir = Path(temporary) / "logic"
            logics_dir.mkdir()
            user_data = Path(temporary) / "private-user-data"
            entrypoint = logics_dir / "RubrovaCustom.lsf"
            entrypoint.write_text(
                "MODULE RubrovaCustom;\\n"
                "REQUIRE MyCompany, RubrovaPOSLocalization, RubrovaIntegrationResilience, RubrovaPaymentTerminals, RubrovaReplenishmentExport, RubrovaRetailReturns, RubrovaRetailRefundLimits, RubrovaAuditTrail, RubrovaCustomerTicket, RubrovaRetailRoles, RubrovaRetailDocumentLocks;\\n",
                encoding="utf-8",
            )

            with (
                patch.object(native, "user_data_root", return_value=user_data),
                patch.dict(native.os.environ, {"RUBROVA_LOCAL_DEMO_PASSWORD": "RubrovaDemoCI26_Only"}),
            ):
                native.ensure_local_demo_fixture(logics_dir)
                native.ensure_local_demo_fixture(logics_dir)

            owner_password_file = user_data / "demo-owner-password.txt"
            self.assertTrue(owner_password_file.is_file())
            self.assertEqual(owner_password_file.read_text(encoding="utf-8").strip(), "RubrovaDemoCI26_Only")
            if native.os.name != "nt":
                self.assertEqual(owner_password_file.stat().st_mode & 0o077, 0)

            updated_entrypoint = entrypoint.read_text(encoding="utf-8")
            self.assertEqual(updated_entrypoint.count("RubrovaLocalDemoRetail"), 1)
            self.assertEqual(updated_entrypoint.count("RubrovaLocalDemoInventory"), 1)
            self.assertEqual(updated_entrypoint.count("RubrovaRetailReturns"), 1)
            self.assertEqual(updated_entrypoint.count("RubrovaRetailRefundLimits"), 1)
            self.assertEqual(updated_entrypoint.count("RubrovaAuditTrail"), 1)
            self.assertEqual(updated_entrypoint.count("RubrovaCustomerTicket"), 1)
            self.assertEqual(updated_entrypoint.count("RubrovaRetailRoles"), 1)
            self.assertEqual(updated_entrypoint.count("RubrovaRetailDocumentLocks"), 1)
            retail_fixture = (logics_dir / "RubrovaLocalDemoRetail.lsf").read_text(encoding="utf-8")
            inventory_fixture = (logics_dir / "RubrovaLocalDemoInventory.lsf").read_text(encoding="utf-8")
            self.assertIn("Caja de demostración Rubrova", retail_fixture)
            self.assertIn("rubrova-demo-owner", retail_fixture)
            self.assertIn("rubrova_propietario", retail_fixture)
            self.assertIn("setSHA256Password(demoOwner, 'RubrovaDemoCI26_Only')", retail_fixture)
            self.assertNotIn("__RUBROVA_LOCAL_DEMO_OWNER_PASSWORD__", retail_fixture)
            self.assertIn("Producto de demostración Rubrova", retail_fixture)
            self.assertIn("canBeSold(item('rubrova-demo-product')) <- TRUE;", retail_fixture)
            self.assertIn("archived(item('rubrova-demo-product')) <- NULL;", retail_fixture)
            self.assertIn("rubrova-demo", retail_fixture)
            bank_creation = retail_fixture.index("NEW bankDemo = Bank {")
            bank_account_creation = retail_fixture.index("NEW cardAccountDemo = BankAccount {")
            pos_creation = retail_fixture.index("NEW cashRegisterDemo = Pos {")
            self.assertLess(bank_creation, bank_account_creation)
            self.assertLess(bank_account_creation, pos_creation)
            self.assertIn("bank(cardAccountDemo) <- bankDemo;", retail_fixture)
            self.assertNotIn("bank(cardAccountDemo) <- rubrovaDemoCardBank()", retail_fixture)
            self.assertIn("bank(rubrovaDemoCardAccount()) <- rubrovaDemoCardBank();", retail_fixture)
            self.assertIn("Inventory.realQuantity(adjustmentLineDemo) <- 10", inventory_fixture)
            self.assertIn("rubrova-demo-location", inventory_fixture)
            self.assertNotIn("@@api", retail_fixture + inventory_fixture)
            self.assertNotIn("rubrovaTest", retail_fixture + inventory_fixture)
            self.assertNotIn("mock-provider", retail_fixture + inventory_fixture)

    def test_local_demo_owner_password_is_generated_once_and_persisted(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "private-user-data"
            with (
                patch.object(native, "user_data_root", return_value=root),
                patch.dict(native.os.environ, {}, clear=True),
            ):
                first = native.local_demo_owner_password()
                second = native.local_demo_owner_password()

            self.assertEqual(first, second)
            self.assertRegex(first, r"^[A-Za-z0-9_-]{20,128}$")
            password_file = root / "demo-owner-password.txt"
            self.assertTrue(password_file.is_file())
            if native.os.name != "nt":
                self.assertEqual(password_file.stat().st_mode & 0o077, 0)

    def test_local_demo_owner_password_rejects_a_different_override(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "private-user-data"
            with patch.object(native, "user_data_root", return_value=root):
                with patch.dict(native.os.environ, {"RUBROVA_LOCAL_DEMO_PASSWORD": "RubrovaDemoCI26_Only"}):
                    native.local_demo_owner_password()
                with patch.dict(native.os.environ, {"RUBROVA_LOCAL_DEMO_PASSWORD": "RubrovaDemoCI26_Changed"}):
                    with self.assertRaisesRegex(native.RuntimeErrorRubrova, "No se reemplazará automáticamente"):
                        native.local_demo_owner_password()
    def test_demo_config_uses_an_isolated_database_and_distinct_ports(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            config_path = root / "demo-runtime-config.json"
            with patch.object(native, "user_data_root", return_value=root):
                config = native.runtime_config.default_config()
                config["local_runtime"]["java_home"] = "/example/jdk-21"
                native.runtime_config.write_config(config_path, config)

                native.initialize_demo_config(config_path)
                result = native.load_config(config_path)

            self.assertEqual(result["execution"]["target"], "native-local")
            self.assertEqual(result["local_runtime"]["data_directory"], str(root / "demo-preview"))
            self.assertEqual(result["local_runtime"]["ports"], {"postgres": 55433, "rmi": 17653, "web": 8081})
            self.assertEqual(result["local_runtime"]["java_home"], "/example/jdk-21")

    def test_demo_config_refuses_to_modify_the_normal_runtime_config(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with patch.object(native, "user_data_root", return_value=root):
                with self.assertRaisesRegex(native.RuntimeErrorRubrova, "demo-runtime-config.json separado"):
                    native.initialize_demo_config(root / "runtime-config.json")

    def test_demo_ui_smoke_uses_the_register_seeded_by_its_fixture(self) -> None:
        inspector = Path(__file__).with_name("inspect-mycompany-ui.py").read_text(encoding="utf-8")
        smoke = Path(__file__).with_name("test-runtime-native-smoke.sh").read_text(encoding="utf-8")
        fixture = Path(__file__).with_name("fixtures") / "RubrovaLocalDemoRetail.lsf"
        fixture_text = fixture.read_text(encoding="utf-8")

        self.assertIn('register_name: str = "Caja de prueba Rubrova"', inspector)
        self.assertIn("register_name=pos_register_name", inspector)
        self.assertIn('RUBROVA_UI_POS_REGISTER_NAME="Caja de demostración Rubrova"', smoke)
        self.assertIn('RUBROVA_UI_DEMO_OWNER_USERNAME=rubrova-demo-owner', smoke)
        self.assertIn('RUBROVA_UI_DEMO_OWNER_PASSWORD="$DEMO_OWNER_PASSWORD"', smoke)
        self.assertIn('owner_username = os.environ.get(', inspector)
        self.assertIn('owner_username = "rubrova-ci-owner"', inspector)
        self.assertIn('owner_username = os.environ.get(', inspector)
        owner_flow_start = inspector.index("if demo_mode:", inspector.index("admin_context = context"))
        owner_flow_end = inspector.index('visible_snapshot(page, "UI_RETAIL_NAVIGATION")', owner_flow_start)
        owner_flow = inspector[owner_flow_start:owner_flow_end]
        self.assertIn("rubrova-demo-owner", owner_flow)
        self.assertIn("rubrova-ci-owner", owner_flow)
        session_start = inspector.index("wait_for_session_open(page, timeout_seconds=45)", owner_flow_end)
        session_end = inspector.index("session_screenshot = screenshot_path.with_name(", session_start)
        session_flow = inspector[session_start:session_end]
        demo_branch = session_flow[:session_flow.index("                else:")]
        self.assertNotIn("rubrovaTestPosSessionSelectionApi", demo_branch)
        self.assertEqual(session_flow.count("rubrovaTestPosSessionSelectionApi"), 1)
        self.assertIn("name(cashRegisterDemo) <- 'Caja de demostración Rubrova'", fixture_text)
        self.assertIn("bank(cardAccountDemo) <- bankDemo;", fixture_text)
        self.assertLess(
            fixture_text.index("NEW bankDemo = Bank {"),
            fixture_text.index("NEW cardAccountDemo = BankAccount {"),
        )
        self.assertLess(
            fixture_text.index("NEW cardAccountDemo = BankAccount {"),
            fixture_text.index("NEW cashRegisterDemo = Pos {"),
        )

    def test_pos_acceptance_preserves_single_register_selector_values(self) -> None:
        inspector = Path(__file__).with_name("inspect-mycompany-ui.py").read_text(encoding="utf-8")
        start = inspector.index("def wait_until_form_loaded(")
        end = inspector.index("def wait_until_pos_session_ready(", start)
        form_wait = inspector[start:end]

        # MyCompany renders a single available POS as an input value. The wait
        # helper must return that visible selector value as part of its snapshot;
        # otherwise the caller rejects a valid POS because body.innerText omits it.
        self.assertIn("const selectors = [...document.querySelectorAll(", form_wait)
        self.assertIn('value: "value" in element ? element.value || "" : ""', form_wait)
        self.assertIn("register_available = register_name in searchable", form_wait)
        self.assertIn("return searchable", form_wait)
        self.assertNotIn("return last_text", form_wait)

    def test_local_demo_pos_is_visible_under_the_native_current_computer_filter(self) -> None:
        fixture = Path(__file__).with_name("fixtures") / "RubrovaLocalDemoRetail.lsf"
        fixture_text = fixture.read_text(encoding="utf-8")
        vendor = Path(__file__).parents[2] / "vendor"
        dashboard = (
            vendor
            / "mycompany"
            / "src"
            / "main"
            / "lsfusion"
            / "retail"
            / "pos"
            / "dashboard"
            / "PosDashboard.lsf"
        ).read_text(encoding="utf-8")
        authentication = (
            vendor / "platform" / "server" / "src" / "main" / "lsfusion" / "system" / "Authentication.lsf"
        ).read_text(encoding="utf-8")
        security = (
            vendor / "platform" / "server" / "src" / "main" / "lsfusion" / "system" / "Security.lsf"
        ).read_text(encoding="utf-8")

        # Protect the exact upstream availability rule rather than weakening the UI smoke.
        self.assertIn("currentComputer = NATIVE Computer ();", authentication)
        self.assertIn("onWebClientStarted()", security)
        self.assertIn(
            "FILTERS in(p, currentComputer()) OR NOT countPos(currentComputer())",
            dashboard,
        )
        # currentComputer() is connection-scoped; bind the demo POS after the
        # owner web session exists, rather than enumerating computers during seeding.
        self.assertIn("onWebClientStarted() + {", fixture_text)
        self.assertIn("IF currentUser() = rubrovaLocalDemoOwner() AND pos('rubrova-demo') THEN {", fixture_text)
        self.assertIn("in(pos('rubrova-demo'), currentComputer()) <- TRUE;", fixture_text)
        self.assertIn("IF NOT rubrovaDemoCashDenomination100() THEN", fixture_text)
        self.assertIn("rubrovaCashDenominationCompany(demoCashDenomination100) <- defaultCompany();", fixture_text)
        self.assertIn("rubrovaCashDenominationCompany(demoCashDenomination50) <- defaultCompany();", fixture_text)
        self.assertIn("rubrovaCashDenominationCompany(demoCashDenomination20) <- defaultCompany();", fixture_text)
        self.assertNotIn("NEW demoCashDenomination100 = RubrovaCashDenomination", fixture_text.split("onWebClientStarted() + {", 1)[0])
        self.assertNotIn("FOR Computer c IS Computer DO", fixture_text)
        self.assertNotIn("in(Pos p, Computer c) <- TRUE;", fixture_text)


    def test_cash_count_ci_fixture_keys_match_company_scoped_denominations(self) -> None:
        fixture_dir = Path(__file__).with_name("fixtures")
        sales_fixture = (fixture_dir / "RubrovaCISalesFixture.lsf").read_text(encoding="utf-8")
        retail_fixture = (fixture_dir / "RubrovaCIRetailFixture.lsf").read_text(encoding="utf-8")

        for code in ("100", "50", "20"):
            key = f"rubrova-ci-company-cash-{code}"
            self.assertIn("rubrovaCashDenominationKey(d) = '" + key + "'", retail_fixture)
            self.assertIn("Retail.rubrovaCashCountLineKey(l) = '" + key + "'", sales_fixture)

        self.assertIn("lineSetupCompleted = CASE WHEN rubrovaCICashCountLineSetupCompleted() THEN 1 ELSE 0", sales_fixture)
        self.assertIn("lineSetupApplyMessage = rubrovaCICashCountLineSetupApplyMessage()", sales_fixture)
        self.assertIn("rubrovaCreateCashCountStaleMovementApi", sales_fixture)
        self.assertLess(
            sales_fixture.index("rubrovaCITestCashCountStaleAuditCount() ="),
            sales_fixture.index("staleAuditEventCount = rubrovaCITestCashCountStaleAuditCount()"),
        )
        self.assertLess(
            sales_fixture.index("rubrovaCITestCashCountStaleAuditCount() ="),
            sales_fixture.index("rubrovaSetCITestCashCountLinesApi ()"),
        )
        self.assertIn("Retail.rubrovaMarkCashExpensePaid(rubrovaCITestStaleCashMovement())", sales_fixture)
        self.assertIn("Rubrova.eventCode(e) = 'CASH_COUNT_STALE'", sales_fixture)
        self.assertIn("rubrovaTestConfirmedCashCountStateApi", sales_fixture)

        # The same read endpoint used by the runtime smoke must export the
        # persisted STALE metadata and its linked audit event. Checking a
        # similarly named field in another fixture endpoint is insufficient.
        self.assertIn("rubrovaTestCashCountStateApi () {", sales_fixture)
        stale_state_api = sales_fixture.split(
            "rubrovaTestCashCountStateApi () {", 1
        )[1].split("} @@api;", 1)[0]
        self.assertIn(
            "staleAtFound = CASE WHEN Retail.rubrovaCashCountStaleAt(rubrovaCITestCashCount()) THEN 1 ELSE 0",
            stale_state_api,
        )
        self.assertIn(
            "staleByFound = CASE WHEN Retail.rubrovaCashCountStaleBy(rubrovaCITestCashCount()) THEN 1 ELSE 0",
            stale_state_api,
        )
        self.assertIn(
            "staleByName = name(Retail.rubrovaCashCountStaleBy(rubrovaCITestCashCount()))",
            stale_state_api,
        )
        self.assertIn(
            "staleAuditEventCount = rubrovaCITestCashCountStaleAuditCount()",
            stale_state_api,
        )

        ui_script = (Path(__file__).with_name("inspect-mycompany-ui.py")).read_text(encoding="utf-8")
        smoke = (Path(__file__).with_name("test-runtime-native-smoke.sh")).read_text(encoding="utf-8")
        self.assertIn("def verify_cash_count_stale_balance(", ui_script)
        self.assertIn("UI_CASH_COUNT_STALE_AFTER_MOVEMENT=true", ui_script)
        self.assertIn("draft_indexes = [", ui_script)
        self.assertIn("UI_CASH_COUNT_STALE_AFTER_MOVEMENT=true", smoke)
        self.assertIn("UI_RESTART_PERSISTENCE_CASH_COUNT_STALE=true", smoke)
        initial_markers = smoke.split("for marker in \\\n", 1)[1].split("; do", 1)[0]
        restart_markers = smoke.split("RESTART_REQUIRED_MARKERS=(", 1)[1].split(")", 1)[0]
        self.assertNotIn('"UI_RESTART_PERSISTENCE_CASH_COUNT_STALE=true"', initial_markers)
        self.assertIn('"UI_RESTART_PERSISTENCE_CASH_COUNT_STALE=true"', restart_markers)

    def test_cash_transfer_smoke_accounts_for_stale_cash_movement(self) -> None:
        ui_script = (Path(__file__).with_name("inspect-mycompany-ui.py")).read_text(encoding="utf-8")
        transfer_flow = ui_script.split("def verify_cash_transfer_workflow(", 1)[1]

        # The prior STALE test posts a real ARS 1 expense and deliberately
        # retains it. Transfer assertions must preserve that ledger effect.
        self.assertIn('"cashBalance": 199', transfer_flow)
        self.assertIn('"combinedBalance": 100199', transfer_flow)
        self.assertIn('"cashBalance": 5199', transfer_flow)
        self.assertIn('"cashBalance": 3199', transfer_flow)
        self.assertNotIn('"cashBalance": 200', transfer_flow)
        self.assertNotIn('"cashBalance": 5200', transfer_flow)
        self.assertNotIn('"cashBalance": 3200', transfer_flow)
        self.assertNotIn('"combinedBalance": 100200', transfer_flow)


    def test_restart_cash_expense_persistence_includes_stale_movement(self) -> None:
        fixture = Path(__file__).with_name("fixtures") / "RubrovaCISalesFixture.lsf"
        sales_fixture = fixture.read_text(encoding="utf-8")
        ui_script = Path(__file__).with_name("inspect-mycompany-ui.py").read_text(encoding="utf-8")

        # The restart API must keep targeting the original ARS 300 UI expense,
        # not the newer ARS 1 outgoing payment that intentionally makes the
        # second cash count STALE.
        self.assertIn(
            "AND Invoicing.note(op) = 'Gasto de prueba Rubrova CI - limpieza';",
            sales_fixture,
        )
        restart_check = ui_script.split(
            'cash_expense = fetch_restart_api_payload(', 1
        )[1].split('if cash_expense.get("sessionStatus")', 1)[0]
        for expected in (
            '"expenseCount": 2',
            '"paidCount": 2',
            '"paidAmount": 301',
            '"cashBalance": 3199',
            '"expenseAmount": 300',
        ):
            self.assertIn(expected, restart_check)
        self.assertIn(
            'if cash_expense.get("expenseNote") != "Gasto de prueba Rubrova CI - limpieza":',
            ui_script,
        )


    def test_preexisting_postgres_is_never_stopped_by_preview_cleanup(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            data_dir = Path(temporary) / "postgres-data"
            data_dir.mkdir()
            (data_dir / "PG_VERSION").write_text("18\n", encoding="utf-8")
            with patch.object(native.subprocess, "run") as run:
                native.stop_postgres(Path(temporary) / "bin", data_dir, started_by_this_process=False)
                run.assert_not_called()

    def test_postgres_cluster_status_is_scoped_to_rubrova_data_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            data_dir = Path(temporary) / "postgres-data"
            data_dir.mkdir()
            (data_dir / "PG_VERSION").write_text("18\n", encoding="utf-8")
            completed = subprocess.CompletedProcess(args=[], returncode=0, stdout="server is running\n")
            with patch.object(native.subprocess, "run", return_value=completed) as run:
                self.assertTrue(native.postgres_cluster_is_running(Path(temporary) / "bin" / "pg_ctl", data_dir))
                self.assertIn(str(data_dir), run.call_args.args[0])

    def test_tomcat_web_xml_and_connector_are_bound_to_loopback_and_configured_ports(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            tomcat_home = root / "tomcat"
            (tomcat_home / "conf").mkdir(parents=True)
            (tomcat_home / "conf" / "server.xml").write_text(
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<Server><Service><Connector port="8080" protocol="HTTP/1.1"/></Service></Server>',
                encoding="utf-8",
            )
            (tomcat_home / "conf" / "context.xml").write_text(
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<Context><WatchedResource>WEB-INF/web.xml</WatchedResource></Context>',
                encoding="utf-8",
            )
            war = root / "client.war"
            web_xml = """<?xml version="1.0" encoding="UTF-8"?>
<web-app xmlns="http://java.sun.com/xml/ns/javaee"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://java.sun.com/xml/ns/javaee http://java.sun.com/xml/ns/javaee/web-app_2_5.xsd"
         version="2.5">
  <context-param><param-name>host</param-name><param-value>localhost</param-value></context-param>
  <context-param><param-name>port</param-name><param-value>7652</param-value></context-param>
  <context-param><param-name>exportName</param-name><param-value>default</param-value></context-param>
  <servlet>
    <servlet-name>LSFWeb</servlet-name>
    <servlet-class>org.springframework.web.servlet.DispatcherServlet</servlet-class>
    <load-on-startup>1</load-on-startup>
  </servlet>
  <servlet-mapping>
    <servlet-name>LSFWeb</servlet-name>
    <url-pattern>/login</url-pattern>
    <url-pattern>/main</url-pattern>
  </servlet-mapping>
  <welcome-file-list><welcome-file>main</welcome-file></welcome-file-list>
</web-app>
"""
            with zipfile.ZipFile(war, "w") as archive:
                archive.writestr("WEB-INF/web.xml", web_xml)
                archive.writestr("index.html", "ok")
            base = root / "tomcat-base"
            native.prepare_tomcat_base(
                tomcat_home,
                base,
                war,
                {"postgres": 55432, "rmi": 17652, "web": 18080},
            )

            deployed_xml = base / "webapps" / "ROOT" / "WEB-INF" / "web.xml"
            deployed_text = deployed_xml.read_text(encoding="utf-8")
            self.assertIn('xmlns="http://java.sun.com/xml/ns/javaee"', deployed_text)
            self.assertNotIn("<ns0:web-app", deployed_text)
            deployed_root = ET.parse(deployed_xml).getroot()
            namespace = deployed_root.tag.split("}", 1)[0] + "}" if deployed_root.tag.startswith("{") else ""
            servlet_classes = {}
            for servlet in deployed_root.findall(f"{namespace}servlet"):
                name = servlet.find(f"{namespace}servlet-name")
                servlet_class = servlet.find(f"{namespace}servlet-class")
                if name is not None and name.text:
                    servlet_classes[name.text] = servlet_class.text.strip() if servlet_class is not None and servlet_class.text else ""
            mappings = {}
            for mapping in deployed_root.findall(f"{namespace}servlet-mapping"):
                name = mapping.find(f"{namespace}servlet-name")
                patterns = [
                    pattern.text.strip()
                    for pattern in mapping.findall(f"{namespace}url-pattern")
                    if pattern.text and pattern.text.strip()
                ]
                if name is not None and name.text:
                    mappings[name.text] = patterns
            self.assertEqual(servlet_classes.get("LSFWeb"), "org.springframework.web.servlet.DispatcherServlet")
            self.assertIn("/login", mappings.get("LSFWeb", []))
            self.assertIn("/main", mappings.get("LSFWeb", []))
            params = {}
            for item in deployed_root.findall(f"{namespace}context-param"):
                name = item.find(f"{namespace}param-name")
                value = item.find(f"{namespace}param-value")
                if name is not None and value is not None:
                    params[name.text or ""] = value.text
            self.assertEqual(params.get("host"), "127.0.0.1")
            self.assertEqual(params.get("port"), "17652")

            context_xml = ET.parse(base / "conf" / "context.xml").getroot()
            managers = context_xml.findall("Manager")
            self.assertEqual(len(managers), 1)
            self.assertEqual(managers[0].get("pathname"), "")

            server_xml = ET.parse(base / "conf" / "server.xml").getroot()
            connector = server_xml.find(".//Connector")
            self.assertIsNotNone(connector)
            self.assertEqual(connector.get("port"), "18080")
            self.assertEqual(connector.get("address"), "127.0.0.1")


    def test_existing_tomcat_session_manager_is_made_non_persistent(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            tomcat_home = root / "tomcat"
            (tomcat_home / "conf").mkdir(parents=True)
            (tomcat_home / "conf" / "server.xml").write_text(
                '<Server><Service><Connector port="8080"/></Service></Server>',
                encoding="utf-8",
            )
            (tomcat_home / "conf" / "context.xml").write_text(
                '<Context><Manager pathname="SESSIONS.ser" maxActiveSessions="-1"/></Context>',
                encoding="utf-8",
            )
            war = root / "client.war"
            web_xml = (
                '<web-app><context-param><param-name>host</param-name><param-value>localhost</param-value></context-param>'
                '<context-param><param-name>port</param-name><param-value>7652</param-value></context-param></web-app>'
            )
            with zipfile.ZipFile(war, "w") as archive:
                archive.writestr("WEB-INF/web.xml", web_xml)

            base = root / "tomcat-base"
            native.prepare_tomcat_base(
                tomcat_home,
                base,
                war,
                {"postgres": 55432, "rmi": 17652, "web": 18080},
            )

            context_root = ET.parse(base / "conf" / "context.xml").getroot()
            managers = context_root.findall("Manager")
            self.assertEqual(len(managers), 1)
            self.assertEqual(managers[0].get("pathname"), "")
            self.assertEqual(managers[0].get("maxActiveSessions"), "-1")


    def test_missing_rmi_parameters_in_client_war_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            tomcat_home = root / "tomcat"
            (tomcat_home / "conf").mkdir(parents=True)
            (tomcat_home / "conf" / "server.xml").write_text(
                '<Server><Service><Connector port="8080"/></Service></Server>',
                encoding="utf-8",
            )
            war = root / "client.war"
            with zipfile.ZipFile(war, "w") as archive:
                archive.writestr("WEB-INF/web.xml", "<web-app/>")
            with self.assertRaisesRegex(native.RuntimeErrorRubrova, "parámetros RMI requeridos"):
                native.prepare_tomcat_base(
                    tomcat_home,
                    root / "tomcat-base",
                    war,
                    {"postgres": 55432, "rmi": 7652, "web": 8080},
                )

    def test_invalid_war_path_is_rejected_before_extraction(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            tomcat_home = root / "tomcat"
            (tomcat_home / "conf").mkdir(parents=True)
            (tomcat_home / "conf" / "server.xml").write_text(
                '<Server><Service><Connector port="8080"/></Service></Server>',
                encoding="utf-8",
            )
            war = root / "unsafe.war"
            with zipfile.ZipFile(war, "w") as archive:
                archive.writestr("../outside.txt", "not allowed")
                archive.writestr(
                    "WEB-INF/web.xml",
                    '<web-app><context-param><param-name>host</param-name><param-value>localhost</param-value></context-param><context-param><param-name>port</param-name><param-value>7652</param-value></context-param></web-app>',
                )
            with self.assertRaisesRegex(native.RuntimeErrorRubrova, "ruta no segura"):
                native.prepare_tomcat_base(
                    tomcat_home,
                    root / "tomcat-base",
                    war,
                    {"postgres": 55432, "rmi": 7652, "web": 8080},
                )


    def test_tomcat_404_fails_fast_and_includes_deployment_logs(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            logs = root / "logs"
            logs.mkdir()
            (logs / "rubrova-console.log").write_text(
                "SEVERE: One or more listeners failed to start; password=never-print-this\n",
                encoding="utf-8",
            )
            (logs / "localhost.2026-11-24.log").write_text(
                "Context startup failed due to previous errors\n",
                encoding="utf-8",
            )
            web_xml = root / "webapps" / "ROOT" / "WEB-INF" / "web.xml"
            web_xml.parent.mkdir(parents=True)
            web_xml.write_text(
                '<web-app><welcome-file-list><welcome-file>main</welcome-file></welcome-file-list></web-app>',
                encoding="utf-8",
            )
            error = native.urllib.error.HTTPError(
                "http://127.0.0.1:18080/",
                404,
                "Not Found",
                {},
                io.BytesIO(b"<html>Not Found</html>"),
            )
            with (
                patch.object(native.urllib.request, "urlopen", side_effect=error),
                self.assertRaises(native.RuntimeErrorRubrova) as captured,
            ):
                native.wait_for_web(
                    "http://127.0.0.1:18080/",
                    FakeProcess(),
                    tomcat_base=root,
                    timeout=30,
                    not_found_grace_seconds=0,
                )

            message = str(captured.exception)
            self.assertIn("HTTP 404", message)
            self.assertIn("One or more listeners failed to start", message)
            self.assertIn("Página de bienvenida configurada: main", message)
            self.assertIn("[redactado]", message)
            self.assertNotIn("never-print-this", message)

    def test_tomcat_web_startup_accepts_a_successful_response(self) -> None:
        class SuccessfulResponse:
            status = 200

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

        with patch.object(native.urllib.request, "urlopen", return_value=SuccessfulResponse()):
            self.assertIsNone(
                native.wait_for_web(
                    "http://127.0.0.1:18080/",
                    FakeProcess(),
                    timeout=5,
                )
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
