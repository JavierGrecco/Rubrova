import test from "node:test";
import { execFileSync } from "node:child_process";
import assert from "node:assert/strict";
import { readFileSync, readdirSync, existsSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const read = (relative) => readFileSync(path.join(root, relative), "utf8");

const lock = JSON.parse(read("platform/mycompany-6.2.lock.json"));
const entrypointSource = read("extensions/lsfusion/RubrovaCustom.lsf");
const remoteConnectionSource = read("vendor/platform/server/src/main/java/lsfusion/server/physics/admin/authentication/controller/remote/RemoteConnection.java");
const moduleSource = read("extensions/lsfusion/RubrovaPOSLocalization.lsf");
const resilienceSource = read("extensions/lsfusion/RubrovaIntegrationResilience.lsf");
const paymentTerminalSource = read("extensions/lsfusion/RubrovaPaymentTerminals.lsf");
const replenishmentExportSource = read("extensions/lsfusion/RubrovaReplenishmentExport.lsf");
const retailReturnsSource = read("extensions/lsfusion/RubrovaRetailReturns.lsf");
const retailRefundLimitsSource = read("extensions/lsfusion/RubrovaRetailRefundLimits.lsf");
const retailCashExpensesSource = read("extensions/lsfusion/RubrovaRetailCashExpenses.lsf");
const retailCashReconciliationSource = read("extensions/lsfusion/RubrovaRetailCashReconciliation.lsf");
const retailRolesSource = read("extensions/lsfusion/RubrovaRetailRoles.lsf");
const fixtureSeedSource = read("scripts/platform/fixtures/RubrovaCISalesFixture.lsf");
const localDemoRetailSource = read("scripts/platform/fixtures/RubrovaLocalDemoRetail.lsf");
const nativeSecuritySource = read("vendor/platform/server/src/main/lsfusion/system/Security.lsf");
const reflectionStartupXmlSource = read("vendor/platform/server/src/main/resources/lsfusion.xml");
const nativeReflectionSyncTaskSource = read("vendor/platform/server/src/main/java/lsfusion/server/physics/admin/reflection/controller/init/SyncTask.java");
const nativeSecurityPolicyJavaSource = read("vendor/platform/server/src/main/java/lsfusion/server/physics/admin/authentication/security/policy/SecurityPolicy.java");
const nativeFormInstanceJavaSource = read("vendor/platform/server/src/main/java/lsfusion/server/logics/form/interactive/instance/FormInstance.java");
const nativeElementSecurityPolicyJavaSource = read("vendor/platform/server/src/main/java/lsfusion/server/physics/admin/authentication/security/policy/ElementSecurityPolicy.java");
const nativeRoleSecurityPolicyJavaSource = read("vendor/platform/server/src/main/java/lsfusion/server/physics/admin/authentication/security/policy/RoleSecurityPolicy.java");
const nativeSecurityManagerJavaSource = read("vendor/platform/server/src/main/java/lsfusion/server/physics/admin/authentication/security/controller/manager/SecurityManager.java");
const retailSecuritySurfaceInventorySource = read("docs/platform-audit/RETAIL_SECURITY_SURFACE_INVENTORY.md");
const securityAuditDocSource = read("docs/SECURITY_AND_AUDIT.md");
const retailRolesPassportSource = read("docs/platform-audit/modules/RubrovaRetailRoles.md");
const cashCountPassportSource = read("docs/platform-audit/modules/RubrovaRetailCashReconciliation.md");
const customerTicketSource = read("extensions/lsfusion/RubrovaCustomerTicket.lsf");
const customerTicketJrxmlSource = read("extensions/lsfusion/Retail_printRubrovaCustomerTicket.jrxml");
const moduleRouteSource = read("scripts/platform/module-integration-route.mjs");
const creditNoteSource = read("vendor/mycompany/src/main/lsfusion/invoicing/invoices/creditnotes/CreditNote.lsf");
const creditNoteReceiptInitialSource = read("vendor/mycompany/src/main/lsfusion/invoicing/inventory/receipts/CreditNoteReceiptInitial.lsf");
const returnPaymentSource = read("vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/return/PosDashboardReturnPayment.lsf");
const cashMovementSource = read("vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/cash/PosDashboardCash.lsf");
const replenishmentBridgeSource = read("scripts/replenishment/adapt_mycompany_native_export.py");
const replenishmentBridgeTestsSource = read("scripts/replenishment/test_adapt_mycompany_native_export.py");
const nativeReplenishmentFixture = JSON.parse(read("docs/fixtures/mycompany-native-replenishment-export.json"));
const replenishmentPolicyFixture = JSON.parse(read("docs/fixtures/replenishment-planning-policy.json"));
const paymentArchitectureSource = read("docs/PAYMENT_TERMINAL_INTEGRATION_ARCHITECTURE.md");
const bundle = read("extensions/lsfusion/MyCompanyResourceBundle_es_AR.properties");
const upstreamBundle = read("vendor/mycompany/src/main/resources/MyCompanyResourceBundle.properties");
const preparerSource = read("scripts/platform/prepare-mycompany-6.2.sh");
const runtimeSmokeSource = read("scripts/platform/test-runtime-smoke.sh");
const nativeSmokeSource = read("scripts/platform/test-runtime-native-smoke.sh");
const processTreeTimeoutSource = read("scripts/platform/run_with_process_tree_timeout.py");
const processTreeTimeoutTestsSource = read("scripts/platform/test_run_with_process_tree_timeout.py");
const nativeSalesFixtureSource = read("scripts/platform/fixtures/RubrovaCISalesFixture.lsf");
const paymentLedgerSource = read("vendor/mycompany/src/main/lsfusion/invoicing/ledgers/Payment.lsf");
const nativeRetailFixtureSource = read("scripts/platform/fixtures/RubrovaCIRetailFixture.lsf");
const nativeLocalDemoRetailSource = read("scripts/platform/fixtures/RubrovaLocalDemoRetail.lsf");
const retailPaymentMethodInitialSource = read("vendor/mycompany/src/main/lsfusion/retail/payments/PaymentMethodInitial.lsf");
const incomingPaymentInitialSource = read("vendor/mycompany/src/main/lsfusion/invoicing/payments/incoming/IncomingPaymentInitial.lsf");
const outgoingPaymentInitialSource = read("vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentInitial.lsf");
const nativeIntegrationFixtureSource = read("scripts/platform/fixtures/RubrovaCIIntegrationFixture.lsf");
const nativeReplenishmentFixtureSource = read("scripts/platform/fixtures/RubrovaCIReplenishmentFixture.lsf");
const upstreamReceiptSource = read("vendor/mycompany/src/main/lsfusion/inventory/receipts/Receipt.lsf");
const fileUtilsSource = read("vendor/mycompany/src/main/lsfusion/utils/FileUtils.lsf");
const retailDocumentLocksSource = read("extensions/lsfusion/RubrovaRetailDocumentLocks.lsf");
const rubrovaCustomSource = read("extensions/lsfusion/RubrovaCustom.lsf");
const upstreamPurchaseOrderReceiptSource = read("vendor/mycompany/src/main/lsfusion/purchase/inventory/receipts/orders/PurchaseOrderReceipt.lsf");
const upstreamPurchaseOrderConfirmedSource = read("vendor/mycompany/src/main/lsfusion/purchase/orders/PurchaseOrderConfirmed.lsf");
const upstreamPurchaseOrderSource = read("vendor/mycompany/src/main/lsfusion/purchase/orders/PurchaseOrder.lsf");
const nativeCostLedgerFixtureSource = read("scripts/platform/fixtures/RubrovaCICostLedgerFixture.lsf");
const sourcePatcherSource = read("scripts/platform/apply-rubrova-source-patches.py");
const sourcePatcherTestsSource = read("scripts/platform/test_apply_rubrova_source_patches.py");
const uiSmokeSource = read("scripts/platform/inspect-mycompany-ui.py");
const dateTimeCellEditorSource = read("vendor/platform/web-client/src/main/java/lsfusion/gwt/client/form/property/cell/classes/controller/DateTimeCellEditor.java");
const dateCellEditorSource = read("vendor/platform/web-client/src/main/java/lsfusion/gwt/client/form/property/cell/classes/controller/DateCellEditor.java");
const dateRangePickerEditorSource = read("vendor/platform/web-client/src/main/java/lsfusion/gwt/client/form/property/cell/classes/controller/DateRangePickerBasedCellEditor.java");
const propertyPanelRendererSource = read("vendor/platform/web-client/src/main/java/lsfusion/gwt/client/form/property/panel/view/PropertyPanelRenderer.java");
const flexTabBarSource = read("vendor/platform/web-client/src/main/java/lsfusion/gwt/client/form/design/view/flex/FlexTabBar.java");
const flexTabbedPanelSource = read("vendor/platform/web-client/src/main/java/lsfusion/gwt/client/form/design/view/flex/FlexTabbedPanel.java");
const formsControllerSource = read("vendor/platform/web-client/src/main/java/lsfusion/gwt/client/form/controller/FormsController.java");
const nativeListenerCheckSource = read("scripts/platform/native-listener-check.sh");
const nativeListenerCheckTestsSource = read("scripts/platform/test-native-listener-check.sh");
const nativePreviewSource = read("scripts/platform/run-local-native-preview.py");
const nativeRuntimeTestsSource = read("scripts/platform/test_runtime_native_preview.py");
const nativeSmokeDiagnosticsSource = read("scripts/platform/native_smoke_diagnostics.py");
const nativeSmokeDiagnosticsTestsSource = read("scripts/platform/test_native_smoke_diagnostics.py");
const localPreviewSource = read("scripts/platform/run-local-preview-macos.sh");
const dockerOverrideSource = read("platform/compose.rubrova.override.yaml");
const deploySmokeSource = read("scripts/platform/test-deploy-mycompany-6.2.sh");
const nativeRuntimeUrlSource = read("scripts/platform/native_runtime_url.py");
const nativeRuntimeUrlTestsSource = read("scripts/platform/test_native_runtime_url.py");
const posSearchSource = read("vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/PosDashboardSearch.lsf");
const paymentMethodSource = read("vendor/mycompany/src/main/lsfusion/retail/pos/PosPaymentMethod.lsf");
const cashAccountSource = read("vendor/mycompany/src/main/lsfusion/invoicing/accounts/cash/CashAccount.lsf");
const bankAccountSource = read("vendor/mycompany/src/main/lsfusion/invoicing/accounts/bank/BankAccount.lsf");
const billSource = read("vendor/mycompany/src/main/lsfusion/invoicing/bills/Bill.lsf");
const purchaseOrderBillSource = read("vendor/mycompany/src/main/lsfusion/purchase/invoicing/bills/orders/PurchaseOrderBill.lsf");
const billCanceledSource = read("vendor/mycompany/src/main/lsfusion/invoicing/bills/BillCanceled.lsf");
const billReceiptSource = read("vendor/mycompany/src/main/lsfusion/invoicing/inventory/receipts/BillReceipt.lsf");
const receiptCostSource = read("vendor/mycompany/src/main/lsfusion/inventory/receipts/ReceiptCost.lsf");
const receiptReservationSource = read("vendor/mycompany/src/main/lsfusion/inventory/receipts/ReceiptRes.lsf");
const shipmentReservationSource = read("vendor/mycompany/src/main/lsfusion/inventory/shipments/ShipmentRes.lsf");
const patchDocumentationSource = read("patches/lsfusion/README.md");
const billReceiptCostSource = read("vendor/mycompany/src/main/lsfusion/invoicing/inventory/receipts/BillReceiptCost.lsf");
const billReceiptCostServiceSource = read("vendor/mycompany/src/main/lsfusion/invoicing/inventory/receipts/BillReceiptCostService.lsf");
const costLedgerSource = read("vendor/mycompany/src/main/lsfusion/inventory/ledgers/cost/CostLedger.lsf");
const objectUtilsHistorySource = read("vendor/mycompany/src/main/lsfusion/utils/ObjectUtils.lsf");
const docHistorySource = read("vendor/mycompany/src/main/lsfusion/utils/Doc.lsf");
const receiptHistorySource = read("vendor/mycompany/src/main/lsfusion/inventory/receipts/Receipt.lsf");
const passportSourceForReissue = read("docs/platform-audit/modules/PurchaseOrderBillReceipt.md");
const applyActionSourceForReissue = read("vendor/platform/server/src/main/java/lsfusion/server/logics/action/session/action/ApplyAction.java");
const dataSessionSourceForReissue = read("vendor/platform/server/src/main/java/lsfusion/server/logics/action/session/DataSession.java");
const sqlHandledExceptionSourceForReissue = read("vendor/platform/server/src/main/java/lsfusion/server/data/sql/exception/SQLHandledException.java");
const sqlConflictExceptionSourceForReissue = read("vendor/platform/server/src/main/java/lsfusion/server/data/sql/exception/SQLConflictException.java");
const sqlTimeoutExceptionSourceForReissue = read("vendor/platform/server/src/main/java/lsfusion/server/data/sql/exception/SQLTimeoutException.java");
const sqlRetryExceptionSourceForReissue = read("vendor/platform/server/src/main/java/lsfusion/server/data/sql/exception/SQLRetryException.java");
const invoiceSource = read("vendor/mycompany/src/main/lsfusion/invoicing/invoices/Invoice.lsf");
const incomingPaymentSource = read("vendor/mycompany/src/main/lsfusion/invoicing/payments/incoming/IncomingPayment.lsf");
const posPaymentSource = read("vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/PosDashboardPayment.lsf");
const outgoingPaymentSource = read("vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPayment.lsf");
const outgoingPaymentTypeSource = read("vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentType.lsf");
const outgoingPaymentDoneSource = read("vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentDone.lsf");
const outgoingPaymentCanceledSource = read("vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentCanceled.lsf");
const outgoingPaymentIncomingSource = read("vendor/mycompany/src/main/lsfusion/invoicing/payments/incoming/IncomingPaymentOutgoing.lsf");
const outgoingPaymentLedgerSource = read("vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentLedger.lsf");
const outgoingPaymentAnalyticSource = read("vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentAnalyticAccount.lsf");
const analyticAccountSource = read("vendor/mycompany/src/main/lsfusion/invoicing/payments/analyticaccounts/AnalyticAccount.lsf");
const sessionPaymentSource = read("vendor/mycompany/src/main/lsfusion/retail/sessions/SessionPayment.lsf");
const salesSummaryReportSource = read("vendor/mycompany/src/main/lsfusion/sales/reports/SalesSummary.lsf");
const salesLedgerReportSource = read("vendor/mycompany/src/main/lsfusion/sales/reports/SalesLedgerReport.lsf");
const salesLedgerCoreSource = read("vendor/mycompany/src/main/lsfusion/sales/ledgers/SalesLedger.lsf");
const salesLedgerInvoiceSource = read("vendor/mycompany/src/main/lsfusion/sales/invoicing/invoices/ledgers/SalesLedgerInvoice.lsf");
const salesLedgerBillSource = read("vendor/mycompany/src/main/lsfusion/sales/invoicing/bills/ledgers/SalesLedgerBill.lsf");
const salesLedgerBillReceiptSource = read("vendor/mycompany/src/main/lsfusion/sales/invoicing/bills/ledgers/SalesLedgerBillReceipt.lsf");
const salesLedgerInvoiceShipmentSource = read("vendor/mycompany/src/main/lsfusion/sales/invoicing/inventory/shipments/SalesLedgerInvoiceShipment.lsf");
const invoiceShipmentSourceForReporting = read("vendor/mycompany/src/main/lsfusion/invoicing/inventory/shipments/InvoiceShipment.lsf");
const invoiceShipmentInitialSourceForReporting = read("vendor/mycompany/src/main/lsfusion/invoicing/inventory/shipments/InvoiceShipmentInitial.lsf");
const shipmentCostSourceForReporting = read("vendor/mycompany/src/main/lsfusion/inventory/shipments/ShipmentCost.lsf");
const costProductSourceForReporting = read("vendor/mycompany/src/main/lsfusion/inventory/ledgers/cost/CostProduct.lsf");
const inventoryReportSourceForReporting = read("vendor/mycompany/src/main/lsfusion/inventory/reporting/InventoryReport.lsf");
const inventoryValuationSourceForReporting = read("vendor/mycompany/src/main/lsfusion/inventory/reporting/InventoryValuation.lsf");
const costLedgerReportSourceForReporting = read("vendor/mycompany/src/main/lsfusion/inventory/reporting/CostLedgerReport.lsf");
const cashManagementPassportSource = read("docs/platform-audit/modules/PosDashboardCash.md");
const retailReportingMapSource = read("docs/platform-audit/MYCOMPANY_6_2_RETAIL_REPORTING_MAP.md");
const inventoryReportPassportSource = read("docs/platform-audit/modules/InventoryReport.md");
const itemAttributeSource = read("vendor/mycompany/src/main/lsfusion/masterdata/items/attributes/ItemAttribute.lsf");
const adjustmentListSource = read("vendor/mycompany/src/main/lsfusion/inventory/adjustments/lists/AdjustmentList.lsf");
const markdownViewerSource = read("vendor/mycompany/src/main/lsfusion/utils/MarkdownViewer.lsf");
const runtimeWorkflowSource = read(".github/workflows/platform-extension.yml");
const vendorSourceWorkflowSource = read(".github/workflows/vendor-upstream-sources.yml");
const plannerWorkflowSource = read(".github/workflows/replenishment-planner.yml");
const localPreflightSource = read("scripts/platform/local-preflight.sh");
const mockProviderSource = read("scripts/platform/mock-integration-provider.py");
const runtimeImageBuilderSource = read("scripts/platform/build-rubrova-runtime-images.sh");
const runtimeServerDockerfile = read("build/rubrova/runtime/Dockerfile.server");
const runtimeClientDockerfile = read("build/rubrova/runtime/Dockerfile.client");
const sourcePatch = read("scripts/platform/apply-rubrova-source-patches.py");
const dialogBoxHelperSource = read("vendor/platform/web-client/src/main/java/lsfusion/gwt/client/base/view/DialogBoxHelper.java");
const modalWindowSource = read("vendor/platform/web-client/src/main/java/lsfusion/gwt/client/base/view/ModalWindow.java");
const formButtonSource = read("vendor/platform/web-client/src/main/java/lsfusion/gwt/client/base/view/FormButton.java");
const spanishGwtMessagesSource = read("patches/lsfusion/ClientMessages_es.properties");
const gwtModuleSource = read("vendor/platform/web-client/src/main/java/lsfusion/gwt/main.gwt.xml");
const webClientPomSource = read("vendor/platform/web-client/pom.xml");
const noShipmentFixtureSource = read("scripts/platform/fixtures/RubrovaCISalesFixture.lsf");
const noShipmentUiSource = read("scripts/platform/inspect-mycompany-ui.py");
const spanishGwtMessagesVendor = read("vendor/platform/web-client/src/main/java/lsfusion/gwt/client/ClientMessages_es.properties");
const spanishServerMessagesSource = read("patches/lsfusion/ServerResourceBundle_es.properties");
const spanishServerMessagesVendor = read("vendor/platform/server/src/main/resources/ServerResourceBundle_es.properties");
const spanishWebMessagesSource = read("patches/lsfusion/ServerMessages_es.properties");
const spanishWebMessagesVendor = read("vendor/platform/web-client/src/main/resources/ServerMessages_es.properties");
const serverMessagesClass = read("vendor/platform/web-client/src/main/java/lsfusion/base/ServerMessages.java");


function maskLsfCommentsAndStrings(source) {
  const masked = source.split("");
  let quote = null;
  let lineComment = false;
  let blockComment = false;

  for (let index = 0; index < source.length; index += 1) {
    const current = source[index];
    const next = source[index + 1];

    if (lineComment) {
      if (current === "\n") lineComment = false;
      else if (current !== "\r") masked[index] = " ";
      continue;
    }

    if (blockComment) {
      if (current === "*" && next === "/") {
        masked[index] = " ";
        masked[index + 1] = " ";
        index += 1;
        blockComment = false;
      } else if (current !== "\n" && current !== "\r") {
        masked[index] = " ";
      }
      continue;
    }

    if (quote) {
      if (current === "\\") {
        masked[index] = " ";
        if (index + 1 < source.length) {
          if (source[index + 1] !== "\n" && source[index + 1] !== "\r") {
            masked[index + 1] = " ";
          }
          index += 1;
        }
      } else {
        if (current === quote) quote = null;
        if (current !== "\n" && current !== "\r") masked[index] = " ";
      }
      continue;
    }

    if (current === "/" && next === "/") {
      masked[index] = " ";
      masked[index + 1] = " ";
      index += 1;
      lineComment = true;
    } else if (current === "/" && next === "*") {
      masked[index] = " ";
      masked[index + 1] = " ";
      index += 1;
      blockComment = true;
    } else if (current === "'" || current === '"') {
      quote = current;
      masked[index] = " ";
    }
  }

  return masked.join("");
}

function findLsfAssignedCalls(source, propertyName) {
  const masked = maskLsfCommentsAndStrings(source);
  const pattern = new RegExp("\\b" + propertyName + "(?:\\s*\\[[^\\]\\r\\n]+\\])?\\s*\\(", "g");
  const assignments = [];

  let match;
  while ((match = pattern.exec(masked)) !== null) {
    const opening = masked.indexOf("(", match.index);
    if (opening < 0) continue;

    let depth = 0;
    let closing = -1;
    for (let index = opening; index < masked.length; index += 1) {
      if (masked[index] === "(") depth += 1;
      else if (masked[index] === ")") {
        depth -= 1;
        if (depth === 0) {
          closing = index;
          break;
        }
      }
    }

    if (closing < 0) {
      pattern.lastIndex = opening + 1;
      continue;
    }

    let afterCall = closing + 1;
    while (afterCall < masked.length && /\s/.test(masked[afterCall])) {
      afterCall += 1;
    }

    if (masked.slice(afterCall, afterCall + 2) === "<-") {
      assignments.push({
        line: source.slice(0, match.index).split(/\r?\n/).length,
        arguments: source.slice(opening + 1, closing),
      });
    }

    // Skip nested calls: only the outer property call can own this assignment.
    pattern.lastIndex = closing + 1;
  }

  return assignments;
}

function findUserRoleVariables(source) {
  const masked = maskLsfCommentsAndStrings(source);
  const variables = new Set();
  const patterns = [
    /\bUserRole[ \t]+([A-Za-z_][A-Za-z0-9_]*)/g,
    /\bOBJECTS[ \t]+([A-Za-z_][A-Za-z0-9_]*)[ \t]*=[ \t]*UserRole\b/g,
    /\bNEW[ \t]+([A-Za-z_][A-Za-z0-9_]*)[ \t]*=[ \t]*UserRole\b/g,
  ];

  for (const pattern of patterns) {
    let match;
    while ((match = pattern.exec(masked)) !== null) variables.add(match[1]);
  }

  return variables;
}

function splitLsfArguments(argumentsSource) {
  const masked = maskLsfCommentsAndStrings(argumentsSource);
  const result = [];
  let start = 0;
  let parentheses = 0;
  let brackets = 0;
  let braces = 0;

  for (let index = 0; index < masked.length; index += 1) {
    const current = masked[index];
    if (current === "(") parentheses += 1;
    else if (current === ")") parentheses -= 1;
    else if (current === "[") brackets += 1;
    else if (current === "]") brackets -= 1;
    else if (current === "{") braces += 1;
    else if (current === "}") braces -= 1;
    else if (current === "," && parentheses === 0 && brackets === 0 && braces === 0) {
      result.push(argumentsSource.slice(start, index).trim());
      start = index + 1;
    }
  }

  result.push(argumentsSource.slice(start).trim());
  return result;
}

function braceDepthAt(source, stopAt) {
  let depth = 0;
  let quote = null;
  let lineComment = false;
  let blockComment = false;
  for (let index = 0; index < stopAt; index += 1) {
    const current = source[index];
    const next = source[index + 1];
    if (lineComment) {
      if (current === "\n") lineComment = false;
      continue;
    }
    if (blockComment) {
      if (current === "*" && next === "/") {
        blockComment = false;
        index += 1;
      }
      continue;
    }
    if (quote) {
      if (current === "\\") {
        index += 1;
      } else if (current === quote) {
        quote = null;
      }
      continue;
    }
    if (current === "/" && next === "/") {
      lineComment = true;
      index += 1;
    } else if (current === "/" && next === "*") {
      blockComment = true;
      index += 1;
    } else if (current === "'" || current === '"') {
      quote = current;
    } else if (current === "{") {
      depth += 1;
    } else if (current === "}") {
      depth -= 1;
    }
  }
  return depth;
}

function parseProperties(source) {
  const entries = new Map();
  source.split(/\r?\n/).forEach((raw, index) => {
    const line = raw.trim();
    if (!line || line.startsWith("#") || line.startsWith("!")) return;
    const separator = line.indexOf("=");
    assert.ok(separator > 0, "Línea " + (index + 1) + ": falta separador =");
    const key = line.slice(0, separator).trim();
    const value = line.slice(separator + 1).trim();
    assert.ok(!entries.has(key), "Clave duplicada: " + key);
    assert.ok(value.length > 0, "Valor vacío: " + key);
    entries.set(key, value);
  });
  return entries;
}

test("FileUtils protege los adjuntos de Receipt Done en el servidor además de la interfaz", () => {
  assert.ok(upstreamReceiptSource.includes("REQUIRE System, Time, DateUtils, FileUtils"));
  assert.ok(upstreamReceiptSource.includes("@defineObjectFiles(receipt, r, 'Receipt file');"));
  assert.ok(fileUtilsSource.includes("IF NOT readonly(fobj) THEN NEW uof"));
  assert.ok(fileUtilsSource.includes("CUSTOM 'inputFile' ON CHANGE"));
  assert.ok(retailDocumentLocksSource.includes("WHEN CHANGED(done(Receipt r)) AND done(r)"));
  assert.ok(retailDocumentLocksSource.includes("dataReadonly(r) <- TRUE"));
  assert.ok(retailDocumentLocksSource.includes("CONSTRAINT CHANGED(dataReadonly(Receipt r))"));
  assert.ok(retailDocumentLocksSource.includes("CONSTRAINT CHANGED(receipt(ReceiptFile f))"));
  assert.ok(retailDocumentLocksSource.includes("readonly(receipt(f))"));
  assert.ok(nativeReplenishmentFixtureSource.includes("rubrovaTestTryCreateReceiptFileApi"));
  assert.ok(nativeReplenishmentFixtureSource.includes("inputFileGuardBlocked = CASE WHEN Inventory.readonly(rubrovaCIPosStockReceipt()) THEN 1 ELSE 0"));
  assert.ok(nativeReplenishmentFixtureSource.includes("rubrovaCIReceiptFileInsertApplyMessage() <- applyMessage();"));
  assert.ok(uiSmokeSource.includes("UI_FILEUTILS_INPUTFILE_GUARD_RESPONSE_CONFIRMED=true"));
  assert.ok(uiSmokeSource.includes("UI_FILEUTILS_NEWFILE_CONSTRAINT_CONFIRMED=true"));
  assert.ok(uiSmokeSource.includes("No se pueden adjuntar archivos a una recepción bloqueada"));
  assert.ok(uiSmokeSource.includes('file_insert_payload.get("receiptFileObjectCount") != baseline_file_object_count'));
  assert.ok(uiSmokeSource.includes("UI_RECEIPT_FILE_OBJECT_INSERT_DENIED=true"));
  assert.ok(retailDocumentLocksSource.includes("AND done(r)"));
  assert.ok(rubrovaCustomSource.includes("RubrovaRetailDocumentLocks"));
  assert.ok(nativeReplenishmentFixtureSource.includes("Inventory.readonly(rubrovaCIPosStockReceipt())"));
  assert.ok(nativeReplenishmentFixtureSource.includes("Inventory.countFiles(rubrovaCIPosStockReceipt())"));
  assert.ok(nativeReplenishmentFixtureSource.includes("rubrovaTestTryInputFileGuardApi"));
  assert.ok(uiSmokeSource.includes("rubrovaTestTryInputFileGuardApi"));
  assert.ok(uiSmokeSource.includes("UI_FILEUTILS_CUSTOM_INPUT_GUARD_DENIED=true"));
  assert.ok(uiSmokeSource.includes('baseline_file_object_count = file_state_before.get("receiptFileObjectCount")'));
  assert.ok(uiSmokeSource.includes('get("receiptFileObjectCount") != baseline_file_object_count'));
  assert.ok(uiSmokeSource.includes("UI_FILEUTILS_CUSTOM_COMPONENT_NO_STATIC_INPUT=true"));
  assert.ok(uiSmokeSource.includes("UI_FILEUTILS_STATIC_FILE_INPUT_COUNT="));
  assert.ok(uiSmokeSource.includes("UI_FILEUTILS_RECEIPT_ATTACHMENTS_UNCHANGED=true"));
  assert.ok(nativeReplenishmentFixtureSource.includes("rubrovaTestTryUnlockDoneReceiptApi"));
  assert.ok(uiSmokeSource.includes("rubrovaTestTryUnlockDoneReceiptApi"));
  assert.ok(uiSmokeSource.includes("UI_RECEIPT_DONE_LOCK_SERVER_SIDE_UNLOCK_DENIED=true"));
});

test("CostLedger captura FIFO fuera de secuencia con ajustes nativos y limpia sus capas", () => {
  assert.ok(nativeCostLedgerFixtureSource.includes("MODULE RubrovaCICostLedgerFixture;"));
  assert.ok(nativeCostLedgerFixtureSource.includes("REQUIRE MyCompany, RubrovaCISalesFixture;"));
  assert.ok(nativeCostLedgerFixtureSource.includes("Inventory.adjustmentInLedger("));
  assert.ok(nativeCostLedgerFixtureSource.includes("Inventory.adjustmentLedger("));
  assert.ok(nativeCostLedgerFixtureSource.includes("Inventory.quantity(rubrovaCIFifoOutboundOutCostLedger(), rubrovaCIFifoFutureInCostLedger())"));
  assert.ok(nativeCostLedgerFixtureSource.includes("Inventory.cancel(rubrovaCIFifoOutboundAdjustment())"));
  assert.ok(nativeCostLedgerFixtureSource.includes("Inventory.cancel(rubrovaCIFifoFutureAdjustment())"));
  assert.ok(nativeCostLedgerFixtureSource.includes("Inventory.cancel(rubrovaCIFifoOldAdjustment())"));
  assert.doesNotMatch(nativeCostLedgerFixtureSource, /NEW Inventory[.](?:InCostLedger|OutCostLedger|CostLedger)/);
  assert.ok(nativeCostLedgerFixtureSource.includes("Inventory.dateTime(fifoOutbound) <- subtractDay(currentDateTime(), 3)"));
  assert.ok(nativeCostLedgerFixtureSource.includes("Inventory.dateTime(fifoFuture) <- subtractDay(currentDateTime(), 1)"));
  assert.ok(nativeCostLedgerFixtureSource.includes("rubrova-ci-fifo-control-product"));
  assert.ok(nativeCostLedgerFixtureSource.includes("Inventory.realQuantity(fifoControlOldLine) <- 10;"));
  assert.ok(nativeCostLedgerFixtureSource.includes("Inventory.realQuantity(fifoControlOutboundLine) <- 5;"));
  assert.ok(nativeCostLedgerFixtureSource.includes("Inventory.quantity(rubrovaCIFifoControlOutboundOutCostLedger(), rubrovaCIFifoControlFutureInCostLedger())"));
  assert.ok(nativeCostLedgerFixtureSource.includes("Inventory.cancel(rubrovaCIFifoControlOutboundAdjustment())"));
  assert.ok(nativeCostLedgerFixtureSource.includes("Inventory.cancel(rubrovaCIFifoControlFutureAdjustment())"));
  assert.ok(nativeCostLedgerFixtureSource.includes("Inventory.cancel(rubrovaCIFifoControlOldAdjustment())"));
  assert.ok(uiSmokeSource.includes("def verify_fifo_cost_ledger_fixture(context: Any, url: str) -> None:"));
  assert.ok(uiSmokeSource.includes("UI_COST_LEDGER_FIFO_NONNEGATIVE_STOCK_RECONCILED=true"));
  assert.ok(uiSmokeSource.includes("UI_COST_LEDGER_FIFO_NEGATIVE_HISTORY_DIAGNOSTIC=true"));
  assert.ok(uiSmokeSource.includes("UI_COST_LEDGER_FIFO_ALLOCATION_RECONCILED=true"));
  assert.ok(uiSmokeSource.includes("UI_COST_LEDGER_FIFO_FIXTURE_CLEANUP=passed"));
  assert.ok(nativeSmokeSource.includes("RUBROVA_UI_VERIFY_FIFO_COST=true"));
  assert.ok(nativeSmokeSource.includes("UI_COST_LEDGER_FIFO_DIAGNOSTIC_CAPTURED=true"));
  assert.ok(costLedgerSource.includes("dateTime(il) <= dateTime(ol)"));
});

test("InventoryReport concilia filas ResLedger anteriores/posteriores al corte y limpia con acciones nativas", () => {
  assert.ok(nativeReplenishmentFixtureSource.includes("rubrovaPrepareHistoricalInventoryLedgerApi ()"));
  assert.ok(nativeReplenishmentFixtureSource.includes("testLocationId = Inventory.id(Sales.rubrovaCITestLocation())"));
  assert.ok(nativeReplenishmentFixtureSource.includes("testLocationName = Inventory.name(Sales.rubrovaCITestLocation())"));
  assert.ok(nativeReplenishmentFixtureSource.includes("rubrovaCIHistoricalFixturePrepared() <- NULL"));
  const historicalFlagsDeclaration = nativeReplenishmentFixtureSource.indexOf("rubrovaCIHistoricalFixturePrepared = DATA BOOLEAN ();");
  const historicalSeedAction = nativeReplenishmentFixtureSource.indexOf("loadDefaultData () + {");
  assert.ok(
    historicalFlagsDeclaration >= 0 && historicalFlagsDeclaration < historicalSeedAction,
    "Las propiedades históricas deben declararse antes del seed que las inicializa."
  );
  assert.ok(nativeReplenishmentFixtureSource.includes("rubrovaCIHistoricalPrecheckPrepared = DATA BOOLEAN ();"));
  assert.ok(nativeReplenishmentFixtureSource.includes("rubrovaCIHistoricalFixtureCleaned = DATA BOOLEAN ();"));
  assert.ok(nativeReplenishmentFixtureSource.includes("rubrovaCIHistoricalFixtureCleaned() <- NULL"));
  assert.ok(nativeReplenishmentFixtureSource.includes("rubrovaCIHistoricalPrecheckPrepared() <- NULL"));
  assert.ok(nativeReplenishmentFixtureSource.includes("Inventory.theoreticalQuantity(historicalAdjustmentLine) <- rubrovaCIHistoricalBaselineOnHandA();"));
  assert.ok(nativeReplenishmentFixtureSource.includes("Inventory.realQuantity(historicalAdjustmentLine) <- rubrovaCIHistoricalBaselineOnHandA() + 10;"));
  assert.doesNotMatch(nativeReplenishmentFixtureSource, /Inventory[.]fillTheoreticalQuantity\(historicalAdjustmentLine\)/);
  assert.ok(nativeReplenishmentFixtureSource.includes("rubrovaCIHistoricalAdjustmentActiveLedgerCount()"));
  assert.ok(nativeReplenishmentFixtureSource.includes("historicalAdjustmentLedgerQuantity = rubrovaCIHistoricalAdjustmentLedgerQuantity()"));
  assert.ok(nativeReplenishmentFixtureSource.includes("rubrovaCleanupHistoricalInventoryLedgerApi ()"));
  assert.ok(nativeReplenishmentFixtureSource.includes("Purchase.confirmed(historicalPastPurchase) <- TRUE"));
  assert.ok(nativeReplenishmentFixtureSource.includes("Purchase.confirmed(historicalFuturePurchase) <- TRUE"));
  assert.ok(nativeReplenishmentFixtureSource.includes("Sales.confirmed(historicalPastSales) <- TRUE"));
  assert.ok(nativeReplenishmentFixtureSource.includes("Sales.confirmed(historicalFutureSales) <- TRUE"));
  assert.ok(nativeReplenishmentFixtureSource.includes("Inventory.precheckAvailability(rubrovaCIHistoricalPastShipment())"));
  assert.ok(nativeReplenishmentFixtureSource.includes("Inventory.precheckAvailability(rubrovaCIHistoricalFutureShipment())"));
  assert.ok(nativeReplenishmentFixtureSource.includes("pastReceiptResQuantity = rubrovaCIHistoricalReceiptResQuantity"));
  assert.ok(nativeReplenishmentFixtureSource.includes("futureShipmentResQuantity = rubrovaCIHistoricalShipmentResQuantity"));
  assert.ok(nativeReplenishmentFixtureSource.includes("Inventory.cancel(rubrovaCIHistoricalPastReceipt())"));
  assert.ok(nativeReplenishmentFixtureSource.includes("Inventory.cancel(rubrovaCIHistoricalFutureShipment())"));
  assert.ok(nativeReplenishmentFixtureSource.includes("Purchase.cancel(rubrovaCIHistoricalPastPurchaseOrder())"));
  assert.ok(nativeReplenishmentFixtureSource.includes("Sales.cancel(rubrovaCIHistoricalFutureSalesOrder())"));
  assert.ok(nativeReplenishmentFixtureSource.includes("Inventory.cancel(rubrovaCIHistoricalAdjustment())"));
  assert.ok(uiSmokeSource.includes("historicalAdjustmentDifference"));
  assert.ok(uiSmokeSource.includes("historicalAdjustmentActiveLedgerCountAfterCleanup"));
  assert.ok(uiSmokeSource.includes("def select_historical_inventory_location()"));
  assert.ok(uiSmokeSource.includes('form.locator(\'[lsfusion-container="GRID(TREE locations)"]\')'));
  assert.ok(uiSmokeSource.includes('tree.locator("tbody tr.data-grid-row")'));
  assert.ok(uiSmokeSource.includes("UI_INVENTORY_REPORT_HISTORICAL_LOCATION_TREE_CANDIDATES="));
  assert.doesNotMatch(uiSmokeSource, /form[.]get_by_text\(location_name, exact=True\)/);
  assert.ok(uiSmokeSource.includes("UI_INVENTORY_REPORT_HISTORICAL_LOCATION_SELECTED=true"));
  assert.ok(uiSmokeSource.includes("testLocationId") && uiSmokeSource.includes('"rubrova-ci-location"'));
  assert.ok(uiSmokeSource.includes("UI_INVENTORY_REPORT_HISTORICAL_ON_HAND_VALUE="));
  assert.equal((nativeSmokeSource.match(/UI_INVENTORY_REPORT_HISTORICAL_ON_HAND_VALUE=/g) || []).length, 2);
  const restartMarkers = nativeSmokeSource.split("RESTART_REQUIRED_MARKERS=(")[1]?.split("\n)")[0] || "";
  assert.ok(restartMarkers.includes("UI_INVENTORY_REPORT_HISTORICAL_ON_HAND_VALUE="));
  assert.doesNotMatch(
    restartMarkers,
    /UI_RETURN_QUANTITY_GUARD_ENABLED|UI_REPLENISHMENT_RECEIPT_DONE_CANCELLATION_VERIFIED|UI_SUPPLIER_BILL_DELIVERED_CANCELLATION_DIAGNOSTICS_CAPTURED/
  );
  assert.ok(nativeSmokeSource.includes('"UI_RETURN_QUANTITY_GUARD_ENABLED=true" \\'));
  assert.ok(nativeSmokeSource.includes('"UI_REPLENISHMENT_RECEIPT_DONE_CANCELLATION_VERIFIED=true" \\'));
  assert.ok(nativeSmokeSource.includes('"UI_SUPPLIER_BILL_DELIVERED_CANCELLATION_DIAGNOSTICS_CAPTURED=true" \\'));
  assert.ok(
    nativeSmokeSource.includes('grep -Fq "UI_SUPPLIER_BILL_DELIVERED_REISSUE_AVAILABLE=true" "$UI_LOG_FILE"') &&
      nativeSmokeSource.includes('grep -Fq "UI_SUPPLIER_BILL_DELIVERED_REISSUE_BLOCKED=true" "$UI_LOG_FILE"'),
    "Los escenarios de cancelación y reemisión se validan en la pasada funcional inicial."
  );
  assert.ok(uiSmokeSource.includes("UI_INVENTORY_REPORT_HISTORICAL_RESLEDGER_ROWS_ACCEPTANCE=passed"));
  assert.ok(uiSmokeSource.includes("UI_INVENTORY_REPORT_HISTORICAL_FIXTURE_CLEANUP=passed"));
  assert.ok(uiSmokeSource.includes('visible_tab_bar_items(form, "Reservation ledger")'));
  assert.ok(uiSmokeSource.includes('visible_tab_bar_items(form, "Informe de inventario")'));
  assert.ok(uiSmokeSource.includes("visible_cells[-3]"));
  assert.ok(uiSmokeSource.includes("rubrovaPrepareHistoricalInventoryLedgerApi"));
  assert.ok(uiSmokeSource.includes("rubrovaCleanupHistoricalInventoryLedgerApi"));
  const persistedOnlyBranch = uiSmokeSource.split('if os.environ.get("RUBROVA_UI_VERIFY_PERSISTED_ONLY", "false").lower() == "true":')[1]?.split("return 0")[0] || "";
  const historicalReportIndex = persistedOnlyBranch.indexOf("verify_inventory_report_historical_cut_ui(context, url, page, screenshot_path)");
  const persistenceIndex = persistedOnlyBranch.indexOf("verify_restarted_persistence(context, url)");
  assert.ok(
    historicalReportIndex >= 0 && persistenceIndex > historicalReportIndex,
    "La fixture histórica se debe cancelar antes de conciliar el saldo persistente del POS."
  );
});

test("InventoryReport tiene pasaporte propio y declara sus límites temporales", () => {
  assert.match(inventoryReportSourceForReporting, /MODULE InventoryReport/);
  assert.match(inventoryReportPassportSource, /dateTime\(rl\) <= dt OR NOT dt/);
  assert.match(inventoryReportPassportSource, /No se debe presentar «disponible al corte»/);
  assert.match(inventoryReportPassportSource, /dateReceived\(l,p\).*dateShipped\(l,p\)/s);
  assert.match(inventoryReportPassportSource, /no es un snapshot versionado/);
  assert.ok(read("docs/platform-audit/README.md").includes("modules/InventoryReport.md"));
  assert.ok(read("docs/platform-audit/MYCOMPANY_6_2_MODULE_INTEGRATION_DIRECTORY.md").includes("Ficha InventoryReport"));
});
test("versión, procedencia, licencias y artefactos están fijados", () => {
  assert.equal(lock.application.version, "6.2");
  assert.equal(lock.application.tag, "6.2");
  assert.match(lock.application.sourceCommit, /^[0-9a-f]{40}$/);
  assert.equal(lock.application.license, "Apache-2.0");
  assert.equal(lock.application.platformLicense, "LGPL-3.0");
  assert.match(lock.artifacts.windowsInstaller.sha256, /^[0-9a-f]{64}$/);
  assert.match(lock.artifacts.applicationJar.sha256, /^[0-9a-f]{64}$/);
  assert.match(lock.artifacts.dockerCompose.sha256, /^[0-9a-f]{64}$/);
  assert.match(lock.artifacts.dockerCompose.url, /\/6\.2\/compose\.yaml$/);
  assert.match(lock.artifacts.dockerCompose.sha256Source, /macOS 26 ARM64 run 44785005509/);
  assert.match(preparerSource, new RegExp("^[ \\t]*JAR_SHA256=\"" + lock.artifacts.applicationJar.sha256 + "\"$", "m"));
  assert.match(preparerSource, new RegExp("^COMPOSE_SHA256=\"" + lock.artifacts.dockerCompose.sha256 + "\"$", "m"));
  assert.match(preparerSource, /El Compose existente no coincide con el SHA-256 fijado/);
  assert.match(preparerSource, /Hash SHA-256 incorrecto para el Compose/);
  assert.match(preparerSource, /RUBROVA_SKIP_OFFICIAL_LOGIC_JAR/);
  assert.match(preparerSource, /Omitiendo el JAR oficial de lógica/);
});

test("la inicialización de conexiones RMI serializa las escrituras de locale por usuario", () => {
  const init = remoteConnectionSource.split("public void initConnectionContext")[1]?.split("private void initUser")[0] || "";
  assert.match(remoteConnectionSource, /private static final Object\[\] userContextLocks = createUserContextLocks\(\)/);
  assert.match(remoteConnectionSource, /Math[.]floorMod\(login == null \? 0 : login[.]hashCode\(\), userContextLocks[.]length\)/);
  assert.match(init, /String userLogin = securityManager[.]parseToken\(token\)/);
  assert.match(init, /synchronized \(userContextLock\(userLogin\)\)/);
  assert.ok(
    init.indexOf("synchronized (userContextLock(userLogin))") < init.indexOf("getExecSession()"),
    "El bloqueo por usuario debe adquirirse antes de abrir una transacción PostgreSQL."
  );
  assert.match(remoteConnectionSource, /clientLanguage[.]change\(userInfo[.]language, session, user\)/);
});

test("las corridas se serializan por trabajo sin bloquear toda la rama por macOS", () => {
  assert.doesNotMatch(
    runtimeWorkflowSource,
    /^concurrency:\s*\n\s*group:\s*rubrova-platform-/m,
    "No debe existir una exclusión mutua global: un macos-26 en cola no puede detener Linux ni los pushes posteriores."
  );
  assert.equal(
    (runtimeWorkflowSource.match(/^      cancel-in-progress: false$/gm) || []).length,
    3,
    "Build y diagnósticos no se cancelan; el smoke nativo sí reemplaza una revisión obsoleta de la misma rama."
  );
  const nativeSmokeJob = runtimeWorkflowSource.split("  native-runtime-smoke:\n")[1]?.split("\n  runtime-smoke:")[0] || "";
  assert.match(nativeSmokeJob, /cancel-in-progress:\s*true/);
  assert.match(runtimeWorkflowSource, /build-fork:\s*\n[\s\S]*?timeout-minutes: 20[\s\S]*?group: rubrova-build-fork-\$\{\{ github[.]ref \}\}[\s\S]*?cancel-in-progress: false/);
  assert.match(
    runtimeWorkflowSource,
    /workflow_dispatch:\s*\n\s*inputs:\s*\n\s*run_macos_smoke:[\s\S]*?type: boolean[\s\S]*?default: false/
  );
  assert.match(
    runtimeWorkflowSource,
    /native-runtime-smoke-macos-arm64:\s*\n\s*if: github[.]event_name == 'workflow_dispatch' && inputs[.]run_macos_smoke == true/
  );
});

test("el paso de smoke offline nativo tiene límite total y heartbeat observable", () => {
  const linuxJobLine = runtimeWorkflowSource.indexOf("  native-runtime-smoke:");
  const nextJobLine = runtimeWorkflowSource.indexOf("\n  runtime-smoke:", linuxJobLine);
  assert.ok(linuxJobLine >= 0 && nextJobLine > linuxJobLine);
  const linuxJobSource = runtimeWorkflowSource.slice(linuxJobLine, nextJobLine);
  const nativeStep = linuxJobSource
    .split("- name: Ejecutar servidor local y comprobar interfaz sin salida a Internet")[1]
    ?.split("\n      - name: Conservar evidencia del runtime nativo")[0] ?? "";
  assert.ok(nativeStep.length > 0, "Debe existir el paso offline nativo.");
  assert.match(nativeStep, /timeout-minutes: 20/);
  assert.match(nativeStep, /RUBROVA_NATIVE_UI_TIMEOUT_SECONDS: "600"/);
  assert.match(nativeStep, /RUBROVA_NATIVE_UI_HEARTBEAT_SECONDS: "30"/);
  assert.ok(nativeStep.includes("python3 scripts/platform/run_with_process_tree_timeout.py"));
  assert.ok(nativeStep.includes("--timeout-seconds 1080 --grace-seconds 20 --heartbeat-seconds 30"));
  assert.ok(nativeStep.includes("-- bash scripts/platform/test-runtime-native-smoke.sh"));
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_UI_TIMEOUT_SECONDS", "600"/);
});

test("el watchdog del smoke elimina procesos hijos en sesiones separadas al alcanzar el límite", () => {
  assert.ok(processTreeTimeoutSource.includes("start_new_session"));
  assert.ok(processTreeTimeoutSource.includes("descendant_pids"));
  assert.ok(processTreeTimeoutTestsSource.includes("test_timeout_kills_root_and_detached_descendant"));
  if (process.platform === "linux") {
    const output = execFileSync(
      "python3",
      ["scripts/platform/test_run_with_process_tree_timeout.py"],
      { cwd: root, encoding: "utf8", timeout: 10_000 }
    );
    assert.match(output, /OK/);
  }
});
test("el smoke nativo instala PostgreSQL sin depender del feed Microsoft del runner", () => {
  const postgresInstallStep = runtimeWorkflowSource
    .split("- name: Instalar PostgreSQL 18 nativo en el runner")[1]
    ?.split("\n      - name: Preparar Chromium para la inspección de interfaz")[0] ?? "";
  assert.ok(postgresInstallStep.length > 0, "Debe existir un paso explícito de instalación nativa de PostgreSQL.");
  assert.match(postgresInstallStep, /packages[.]microsoft[.]com/);
  assert.match(postgresInstallStep, /RUBROVA_APT_DISABLED_MICROSOFT_ENTRIES/);
  assert.match(postgresInstallStep, /source[.]suffix == "[.]sources"/);
  assert.match(postgresInstallStep, /sudo apt-get update/);
  assert.ok(
    postgresInstallStep.indexOf("RUBROVA_APT_DISABLED_MICROSOFT_ENTRIES")
      < postgresInstallStep.indexOf("sudo apt-get update"),
    "El feed Microsoft no requerido debe aislarse antes de actualizar los índices APT."
  );
  assert.match(postgresInstallStep, /postgresql-18 postgresql-client-18 iproute2/);
});

test("el watchdog nativo usa límite y heartbeat configurables y finaliza todo el grupo Chromium", () => {
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_UI_TIMEOUT_SECONDS/);
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_UI_HEARTBEAT_SECONDS/);
  assert.match(nativeSmokeSource, /start_new_session=True/);
  assert.match(nativeSmokeSource, /process[.]wait\(timeout=min\(float\(heartbeat_seconds\), remaining\)\)/);
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_UI_WATCHDOG_RUNNING=/);
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_UI_WATCHDOG_TIMEOUT=true/);
  assert.match(nativeSmokeSource, /os[.]killpg\(process[.]pid, signal[.]SIGTERM\)/);
  assert.match(nativeSmokeSource, /signal[.]SIGKILL/);
  assert.ok(nativeSmokeSource.includes("os.killpg(process.pid, signal.SIGKILL)"));
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_UI_WATCHDOG=passed/);
});

test("el smoke aceptado corre en Linux x86_64 y sólo admite emulación Mac con opt-in", () => {
  assert.match(runtimeSmokeSource, /uname -s/);
  assert.match(runtimeSmokeSource, /uname -m/);
  assert.match(runtimeSmokeSource, /Linux.*x86_64/);
  assert.match(runtimeSmokeSource, /Darwin.*arm64/);
  assert.match(runtimeSmokeSource, /RUBROVA_ALLOW_EXPERIMENTAL_MACOS_AMD64_EMULATION/);
  assert.match(runtimeSmokeSource, /LOCAL_MAC_PREVIEW=true/);
  assert.match(runtimeSmokeSource, /platform: linux\/amd64/);
  assert.match(runtimeSmokeSource, /ports: !override/);
  assert.match(runtimeSmokeSource, /127[.]0[.]0[.]1:8080:8080/);
  assert.match(runtimeSmokeSource, /127[.]0[.]0[.]1:7652:7652/);
  assert.match(runtimeSmokeSource, /RUBROVA_KEEP_RUNTIME_STACK/);
  assert.match(runtimeSmokeSource, /VISTA PREVIA RUBROVA ACTIVA/);
  assert.match(runtimeSmokeSource, /logics\.topModule = RubrovaCustom/);
  assert.match(runtimeSmokeSource, /compose config --quiet/);
  assert.match(runtimeSmokeSource, /compose up -d/);
  assert.ok(runtimeSmokeSource.includes('    image: $CLIENT_IMAGE\n    platform: linux/amd64\n    networks:\n      - default\n      - ingress\n    # Publish through the non-internal ingress bridge, bound only to loopback.\n    ports: !override\n      - "127.0.0.1:8080:8080"\n    pull_policy: never'));
  assert.match(runtimeSmokeSource, /CLIENT_HOST_BINDINGS_JSON/);
  assert.match(runtimeSmokeSource, /HostIp/);
  assert.match(runtimeSmokeSource, /HostPort/);
  assert.match(runtimeSmokeSource, /RUBROVA_CLIENT_LOOPBACK_BINDING=127[.]0[.]0[.]1:8080/);
  assert.match(runtimeSmokeSource, /diagnose_client_web_connectivity/);
  assert.match(runtimeSmokeSource, /--noproxy/);
  assert.match(runtimeSmokeSource, /RUBROVA_HTTP_DIAGNOSTIC_GRACE_SECONDS/);
  assert.match(runtimeSmokeSource, /:1F90/);
  assert.match(runtimeSmokeSource, /CLIENT_INTERNAL_HTTP/);
  assert.match(runtimeSmokeSource, /RUBROVA_CLIENT_PUBLISHED_PORT=127[.]0[.]0[.]1:8080/);
  assert.match(runtimeSmokeSource, /enable_ip_masquerade: "false"/);
  assert.match(runtimeSmokeSource, /networks:\n      - default\n      - ingress/);
  assert.match(runtimeSmokeSource, /RUBROVA_CLIENT_EXTERNAL_EGRESS=blocked/);
  assert.match(runtimeSmokeSource, /RUBROVA_INGRESS_EGRESS_MASQUERADE=false/);
  assert.match(runtimeSmokeSource, /build-rubrova-runtime-images[.]sh/);
  assert.match(runtimeSmokeSource, /pull_policy: never/);
  assert.match(runtimeSmokeSource, /rubrova\/server:6[.]2-/);
  assert.match(runtimeSmokeSource, /rubrova\/logics:6[.]2-/);
  assert.match(runtimeSmokeSource, /rubrova\/client:6[.]2-/);
  assert.doesNotMatch(runtimeSmokeSource, /image: lsfusion\/(mycompany|server|client):/);
  assert.match(runtimeSmokeSource, /RUBROVA_BUILD_ARTIFACTS_DIR/);
  assert.match(runtimeSmokeSource, /compose config --images/);
  assert.match(runtimeSmokeSource, /RUBROVA_PLAYWRIGHT_PYTHON/);
  assert.match(nativeRetailFixtureSource, /rubrova-ci/);
  assert.match(nativeRetailFixtureSource, /rubrova-ci-product/);
  assert.match(nativeRetailFixtureSource, /Producto de prueba Rubrova/);
  assert.match(nativeRetailFixtureSource, /7790000000013/);
  assert.match(nativeRetailFixtureSource, /salesPrice\(productCI\) <- 1250/);
  assert.match(nativeSalesFixtureSource, /rubrova-ci-location/);
  assert.doesNotMatch(nativeSalesFixtureSource, /rubrovaCITestStockSeeded/);
  assert.doesNotMatch(nativeSalesFixtureSource, /realQuantity\(adjustmentLineCI\) <- 10/,
    "El stock inicial que consume el POS no debe sembrarse mediante Adjustment.");
  assert.doesNotMatch(nativeReplenishmentFixtureSource,
    /NEW posStockOrderCI = Purchase[.]Order|vendorReference\(posStockOrderCI\) <- 'rubrova-ci-pos-stock'/,
    "El pedido que abastece el POS debe nacer del formulario, no de loadDefaultData.");
  assert.match(nativeRetailFixtureSource,
    /MasterData[.]canBePurchased\(item\('rubrova-ci-product'\)\) <- TRUE/,
    "El artículo de CI debe estar habilitado para compra antes de que el operador lo seleccione.");
  assert.match(uiSmokeSource, /def create_retail_purchase_order_from_ui\(page: Any\)/);
  assert.ok(
    upstreamPurchaseOrderConfirmedSource.includes("confirmDraft = confirm SHOWIF (status(o) = OrderStatus.draft)"),
    "La interfaz debe reutilizar la acción Confirm nativa de MyCompany para pedidos Draft."
  );
  assert.ok(uiSmokeSource.includes('click_lsfusion_property_action(page, "_ADDFORMNEWSESSION_Purchase_orders_o_Purchase_Order()", "NUEVO_PEDIDO_COMPRA")'));
  assert.match(uiSmokeSource, /lsfusion_property_editor\(page, "nameVendor\(o\)"\)/,
    "La apertura del pedido se detecta por el proveedor visible en el encabezado nativo.");
  assert.match(uiSmokeSource, /select_native_purchase_order_tab\(page, "Other information"\)/,
    "La referencia del proveedor se completa en la pestaña nativa donde MyCompany la declara.");
  assert.match(uiSmokeSource, /select_native_purchase_order_tab\(page, "Lines"\)/,
    "La carga de artículos se realiza en la pestaña Lines de MyCompany.");
  assert.match(uiSmokeSource, /click_lsfusion_action_by_caption\(page, "Agregar", "AGREGAR_LINEA_PEDIDO"\)/);
  assert.match(uiSmokeSource, /activate_native_grid_cell_editor\(\s*page, "GRID\(l\)", "Artículo", "nameItem\(l\)", "EDITAR_ARTICULO_LINEA"\s*\)/);
  const lineGridEditorStart = uiSmokeSource.indexOf("def activate_native_grid_cell_editor(");
  const lineGridEditorEnd = uiSmokeSource.indexOf("def create_retail_purchase_order_from_ui(", lineGridEditorStart);
  const lineGridEditor = uiSmokeSource.slice(lineGridEditorStart, lineGridEditorEnd);
  assert.ok(lineGridEditorStart >= 0 && lineGridEditorEnd > lineGridEditorStart,
    "Falta el editor de celdas nativo para la nueva línea de compra.");
  const purchaseOrderCreateStart = uiSmokeSource.indexOf("def create_retail_purchase_order_from_ui(");
  const purchaseOrderCreateEnd = uiSmokeSource.indexOf("def verify_retail_purchase_receipt_stock(", purchaseOrderCreateStart);
  const purchaseOrderCreateFlow = uiSmokeSource.slice(purchaseOrderCreateStart, purchaseOrderCreateEnd);
  assert.ok(purchaseOrderCreateFlow.includes('set_native_purchase_order_editor(page, "vendorReference(o)", "rubrova-ci-pos-stock")'),
    "La referencia del proveedor debe completarse desde la pestaña nativa Other information.");
  assert.ok(purchaseOrderCreateFlow.includes('print("UI_PURCHASE_ORDER_VENDOR_REFERENCE_PERSISTED=true")'),
    "La persistencia de la referencia debe verificarse al salir del editor, no por texto de otra pestaña.");
  assert.ok(!purchaseOrderCreateFlow.includes('"rubrova-ci-pos-stock" not in filled_snapshot'),
    "No se debe exigir que la referencia de una pestaña oculta aparezca en body.innerText.");
  assert.ok(purchaseOrderCreateFlow.includes('"Producto de prueba Rubrova" not in filled_snapshot'),
    "El artículo debe permanecer visible en la grilla después de cerrar su editor.");
  const purchaseOrderFormStart = upstreamPurchaseOrderSource.indexOf("FORM order 'Purchase order'");
  const purchaseOrderFormEnd = upstreamPurchaseOrderSource.indexOf("OBJECTS tg = TaxGroup", purchaseOrderFormStart);
  const purchaseOrderLineProperties = upstreamPurchaseOrderSource.slice(purchaseOrderFormStart, purchaseOrderFormEnd);
  assert.ok(purchaseOrderFormStart >= 0 && purchaseOrderFormEnd > purchaseOrderFormStart,
    "No se pudo aislar la declaración nativa de las líneas de compra.");
  const indexPropertyPosition = purchaseOrderLineProperties.indexOf("index,");
  const nameItemPropertyPosition = purchaseOrderLineProperties.indexOf("nameItem ON CHANGE");
  const quantityPropertyPosition = purchaseOrderLineProperties.indexOf("quantity, price, untaxedAmount");
  assert.ok(indexPropertyPosition >= 0 && nameItemPropertyPosition > indexPropertyPosition,
    "La propiedad nameItem debe seguir a index en la declaración nativa de PurchaseOrder.");
  assert.ok(quantityPropertyPosition > nameItemPropertyPosition,
    "Las propiedades de cantidad, precio e importe deben seguir al artículo en MyCompany.");
  assert.ok(purchaseOrderLineProperties.includes("INPUT i = item(l) LIST name(i) ACTIONS"),
    "El test debe conservar el mecanismo nativo INPUT/LIST de selección de artículos.");
  assert.ok(purchaseOrderLineProperties.includes("DO item(l) <- i;"),
    "El artículo debe asignarse mediante la acción ON CHANGE nativa de MyCompany.");
  assert.ok(lineGridEditor.includes("grid_properties = ("),
    "El inspector debe mapear columnas mediante el orden declarado de propiedades.");
  assert.ok(lineGridEditor.includes("property_index = grid_properties.index(property_name)"),
    "La columna debe identificarse por el nombre de propiedad, no por un caption DOM.");
  assert.ok(lineGridEditor.includes('td.data-grid-column-row-pref-cell'),
    "El inspector debe reconocer las celdas estructurales del encabezado lsFusion 6.2.");
  assert.ok(lineGridEditor.includes("row_cells.count() == header_property_cells.count()"),
    "La estructura de la fila debe coincidir con las celdas de propiedad del encabezado.");
  assert.ok(lineGridEditor.includes("cell = row_cells.nth(property_index)"),
    "El doble clic debe dirigirse a la celda según el orden nativo del formulario.");
  assert.ok(lineGridEditor.includes("cell.dblclick(no_wait_after=True)"),
    "El artículo debe entrar en edición con la interacción nativa de doble clic.");
  assert.match(lineGridEditor, /cell\.locator\(\s*"input\.is-editing, textarea\.is-editing/,
    "MyCompany 6.2 expone nameItem ON CHANGE como editor inline dentro de la celda.");
  assert.ok(lineGridEditor.includes("return editor, cell"),
    "La carga del artículo debe reutilizar el editor y la celda inline realmente abiertos.");
  assert.ok(!lineGridEditor.includes("lsfusion_property_editor(page, property_expression)"),
    "No se debe exigir un PROPERTY independiente cuando MyCompany edita nameItem dentro de GRID(l).");
  assert.ok(lineGridEditor.includes("UI_PURCHASE_ORDER_GRID_"),
    "El smoke debe registrar la estructura de la grilla antes de editar.");
  assert.ok(purchaseOrderCreateFlow.includes("editor_override=item_editor")
    && purchaseOrderCreateFlow.includes("value_container=item_cell"),
    "El artículo debe escribirse mediante el input inline y verificarse contra la celda nativa.");
  assert.ok(purchaseOrderCreateFlow.includes('page, "GRID(l)", "Cant.", "quantity(l)", "EDITAR_CANTIDAD_LINEA"')
    && purchaseOrderCreateFlow.includes('page, "GRID(l)", "Precio", "price(l)", "EDITAR_PRECIO_LINEA"'),
    "Cantidad y precio deben editarse en sus celdas nativas, no buscar PROPERTY(quantity/price).");
  assert.ok(purchaseOrderCreateFlow.includes('editor_override=quantity_editor')
    && purchaseOrderCreateFlow.includes('value_container=quantity_cell')
    && purchaseOrderCreateFlow.includes('editor_override=price_editor')
    && purchaseOrderCreateFlow.includes('value_container=price_cell'),
    "Los valores numéricos deben escribirse y verificarse en el editor inline de cada celda.");
  assert.ok(uiSmokeSource.includes("def parse_local_decimal(raw_value: str)")
    && uiSmokeSource.includes("actual_decimal == wanted_decimal"),
    "El formato numérico es_AR debe compararse por valor decimal y no por formato visual.");
  assert.ok(uiSmokeSource.includes("editor.press(\"Tab\", timeout=1_500)")
    && uiSmokeSource.includes("editor.count() and editor.is_visible()"),
    "La selección no debe esperar sobre un input inline que MyCompany ya haya reemplazado.");
  const addLineHelperStart = uiSmokeSource.indexOf("def click_lsfusion_action_by_caption(");
  const addLineHelperEnd = uiSmokeSource.indexOf("def fetch_sales_fixture_payload(", addLineHelperStart);
  const addLineHelper = uiSmokeSource.slice(addLineHelperStart, addLineHelperEnd);
  assert.ok(addLineHelperStart >= 0 && addLineHelperEnd > addLineHelperStart,
    "Falta el resolver de acciones nativas por rótulo visible exacto.");
  assert.match(addLineHelper, /NodeFilter\.SHOW_TEXT/,
    "El alta de línea debe localizar el texto visible real de la acción, no botones supuestos.");
  assert.match(addLineHelper, /property\.startsWith\("PROPERTY\("/,
    "El rótulo debe resolverse a su contenedor de propiedad lsFusion.");
  assert.match(addLineHelper, /len\(property_candidates\)\s*!=\s*1/,
    "La acción debe fallar de forma cerrada cuando la resolución sea ambigua.");
  assert.match(addLineHelper, /click_lsfusion_property_action\(page, property_expression, label\)/,
    "La acción de alta debe ejecutarse por el selector nativo PROPERTY resuelto.");
  assert.match(uiSmokeSource, /set_native_purchase_order_editor\(page, "vendorReference\(o\)", "rubrova-ci-pos-stock"\)/);
  const purchaseOrderEditorStart = uiSmokeSource.indexOf("def set_native_purchase_order_editor(");
  const purchaseOrderEditorEnd = uiSmokeSource.indexOf("def select_native_purchase_order_tab(", purchaseOrderEditorStart);
  const purchaseOrderEditor = uiSmokeSource.slice(purchaseOrderEditorStart, purchaseOrderEditorEnd);
  assert.match(uiSmokeSource, /UI_PURCHASE_ORDER_RADIO_GROUP_SELECTED_/,
    "Los radios de MyCompany se verifican marcados después de la interacción.");
  assert.match(uiSmokeSource, /radio_group\.evaluate_all\(/,
    "La opción de ubicación/moneda se identifica dentro del grupo de PROPERTY correspondiente.");
  assert.match(purchaseOrderEditor, /label\[for=/,
    "Los radios estilizados deben resolverse por su etiqueta HTML asociada.");
  assert.match(purchaseOrderEditor, /visible_labels\[0\]\.click\(no_wait_after=True\)/,
    "La automatización debe activar la etiqueta visible como lo haría un operador.");
  assert.match(purchaseOrderEditor, /editor = selected_radio/,
    "La lectura final debe verificar la opción elegida y no el primer radio del grupo.");
  assert.match(purchaseOrderEditor, /UI_PURCHASE_ORDER_RADIO_GROUP_CLICK_TARGET_/,
    "El smoke debe registrar si usó la etiqueta visible o el input visible.");
  assert.match(purchaseOrderEditor, /if not selected_radio\.is_visible\(\):[\s\S]*?selected_radio\.check\(\)/,
    "Sólo se debe marcar directamente el input cuando no hay etiqueta y el control es visible.");
  assert.match(uiSmokeSource, /UI_PURCHASE_ORDER_RADIO_GROUP_CLICK_TARGET_/);
  assert.match(uiSmokeSource, /click_exact_action\(page, "Confirmar"\)/,
    "La confirmación debe ejecutarse desde el botón visible de MyCompany.");
  assert.doesNotMatch(uiSmokeSource, /confirmDraft\(o\)/,
    "No se debe confundir el alias de acción del formulario con un editor PROPERTY.");
  assert.match(uiSmokeSource, /UI_PURCHASE_ORDER_CREATED_FROM_NATIVE_UI=true/);
  const createOrderFlowStart = uiSmokeSource.indexOf("def verify_retail_purchase_receipt_stock(");
  const createOrderFlowEnd = uiSmokeSource.indexOf("def verify_replenishment_source_export(", createOrderFlowStart);
  const createOrderFlow = uiSmokeSource.slice(createOrderFlowStart, createOrderFlowEnd);
  assert.ok(
    createOrderFlow.indexOf("create_retail_purchase_order_from_ui(purchase_page)")
      < createOrderFlow.indexOf("rubrovaCaptureRetailPurchaseReceiptForUISmokeApi"),
    "El pedido debe crearse/confirmarse en UI antes de identificar su Receipt Ready."
  );
  assert.match(nativeReplenishmentFixtureSource, /rubrovaCaptureRetailPurchaseReceiptForUISmokeApi/);
  const posStockCaptureStart = nativeReplenishmentFixtureSource.indexOf(
    "rubrovaCaptureRetailPurchaseReceiptForUISmokeApi 'Identificar recepción Ready del pedido POS'"
  );
  const posStockCaptureEnd = nativeReplenishmentFixtureSource.indexOf(
    "// Read-only reconciliation after the operator has filled quantities",
    posStockCaptureStart
  );
  const posStockCaptureApi = nativeReplenishmentFixtureSource.slice(
    posStockCaptureStart, posStockCaptureEnd
  );
  assert.ok(posStockCaptureStart >= 0 && posStockCaptureEnd > posStockCaptureStart,
    "La fixture debe capturar la identidad de Receipt Ready antes del recorrido UI.");
  assert.match(posStockCaptureApi,
    /rubrovaCIPosStockReceiptReference\(\) <- Purchase[.]reserveReceipt\(rubrovaCIPosStockOrder\(\)\)/);
  assert.match(posStockCaptureApi,
    /rubrovaCIPosStockOnHandBefore\(\) <-/);
  assert.doesNotMatch(posStockCaptureApi,
    /Inventory[.]done\(rubrovaCIPosStockReceiptLine\(\)\) <-|Inventory[.]validate\(rubrovaCIPosStockReceipt\(\)\)/,
    "La API de captura no debe completar ni validar la recepción; esas acciones pertenecen a la UI.");
  const posStockReadApiStart = nativeReplenishmentFixtureSource.indexOf(
    "rubrovaTestRetailPurchaseStockStateApi () {"
  );
  const posStockReadApiEnd = nativeReplenishmentFixtureSource.indexOf(
    "} @@api;", posStockReadApiStart
  );
  const posStockReadApi = nativeReplenishmentFixtureSource.slice(
    posStockReadApiStart, posStockReadApiEnd
  );
  assert.ok(posStockReadApiStart >= 0 && posStockReadApiEnd > posStockReadApiStart,
    "La fixture debe exponer la conciliación independiente posterior a la recepción UI.");
  assert.match(posStockReadApi, /Inventory[.]ledgerDone\(rubrovaCIPosStockReceiptLine\(\)\)/);
  assert.match(posStockReadApi, /Inventory[.]toDo\(rubrovaCIPosStockReceiptLine\(\)\)/,
    "La conciliación distingue la cantidad recibida pendiente de put-away, ubicada en el depósito principal.");
  assert.match(uiSmokeSource, /"receiptLedgerDoneQuantity": 0[\s\S]*"receiptMainLocationQuantity": 10/);
  assert.match(posStockReadApi, /Inventory[.]costAmount\(rubrovaCIPosStockReceipt\(\)\)/);
  assert.match(posStockReadApi, /Inventory[.]inQuantity\(Sales[.]rubrovaCITestLocation\(\), Sales[.]rubrovaCITestProduct\(\)\)/);
  assert.match(posStockReadApi, /Inventory[.]outQuantity\(Sales[.]rubrovaCITestLocation\(\), Sales[.]rubrovaCITestProduct\(\)\)/);
  assert.match(posStockReadApi, /NOT Inventory[.]canceled\(rubrovaCIPosStockReceipt\(\)\) THEN TRUE ELSE NULL/,
    "lsFusion serializa FALSE como NULL; el probe no debe impedir inicializar el módulo.");
  assert.doesNotMatch(posStockReadApi,
    /Inventory[.]done\(rubrovaCIPosStockReceiptLine\(\)\) <-|Inventory[.]validate\(rubrovaCIPosStockReceipt\(\)\)/,
    "El endpoint posterior sólo debe leer documentos y ledgers.");
  assert.match(uiSmokeSource, /def verify_retail_purchase_receipt_stock\(\s*context: Any, url: str, page: Any/);
  assert.match(uiSmokeSource, /rubrovaCaptureRetailPurchaseReceiptForUISmokeApi/);
  assert.match(uiSmokeSource, /rubrovaTestRetailPurchaseStockStateApi/);
  assert.match(uiSmokeSource, /purchase_context[.]request[.]get\(\s*endpoint \+ "rubrovaTestRetailPurchaseStockStateApi"/,
    "La conciliación posterior a Fill done debe usar la misma sesión autenticada que edita la Receipt.");
  assert.match(uiSmokeSource, /verify_retail_purchase_receipt_stock\(context, url, page\)/);
  assert.match(uiSmokeSource, /click_lsfusion_property_action\(\s*purchase_page, "setDone\(r\)"/);
  assert.match(uiSmokeSource, /receipt_cell[.]dblclick\(no_wait_after=True\)/);
  assert.match(uiSmokeSource, /UI_PURCHASE_RECEIPT_EDIT_ACTION_CELL_DOUBLE_CLICKED=true/);
  assert.match(uiSmokeSource, /UI_PURCHASE_RECEIPT_NUMBER_CELL=/);
  assert.match(upstreamPurchaseOrderReceiptSource, /PROPERTIES\(rc\) NEWSESSION EDIT GRID/);
  assert.match(upstreamReceiptSource, /PROPERTIES\(r\) NEWSESSION NEW, EDIT, DELETE/);
  assert.doesNotMatch(uiSmokeSource.slice(
    uiSmokeSource.indexOf("def verify_retail_purchase_receipt_stock("),
    uiSmokeSource.indexOf("def verify_replenishment_source_export(")
  ), /receipt_rows[.]first[.]dblclick|get_by_text\("Editar", exact=True\)|"edit\(rc\)"/,
    "La recepción debe abrirse con el doble clic nativo sobre su celda, no con el toolbar del pedido ni una propiedad inventada.");
  assert.match(uiSmokeSource, /click_lsfusion_property_action\(\s*purchase_page, "validate\(r\)"/);
  assert.match(uiSmokeSource, /UI_PURCHASE_RECEIPT_FILL_DONE_SESSION_STAGED=true/);
  assert.match(uiSmokeSource, /ReceiptDone\s+# begins validate\(r\) with APPLY/);
  const receiptUiFlowStart = uiSmokeSource.indexOf("def verify_retail_purchase_receipt_stock(");
  const receiptUiFlowEnd = uiSmokeSource.indexOf("def verify_replenishment_source_export(", receiptUiFlowStart);
  const receiptUiFlow = uiSmokeSource.slice(receiptUiFlowStart, receiptUiFlowEnd);
  const stagedFill = receiptUiFlow.indexOf("UI_PURCHASE_RECEIPT_FILL_DONE_SESSION_STAGED=true");
  const nativeValidate = receiptUiFlow.indexOf('"validate(r)", "VALIDAR_RECEPCION_DONE"');
  const committedReadback = receiptUiFlow.indexOf('read_purchase_stock_state("UI_RETAIL_PURCHASE_RECEIPT_STOCK")');
  assert.ok(
    stagedFill >= 0 && nativeValidate > stagedFill && committedReadback > nativeValidate,
    "La lectura independiente de Receipt/ledger debe ocurrir después de validate(r), que aplica la sesión del formulario."
  );
  assert.doesNotMatch(
    receiptUiFlow.slice(stagedFill, nativeValidate),
    /read_purchase_stock_state\(/,
    "No consultar el estado persistido antes de que validate(r) aplique la sesión Receipt."
  );
  assert.match(uiSmokeSource, /UI_PURCHASE_RECEIPT_NATIVE_VALIDATE_CLICKED=true/);
  assert.match(uiSmokeSource, /UI_PURCHASE_RECEIPT_NATIVE_UI_COMPLETED=true/);
  assert.match(uiSmokeSource, /UI_RETAIL_PURCHASE_RECEIPT_STOCK_RECONCILED=true/);
  assert.match(nativeSmokeSource, /UI_RETAIL_PURCHASE_RECEIPT_STOCK_RECONCILED=true/);
  assert.match(nativeSalesFixtureSource, /Retail[.]location\(Retail[.]pos\('rubrova-ci'\)\) <- rubrovaCITestLocation\(\)/);
  assert.match(nativeSalesFixtureSource, /rubrovaTestSalesReconciliationApi/);
  assert.match(nativeSalesFixtureSource, /rubrovaTestInventoryApi/);
  assert.match(uiSmokeSource, /UI_SALE_STOCK_DEDUCTED=true/);
  assert.match(nativeRetailFixtureSource, /Cuenta central CI/);
  assert.match(nativeRetailFixtureSource, /Efectivo CI/);
  assert.match(nativeRetailFixtureSource, /BankAccount/);
  assert.match(nativeRetailFixtureSource, /defaultCurrency\(\)/);
  assert.match(nativeRetailFixtureSource, /invoiceType\(cashRegisterCI\) <- invoiceType\('retail'\)/);
  assert.match(nativeRetailFixtureSource, /MyCompany exige un tipo de comprobante/);
  assert.match(nativeRetailFixtureSource, /CashAccount/);
  assert.match(nativeRetailFixtureSource, /account\(cashRegisterCI, PaymentMethod pm\)/);
  assert.match(runtimeSmokeSource, /inspect-mycompany-ui[.]py/);
  assert.match(runtimeSmokeSource, /Inspeccionando el login y la pantalla autenticada con Chromium/);
  assert.match(runtimeSmokeSource, /RUBROVA_RMI_TIMEOUT_SECONDS/);
  assert.match(runtimeSmokeSource, /RUBROVA_ONSTARTED_TIMEOUT_SECONDS/);
  assert.match(runtimeSmokeSource, /DB_BOOTSTRAP_STATE=/);
  assert.match(runtimeSmokeSource, /COLD_SERVER_LOGS/);
  assert.match(runtimeSmokeSource, /SERVER_FINAL_START_TIMEOUT_SECONDS/);
  assert.match(runtimeSmokeSource, /COLD_SERVER_READY=true/);
  assert.match(runtimeSmokeSource, /Server has successfully started in/);
  assert.match(runtimeSmokeSource, /METRIC_COLD_SERVER_STARTUP_MS/);
  assert.match(runtimeSmokeSource, /METRIC_COLD_SQL_TIMEOUTS/);
  assert.match(runtimeSmokeSource, /METRIC_COLD_MATERIALIZATION_TIMEOUTS/);
  assert.ok(
    runtimeSmokeSource.includes('COLD_MATERIALIZATION_TIMEOUTS="$(count_file_matches "$LOG_DIR/adjust.log" \'FAILED TIMEOUT\')"'),
    "Los timeouts de materialización se registran en adjust.log, no en start.log."
  );
  assert.ok(
    runtimeSmokeSource.includes('PRE_RESTART_MATERIALIZATION_TIMEOUTS="$(count_file_matches "$LOG_DIR/adjust.log" \'FAILED TIMEOUT\')"')
    && runtimeSmokeSource.includes('AFTER_RESTART_MATERIALIZATION_TIMEOUTS="$(count_file_matches "$LOG_DIR/adjust.log" \'FAILED TIMEOUT\')"'),
    "La medición fría y caliente debe leer el mismo archivo adjust.log."
  );
  assert.match(runtimeSmokeSource, /compose restart server/);
  assert.match(runtimeSmokeSource, /compose restart client/);
  assert.ok(runtimeSmokeSource.includes('extract_last_server_startup_ms "$SERVER_RESTART_LOGS"'));
  assert.ok(
    runtimeSmokeSource.indexOf('Arranque completo: onStarted terminó') <
    runtimeSmokeSource.indexOf('COLD_SERVER_READY=true'),
    "La medición fría debe esperar a la finalización del motor, posterior a onStarted."
  );
  assert.match(runtimeSmokeSource, /METRIC_WARM_SERVER_STARTUP_MS/);
  assert.match(runtimeSmokeSource, /METRIC_WARM_ONSTARTED_EVENTS/);
  assert.match(runtimeSmokeSource, /METRIC_WARM_SQL_TIMEOUTS/);
  assert.match(runtimeSmokeSource, /METRIC_WARM_MATERIALIZATION_TIMEOUTS/);
  assert.match(runtimeSmokeSource, /RUBROVA_UI_VERIFY_PERSISTED_ONLY/);
  assert.match(runtimeSmokeSource, /RUBROVA_UI_TEST_LOGIN:-false/);
  assert.match(runtimeSmokeSource, /count_delta_after_restart/);
  assert.ok(runtimeSmokeSource.includes("SELECT EXISTS (SELECT 1 FROM dumb) AND EXISTS (SELECT 1 FROM _auto WHERE time_currentdate IS NOT NULL)"));
  assert.match(runtimeSmokeSource, /PostgreSQL verificado: dumb existe con su registro interno/);
  assert.match(runtimeSmokeSource, /Executing onStarted action finished/);
  assert.match(runtimeSmokeSource, /ONSTARTED_READY/);
  assert.match(runtimeSmokeSource, /onStarted terminó/);
  assert.match(runtimeSmokeSource, /RMI_READY/);
  assert.match(runtimeSmokeSource, /:1DE4/);
  assert.match(runtimeSmokeSource, /RUBROVA_UI_TEST_LOGIN/);
  assert.match(uiSmokeSource, /locale="es-AR"/);
  assert.match(uiSmokeSource, /page[.]goto[(]url/);
  assert.match(uiSmokeSource, /RUBROVA_UI_TEST_LOGIN/);
  assert.match(uiSmokeSource, /input\[type="submit"\]/);
  assert.match(uiSmokeSource, /UI_LOGIN_SUBMIT_CLICKED=true/);
  assert.ok(uiSmokeSource.includes('page.wait_for_url("**/main", timeout=30_000)'), "Falta la espera explícita de la ruta autenticada /main.");
  assert.match(uiSmokeSource, /UI_LOGIN_NAVIGATION_STATUS=main/);
  assert.match(uiSmokeSource, /UI_LOGIN_BODY_STABLE=true/);
  assert.match(uiSmokeSource, /body can be temporarily unavailable/);
  assert.match(uiSmokeSource, /submit_field[.]click[(]no_wait_after=True[)]/);
  assert.match(uiSmokeSource, /UI_LOGIN_STATUS=authenticated/);
  assert.match(uiSmokeSource, /click_exact_link\(page, "Punto de venta"\)/);
  assert.match(uiSmokeSource, /UI_RETAIL_NAVIGATION/);
  assert.match(uiSmokeSource, /def wait_until_form_loaded\(/);
  assert.match(uiSmokeSource, /register_name: str = "Caja de prueba Rubrova"/);
  assert.match(uiSmokeSource, /register_available = register_name in searchable/);
  assert.match(uiSmokeSource, /register_name=pos_register_name/);
  assert.match(uiSmokeSource, /def select_pos_register\(page: Any, register_name: str\)/);
  assert.ok(uiSmokeSource.includes("page.locator('input[type=\"text\"]').evaluate_all("));
  assert.ok(uiSmokeSource.includes("element.value === expected"));
  assert.ok(uiSmokeSource.includes("UI_POS_REGISTER_VALUE_FIELD_MATCH_COUNT"));
  assert.ok(uiSmokeSource.includes("UI_POS_REGISTER_ALREADY_SELECTED_BY_VALUE=true"));
  assert.ok(uiSmokeSource.includes('radio_id = visible_matches[0].get_attribute("for")'));
  assert.ok(uiSmokeSource.includes("radio.is_checked()"));
  assert.ok(uiSmokeSource.includes("UI_POS_REGISTER_ALREADY_SELECTED=true"));
  assert.ok(uiSmokeSource.includes("page.mouse.move(0, 0)"));
  assert.ok(uiSmokeSource.includes("radio.check(timeout=10_000)"));
  assert.ok(uiSmokeSource.includes("UI_POS_REGISTER_SELECTION_VERIFIED=true"));
  assert.match(uiSmokeSource, /select_pos_register\(page, pos_register_name\)/);
  assert.match(uiSmokeSource, /pos_register_name: str \| None = None/);
  assert.ok(uiSmokeSource.includes("pos_register_name=pos_register_name,"));
  assert.match(uiSmokeSource, /rubrovaTestPosSessionSelectionApi/);
  const demoSessionGuard = uiSmokeSource.indexOf("if demo_mode:");
  const serverSessionApi = uiSmokeSource.indexOf('session_api_base + "rubrovaTestPosSessionSelectionApi"');
  assert.ok(demoSessionGuard >= 0 && serverSessionApi > demoSessionGuard, "La API exclusiva del fixture CI debe quedar detrás del guard de demo_mode.");
  assert.match(uiSmokeSource, /UI_POS_SESSION_SELECTION_API=skipped_single_register_demo/);
  assert.match(uiSmokeSource, /UI_POS_SESSION_SELECTION_CONFIRMED_BY_UI=true/);
  assert.match(uiSmokeSource, /UI_POS_SESSION_BOUND_TO_REQUESTED_REGISTER=true/);
  assert.match(nativeSalesFixtureSource, /rubrovaTestPosSessionSelectionApi/);
  assert.match(nativeSalesFixtureSource, /mainOpenSessions = rubrovaCIMainOpenSessionCount\(\)/);
  assert.match(nativeSalesFixtureSource, /refundOpenSessions = rubrovaCIRefundOpenSessionCount\(\)/);
  assert.match(uiSmokeSource, /RUBROVA_UI_POS_REGISTER_NAME/);
  assert.match(uiSmokeSource, /wait_until_form_loaded\([\s\S]*?label \+ "_POS_BEFORE_OPEN",[\s\S]*?register_name=pos_register_name,[\s\S]*?\)/);
  assert.match(uiSmokeSource, /UI_POS_SCREEN_AVAILABLE=true/);
  assert.doesNotMatch(uiSmokeSource, /UI_POS_SCREEN_AVAILABLE=false/);
  assert.ok(uiSmokeSource.includes("def click_exact_action(page: Any, label: str, *, require_spanish: bool = False) -> bool"));
  assert.match(uiSmokeSource, /ACTION_CONTAINER_BY_LABEL = \{/);
  assert.match(uiSmokeSource, /"Abrir turno": "PROPERTY\(openSession\(p\)\)"/);
  assert.match(uiSmokeSource, /"Ok \(ctrl ENTER\)": "PROPERTY\(overFormOk\)"/);
  assert.ok(uiSmokeSource.includes('button[lsfusion-container="{container}"]'));
  assert.match(uiSmokeSource, /UI_ACTION_.*_MATCH_COUNT/);
  assert.match(uiSmokeSource, /UI_ACTION_.*_CLICKED=true/);
  assert.match(uiSmokeSource, /wait_for_session_open\(page, timeout_seconds=45\)/);
  assert.match(uiSmokeSource, /UI_SESSION_OPEN=true/);
  assert.match(uiSmokeSource, /UI_SESSION_CLOSE_ACTION_FOUND=true/);
  assert.match(uiSmokeSource, /UI_SESSION_SCREENSHOT/);
  assert.match(uiSmokeSource, /Buscar artículos/);
  assert.match(uiSmokeSource, /Producto de prueba Rubrova/);
  assert.match(uiSmokeSource, /UI_TEST_PRODUCT_FOUND=true/);
  assert.ok(uiSmokeSource.includes('[lsfusion-container="GRID(it)"]'), "La búsqueda del POS debe inspeccionar el grid real de artículos.");
  assert.match(uiSmokeSource, /item_search_rows = item_search_grid[.]locator\(/);
  assert.match(uiSmokeSource, /tr[.]data-grid-row:not\([.]data-grid-column-row\)/);
  assert.doesNotMatch(uiSmokeSource, /page[.]get_by_text\(product_name, exact=True\)/);
  assert.match(uiSmokeSource, /UI_TEST_PRODUCT_ADDED_TO_RECEIPT=true/);
  assert.match(uiSmokeSource, /click_exact_action\(page, "Select \(DBLCLK\)"\)/);
  assert.ok(uiSmokeSource.includes('[lsfusion-container="GRID(l)"]'), "El smoke debe comprobar el grid real de líneas de InvoiceLine.");
  const posReceiptSelectionSmoke = uiSmokeSource
    .split('print("UI_TEST_PRODUCT_SELECTION_ACTION_CLICKED=true")')[1]
    ?.split("# Leer la configuración efectiva del POS")[0] ?? "";
  assert.ok(posReceiptSelectionSmoke.includes("receipt_grid_candidates = page.locator("));
  assert.ok(posReceiptSelectionSmoke.includes("matching_receipt_grids = []"));
  assert.ok(posReceiptSelectionSmoke.includes("candidate_visible"));
  assert.ok(posReceiptSelectionSmoke.includes("product_name in row"));
  assert.ok(posReceiptSelectionSmoke.includes("UI_RECEIPT_GRID_SELECTED_BY_PRODUCT_LINE=true"));
  assert.ok(
    !posReceiptSelectionSmoke.includes("receipt_grid = page.locator('[lsfusion-container=\"GRID(l)\"]')"),
    "La aceptación POS no debe elegir GRID(l) mediante un selector ambiguo.",
  );
  assert.match(uiSmokeSource, /UI_RECEIPT_PRODUCT_LINE_COUNT/);
  assert.match(uiSmokeSource, /UI_RECEIPT_PRODUCT_LINES/);
  assert.match(posSearchSource, /selectPosSearch 'Select' \(Invoice i, Item it\)/);
  assert.match(posSearchSource, /setQuantity\(i, it, 1\)/);
  assert.match(posSearchSource, /CHANGEMOUSE 'DBLCLK'/);
  assert.match(uiSmokeSource, /UI_PAYMENT_DIALOG_OPEN=true/);
  assert.match(uiSmokeSource, /UI_PAYMENT_CASH_METHOD_AVAILABLE=true/);
  assert.match(uiSmokeSource, /UI_PAYMENT_CONFIRM_ACTION_CLICKED=true/);
  assert.match(uiSmokeSource, /UI_PAYMENT_CONFIRMED=true/);
  assert.match(uiSmokeSource, /rubrovaTestSalesReconciliationApi/);
  assert.match(uiSmokeSource, /rubrovaTestInventoryApi/);
  assert.ok(uiSmokeSource.includes('sales_api_base = application_endpoint_url(url, "exec/Sales.")'));
  assert.ok(uiSmokeSource.includes('api_base = application_endpoint_url(url, "exec/Rubrova.")'));
  assert.ok(uiSmokeSource.includes('base = application_endpoint_url(url, "exec/")'));
  assert.ok(!uiSmokeSource.includes('url.rstrip("/") + "/exec/'));
  assert.match(uiSmokeSource, /def attach_browser_diagnostics\(/);
  assert.match(uiSmokeSource, /page[.]on\("pageerror", on_page_error\)/);
  assert.ok(uiSmokeSource.includes('"dispatch_responses"'));
  assert.match(nativeRuntimeUrlSource, /urlsplit\(base_url\)/);
  assert.match(nativeRuntimeUrlSource, /urlunsplit\(/);
  assert.match(nativeRuntimeUrlTestsSource, /test_login_route_does_not_become_an_api_path_prefix/);
  assert.ok(uiSmokeSource.includes('sales_api_base + "rubrovaTestSalesReconciliationApi"'));
  assert.ok(uiSmokeSource.includes('sales_api_base + "rubrovaTestInventoryApi"'));
  assert.match(uiSmokeSource, /UI_SALE_PAYMENT_RECONCILED=true/);
  assert.match(uiSmokeSource, /UI_SALE_CASH_BALANCE_RECONCILED=true/);
  assert.match(uiSmokeSource, /UI_SALE_STOCK_DEDUCTED=true/);
  assert.match(uiSmokeSource, /def verify_restarted_persistence\(/);
  assert.match(uiSmokeSource, /RUBROVA_UI_VERIFY_PERSISTED_ONLY/);
  assert.match(uiSmokeSource, /UI_RESTART_PERSISTENCE_SALE_RECONCILED=true/);
  assert.match(uiSmokeSource, /UI_RESTART_PERSISTENCE_STOCK_RECONCILED=true/);
  assert.match(uiSmokeSource, /UI_RESTART_PERSISTENCE_SESSION_CLOSED=true/);
  assert.match(uiSmokeSource, /UI_RESTART_PERSISTENCE_INCIDENTS_RETAINED=true/);
  assert.match(uiSmokeSource, /UI_RESTART_PERSISTENCE_VERIFIED=true/);
  assert.doesNotMatch(uiSmokeSource, /UI_PAYMENT_CLOSED_WITHOUT_CHARGE/);
  assert.match(uiSmokeSource, /UI_RECEIPT_WITH_ITEM/);
  assert.match(uiSmokeSource, /UI_ITEM_SCREENSHOT/);
  assert.match(uiSmokeSource, /la venta sintética se confirmará explícitamente/);
  assert.doesNotMatch(uiSmokeSource, /click_exact_action\(page, "Cobrar"\)/);
  assert.match(uiSmokeSource, /\{label\}_RENDER_STATUS=ready/);
  assert.match(uiSmokeSource, /stable_reads >= 2/);
  assert.match(uiSmokeSource, /timeout_seconds: int = 45/);
  assert.match(uiSmokeSource, /"loading" in normalized or "cargando" in normalized/);
  assert.match(uiSmokeSource, /UI_POS_SCREEN/);
  assert.match(uiSmokeSource, /-retail/);
  assert.match(uiSmokeSource, /-pos/);
  assert.match(uiSmokeSource, /AppServerNotAvailableDispatchException/);
  assert.match(uiSmokeSource, /NotBoundException/);
  assert.match(uiSmokeSource, /wait_for_application_server/);
  assert.match(uiSmokeSource, /RUBROVA_UI_READY_TIMEOUT_SECONDS/);
  assert.match(uiSmokeSource, /UI_APPLICATION_SERVER_READY=true/);
  assert.match(uiSmokeSource, /page[.]screenshot/);
  assert.match(uiSmokeSource, /_INPUTS=/);
  assert.match(uiSmokeSource, /_SELECTORS=/);
  assert.match(uiSmokeSource, /selectedText/);
  assert.match(uiSmokeSource, /Caja de prueba Rubrova/);
  assert.match(uiSmokeSource, /Abrir turno/);
  assert.match(uiSmokeSource, /\{label\}_POS_REGISTER_FOUND=true/);
  assert.match(uiSmokeSource, /\{label\}_RENDER_STATUS=ready/);
  assert.match(uiSmokeSource, /_BUTTONS=/);
  assert.match(uiSmokeSource, /_LINKS=/);
  assert.match(uiSmokeSource, /_ALERTS=/);
  assert.match(uiSmokeSource, /className: typeof element.className/);
  assert.match(uiSmokeSource, /UI_INITIAL/);
  assert.match(uiSmokeSource, /UI_AFTER_LOGIN/);
  assert.match(uiSmokeSource, /RUBROVA_UI_STOP_AFTER_LOGIN/);
  assert.match(runtimeWorkflowSource, /playwright==1[.]65[.]2/);
  assert.match(runtimeWorkflowSource, /playwright install chromium/);
  assert.equal((runtimeWorkflowSource.match(/PLAYWRIGHT_BROWSERS_PATH:/g) || []).length, 6, "Cada instalación y ejecución de Playwright debe declarar una caché de navegadores explícita.");
  assert.equal(runtimeWorkflowSource.split("PLAYWRIGHT_BROWSERS_PATH: ${{ runner.temp }}/rubrova-native-playwright-browsers").length - 1, 4, "Los smokes nativos deben compartir la misma caché de Chromium.");
  assert.equal(runtimeWorkflowSource.split("PLAYWRIGHT_BROWSERS_PATH: ${{ runner.temp }}/rubrova-playwright-browsers").length - 1, 2, "El smoke Docker debe compartir la caché de Chromium entre instalación y ejecución.");
  assert.equal((runtimeWorkflowSource.match(/RUBROVA_PLAYWRIGHT_BROWSER_READY=true/g) || []).length, 3, "Cada job que instala Chromium debe comprobar que el navegador realmente puede arrancar.");
  assert.match(runtimeWorkflowSource, /RUBROVA_UI_TEST_LOGIN: "true"/);
  assert.match(runtimeWorkflowSource, /RUBROVA_UI_REQUIRE_POSITIVE_REPLENISHMENT: "true"/,
    "Docker debe preparar la reserva nativa de salida antes de comparar expected/planned, igual que el smoke nativo.");
  assert.match(runtimeWorkflowSource, /RUBROVA_UI_READY_TIMEOUT_SECONDS: 180/);
  assert.ok(runtimeWorkflowSource.includes("group: rubrova-runtime-smoke-${{ github.ref }}"));
  assert.match(runtimeWorkflowSource, /build-fork:/);
  assert.ok(runtimeWorkflowSource.includes("group: rubrova-build-fork-${{ github.ref }}"));
  assert.doesNotMatch(runtimeWorkflowSource, /group: rubrova-platform-/);
  assert.equal(
    (runtimeWorkflowSource.match(/^      cancel-in-progress: false$/gm) || []).length,
    3,
    "Build y diagnósticos conservan su ejecución; una revisión nueva reemplaza el smoke nativo obsoleto."
  );
  const nativeSmokeJobSource = runtimeWorkflowSource.split("  native-runtime-smoke:\n")[1]?.split("\n  runtime-smoke:")[0] || "";
  assert.match(nativeSmokeJobSource, /cancel-in-progress:\s*true/);
  assert.match(runtimeWorkflowSource, /build-fork:\s*\n[\s\S]*?timeout-minutes: 20[\s\S]*?cancel-in-progress: false/);
  assert.match(runtimeWorkflowSource, /inputs[.]run_macos_smoke == true/);
  assert.ok(!runtimeWorkflowSource.includes("El cliente web no respondió durante el smoke Docker/Linux"),
    "El diagnóstico debe describir el fallo funcional real, no atribuirlo a conectividad sin evidencia.");
  assert.doesNotMatch(runtimeWorkflowSource, /native-runtime-smoke:\n    if:/);
  assert.match(runtimeWorkflowSource, /native-runtime-smoke-macos-arm64:\n    if: github[.]event_name == 'workflow_dispatch' && inputs[.]run_macos_smoke == true\n    name: Smoke de servidor nativo sin Docker \(macOS ARM64\)/);
  assert.match(runtimeWorkflowSource, /native-runtime-smoke-macos-arm64:\n    if: github[.]event_name == 'workflow_dispatch' && inputs[.]run_macos_smoke == true/,
    "El smoke macOS ARM64 queda optativo y sólo se ejecuta mediante workflow_dispatch explícito.");
  assert.match(runtimeWorkflowSource, /runtime-smoke:\n    name: Diagnóstico POS sobre runtime Docker\/Linux \(no bloqueante\)/);
  assert.doesNotMatch(runtimeWorkflowSource, /runtime-smoke:\n    if:/,
    "El diagnóstico POS Docker debe ejecutarse automáticamente, aunque siga siendo no bloqueante.");
  assert.match(runtimeWorkflowSource, /native-runtime-smoke-macos-arm64:/);
  assert.match(runtimeWorkflowSource, /runs-on: macos-26/);
  assert.ok(runtimeWorkflowSource.includes('test "$(uname -m)" = "arm64"'));
  assert.match(runtimeWorkflowSource, /brew --prefix postgresql@18/);
  assert.match(runtimeWorkflowSource, /python-version: "3[.]13"/);
  assert.match(runtimeWorkflowSource, /RUBROVA_BLOCK_EGRESS: "false"/);
  assert.doesNotMatch(runtimeWorkflowSource, /if: github[.]event_name == 'workflow_dispatch' && inputs[.]validate_macos/);
  assert.match(runtimeWorkflowSource, /RUBROVA_BLOCK_EGRESS: "true"/);
  assert.match(runtimeWorkflowSource, /RUBROVA_POSTGRES_BIN: \/usr\/lib\/postgresql\/18\/bin/);
  assert.doesNotMatch(runtimeWorkflowSource, /if: github[.]event_name == 'workflow_dispatch' && inputs[.]run_docker_smoke/);
  assert.match(runtimeWorkflowSource, /continue-on-error: true/);
  assert.ok(runtimeWorkflowSource.includes("echo '- El job puede terminar `success` por `continue-on-error: true`;"));
  assert.ok(runtimeWorkflowSource.includes("echo '- Revisar el paso `Levantar runtime Rubrova, inspeccionar POS y limpiar datos efímeros`"));
  assert.match(runtimeWorkflowSource, /Diagnóstico POS sobre runtime Docker\/Linux \(no bloqueante\)/);
  assert.match(nativeSmokeSource, /run-local-native-preview[.]py/);
  assert.match(nativeSmokeSource, /inspect-mycompany-ui[.]py/);
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_EGRESS_BLOCKED=true/);
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_OFFLINE_ACCEPTANCE=not_tested/);
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_RUNTIME_SURVIVED_LOCAL_PROBE=true/);
  assert.match(nativeSmokeSource, /mock-integration-provider[.]py/);
  assert.match(nativeSmokeSource, /RUBROVA_CI_SALES_FIXTURE=true/);
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_POS_ACCEPTANCE=passed/);
  assert.match(nativeSmokeSource, /UI_SALE_PAYMENT_RECONCILED=true/);
  assert.match(nativeSmokeSource, /UI_SALE_STOCK_DEDUCTED=true/);
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_RESTART_PERSISTENCE=passed/);
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_PORTS_RELEASED=true/);
  assert.match(nativeSmokeSource, /assert_native_ports_released/);
  assert.match(nativeSmokeSource, /lsof -nP -t -iTCP:/);
  assert.match(nativeSmokeSource, /ss -H -ltn/);
  assert.match(nativeSmokeSource, /RUBROVA_UI_VERIFY_PERSISTED_ONLY=true/);
  assert.match(nativeSmokeSource, /UI_RESTART_PERSISTENCE_INCIDENTS_RETAINED=true/);
  assert.match(nativePreviewSource, /signal[.]signal\(signal[.]SIGTERM, handle_shutdown_signal\)/);
  assert.match(nativePreviewSource, /os[.]killpg\(process[.]pid, signal[.]SIGTERM\)/);
  assert.match(nativePreviewSource, /os[.]killpg\(process[.]pid, signal[.]SIGKILL\)/);
  assert.match(nativePreviewSource, /raise KeyboardInterrupt/);
  assert.match(nativePreviewSource, /def ensure_ci_sales_fixture/);
  assert.match(nativePreviewSource, /RUBROVA_CI_SALES_FIXTURE/);
  assert.match(
    nativeSalesFixtureSource,
    /^REQUIRE MyCompany, Reflection, RubrovaPOSLocalization, RubrovaCIRetailFixture, RubrovaCustomerTicket, RubrovaRetailRoles;$/m,
    "La fixture de ventas debe declarar la dependencia directa del módulo que aporta los tipos del ticket comercial."
  );
  assert.match(nativeSalesFixtureSource, /rubrovaTestSalesReconciliationApi/);
  assert.match(nativeSalesFixtureSource, /rubrovaTestSessionCloseApi/);
  assert.match(nativeRetailFixtureSource, /Caja de prueba Rubrova/);
  assert.ok(nativeRetailFixtureSource.includes("canBeSold(item('rubrova-ci-product')) <- TRUE;"));
  assert.ok(nativeRetailFixtureSource.includes("archived(item('rubrova-ci-product')) <- NULL;"));
  assert.ok(nativeLocalDemoRetailSource.includes("canBeSold(item('rubrova-demo-product')) <- TRUE;"));
  assert.ok(nativeLocalDemoRetailSource.includes("archived(item('rubrova-demo-product')) <- NULL;"));
  assert.ok(nativeRetailFixtureSource.includes("canBeSold(item('rubrova-ci-product')) <- TRUE;"));
  assert.ok(nativeRetailFixtureSource.includes("archived(item('rubrova-ci-product')) <- NULL;"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaTestPosCatalogProductApi"));
  assert.ok(uiSmokeSource.includes("rubrovaTestPosCatalogProductApi"));
  assert.ok(posSearchSource.includes("FILTERS canBeSold(it),"));
  assert.ok(posSearchSource.includes("            active(it)"));
  assert.match(nativeIntegrationFixtureSource, /rubrovaTestHttpRecovery/);
  assert.match(nativePreviewSource, /RubrovaCIReplenishmentFixture[.]lsf/);
  assert.match(nativePreviewSource, /RubrovaCIReplenishmentFixture/);
  assert.match(nativeReplenishmentFixtureSource, /rubrova-ci-outgoing/);
  assert.match(sourcePatcherSource, /RECEIPT_RES_REQUIRE_AFTER/);
  assert.match(sourcePatcherSource, /AND NOT canceled\(receipt\(line\)\)/);
  assert.match(sourcePatcherSource, /apply_receipt_cancellation_reservation_guard\(\)/);
  assert.match(sourcePatcherTestsSource, /class ReceiptCancellationReservationPatchTests/);
  assert.match(sourcePatcherSource, /INVENTORY_REPORT_FILTER_AFTER/);
  assert.ok(sourcePatcherSource.includes("dateTime(rl) <= dt OR NOT dt"));
  assert.ok(sourcePatcherSource.includes("apply_inventory_report_reservation_date_filter()"));
  assert.ok(sourcePatcherSource.includes("apply_inventory_report_historical_aggregate_guard()"));
  assert.match(sourcePatcherTestsSource, /class InventoryReportReservationDatePatchTests/);
  assert.match(sourcePatcherTestsSource, /class InventoryReportHistoricalAggregateGuardTests/);
  assert.match(sourcePatcherTestsSource, /test_partial_historical_guard_patch_fails_without_mutating_source/);
  assert.ok(sourcePatcherSource.includes("RECEIPT_RESERVATION_DATE_AFTER"));
  assert.ok(sourcePatcherSource.includes("SHIPMENT_RESERVATION_DATE_AFTER"));
  assert.ok(sourcePatcherSource.includes("apply_reservation_ledger_scheduled_dates()"));
  assert.match(sourcePatcherTestsSource, /class ReservationLedgerScheduledDatePatchTests/);
  assert.match(sourcePatcherTestsSource, /test_mixed_receipt_shipment_patch_state_fails_without_mutating_either_file/);
  assert.ok(receiptReservationSource.includes("scheduledDateTime(receipt(line(r)))"));
  assert.ok(!receiptReservationSource.includes("executionDateTime(receipt(line(r)))"));
  assert.ok(shipmentReservationSource.includes("scheduledDateTime(shipment(line(r)))"));
  assert.ok(!shipmentReservationSource.includes("executionDateTime(shipment(line(r)))"));
  assert.ok(patchDocumentationSource.includes("Fechas programadas de ResLedger"));
  assert.match(nativeReplenishmentFixtureSource, /rubrova-ci-incoming/);
  const outgoingOrderGrouping = nativeReplenishmentFixtureSource
    .split("rubrovaCIOutgoingOrder() = ")[1]
    ?.split(";")[0] ?? "";
  assert.ok(outgoingOrderGrouping.startsWith("GROUP MAX Sales.Order o"));
  assert.ok(
    outgoingOrderGrouping.includes("\n    IF Sales.customerReference(o) = 'rubrova-ci-outgoing'"),
    "La agrupación lsFusion debe filtrar con IF; WHERE no está permitido en este GroupingType."
  );
  assert.ok(
    !outgoingOrderGrouping.includes("WHERE"),
    "No introducir WHERE después de GROUP MAX en el fixture nativo."
  );
  assert.match(nativeReplenishmentFixtureSource, /rubrovaCIReplenishmentPartner\(\) <- partnerCI/);
  assert.match(nativeReplenishmentFixtureSource, /Sales[.]customer\(salesOrderCI\) <- rubrovaCIReplenishmentPartner\(\)/);
  assert.match(nativeReplenishmentFixtureSource, /Purchase[.]vendor\(purchaseOrderCI\) <- rubrovaCIReplenishmentPartner\(\)/);
  assert.match(nativeReplenishmentFixtureSource, /Sales[.]confirmed\(salesOrderCI\)/);
  assert.match(nativeReplenishmentFixtureSource, /Purchase[.]confirmed\(purchaseOrderCI\)/);
  assert.match(nativeReplenishmentFixtureSource, /rubrovaPrepareOutgoingReservation/);
  assert.match(nativeReplenishmentFixtureSource, /Inventory[.]precheckAvailability\(rubrovaCIOutgoingShipment\(\)\)/);
  assert.match(nativeReplenishmentFixtureSource, /rubrovaTestPurchaseReceiptCancellationReservationApi/);
  assert.match(nativeReplenishmentFixtureSource, /rubrovaCIReceiptReservationDateTime/);
  assert.match(nativeReplenishmentFixtureSource, /originalReservationDateMatchesSchedule/);
  assert.match(nativeReplenishmentFixtureSource, /replacementReservationDateMatchesSchedule/);
  assert.match(nativeReplenishmentFixtureSource, /outgoingReservationDateMatchesSchedule/);
  assert.match(uiSmokeSource, /UI_REPLENISHMENT_RECEIPT_SCHEDULED_DATE_VERIFIED/);
  assert.match(uiSmokeSource, /UI_REPLENISHMENT_SHIPMENT_SCHEDULED_DATE_VERIFIED/);
  assert.match(nativeReplenishmentFixtureSource, /Inventory[.]cancel\(rubrovaCIReceiptOriginal\(\)\)/);
  assert.match(nativeReplenishmentFixtureSource, /Purchase[.]quantity\(rubrovaCIIncomingOrderLine\(\)\) <- 4/);
  assert.match(nativeReplenishmentFixtureSource, /rubrovaCIReceiptExpectedAfterCancel/);
  assert.match(nativeReplenishmentFixtureSource, /rubrovaCIReceiptExpectedAfterReplacement/);
  for (const suffix of ["Before", "WithAvailable", "AfterCancel", "AfterReplacement"]) {
    assert.match(
      nativeReplenishmentFixtureSource,
      new RegExp("rubrovaCIReceiptOnHand" + suffix + "\\(\\) <- \\(OVERRIDE Inventory[.]onHand")
    );
  }
  for (const [field, expected] of Object.entries({
    baselineExpected: "3[.]0", baselinePlanned: "2[.]0", baselineAvailable: "8[.]0", baselineOnHand: "10[.]0",
    withIncreaseAvailableExpected: "3[.]0", withIncreaseAvailablePlanned: "-1[.]0", withIncreaseAvailable: "11[.]0", withIncreaseAvailableOnHand: "10[.]0",
    afterCancelExpected: "0[.]0", afterCancelPlanned: "2[.]0", afterCancelAvailable: "8[.]0", afterCancelOnHand: "10[.]0",
    afterReplacementExpected: "4[.]0", afterReplacementPlanned: "-2[.]0", afterReplacementAvailable: "12[.]0", afterReplacementOnHand: "10[.]0",
  })) {
    assert.match(uiSmokeSource, new RegExp('"' + field + '": ' + expected));
  }
  assert.match(uiSmokeSource, /if os[.]environ[.]get\("RUBROVA_UI_DEMO_MODE", "false"\)[.]lower\(\) != "true":\s+verify_purchase_receipt_cancellation_reservation/);
  assert.match(uiSmokeSource, /def verify_purchase_receipt_cancellation_reservation\(/);
  assert.match(uiSmokeSource, /rubrovaTestPurchaseReceiptCancellationReservationApi/);
  assert.match(uiSmokeSource, /UI_REPLENISHMENT_RECEIPT_CANCELLATION_DIAGNOSTICS_VERIFIED=true/);
  assert.match(uiSmokeSource, /verify_purchase_receipt_cancellation_reservation\(context, url\)/);
  assert.match(nativeSmokeSource, /UI_REPLENISHMENT_RECEIPT_CANCELLATION_DIAGNOSTICS_VERIFIED=true/);
  assert.match(uiSmokeSource, /def prepare_ci_outgoing_reservation\(/);
  assert.ok(uiSmokeSource.includes('"Informes": "Inventory.reporting"'));
  assert.ok(uiSmokeSource.includes('"Informe de inventario": "Inventory.inventoryReport"'));
  assert.ok(uiSmokeSource.includes("def verify_inventory_report_historical_cut_ui("));
  assert.ok(uiSmokeSource.includes("UI_INVENTORY_REPORT_HISTORICAL_METRICS_HIDDEN=true"));
  assert.ok(uiSmokeSource.includes("UI_INVENTORY_REPORT_PIVOT_HISTORICAL_METRICS_HIDDEN=true"));
  assert.ok(uiSmokeSource.includes("UI_INVENTORY_REPORT_CURRENT_METRICS_RESTORED=true"));
  assert.ok(uiSmokeSource.includes("verify_inventory_report_historical_cut_ui(context, url, page, screenshot_path)"));
  assert.ok(uiSmokeSource.includes('lsfusion_property_editor(page, "dateTime(dt)")'));
  assert.ok(uiSmokeSource.includes('form.get_by_text("Select date", exact=True)'));
  assert.ok(uiSmokeSource.includes('UI_INVENTORY_REPORT_DATE_SELECTOR_SOURCE=visible-caption'));
  assert.ok(uiSmokeSource.includes('target.click(no_wait_after=True)'));
  assert.ok(uiSmokeSource.includes('UI_INVENTORY_REPORT_DATE_CAPTION_DIAGNOSTIC='));
  assert.match(dateTimeCellEditorSource, /class DateTimeCellEditor extends DateCellEditor/);
  assert.match(dateCellEditorSource, /class DateCellEditor extends DateRangePickerBasedCellEditor/);
  assert.ok(dateRangePickerEditorSource.includes("openPicker(); // date range picker is opened only on click"));
  assert.ok(dateRangePickerEditorSource.includes("editElement.daterangepicker(options)"));
  assert.ok(propertyPanelRendererSource.includes('label.getElement().setAttribute("for", globalID)'));
  assert.ok(propertyPanelRendererSource.includes("GwtClientUtils.fireOnMouseDown(valueElement)"));
  assert.ok(propertyPanelRendererSource.includes("MouseDownEvent.getType()"));
  assert.ok(uiSmokeSource.includes('inventory_grid_id = "GRID(lp)"'));
  assert.ok(uiSmokeSource.includes('("expected", "esperado", "esperada")'));
  assert.ok(uiSmokeSource.includes('("reserved", "reservado", "reservada")'));
  assert.ok(uiSmokeSource.includes('("available", "disponible")'));
  assert.ok(uiSmokeSource.includes('component.locator("tr.data-grid-column-row")'));
  assert.ok(uiSmokeSource.includes('candidate_id in ("GRID(rlp)", "PIVOT(rlp)")'));
  assert.ok(uiSmokeSource.includes('table_select_matches[0].select_option(label="Table")'));
  assert.ok(uiSmokeSource.includes("UI_INVENTORY_REPORT_PIVOT_TABLE_VIEW_SELECTED=true"));
  assert.ok(uiSmokeSource.includes('print(f"{marker}_COLUMN_STATE="'));
  assert.ok(uiSmokeSource.includes('"UI_INVENTORY_REPORT_CURRENT_GRID",'));
  assert.ok(uiSmokeSource.includes('"UI_INVENTORY_REPORT_HISTORICAL_GRID",'));
  assert.ok(uiSmokeSource.includes('{"onHandA": ("existencia",)}'));
  assert.ok(uiSmokeSource.includes('{"onHandRec": ("on hand (including nesting)",)}'));
  assert.ok(uiSmokeSource.includes('"UI_INVENTORY_REPORT_HISTORICAL_ON_HAND_GRID",'));
  assert.ok(uiSmokeSource.includes('"UI_INVENTORY_REPORT_HISTORICAL_NESTED_ON_HAND_GRID",'));
  assert.ok(uiSmokeSource.includes('"UI_INVENTORY_REPORT_HISTORICAL_PIVOT_ON_HAND",'));
  assert.ok(uiSmokeSource.includes('UI_INVENTORY_REPORT_PIVOT_HISTORICAL_ON_HAND_VISIBLE=true'));
  assert.ok(uiSmokeSource.includes('"UI_INVENTORY_REPORT_HISTORICAL_PIVOT",'));
  assert.match(uiSmokeSource, /rubrovaPrepareOutgoingReservation/);
  assert.match(uiSmokeSource, /UI_REPLENISHMENT_CI_RESERVATION_PREPARED=/);
  assert.match(nativeReplenishmentFixtureSource, /Inventory[.]increaseAvailableStock\(Inventory[.]receiptType\('receipt'\)\) <- NULL/);
  assert.match(nativeSmokeSource, /RUBROVA_UI_REQUIRE_POSITIVE_REPLENISHMENT=true/);
  assert.match(uiSmokeSource, /RUBROVA_UI_REQUIRE_POSITIVE_REPLENISHMENT/);
  assert.match(uiSmokeSource, /UI_REPLENISHMENT_POSITIVE_FIXTURES/);
  assert.match(uiSmokeSource, /row[.]get\("increaseAvailableStock"\) is not None/);
  assert.match(uiSmokeSource, /incoming_increase_available is True/);
  assert.match(nativeReplenishmentFixtureSource, /increaseAvailableStock.*<- NULL/);
  assert.match(nativeSmokeSource, /native-diagnostics[.]log/);
  assert.match(runtimeWorkflowSource, /rubrova-native-smoke\/native-diagnostics[.]log/);
  assert.ok(runtimeWorkflowSource.includes("${{ runner.temp }}/rubrova-native-smoke/security-policy-runtime-catalog.json"));
  assert.ok(runtimeWorkflowSource.includes("${{ runner.temp }}/rubrova-native-smoke-macos-arm64/security-policy-runtime-catalog.json"));
  assert.doesNotMatch(nativeSmokeSource, /(^|[ \\t])docker([ \\t]|$)|docker-compose/);
  assert.match(nativePreviewSource, /RUBROVA_BUILD_ARTIFACTS_DIR/);
  assert.match(nativePreviewSource, /def validate_client_validation_api\(client_war: Path\)/);
  assert.match(nativePreviewSource, /javax\/validation\/ParameterNameProvider[.]class/);
  assert.match(nativeRuntimeTestsSource, /test_client_war_accepts_bean_validation_1_1_api/);
  assert.match(nativeRuntimeTestsSource, /test_client_war_rejects_validation_api_1_0_without_parameter_name_provider/);
  assert.match(nativePreviewSource, /-Dlsfusion[.]rmi[.]bindAddress=127[.]0[.]0[.]1/);
  assert.match(nativePreviewSource, /def tomcat_startup_diagnostics/);
  assert.match(nativePreviewSource, /ports\['web'\]\}\/login/);
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_WEB_URL.*8080\/login/);
  assert.match(uiSmokeSource, /127[.]0[.]0[.]1:8080\/login/);
  assert.match(nativePreviewSource, /HTTP 404 en el cliente/);
  assert.match(nativePreviewSource, /ET[.]register_namespace\("", namespace\[1:-1\]\)/);
  assert.match(nativePreviewSource, /manager[.]set\("pathname", ""\)/);
  assert.match(nativeRuntimeTestsSource, /test_existing_tomcat_session_manager_is_made_non_persistent/);
  assert.match(nativePreviewSource, /lsFusion's web sessions contain Spring\/lsFusion objects/);
  assert.match(nativePreviewSource, /PostgreSQL/);
  assert.match(nativePreviewSource, /Tomcat servlet mapping:/);
  assert.match(nativePreviewSource, /Ruta \/login declarada en web.xml/);
  assert.match(nativeRuntimeTestsSource, /self[.]assertIn\('xmlns="http:\/\/java[.]sun[.]com\/xml\/ns\/javaee"'/);
  assert.match(nativeRuntimeTestsSource, /self[.]assertEqual\(servlet_classes[.]get\("LSFWeb"\)/);
  assert.match(nativeRuntimeTestsSource, /self[.]assertIn\("\/login", mappings[.]get\("LSFWeb", \[\]\)\)/);

  assert.match(sourcePatch, /RMI_SERVER_SOCKET_TARGET/);
  assert.match(sourcePatch, /System[.]getProperty\("lsfusion[.]rmi[.]bindAddress"\)/);
  assert.match(sourcePatch, /new InetSocketAddress\(InetAddress[.]getByName/);
  assert.match(nativeSmokeSource, /RMI_LISTENERS=.*ss -H -ltn/);
  assert.match(nativeSmokeSource, /lsof -nP -iTCP:7652 -sTCP:LISTEN/);
  assert.match(nativeSmokeSource, /Linux:x86_64\|Darwin:arm64/);
  assert.match(nativeSmokeSource, /config\["local_runtime"\]\["data_directory"\]/);
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_RMI_LOOPBACK=true/);
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_POSTGRES_LOOPBACK=true/);
  assert.match(nativeSmokeSource, /source "\$SCRIPT_DIR\/native-listener-check[.]sh"/);
  assert.match(nativeListenerCheckSource, /\[::ffff:127[.]0[.]0[.]1\]/);
  assert.match(nativeListenerCheckSource, /listener fuera del loopback permitido/);
  assert.match(nativeListenerCheckTestsSource, /192[.]168[.]1[.]20:7652/);
  assert.match(nativeListenerCheckTestsSource, /mixed loopback and external listeners/);
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_EXTERNAL_CONNECTIVITY=blocked/);
  assert.equal(
    (runtimeWorkflowSource.match(/CHECKED_OUT_SHA=/g) || []).length,
    3,
    "Build y smoke deben registrar y verificar el SHA exacto del checkout."
  );

  assert.match(runtimeWorkflowSource, /needs: \[validate, build-fork\]/);
  assert.match(runtimeWorkflowSource, /java-version: "21"/);
  assert.match(runtimeWorkflowSource, /mvn -B -ntp -f build\/rubrova\/pom[.]xml -Passemble -DskipTests package/);
  assert.match(runtimeWorkflowSource, /Empaquetar servidor y cliente reutilizando GWT/);
  assert.match(runtimeWorkflowSource, /mvn -B -ntp -f vendor/);
  assert.match(runtimeWorkflowSource, /-DskipTests -Dgwt[.]skipCompilation=true package/);
  assert.match(runtimeWorkflowSource, /GWT compilation is skipped/);
  const buildForkJobSource = runtimeWorkflowSource.split("  build-fork:\n")[1]?.split("\n  native-runtime-smoke:")[0];
  assert.ok(buildForkJobSource, "Debe existir el job build-fork y conservar sus límites propios.");
  assert.match(buildForkJobSource, /^\s{4}timeout-minutes: 20$/m, "La compilación y el empaquetado deben terminar dentro del límite de 20 minutos.");
  assert.match(buildForkJobSource, /timeout --signal=TERM --kill-after=30s 8m/, "El reempaquetado debe conservar su límite estricto de ocho minutos.");
  assert.match(runtimeWorkflowSource, /if grep -Fq "Compiling module lsfusion[.]gwt[.]main"/);
  assert.match(runtimeWorkflowSource, /GWT_BOOTSTRAP/);
  assert.match(runtimeWorkflowSource, /GWT_FRAGMENT/);
  assert.match(runtimeWorkflowSource, /timeout --signal=TERM --kill-after=30s 8m/);
  assert.match(runtimeWorkflowSource, /GWT_BOOTSTRAP/);
  assert.match(runtimeWorkflowSource, /GWT_FRAGMENT/);
  assert.match(runtimeWorkflowSource, /timeout --signal=TERM --kill-after=30s 8m/);
  assert.doesNotMatch(runtimeWorkflowSource, /-f vendor\/platform\/pom[.]xml -pl server,web-client -am -Passemble/);
  assert.match(runtimeWorkflowSource, /WEB-INF\/lib\/api-6[.]2[.]jar/);
  assert.match(runtimeWorkflowSource, /rubrova-client-api[.]jar/);
  assert.match(runtimeWorkflowSource, /lsfusion\/base\/DaemonThreadFactory[.]class/);
  assert.match(runtimeWorkflowSource, /lsfusion\/base\/log\/CustodianDailyRollingFileAppender[.]class/);
  assert.match(runtimeWorkflowSource, /org\/apache\/log4j\/rolling\/RollingFileAppender[.]class/);
  assert.match(runtimeWorkflowSource, /Servidor autónomo: API, logging y runtime están incluidos en server[.]jar/);
  assert.match(runtimeWorkflowSource, /vendor\/platform\/web-client\/target/);
  assert.match(runtimeWorkflowSource, /Diagnóstico POS sobre runtime Docker\/Linux \(no bloqueante\)/);
  assert.match(runtimeWorkflowSource, /actions\/setup-java@v6/);
  assert.match(runtimeWorkflowSource, /actions\/upload-artifact@v7/);
  assert.match(runtimeWorkflowSource, /actions\/download-artifact@v8/);
  assert.doesNotMatch(runtimeWorkflowSource, /actions\/setup-java@v4/);
  assert.doesNotMatch(runtimeWorkflowSource, /actions\/(upload|download)-artifact@v4/);
  assert.match(runtimeWorkflowSource, /rubrova-runtime-application/);
  assert.match(runtimeWorkflowSource, /cancel-in-progress: false/);
  assert.match(runtimeWorkflowSource, /after-login[.]png/);
  assert.match(runtimeWorkflowSource, /rubrova-mycompany-ui-retail[.]png/);
  assert.match(runtimeWorkflowSource, /rubrova-mycompany-ui-pos[.]png/);
  assert.ok(runtimeWorkflowSource.includes(
    "RUBROVA_NATIVE_SMOKE_DIR: ${{ runner.temp }}/rubrova-mycompany-ui-security"
  ), "El diagnóstico Docker debe proporcionar un destino persistente para el catálogo Security.");
  assert.ok(runtimeWorkflowSource.includes(
    "${{ runner.temp }}/rubrova-mycompany-ui-security/security-policy-runtime-catalog.json"
  ), "El catálogo Security generado por el diagnóstico Docker debe conservarse como artefacto.");
  assert.ok(runtimeSmokeSource.includes(
    'RUBROVA_NATIVE_SMOKE_DIR="${RUBROVA_NATIVE_SMOKE_DIR:-$WORK_DIR/security-smoke}"'
  ), "La inspección local debe tener un destino por defecto para el catálogo Security.");
  assert.match(runtimeSmokeSource, /EXTENSION_OVERRIDE_FILE/);
  assert.match(runtimeSmokeSource, /IMAGE_OVERRIDE_FILE/);
  assert.match(dockerOverrideSource, /JAVA_OPTS:/);
  assert.match(dockerOverrideSource, /RubrovaCustom/);
  assert.match(dockerOverrideSource, /USER_SETLANGUAGE: "es"/);
  assert.match(dockerOverrideSource, /USER_SETCOUNTRY: "AR"/);
  assert.match(runtimeSmokeSource, /JAVA_OPTS=-Dlogics\.topModule=RubrovaCustom/);
  assert.match(runtimeSmokeSource, /Argumento Java activo/);
  assert.match(runtimeSmokeSource, /RUBROVA_CUSTOM_LOG_EVIDENCE/);
  assert.match(runtimeSmokeSource, /RUBROVA_LOCALIZATION_LOG_EVIDENCE/);
  assert.match(runtimeSmokeSource, /Los registros confirman los módulos Rubrova, incluidos los roles comerciales, el historial de auditoría, el ticket comercial y el conteo físico de efectivo, y las cuatro fixtures CI canónicas/);
  assert.match(runtimeSmokeSource, /RUBROVA_CI_SALES_LOG_EVIDENCE/);
  assert.match(uiSmokeSource, /UI_RECEIPT_PRODUCT_LINES/);
  assert.match(uiSmokeSource, /UI_RECEIPT_LINE_COUNT/);
  assert.match(runtimeSmokeSource, /RubrovaIntegrationResilience=\$RUBROVA_RESILIENCE_LOG_EVIDENCE/);
  assert.match(runtimeSmokeSource, /docker inspect/);
  assert.match(runtimeSmokeSource, /docker exec/);
  assert.match(runtimeSmokeSource, /logics\\\\\.\(topModule\|includePaths\|excludePaths\)/);
  assert.match(runtimeSmokeSource, /EXPECTED_UPSTREAM_MODULES=712/);
  assert.match(runtimeSmokeSource, /EXPECTED_TOTAL_MODULES/);
  assert.ok(runtimeSmokeSource.includes('EXPECTED_UPSTREAM_MODULES + 15'));
  assert.match(runtimeSmokeSource, /RubrovaCIRetailFixture[.]lsf/);
  assert.match(runtimeSmokeSource, /RubrovaCISalesFixture[.]lsf/);
  assert.match(runtimeSmokeSource, /RUBROVA_CI_RETAIL_LOG_EVIDENCE/);
  assert.match(nativeSalesFixtureSource, /currency\(priceType\('retail'\)\) <- MasterData[.]defaultCurrency\(\)/);
  assert.match(runtimeSmokeSource, /RUBROVA_CI_SALES_LOG_EVIDENCE/);
  assert.match(uiSmokeSource, /UI_RECEIPT_PRODUCT_LINES/);
  assert.match(uiSmokeSource, /UI_RECEIPT_LINE_COUNT/);
  assert.match(runtimeSmokeSource, /RUBROVA_RESILIENCE_LOG_EVIDENCE/);
  assert.match(runtimeSmokeSource, /RUBROVA_REPLENISHMENT_EXPORT_LOG_EVIDENCE/);
  assert.match(runtimeSmokeSource, /RubrovaIntegrationResilience\|RubrovaPaymentTerminals\|RubrovaReplenishmentExport\|RubrovaRetailReturns\|RubrovaRetailRefundLimits\|RubrovaRetailCashExpenses\|RubrovaRetailCashReconciliation\|RubrovaAuditTrail\|RubrovaCustomerTicket\|RubrovaRetailRoles\|RubrovaCIRetailFixture\|RubrovaCISalesFixture\|RubrovaCIReplenishmentFixture\|RubrovaCICostLedgerFixture\|topModule/);
  assert.match(runtimeSmokeSource, /RUBROVA_UI_INSPECTION_LOG=.*mycompany-ui-inspection[.]log/);
  assert.ok(runtimeSmokeSource.includes('2>&1 | tee "$RUBROVA_UI_INSPECTION_LOG"'));
  const retailReturnsRuntimeEvidence = runtimeSmokeSource
    .split("RUBROVA_RETAIL_RETURNS_RUNTIME_EVIDENCE=false")[1]
    ?.split('if [[ "$RUBROVA_CUSTOM_LOG_EVIDENCE"')[0] ?? "";
  assert.ok(retailReturnsRuntimeEvidence.includes("RUBROVA_RETAIL_REFUND_LIMITS_LOG_EVIDENCE"));
  assert.ok(retailReturnsRuntimeEvidence.includes("UI_NATIVE_RETURN_COMPLETED_END_TO_END=true"));
  assert.ok(retailReturnsRuntimeEvidence.includes("UI_CUMULATIVE_REFUNDS_FINAL="));
  assert.match(runtimeSmokeSource, /MODULE_PROGRESS_CHANGED_AT/);
  assert.match(runtimeSmokeSource, /Exception while starting logics instance/);
  assert.match(runtimeSmokeSource, /missing \.\+ at/);
  assert.match(runtimeSmokeSource, /se cancela la espera de arranque/);
  assert.match(runtimeSmokeSource, /módulos Rubrova/);
  assert.match(runtimeSmokeSource, /http:\/\/127\.0\.0\.1:8080\/login/);
  assert.match(runtimeImageBuilderSource, /server[.]jar/);
  assert.match(runtimeImageBuilderSource, /logics[.]jar/);
  assert.match(runtimeImageBuilderSource, /client[.]war/);
  assert.match(runtimeImageBuilderSource, /vendor\/platform\/server\/entrypoint[.]sh/);
  assert.match(runtimeImageBuilderSource, /vendor\/platform\/server\/src\/main\/resources\/logics\/docker\/Dockerfile/);
  assert.match(runtimeImageBuilderSource, /docker build --platform linux\/amd64/);
  assert.match(runtimeImageBuilderSource, /rubrova\/server:6[.]2-/);
  assert.match(runtimeImageBuilderSource, /rubrova\/logics:6[.]2-/);
  assert.match(runtimeImageBuilderSource, /rubrova\/client:6[.]2-/);
  assert.match(runtimeServerDockerfile, /COPY server[.]jar \/server[.]jar/);
  assert.doesNotMatch(runtimeServerDockerfile, /ADD https?:/);
  assert.match(runtimeClientDockerfile, /COPY client[.]war \/usr\/local\/tomcat\/webapps\/ROOT[.]war/);
  assert.doesNotMatch(runtimeClientDockerfile, /ADD https?:/);
  assert.match(runtimeSmokeSource, /compose down --volumes --remove-orphans/);
  assert.match(runtimeSmokeSource, /trap cleanup EXIT/);
  assert.match(runtimeSmokeSource, /mktemp -d.*rubrova-runtime/);
  assert.match(runtimeSmokeSource, /sudo -n rm -rf/);
  assert.match(runtimeSmokeSource, /docker image inspect/);
  assert.match(runtimeSmokeSource, /IMAGEN LOCAL VERIFICADA/);
  assert.ok(runtimeSmokeSource.includes('compose ps -a -q "$local_service"'), "La verificación debe incluir el contenedor logics aunque haya terminado correctamente.");
  assert.match(runtimeSmokeSource, /DIGEST EXTERNO VERIFICADO/);
  assert.match(runtimeSmokeSource, /show_client_tomcat_logs/);
  assert.match(runtimeSmokeSource, /One or more listeners failed to start/);
  assert.ok(runtimeSmokeSource.includes(":1DE4[[:space:]]+"), "El healthcheck del servidor debe comprobar el puerto RMI 7652 en /proc/net/tcp.");
  assert.match(runtimeSmokeSource, /service_healthy/);
  const postgresDigest = lock.dockerImages.postgres.digest;
  assert.match(postgresDigest, /^sha256:[0-9a-f]{64}$/);
  assert.ok(runtimeSmokeSource.includes(`image: postgres:18@${postgresDigest}`));
  assert.doesNotMatch(runtimeSmokeSource, /image: lsfusion\/(mycompany|server|client):/);
  assert.equal(lock.dockerImages.postgres.volumeMount, "/var/lib/postgresql");
  assert.equal(lock.dockerImages.postgres.dataDirectory, "/var/lib/postgresql/18/docker");
  assert.ok(dockerOverrideSource.includes("image: postgres:18@" + lock.dockerImages.postgres.digest));
  assert.match(dockerOverrideSource, /\.\/docker-db-pg18:\/var\/lib\/postgresql/);
  assert.match(dockerOverrideSource, /condition: service_healthy/);
  assert.match(dockerOverrideSource, /pg_isready -U postgres -d postgres/);
  assert.match(runtimeSmokeSource, /\.\/docker-db-pg18:\/var\/lib\/postgresql/);
  assert.match(runtimeSmokeSource, /condition: service_healthy/);
  assert.match(runtimeSmokeSource, /pg_isready -U postgres -d postgres/);
  assert.match(runtimeSmokeSource, /DB_PGDATA=.*PGDATA/);
  assert.match(runtimeSmokeSource, /docker-db-pg18 -> \/var\/lib\/postgresql/);
  assert.match(runtimeSmokeSource, /PG_VERSION/);
  assert.match(runtimeSmokeSource, /DB_CONTAINER_ID/);
  assert.equal(lock.dockerImages.digestPlatform, "linux/amd64");
  assert.match(runtimeSmokeSource, /docker-server\/logs/);
  assert.match(runtimeSmokeSource, /compose logs --no-color --tail=180 server/);
  assert.match(runtimeSmokeSource, /tail -n 80/);
  assert.match(runtimeSmokeSource, /successfully started/);
  assert.match(runtimeSmokeSource, /RubrovaPOSLocalization/);
  assert.match(runtimeSmokeSource, /RubrovaIntegrationResilience/);
});


test("la conciliación POS reintenta timeouts transitorios sin ocultar errores HTTP o una venta ausente", () => {
  assert.ok(uiSmokeSource.includes("sales_deadline = time.monotonic() + 45"));
  assert.ok(uiSmokeSource.includes("except PlaywrightTimeoutError as error:"));
  assert.ok(uiSmokeSource.includes("UI_SALES_RECONCILIATION_TRANSIENT_TIMEOUT_COUNT="));
  assert.ok(uiSmokeSource.includes("UI_SALES_RECONCILIATION_TRANSIENT_TIMEOUTS_TOTAL="));
  assert.ok(uiSmokeSource.includes("La conciliación de la venta respondió HTTP "));
  assert.ok(uiSmokeSource.includes("La venta no apareció en la conciliación dentro de 45 segundos"));
});

test("la vista previa macOS prepara Chromium y conserva una base sintética para probar el POS", () => {
  assert.match(localPreviewSource, /playwright==1[.]65[.]2/);
  assert.match(localPreviewSource, /parts < \(2, 24, 4\)/);
  assert.match(localPreviewSource, /rubrova-local-preview-.*date \+%Y%m%d%H%M%S/);
  assert.match(localPreviewSource, /playwright install chromium/);
  assert.match(localPreviewSource, /RUBROVA_ALLOW_EXPERIMENTAL_MACOS_AMD64_EMULATION=true/);
  assert.match(localPreviewSource, /RUBROVA_KEEP_RUNTIME_STACK=true/);
  assert.match(localPreviewSource, /RUBROVA_KEEP_RUNTIME_WORK_DIR=true/);
  assert.match(localPreviewSource, /RUBROVA_UI_TEST_LOGIN=true/);
  assert.ok(nativePreviewSource.includes("RubrovaReplenishmentExport, RubrovaRetailReturns, RubrovaRetailRefundLimits, RubrovaAuditTrail, RubrovaCustomerTicket, RubrovaRetailRoles, RubrovaRetailDocumentLocks;"));
  assert.doesNotMatch(nativePreviewSource, /RubrovaRetailRefundLimits, RubrovaRetailRefundLimits;/);
  assert.match(localPreviewSource, /bash .*test-runtime-smoke[.]sh/);
  assert.match(localPreviewSource, /http:\/\/127[.]0[.]0[.]1:8080\/login/);
});

test("gastos de caja reutilizan OutgoingPayment, sesión genérica y cierre protegido", () => {
  assert.match(retailCashExpensesSource, /^MODULE RubrovaRetailCashExpenses;/m);
  assert.match(retailCashExpensesSource, /^REQUIRE MyCompany, Numerator, RubrovaRetailRoles;$/m);
  assert.ok(retailCashExpensesSource.includes("NEW expenseNumerator = Numerator {"));
  assert.doesNotMatch(retailCashExpensesSource, /Invoicing[.]Numerator/);
  assert.equal((retailCashExpensesSource.match(/^NAMESPACE /gm) || []).length, 1);
  assert.ok(retailCashExpensesSource.includes("Invoicing.OutgoingPayment"));
  assert.ok(retailCashExpensesSource.includes("Invoicing.cash(expenseType) <- TRUE;"));
  assert.ok(retailCashExpensesSource.includes("Invoicing.bank(expenseType) <- NULL;"));
  assert.ok(retailCashExpensesSource.includes("Invoicing.interpay(expenseType) <- NULL;"));
  assert.ok(retailCashExpensesSource.includes("Invoicing.autoCreateIncomingPayment(expenseType) <- NULL;"));
  assert.ok(retailCashExpensesSource.includes("Invoicing.analyticAccount(op) <- rubrovaRetailExpenseOther();"));
  const paidExpenseInvariant = retailCashExpensesSource.match(
    /CONSTRAINT Invoicing[.]type\(Invoicing[.]OutgoingPayment op\) = rubrovaRetailCashExpenseType\(\)\s+AND Invoicing[.]done\(op\)\s+AND \(Invoicing[.]amount\(op\) <= 0\s+OR NOT Invoicing[.]note\(op\)\s+OR NOT Invoicing[.]analyticAccount\(op\)\)\s+MESSAGE 'Un gasto pagado requiere importe positivo, descripción y categoría';/
  );
  assert.ok(paidExpenseInvariant, "El gasto pagado conserva sus invariantes documentales.");
  assert.doesNotMatch(paidExpenseInvariant[0], /opened\(session\(op\)\)/,
    "Cerrar el turno no debe invalidar un gasto que ya fue pagado.");
  assert.ok(retailCashExpensesSource.includes(
    "AND SET(Invoicing.done(op))\n    AND NOT opened(session(op))\n    MESSAGE 'No se puede pagar un gasto desde un turno cerrado';"
  ), "La sesión abierta se valida sólo al pasar de Draft a Done.");
  assert.ok(retailCashExpensesSource.includes("rubrova.pos.new_cash_expense"));
  assert.ok(retailCashExpensesSource.includes("rubrova.expense.mark_paid"));
  assert.ok(retailCashExpensesSource.includes("rubrova.pos.cash_expenses"));
  assert.ok(retailCashExpensesSource.includes("session(op) <- openedSession(p);"));
  assert.ok(retailCashExpensesSource.includes("beforeClose(Session s) +"));
  assert.ok(retailCashExpensesSource.includes("rubrovaPendingCashExpenseCount(s) > 0"));
  assert.ok(retailCashExpensesSource.includes("Invoicing.companyAccount(op) != cashAccount(pos(session(op)))"));
  assert.ok(retailCashExpensesSource.includes("Invoicing.analyticAccount(op)"));
  assert.ok(retailCashExpensesSource.includes("Invoicing.done(op) <- TRUE;"));
  assert.ok(retailCashExpensesSource.includes("Invoicing.dataReadonly(op) <- TRUE;"));
  assert.ok(retailCashExpensesSource.includes("FORM rubrovaRetailCashExpenseReport 'Gastos operativos de caja'"));
  assert.ok(retailCashExpensesSource.includes("Invoicing.nameAnalyticAccount ROW, Invoicing.amount MEASURE"));
  assert.ok(retailCashExpensesSource.includes(
    "OBJECTS e = Invoicing.OutgoingPayment\n    PROPERTIES(e) READONLY Invoicing.dateTime, Invoicing.number"
  ), "El detalle de gastos debe ser una grilla estándar, no exigir al usuario configurar un pivot.");
  assert.doesNotMatch(retailCashExpensesSource, /OBJECTS e = Invoicing[.]OutgoingPayment PIVOT/,
    "El detalle es una lista operativa; sólo Evolución y Categorías requieren pivots.");
  assert.ok(retailCashExpensesSource.includes("PROPERTIES(e) READONLY Invoicing.amount"));
  assert.ok(uiSmokeSource.includes('lsfusion-container="GRID(e)"'));
  assert.ok(uiSmokeSource.includes("UI_CASH_EXPENSE_REPORT_DETAIL_GRID_RENDERED=true"),
    "La aceptación visual debe comprobar una fila real de la grilla de detalle, no sólo labels del formulario.");
  assert.ok(retailCashExpensesSource.includes("Invoicing.type(ew) = rubrovaRetailCashExpenseType()"));
  assert.ok(retailCashExpensesSource.includes("Invoicing.done(ew), NOT Invoicing.canceled(ew)"));
  assert.ok(retailCashExpensesSource.includes("'Turno' = number(session(e))"));
  assert.ok(retailCashExpensesSource.includes("'Caja' = namePos(session(e))"));
  assert.ok(retailCashExpensesSource.includes("PROPERTIES READONLY 'Turno' = number(session(e)), 'Caja' = namePos(session(e))"));
  assert.doesNotMatch(retailCashExpensesSource, /PROPERTIES\(e\) READONLY[^\n]*'Turno'/,
    "Las columnas calculadas deben declararse fuera de PROPERTIES(e), como en SalesLedgerReport.");
  assert.ok(retailCashExpensesSource.includes("NEW FOLDER rubrovaRetailReports 'Informes' {"));
  assert.ok(retailCashExpensesSource.includes("NEW rubrovaRetailCashExpenseReport;"));
  assert.match(uiSmokeSource, /def verify_cash_expense_report_ui\(/);
  assert.ok(uiSmokeSource.includes("UI_CASH_EXPENSE_REPORT_CATEGORY_RECONCILED=true"));
  assert.ok(uiSmokeSource.includes("UI_CASH_EXPENSE_REPORT_DETAIL_RECONCILED=true"));
  assert.ok(retailCashExpensesSource.includes("IF NOT Invoicing.number(op)"));
  assert.ok(retailCashExpensesSource.includes("incrementValueSession(Invoicing.numerator(Invoicing.type(op)))"));
  assert.match(retailCashExpensesSource, /IF NOT openedSession\(p\) THEN \{\s*MESSAGE [^;]+;\s*\} ELSE \{/);
  assert.match(retailCashExpensesSource, /IF NOT opened\(session\(op\)\) THEN \{\s*MESSAGE [^;]+;\s*\} ELSE \{/);
  assert.doesNotMatch(retailCashExpensesSource, /DESIGN Invoicing[.]outgoingPayment/);
  assert.ok(retailCashExpensesSource.includes("rubrovaNewCashExpense '{rubrova.pos.new_cash_expense}'"));
  assert.ok(retailCashExpensesSource.includes("rubrovaMarkCashExpensePaid '{rubrova.expense.mark_paid}'"));
  assert.ok(moduleSource.includes("RubrovaRetailCashExpenses"));
  assert.ok(runtimeSmokeSource.includes("RubrovaRetailCashExpenses.lsf"));
  assert.ok(runtimeSmokeSource.includes("RUBROVA_RETAIL_CASH_EXPENSES_LOG_EVIDENCE"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaPrepareCITestCashExpenseApi"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaTestCashExpenseStateApi"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaTestCashExpenseReportAllowedRolesApi"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaTestCashExpenseReportCompanyIsolationApi"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaTestCashExpenseReportDeniedRolesApi"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaCITestOtherAccountant()"));
  assert.ok(nativeSalesFixtureSource.includes("ownerOtherCompanyCannotReadReport"));
  assert.ok(nativeSalesFixtureSource.includes("otherAccountantPrimaryCompanyMismatch"));
  assert.match(nativeSalesFixtureSource, /rubrovaEmployeeStoreAccess\(\s*rubrovaCITestEmployee\(rubrovaCITestAccountant\(\)\),\s*rubrovaCITestStore\(\)\s*\)\s*<-\s*TRUE/);
  assert.ok(uiSmokeSource.includes("def verify_cash_expense_report_scope(context: Any, url: str) -> None:"));
  assert.ok(uiSmokeSource.includes("UI_CASH_EXPENSE_REPORT_ROLE_SCOPE_VERIFIED=true"));
  assert.ok(nativeSalesFixtureSource.includes("Invoicing.incomingPayment(op)"));
  assert.match(uiSmokeSource, /def verify_cash_expense_workflow\(/);
  assert.match(uiSmokeSource, /amount_editor\.press_sequentially\("300", delay=75\)/);
  assert.match(uiSmokeSource, /amount_editor\.press\("Tab"\)/);
  assert.ok(uiSmokeSource.includes("Property Importe is not set"));
  assert.ok(uiSmokeSource.includes('PROPERTY(formOk())'),
    "El DIALOG síncrono debe cerrarse con formOk(), no sólo guardarse con formApply().");
  assert.ok(uiSmokeSource.includes("UI_CASH_EXPENSE_DIALOG_OK_CLICKED=true"));
  assert.ok(uiSmokeSource.includes("UI_CASH_EXPENSE_DIALOG_CLOSED=true"));
  assert.ok(uiSmokeSource.includes('expense_number.startswith("RCE/")'),
    "El numerador RCE debe conservar el formato nativo RCE/000001.");
  assert.match(uiSmokeSource, /UI_CASH_EXPENSE_DRAFT_NO_LEDGER_EFFECT=true/);
  assert.match(uiSmokeSource, /UI_CASH_EXPENSE_CLOSE_BLOCKED=true/);
  assert.ok(uiSmokeSource.includes(
    'cash_count_blocked_message = dismiss_ls_fusion_message('
  ), "El smoke debe cerrar el segundo MESSAGE generado por el gate de conteo.");
  assert.ok(uiSmokeSource.includes(
    "Antes de cerrar el turno, registrá y confirmá un conteo físico de efectivo"
  ));
  assert.ok(uiSmokeSource.includes(
    'wait_for_no_visible_gwt_modal(page, "gasto_pendiente_y_conteo_faltante")'
  ), "No debe volver a hacer clic sobre la UI hasta retirar el overlay de ambos bloqueos.");
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_CLOSE_BLOCKED_AFTER_EXPENSE=true"));
  assert.ok(uiSmokeSource.includes("UI_CASH_EXPENSE_AND_COUNT_CLOSE_MESSAGES_DISMISSED=true"));
  assert.match(uiSmokeSource, /UI_CASH_EXPENSE_PAID_REDUCES_LEDGER=true/);
  assert.ok(uiSmokeSource.includes('rubrovaMarkCashExpensePaid(rce)'));
  assert.ok(uiSmokeSource.includes('rubrovaMarkCashExpensePaid(p)'));
  assert.ok(uiSmokeSource.includes('UI_CASH_EXPENSE_GRID_ACTION_NO_EFFECT=true'));
  assert.ok(uiSmokeSource.includes('UI_CASH_EXPENSE_FORM_ACTION_CLICKED=true'));
  assert.ok(uiSmokeSource.includes('UI_CASH_EXPENSE_GRID_ACTION_RECONCILED=true'));
  const closeMessageInspectorStart = uiSmokeSource.indexOf(
    "def dismiss_ls_fusion_message(page: Any, expected_text: str) -> str:"
  );
  const closeMessageInspectorEnd = uiSmokeSource.indexOf(
    "def activate_open_form_tab(page: Any, label: str) -> None:"
  );
  assert.ok(closeMessageInspectorStart >= 0 && closeMessageInspectorEnd > closeMessageInspectorStart,
    "Debe aislarse el helper completo que inspecciona el MESSAGE beforeClose.");
  const closeMessageInspector = uiSmokeSource.slice(
    closeMessageInspectorStart, closeMessageInspectorEnd
  );
  const closeMessageTextFallbackStart = closeMessageInspector.indexOf("if expected_text in body:");
  const closeMessageTextFallbackEnd = closeMessageInspector.indexOf(
    "page.wait_for_timeout(250)", closeMessageTextFallbackStart
  );
  assert.ok(closeMessageTextFallbackStart >= 0 && closeMessageTextFallbackEnd > closeMessageTextFallbackStart,
    "El fallback debe volver a evaluar el MESSAGE mientras aparece.");
  const closeMessageTextFallback = closeMessageInspector.slice(
    closeMessageTextFallbackStart, closeMessageTextFallbackEnd
  );
  assert.match(closeMessageTextFallback, /page[.]wait_for_timeout\(100\)\s+continue/,
    "El inspector debe reintentar durante el fade-in en vez de abortar cuando el texto aparece antes del botón.");
  assert.doesNotMatch(closeMessageTextFallback, /raise RuntimeError/,
    "Un frame inicial con opacity: 0 no debe transformarse en un fallo definitivo.");
  assert.ok(uiSmokeSource.includes('document.elementFromPoint(x, y)'));
  assert.ok(uiSmokeSource.includes('_PHYSICAL_CLICKED=true'));
  assert.match(uiSmokeSource, /UI_RESTART_PERSISTENCE_CASH_EXPENSE=true/);
  for (const marker of [
    "UI_CASH_EXPENSE_OPENING_BALANCE_RECONCILED=true",
    "UI_CASH_EXPENSE_FORM_RENDERED=true",
    "UI_CASH_EXPENSE_FORM_FIELDS_FILLED=true",
    "UI_CASH_EXPENSE_NUMBER_ASSIGNED=true",
    "UI_CASH_EXPENSE_DRAFT_NO_LEDGER_EFFECT=true",
    "UI_CASH_EXPENSE_GRID_ROW_RENDERED=true",
    "UI_CASH_EXPENSE_CLOSE_BLOCKED=true",
    "UI_CASH_EXPENSE_PAID_REDUCES_LEDGER=true",
    "UI_CASH_EXPENSE_NO_INCOMING_MIRROR=true",
    "UI_CASH_EXPENSE_RECONCILED=true",
    "UI_RESTART_PERSISTENCE_CASH_EXPENSE=true",
  ]) assert.ok(nativeSmokeSource.includes(marker), "Falta exigir la aceptación de gasto: " + marker);
});


test("el conteo físico conserva snapshots por denominación y nunca genera movimientos contables", () => {

  assert.ok(retailRolesSource.includes("rubrovaCanAccessCompany(User u, MasterData.Company c)"));
  assert.ok(retailRolesSource.includes("rubrovaCanAccessStore(User u, RubrovaRetailStore s)"));
  assert.ok(retailRolesSource.includes("rubrovaCanAccessPos(User u, Pos p)"));
  assert.ok(retailRolesSource.includes("rubrovaCanAccessSession(User u, Session s)"));
  assert.ok(retailRolesSource.includes("rubrovaCanReadSession(User u, Session s)"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCanReadSession(currentUser(), rubrovaCashCountSession(c))"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCanReadSession(currentUser(), s)"));
  assert.ok(retailRolesSource.includes("rubrovaCanApproveCashCount(User approver, User operator, Session s)"));
  assert.ok(retailRolesSource.includes("MasterData.legalEntity(rubrovaEmployeeForUser(u)) = c"));
  assert.ok(retailRolesSource.includes("rubrovaEmployeeSessionScopeRestricted("));
  assert.ok(retailRolesSource.includes("NOT rubrovaEmployeePosScopeRestricted("));
  assert.ok(retailRolesSource.includes("rubrovaIsOwner(u)"));
  assert.ok(retailRolesSource.includes("PROPERTIES(posScope) READONLY name, id, company, rubrovaStore"));
  assert.ok(!retailRolesSource.includes("PROPERTIES(posScope) READONLY namePos, id, company, rubrovaStore"));
  assert.ok(retailRolesSource.includes("Rubrova.rubrovaAppendAuditEvent("));
  const otherCompanySelectorIndex = nativeSalesFixtureSource.indexOf("rubrovaCITestOtherCompany() = GROUP MAX MasterData.Company c");
  const startupLoaderIndex = nativeSalesFixtureSource.indexOf("loadDefaultData () + {");
  assert.ok(otherCompanySelectorIndex >= 0 && otherCompanySelectorIndex < startupLoaderIndex,
    "El selector de empresa de contraste debe declararse antes del cargador de datos iniciales.");
  const sessionSelector = "rubrovaCITestSession() = GROUP MAX Retail.Session s";
  const sessionSelectorIndex = nativeSalesFixtureSource.indexOf(sessionSelector);
  assert.ok(sessionSelectorIndex >= 0 && sessionSelectorIndex < startupLoaderIndex,
    "El selector de sesión CI debe declararse antes de los cargadores y acciones que lo consumen.");
  assert.ok(!nativeSalesFixtureSource.slice(0, sessionSelectorIndex).includes("rubrovaCITestSession()"),
    "La fixture no debe usar el selector de sesión antes de declararlo.");
  assert.ok(nativeSalesFixtureSource.includes("NEW cashierCI = MasterData.Employee"));
  assert.ok(nativeSalesFixtureSource.includes("MasterData.legalEntity(cashierCI) <- MasterData.defaultCompany();"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaCITestGrantCashCountScopesApi"));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_SCOPED_AUTH_VERIFIED=true"));
  assert.ok(uiSmokeSource.includes("technicalAdminCannotAccessCompany"));

  assert.ok(retailCashReconciliationSource.includes("DATA MasterData.Company (RubrovaCashDenomination)"));
  assert.ok(retailCashReconciliationSource.includes("DATA MasterData.Company (RubrovaCashCount)"));
  assert.ok(retailCashReconciliationSource.includes("(MasterData.Company companyValue, Currency cur)"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashDenominationCompany(d) = companyValue"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountCompany(c) <- company(p);"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashDenominationCompany(d) = rubrovaCashCountCompany(c)"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCanManageCompanyScope(currentUser(), rubrovaCashDenominationCompany(d))"));
  assert.ok(retailCashReconciliationSource.includes("CASH_DENOMINATION_CONFIG_CHANGED"));
  assert.ok(retailCashReconciliationSource.includes("STRING[30](PREV(rubrovaCashDenominationValue(d)))"));
  assert.ok(retailCashReconciliationSource.includes("STRING[20](PREV(rubrovaCashDenominationVersion(d)))"));
  assert.ok(retailCashReconciliationSource.includes("'Cambio de denominación. Anterior: '"));
  assert.ok(retailCashReconciliationSource.includes("+ '. Nuevo: ' + rubrovaCashDenominationCode(d)"));
  assert.ok(retailCashReconciliationSource.includes(
    "STRING[20](rubrovaCashDenominationVersion(d))"
  ));
  assert.ok(retailCashReconciliationSource.includes(
    "NULL, NULL, NULL, NULL, NULL,\n        MasterData.id(rubrovaCashDenominationCompany(d))"
  ), "Los snapshots TEXT se dejan NULL y el antes/después tipado se conserva en summary para usar la firma nativa completa.");
  assert.ok(!retailCashReconciliationSource.includes("CONCAT ' ', PREV(rubrovaCashDenominationCode(d))"));
  assert.ok(retailCashReconciliationSource.includes("Ya existe esa versión de denominación"));
  assert.ok(retailCashReconciliationSource.includes("La denominación ya participa en conteos históricos"));
  assert.ok(retailCashReconciliationSource.includes(
    "CHANGED(rubrovaCashDenominationCompany(d)) OR\n    CHANGED(rubrovaCashDenominationCurrency(d)) OR\n    CHANGED(rubrovaCashDenominationCode(d))"
  ));
  assert.ok(retailCashReconciliationSource.includes(
    "AND rubrovaCashDenominationActiveCodeCount(d) > 1"
  ));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountLineValue(l) <- rubrovaCashDenominationValue(d);"));
  assert.ok(!retailCashReconciliationSource.includes("Invoicing.Currency"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaTestSeedCashDenominationsApi"));
  assert.ok(nativeSalesFixtureSource.includes("otherCompanyDenominationCount ="));
  assert.ok(uiSmokeSource.includes("UI_CASH_DENOMINATION_COMPANY_SCOPE_VERIFIED=true"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountLedgerSnapshot"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountActiveDraft 'Borrador activo del turno' = DATA RubrovaCashCount (Session);"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountActiveDraft(openedSession(p)) <- c;"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountActiveDraft(rubrovaCashCountSession(c)) <- NULL;"));
  assert.ok(retailCashReconciliationSource.includes("CONSTRAINT CHANGED(rubrovaCashCountActiveDraft(Session s))"));
  assert.ok(nativeSalesFixtureSource.includes("activeDraftLockFound = CASE WHEN Retail.rubrovaCashCountActiveDraft"));
  assert.ok(uiSmokeSource.includes('"activeDraftLockFound": 0'));
  assert.ok(nativeRetailFixtureSource.includes("rubrovaCICashDenomination100()"));
  assert.ok(nativeRetailFixtureSource.includes("rubrovaCICashDenomination50()"));
  assert.ok(nativeRetailFixtureSource.includes("rubrovaCICashDenomination20()"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaSetCITestCashCountLinesApi"));
  assert.ok(retailCashReconciliationSource.includes(
    "CONSTRAINT CHANGED(rubrovaCashCountStatus(RubrovaCashCount c))\n    AND rubrovaCashCountStatus(c) = 'DRAFT'\n    AND rubrovaPendingCashCountCount(rubrovaCashCountSession(c)) > 1"
  ), "Una constraint del servidor debe impedir más de un borrador activo por turno.");
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_CONCURRENT_CREATE_REQUESTS_DISPATCHED=true"));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_CONCURRENT_CREATE_SINGLE_DRAFT=true"));
  assert.ok(uiSmokeSource.includes("concurrent_cashier_context"));
  assert.ok(uiSmokeSource.includes("pendingCashCountCount"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaTestCashCountAuthorizationApi"));
  for (const roleField of [
    "sellerFound", "ownerFound", "warehouseFound", "kitchenFound", "accountantFound", "auditorFound",
    "managerCanRequest", "ownerCanRequest", "businessAdministratorCannotRequest", "technicalAdminCannotRequest",
    "managerCanApproveDifferentOperator", "managerCannotApproveSelf",
    "ownerCanApproveDifferentOperator", "ownerCannotApproveSelf",
    "technicalAdminCannotApprove", "businessAdministratorCannotApprove"
  ]) {
    assert.ok(nativeSalesFixtureSource.includes(roleField + " ="), `Falta la matriz de fixture para ${roleField}.`);
    assert.ok(uiSmokeSource.includes("\"" + roleField + "\""), `El smoke no verifica ${roleField}.`);
  }
  assert.ok(retailRolesSource.includes("rubrovaCanApproveCashCount(User u) ="));
  assert.ok(retailRolesSource.includes("rubrovaIsManager(u) OR rubrovaIsOwner(u)"));
  assert.ok(retailRolesSource.includes("rubrovaCanApproveCashCount(User approver, User operator) ="));
  const roleAssignmentsStart = nativeSalesFixtureSource.indexOf(
    `onFinallyStarted() + {
    Retail.rubrovaRoleMembershipSeedMode() <- TRUE;
    in(rubrovaCITestCashier(), userRoleSID('rubrova_cajero')) <- TRUE;`
  );
  assert.ok(
    roleAssignmentsStart > nativeSalesFixtureSource.indexOf("loadDefaultData () + {"),
    "Las membresías CI deben asignarse después de crear UserRole, no durante loadDefaultData."
  );
  for (const [user, roleSid] of [
    ["rubrovaCITestCashier", "rubrova_cajero"],
    ["rubrovaCITestSeller", "rubrova_vendedor"],
    ["rubrovaCITestCashManager", "rubrova_gerente"],
    ["rubrovaCITestSupervisor", "rubrova_encargado"],
    ["rubrovaCITestBusinessAdministrator", "rubrova_administrador"],
    ["rubrovaCITestOwner", "rubrova_propietario"],
    ["rubrovaCITestWarehouse", "rubrova_deposito"],
    ["rubrovaCITestKitchen", "rubrova_cocina"],
    ["rubrovaCITestAccountant", "rubrova_contador"],
    ["rubrovaCITestAuditor", "rubrova_auditor"],
  ]) {
    assert.ok(
      nativeSalesFixtureSource.includes(`in(${user}(), userRoleSID('${roleSid}')) <- TRUE;`),
      `Falta asignar la membresía nativa de ${roleSid}.`
    );
  }
  assert.ok(retailCashReconciliationSource.includes("NOT rubrovaCanApproveCashCount(currentUser(), rubrovaCashCountOperator(c), rubrovaCashCountSession(c))"));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_TECHNICAL_ADMIN_REJECTED=true"));
  assert.ok(uiSmokeSource.includes("rubrova-ci-cash-manager"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaTestCashCountStateApi"));
  const cashCountStateApiStart = nativeSalesFixtureSource.indexOf("rubrovaTestCashCountStateApi () {");
  const cashCountStateApiEnd = nativeSalesFixtureSource.indexOf("} @@api;", cashCountStateApiStart);
  assert.ok(cashCountStateApiStart >= 0 && cashCountStateApiEnd > cashCountStateApiStart,
    "La fixture debe declarar el endpoint de lectura del conteo físico.");
  const cashCountStateApi = nativeSalesFixtureSource.slice(cashCountStateApiStart, cashCountStateApiEnd);
  assert.ok(cashCountStateApi.includes(
    "uncountedLineCount = Retail.rubrovaCashCountUncountedLineCount(rubrovaCITestCashCount())"
  ), "La lectura del conteo debe distinguir denominaciones NULL de cero explícito.");
  assert.ok(nativeSalesFixtureSource.includes(
    "AND Retail.rubrovaCashCountReason(c) = 'Diferencia de prueba CI'"
  ), "La persistencia del primer conteo debe usar una identidad estable, no el último confirmado.");
  const staleCashCountApiStart = nativeSalesFixtureSource.indexOf("rubrovaTestStaleCashCountStateApi () {");
  const staleCashCountApiEnd = nativeSalesFixtureSource.indexOf("} @@api;", staleCashCountApiStart);
  assert.ok(staleCashCountApiStart >= 0 && staleCashCountApiEnd > staleCashCountApiStart,
    "La fixture debe exponer la lectura persistida del conteo STALE por separado.");
  const staleCashCountApi = nativeSalesFixtureSource.slice(staleCashCountApiStart, staleCashCountApiEnd);
  assert.ok(nativeSalesFixtureSource.includes(
    "AND Retail.rubrovaCashCountStatus(c) = 'STALE'"
  ), "La referencia STALE debe seleccionar el conteo desactualizado y no cualquier conteo del turno.");
  assert.ok(uiSmokeSource.includes('base + "rubrovaTestStaleCashCountStateApi", "cash_count_stale"'),
    "El smoke de reinicio debe consultar el endpoint exclusivo del conteo STALE.");
  assert.ok(nativeSalesFixtureSource.includes("Retail.rubrovaMarkCashControlCountReviewed(rubrovaCITestCashCount())"));
  assert.ok(nativeSalesFixtureSource.includes("Rubrova.eventCode(e) = 'CASH_COUNT_REVIEW_DENIED'"));
  assert.ok(nativeSalesFixtureSource.includes("deniedReviewAuditCount = rubrovaCITechnicalAdminReviewDeniedEventCount()"));
  assert.ok(nativeSalesFixtureSource.includes("operatorName = Retail.rubrovaCashCountOperatorName(rubrovaCITestCashCount())"));
  assert.ok(nativeSalesFixtureSource.includes("operatorIsReviewer = CASE WHEN Retail.rubrovaCashCountOperator(rubrovaCITestCashCount()) = Retail.rubrovaCashCountReviewedBy(rubrovaCITestCashCount())"));
  assert.ok(uiSmokeSource.includes('"activeDraftLockFound", "review persisted")'));
  assert.ok(nativeSalesFixtureSource.includes("fixturePosName = Retail.namePos(rubrovaCITestSession())"));
  assert.ok(nativeSalesFixtureSource.includes("openedPosName = Retail.namePos(Retail.openedSession(Retail.pos('rubrova-ci')))"));
  assert.ok(uiSmokeSource.includes("def open_cash_count_test_pos_context("));
  assert.ok(uiSmokeSource.includes("expect_open_session: bool = True"));
  assert.ok(uiSmokeSource.includes("if expect_open_session:"));
  assert.ok(uiSmokeSource.includes('owner_username = "rubrova-ci-owner"'));
  assert.ok(uiSmokeSource.includes("owner_username = os.environ.get("));
  assert.ok(uiSmokeSource.includes('print(f"UI_POS_SESSION_OPERATOR={owner_username}")'));
  assert.ok(uiSmokeSource.includes("RUBROVA_UI_DEMO_OWNER_PASSWORD"));
  assert.ok(uiSmokeSource.includes("UI_POS_SESSION_SELECTION_API=skipped_single_register_demo"));
  const demoSessionStart = uiSmokeSource.indexOf("wait_for_session_open(page, timeout_seconds=45)");
  const demoSessionElse = uiSmokeSource.indexOf("                else:", demoSessionStart);
  const demoSessionApi = uiSmokeSource.indexOf("rubrovaTestPosSessionSelectionApi", demoSessionStart);
  assert.ok(demoSessionStart >= 0 && demoSessionElse > demoSessionStart && demoSessionApi > demoSessionElse,
    "La demo omite el endpoint CI; la validación API queda en la rama CI.");
  assert.ok(uiSmokeSource.includes("UI_POS_SESSION_OPENED_BY_BUSINESS_OWNER=true"));
  assert.ok(uiSmokeSource.includes("admin_context=admin_context"));
  assert.ok(uiSmokeSource.includes('"rubrovaTestTechnicalAdminCashCountReviewApi"'));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_TECHNICAL_ADMIN_SERVER_ACTION_DENIED=true"));
  assert.doesNotMatch(uiSmokeSource, /select_cash_count_header_on_pos\(\s*admin_page/);
  assert.ok(uiSmokeSource.includes("A real business owner identity for POS/session/sales operations") || uiSmokeSource.includes("real business"));
  assert.ok(uiSmokeSource.includes("fixture_state = fetch_sales_fixture_payload("));
    assert.match(uiSmokeSource, /fetch_sales_fixture_payload\(\s*parent_context,\s*url,\s*"rubrovaTestCashCountStateApi"/);
  assert.ok(uiSmokeSource.includes('visible_snapshot(page, "UI_RETAIL_NAVIGATION")'));
  assert.ok(uiSmokeSource.includes('fixture_state.get("fixturePosName") == pos_register_name'));
  assert.ok(uiSmokeSource.includes('fixture_state.get("openedPosName") == pos_register_name'));
  assert.ok(uiSmokeSource.includes('fixture_state.get("sessionStatus") == "OPEN"'));
  assert.ok(uiSmokeSource.includes('fixture_state.get("fixtureSessionNumber") or ""'));
  assert.ok(uiSmokeSource.includes('"openedSessionMatchesFixture"'));
  assert.ok(uiSmokeSource.includes("session_body = wait_until_pos_session_ready("));
  assert.ok(uiSmokeSource.includes("normalized_register not in normalized_body"));
  assert.ok(uiSmokeSource.includes("fixture_session_number.casefold() not in normalized_body.casefold()"));
  assert.ok(uiSmokeSource.includes('f"{label}_POS_REGISTER_ALREADY_SELECTED_BY_SESSION=true"'));
  assert.ok(uiSmokeSource.includes("radio_selector_found"));
  assert.ok(uiSmokeSource.includes("text_inputs = {"));
  assert.ok(uiSmokeSource.includes('input[type="text"], input[type="search"], input:not([type])'));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaCashCountLineQuantity(l) <- 2"));
  assert.ok(uiSmokeSource.includes("def verify_cash_count_workflow("));
  assert.ok(uiSmokeSource.includes("def cash_count_grid_property_cell("));
  assert.ok(uiSmokeSource.includes('grid_properties = ('));
  assert.ok(uiSmokeSource.includes('"rubrovaCashCountReviewed"'));
  assert.ok(uiSmokeSource.includes('"rubrovaCashCountReason"'));
  assert.ok(uiSmokeSource.includes("data-grid-column-row-pref-cell"));
  assert.ok(uiSmokeSource.includes("if row_cells.count() != len(grid_properties):"));
  assert.ok(uiSmokeSource.includes("cell = row_cells.nth(property_index)"));
  assert.ok(uiSmokeSource.includes("each rendered with colspan=2"));
  assert.doesNotMatch(uiSmokeSource, /dom_column_index/);
  assert.ok(uiSmokeSource.includes('input[type="checkbox"]'));
  assert.doesNotMatch(uiSmokeSource, /cash_count_grid_column_cell\(/);
  assert.ok(uiSmokeSource.includes("tr.data-grid-column-row"));
  assert.ok(uiSmokeSource.includes("def wait_for_cash_count_state("));
  assert.ok(uiSmokeSource.includes('page, "rubrovaCashCountReviewed", "UI_CASH_COUNT_REVIEWED_COLUMN"'));
  assert.ok(uiSmokeSource.includes('page, "rubrovaCashCountReason", "UI_CASH_COUNT_REASON_AFTER_NATIVE_ACTION"'));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_REVIEWED_PERSISTED=true"));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_REASON_PERSISTED=true"));
  assert.doesNotMatch(uiSmokeSource, /lsfusion_property_editor\(page, "rubrovaCashCountReviewed\(rcc\)"\)/);
  assert.doesNotMatch(uiSmokeSource, /lsfusion_property_editor\(page, "rubrovaCashCountReason\(rcc\)"\)/);
  assert.ok(uiSmokeSource.includes("def verify_cash_count_persistence("));
  assert.ok(uiSmokeSource.includes("creation_deadline = time.monotonic() + 10.0"));
  assert.ok(uiSmokeSource.includes("log_payload=False"));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_CREATE_POLL_ATTEMPTS="));
  assert.ok(uiSmokeSource.includes("page.wait_for_timeout(min(250, max(1, int(remaining * 1000))))"));
  assert.ok(nativeSmokeSource.includes("UI_CASH_COUNT_RECONCILED=true"));
  assert.ok(nativeSmokeSource.includes("UI_RESTART_PERSISTENCE_CASH_COUNT=true"));
  assert.ok(retailCashReconciliationSource.includes("(OVERRIDE Invoicing.balance(cashAccount(p)), 0.0)"));
  assert.ok(retailCashReconciliationSource.includes("(OVERRIDE Invoicing.balance(rubrovaCashCountAccount(c)), 0.0)"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountReviewed(c) <- NULL"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountLineValue"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountLineVersion"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountDifference"));
  assert.ok(retailCashReconciliationSource.includes("STRING[120](c)"),
    "La auditoría identifica conteos mediante la conversión del objeto, no una propiedad id inexistente.");
  assert.ok(!retailCashReconciliationSource.includes("id(c)"),
    "RubrovaCashCount no declara un atributo id y no debe resolver id[Retail.RubrovaCashCount].");
  assert.ok(retailCashReconciliationSource.includes("MOVE PROPERTY(rubrovaNewCashControlCount(p))"));
  assert.ok(retailCashReconciliationSource.includes("MOVE BOX(rcc)"));
  assert.ok(retailCashReconciliationSource.includes("MOVE BOX(rccl)"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountDifference, rubrovaCashCountReviewed"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaMarkCashControlCountReviewed"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountReviewed(c) <- TRUE;"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountReviewedAt(c) <- currentDateTime();"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountReviewedBy(c) <- currentUser();"));
  assert.ok(retailCashReconciliationSource.includes("PROPERTIES(rcc) rubrovaMarkCashControlCountReviewed DRAW rcc TOOLBAR"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaSetCashControlCountReason '{rubrova.cash_count.set_reason}' (RubrovaCashCount c)"));
  assert.ok(retailCashReconciliationSource.includes("FORM rubrovaCashCountReasonInput '{rubrova.cash_count.reason_input}'"));
  assert.ok(retailCashReconciliationSource.includes("OBJECTS motivo = ISTRING[300] PANEL"));
  assert.ok(retailCashReconciliationSource.includes("PROPERTIES(motivo) VALUE"));
  assert.ok(retailCashReconciliationSource.includes("DIALOG rubrovaCashCountReasonInput OBJECTS motivo INPUT DO {"));
  assert.doesNotMatch(retailCashReconciliationSource, /INPUT motivo = ISTRING\[300\] DO/);
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountReason(c) <- motivo;"));
  assert.ok(retailCashReconciliationSource.includes(
    "CONSTRAINT CHANGED(rubrovaCashCountReason(RubrovaCashCount c))\n    AND NOT rubrovaCashCountReviewed(c)"
  ));
  assert.ok(retailCashReconciliationSource.includes("APPLY SERIALIZABLE;"));
  assert.ok(retailCashReconciliationSource.includes("MESSAGE 'Motivo de la diferencia guardado';"));
  assert.ok(retailCashReconciliationSource.includes("PROPERTIES(rcc) READONLY rubrovaCashCountReason"));
  assert.ok(retailCashReconciliationSource.includes("PROPERTIES(rcc) rubrovaSetCashControlCountReason DRAW rcc TOOLBAR"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountReviewedAt,"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountReviewedByNameSnapshot"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountReviewedByNameSnapshot(c) <- IF name(currentUser()) THEN name(currentUser()) ELSE currentUserLogin();"));
  assert.ok(retailCashReconciliationSource.includes("ELSE name(rubrovaCashCountReviewedBy(c));"));
  assert.doesNotMatch(retailCashReconciliationSource, /changeOnSingleClick/);
  assert.ok(uiSmokeSource.includes('"rubrovaMarkCashControlCountReviewed(rcc)"'));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_REVIEWED_ACTION_CLICKED=true"));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_REVIEWED_UI_STATE=true"));
  assert.ok(uiSmokeSource.includes('"reviewedAtFound"'));
  assert.ok(uiSmokeSource.includes('"reviewedByFound"'));
  assert.ok(uiSmokeSource.includes('reviewed_after.get("reviewedByName")'));
  assert.ok(uiSmokeSource.includes('click_lsfusion_property_action(\n        page, "rubrovaSetCashControlCountReason(rcc)", "Registrar motivo de diferencia"'));
  assert.ok(uiSmokeSource.includes('dialog_title="Motivo de la diferencia"'));
  assert.ok(uiSmokeSource.includes('def lsfusion_property_editor('));
  assert.ok(uiSmokeSource.includes('UI_LSFUSION_DIALOG_EDITOR_FALLBACK=true'));
  assert.ok(uiSmokeSource.includes('UI_LSFUSION_DIALOG_EDITOR_DIAGNOSTIC='));
  assert.ok(uiSmokeSource.includes('getEditors(ancestor)'));
  assert.ok(uiSmokeSource.includes('click_lsfusion_property_action(page, "formOk()", "Guardar motivo de diferencia")'));
  assert.ok(uiSmokeSource.includes("is_focusable_native_action"));
  assert.ok(uiSmokeSource.includes('tag_name in {"div", "span"}'));
  assert.ok(uiSmokeSource.includes('str(container.get_attribute("tabindex") or "") == "0"'));
  assert.ok(uiSmokeSource.includes('"btn" in class_tokens or container.get_attribute("role") == "button"'));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_REASON_DIALOG_VALUE_INPUT="));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_REASON_DIALOG_CLOSED=true"));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_REASON_RENDERED_AFTER_SAVE="));
  assert.ok(uiSmokeSource.includes("reason_input.press_sequentially(reason_value, delay=75)"),
    "El editor built-in del DIALOG debe recibir eventos de teclado, no sólo un cambio DOM.");
  assert.ok(uiSmokeSource.includes('reason_input.press("Tab")'),
    "El editor del DIALOG debe perder foco antes de que formOk() devuelva el valor.");
  assert.doesNotMatch(uiSmokeSource, /reviewed_checkbox\.check\(/);
  assert.doesNotMatch(uiSmokeSource, /reviewed_cell\.click\(/);
  assert.ok(nativeSalesFixtureSource.includes("reviewedAtFound = CASE WHEN Retail.rubrovaCashCountReviewedAt"));
  assert.ok(nativeSalesFixtureSource.includes("reviewedByFound = CASE WHEN Retail.rubrovaCashCountReviewedBy"));
  assert.ok(bundle.includes("rubrova.cash_count.reviewed=Revisado"));
  assert.ok(bundle.includes("rubrova.cash_count.mark_reviewed=Marcar como revisado"));
  assert.ok(bundle.includes("rubrova.cash_count.set_reason=Registrar motivo de diferencia"));
  assert.ok(retailCashReconciliationSource.includes(
    "rubrovaCashCountLinesEditable 'Cantidades editables' (RubrovaCashCount c) =\n    rubrovaCashCountStatus(c) = 'DRAFT'\n    AND NOT rubrovaCashCountReviewed(c);"
  ));
  assert.ok(retailCashReconciliationSource.includes(
    "CONSTRAINT CHANGED(rubrovaCashCountLineQuantity(RubrovaCashCountLine l))"
  ));
  assert.ok(retailCashReconciliationSource.includes(
    "AND NOT rubrovaCashCountLinesEditable(rubrovaCashCountLineCount(l))"
  ), "CHANGED debe bloquear tanto cambios valor→valor como borrados a NULL.");
  assert.ok(retailCashReconciliationSource.includes("CONSTRAINT CHANGED(rubrovaCashCountReason(RubrovaCashCount c))"));
  assert.ok(retailCashReconciliationSource.includes("CONSTRAINT CHANGED(rubrovaCashCountReviewed(RubrovaCashCount c))"));
  assert.ok(retailCashReconciliationSource.includes(
    "PROPERTIES(rccl) rubrovaCashCountLineQuantity\n        DISABLEIF NOT rubrovaCashCountLinesEditable(rcc)"
  ));
  assert.ok(retailCashReconciliationSource.includes(
    "PROPERTIES(rcc) READONLY rubrovaCashCountReason"
  ), "El motivo debe conservar su acción nativa de captura después de revisar.");
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_REVIEWED_QUANTITIES_READONLY="));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_REVIEWED_QUANTITIES_LOCKED=true"));
  assert.ok(uiSmokeSource.includes("quantity_cell = cells.nth(5)"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaAttemptReviewedCashCountQuantityMutationApi"));
  assert.ok(nativeSalesFixtureSource.includes("Retail.rubrovaCashCountLineQuantity(l) <- 99;"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaAttemptReviewedCashCountQuantityDropApi"));
  assert.ok(nativeSalesFixtureSource.includes("Retail.rubrovaCashCountLineQuantity(l) <- NULL;"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaCICashCountQuantityMutationApplyMessage() <- applyMessage();"));
  assert.ok(uiSmokeSource.includes("rubrovaAttemptReviewedCashCountQuantityMutationApi"));
  assert.ok(uiSmokeSource.includes("rubrovaAttemptReviewedCashCountQuantityDropApi"));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_SERVER_QUANTITY_MUTATION_REJECTED=true"));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_SERVER_QUANTITY_DROP_REJECTED=true"));
  assert.ok(uiSmokeSource.includes('payload.get("applyMessage")'));
  assert.ok(uiSmokeSource.includes("Un conteo revisado o finalizado no se puede modificar"));
  assert.ok(uiSmokeSource.includes("active_editors.count() != 0"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountStatus(c) <- 'STALE'"));
  assert.ok(retailCashReconciliationSource.includes("APPLY SERIALIZABLE"));
  assert.ok(retailCashReconciliationSource.includes("currentUser()"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountReviewedAt(c) <- currentDateTime();"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountReviewedBy(c) <- currentUser();"));
  assert.ok(retailCashReconciliationSource.includes("Invoicing.balance(cashAccount(p))"));
  assert.ok(!retailCashReconciliationSource.includes("CONSTRAINT rubrovaPendingCashCountCount"));
  assert.ok(retailCashReconciliationSource.includes("NEWSESSION {\n            IF rubrovaCashCountActiveDraft(openedSession(p))\n                OR rubrovaPendingCashCountCount(openedSession(p)) > 0 THEN"));
  assert.ok(retailCashReconciliationSource.includes("APPLY SERIALIZABLE"));
  assert.ok(
    retailCashReconciliationSource.includes(
      "rubrovaCashCountLineSort(l) <- rubrovaCashDenominationSort(d);\n                        }\n                    }\n                }\n                APPLY SERIALIZABLE;\n                IF canceled() THEN RETURN;"
    ),
    "Después de crear el encabezado y todas las líneas, se cierra NEW, se aplica SERIALIZABLE y se abandona la acción si se cancela."
  );
  assert.ok(uiSmokeSource.includes('visible_snapshot(page, "UI_CASH_COUNT_CREATE_FAILED")'));
  for (const code of ["100", "50", "20"]) {
    const key = `rubrova-ci-company-cash-${code}`;
    assert.ok(nativeRetailFixtureSource.includes("rubrovaCashDenominationKey(d) = '" + key + "'"));
    assert.ok(nativeSalesFixtureSource.includes("Retail.rubrovaCashCountLineKey(l) = '" + key + "'"));
  }
  assert.doesNotMatch(nativeSalesFixtureSource, /rubrova-ci-cash-(?:100|50|20)/);
  assert.ok(nativeSalesFixtureSource.includes("lineSetupCompleted = CASE WHEN rubrovaCICashCountLineSetupCompleted() THEN 1 ELSE 0"));
  assert.ok(nativeSalesFixtureSource.includes("lineSetupApplyMessage = rubrovaCICashCountLineSetupApplyMessage()"));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_LINE_SETUP_APPLIED=true"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaCITestCashCountGlobalCount()"));
  assert.ok(nativeSalesFixtureSource.includes("AND Retail.rubrovaCashCountCreatedAt(c)"));
  assert.ok(nativeSalesFixtureSource.includes("AND Retail.rubrovaCashCountLineCount(l)"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaCashCountPos(c) = Retail.pos('rubrova-ci')"));
  assert.ok(nativeSalesFixtureSource.includes("openedSessionMatchesFixture"));
  assert.ok(uiSmokeSource.includes("baseline_counts = {"));
  assert.ok(uiSmokeSource.includes('"cashCountByPosCount": 0'));
  assert.ok(uiSmokeSource.includes('baseline_counts["allCashCountLineCount"] + 3'));
  assert.doesNotMatch(uiSmokeSource, /"allCashCountCount": 0/);
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_PRECONDITIONS=passed"));
  assert.ok(uiSmokeSource.includes('"ticketBalanceAtSale": 0'));
  assert.ok(uiSmokeSource.includes("if raw_value is None:"));
  assert.ok(retailCashReconciliationSource.includes("rubrovaCashCountLineQuantity(RubrovaCashCountLine l) < 0"));
  assert.doesNotMatch(retailCashReconciliationSource, /Invoicing\.(IncomingPayment|OutgoingPayment)|Invoicing\.done\(/);
  assert.ok(moduleSource.includes("RubrovaRetailCashReconciliation"));
  assert.ok(lock.extension.modules.some(item => item.name === "RubrovaRetailCashReconciliation"));
  assert.ok(cashCountPassportSource.includes("No es aún el arqueo de apertura/cierre"));
  assert.ok(runtimeSmokeSource.includes("RubrovaRetailCashReconciliation.lsf"));
  assert.ok(nativePreviewSource.includes("RubrovaRetailCashReconciliation.lsf"));
  assert.ok(deploySmokeSource.includes("RubrovaRetailCashReconciliation.lsf"));
});

test("el guard acumulado es visible para el POS sin crear un ciclo con MyCompany", () => {
  assert.match(retailReturnsSource, /^REQUIRE CreditNote, OutgoingPaymentDebt;/m);
  assert.equal((retailReturnsSource.match(/^NAMESPACE /gm) || []).length, 1,
    "Cada módulo LSF debe declarar un único NAMESPACE.");
  assert.ok(!retailReturnsSource.split("\n")[1].split("//")[0].includes("MyCompany"));
  assert.match(retailRefundLimitsSource, /^REQUIRE CreditNote, SessionPayment, IncomingPaymentDebt, RubrovaRetailReturns;/m);
  assert.equal((retailRefundLimitsSource.match(/^NAMESPACE /gm) || []).length, 1,
    "Cada módulo LSF debe declarar un único NAMESPACE.");
  assert.ok(!retailRefundLimitsSource.split("\n")[1].split("//")[0].includes("MyCompany"));
  assert.match(moduleSource, /^REQUIRE MyCompany, RubrovaRetailRefundLimits, RubrovaRetailCashExpenses, RubrovaRetailCashReconciliation;$/m);
  assert.match(moduleSource, /PROPERTY\(rubrovaOriginalPaidForReturn\(b, pm\)\)/);
  assert.match(moduleSource, /PROPERTY\(rubrovaRefundRemaining\(b, pm\)\)/);
  assert.doesNotMatch(moduleSource, /invoicePaid\s*\(b,\s*pm\)/);
  assert.match(sourcePatch, /RETURN_PAYMENT_REQUIRE_BEFORE = "REQUIRE PosDashboardReturn, PosDashboardPayment, CreditNote, OutgoingPaymentDone;"/);
  assert.match(sourcePatch, /RETURN_PAYMENT_REQUIRE_AFTER = "REQUIRE PosDashboardReturn, PosDashboardPayment, CreditNote, OutgoingPaymentDone, RubrovaRetailRefundLimits;"/);
  assert.ok(sourcePatch.includes("source = source.replace(RETURN_PAYMENT_REQUIRE_BEFORE, RETURN_PAYMENT_REQUIRE_AFTER, 1)"));
  assert.ok(returnPaymentSource.includes("REQUIRE PosDashboardReturn, PosDashboardPayment, CreditNote, OutgoingPaymentDone, RubrovaRetailRefundLimits;"));
});


test("la extensión superior requiere MyCompany sin copiar sus módulos", () => {
  assert.match(entrypointSource, /^MODULE RubrovaCustom;/m);
  assert.match(entrypointSource, /^REQUIRE MyCompany, RubrovaPOSLocalization, RubrovaIntegrationResilience, RubrovaPaymentTerminals, RubrovaReplenishmentExport, RubrovaRetailReturns, RubrovaRetailRefundLimits, RubrovaAuditTrail, RubrovaCustomerTicket, RubrovaRetailRoles, RubrovaRetailDocumentLocks;$/m);
  assert.match(moduleSource, /^MODULE RubrovaPOSLocalization;/m);
  assert.match(moduleSource, /^REQUIRE MyCompany, RubrovaRetailRefundLimits, RubrovaRetailCashExpenses, RubrovaRetailCashReconciliation;/m);
  assert.match(resilienceSource, /^MODULE RubrovaIntegrationResilience;/m);
  assert.match(resilienceSource, /^REQUIRE MyCompany;/m);
  assert.match(resilienceSource, /timeoutHttp\(\) <- timeoutMilliseconds/);
  assert.match(resilienceSource, /HEADERSTO responseHeaders/);
  assert.match(resilienceSource, /responseHeaders\(STRING\[100\] headerName\)/, "HEADERSTO debe consultar el nombre del encabezado con la clase STRING[100], no con la clase del valor TEXT.");
  assert.match(resilienceSource, /GROUP MAX responseHeaders\(STRING\[100\] headerName\)/);
  assert.match(resilienceSource, /retryAfterHeader 'Reintentar después de' = DATA ISTRING\[100\] \(IntegrationIncident\)/);
  assert.match(resilienceSource, /retryAfterHeader\(incident\) <- retryAfterHeaderValue/);
  assert.match(resilienceSource, /timeoutMilliseconds > 30000/);
  assert.match(resilienceSource, /NEWSESSION/);
  assert.match(resilienceSource, /rubrovaRecordIntegrationIncident/);
  assert.match(resilienceSource, /logToFile\('rubrova-integration-emergency'/);
  assert.match(resilienceSource, /resolveIntegrationIncident/);
  assert.match(resilienceSource, /rubrovaHttpGet/);
  assert.ok(resilienceSource.indexOf("rubrovaHandleHttpStatusFailure 'Clasificar error HTTP externo'") < resilienceSource.indexOf("rubrovaHttpGet 'Consultar servicio externo (GET)'"), "El clasificador HTTP debe declararse antes de su primera llamada en lsFusion.");
  assert.match(resilienceSource, /EXTERNAL HTTP GET url/);
  assert.match(resilienceSource, /TIMEOUT_OR_NETWORK/);
  assert.match(resilienceSource, /rubrovaHandleHttpStatusFailure/);
  assert.match(resilienceSource, /RATE_LIMITED/);
  assert.match(resilienceSource, /REMOTE_5XX/);
  assert.match(resilienceSource, /REMOTE_TRANSIENT/);
  assert.match(resilienceSource, /rubrovaHttpCanRetry = DATA LOCAL BOOLEAN/);
  assert.match(resilienceSource, /rubrovaHttpCanRetry\(\) <- responseStatus = 408/);
  assert.match(resilienceSource, /responseStatus = 408 OR responseStatus = 425/);
  assert.match(resilienceSource, /rubrovaShowIntegrationFailure/);
  assert.match(resilienceSource, /REMOTE_HTTP_ERROR/);
  assert.match(resilienceSource, /rubrovaHttpSucceeded\(\) <- TRUE/);
  assert.doesNotMatch(resilienceSource, /technicalDetail\(incident\) <- messageCaughtException/);
  assert.match(resilienceSource, /safeToRetry/);
  assert.match(resilienceSource, /technicalDetail/);
  assert.match(resilienceSource, /DO NOT STORE|No almacenar tokens/i);
  assert.equal(lock.extension.topModule, "RubrovaCustom");
  assert.match(moduleSource, /^NAMESPACE Retail;/m);
  assert.match(moduleSource, /DESIGN posDashboard/);
  assert.ok(moduleSource.includes("PROPERTY(index(l)) { caption = '{rubrova.pos.line_short}'; charWidth = 3; }"));
  assert.ok(moduleSource.includes("PROPERTY(quantity(l)) { caption = '{rubrova.pos.quantity_short}'; charWidth = 7; }"));
  assert.ok(moduleSource.includes("PROPERTY(discount(l)) { caption = '{rubrova.pos.discount_percent_short}'; charWidth = 7; }"));
  assert.ok(moduleSource.includes("PROPERTY(discountPrice(l)) { caption = '{rubrova.pos.discount_price_short}'; charWidth = 10; }"));
  assert.ok(moduleSource.includes("PROPERTY(available(i, it)) { caption = '{rubrova.pos.available_short}'; charWidth = 8; }"));
  assert.ok(moduleSource.includes("PROPERTY(quantity(i, it)) { caption = '{rubrova.pos.quantity_short}'; charWidth = 7; }"));
  assert.match(moduleSource, /DESIGN posPayment/);
  assert.ok(nativeSalesFixtureSource.includes("Invoicing.currency(Invoicing.invoiceType('retail')) <- MasterData.defaultCurrency()"));
  assert.match(moduleSource, /Sales[.]currency\(Sales[.]priceType\('retail'\)\) <- defaultCurrency\(\)/);
  assert.match(moduleSource, /Invoicing[.]checkReturnedQuantity\(Invoicing[.]invoiceType\('retail'\)\) <- TRUE/);
  assert.match(nativeSalesFixtureSource, /rubrovaReturnSafetyApi/);
  assert.match(nativeSalesFixtureSource, /retailReturnQuantityGuardEnabled = Invoicing[.]checkReturnedQuantity/);
  assert.match(uiSmokeSource, /verify_return_quantity_guard\(context, url\)/);
  assert.match(uiSmokeSource, /UI_RETURN_QUANTITY_GUARD_ENABLED=true/);
  assert.match(nativeSmokeSource, /UI_RETURN_QUANTITY_GUARD_ENABLED=true/);
  assert.match(moduleSource, /name\(cashPaymentMethod\(\)\) <- 'Efectivo'/);
  assert.match(moduleSource, /name\(paymentMethod\('card'\)\) <- 'Tarjeta'/);
  assert.match(moduleSource, /DESIGN posPaymentReturn/);
  assert.match(moduleSource, /PROPERTY\(rubrovaOriginalPaidForReturn\(b, pm\)\)/);
  assert.match(moduleSource, /PROPERTY\(rubrovaRefundRemaining\(b, pm\)\)/);
  assert.doesNotMatch(moduleSource, /invoicePaid\s*\(b,\s*pm\)/);
  assert.match(moduleSource, /PROPERTY\(overFormOk\)/);
  assert.match(moduleSource, /PROPERTY\(nameVendor\(b\)\)/);
  assert.match(moduleSource, /PROPERTY\(amount\(b\)\).*rubrova\.pos\.return_amount/);
  assert.match(moduleSource, /nameDepositPaymentType/);
  assert.match(moduleSource, /nameWithdrawPaymentType/);
  assert.match(moduleSource, /nameIncomingPaymentType/);
  assert.match(moduleSource, /nameOutgoingPaymentType/);
});

test("depósitos y retiros reutilizan las transferencias espejo nativas de MyCompany", () => {
  assert.match(cashMovementSource, /deposit 'Deposit cash' \(Pos p\)/);
  assert.match(cashMovementSource, /withdraw 'Withdraw' \(Pos p\)/);
  assert.ok(cashMovementSource.includes("type(ip) <- depositPaymentType();"));
  assert.ok(cashMovementSource.includes("session(ip) <- openedSession(p);"));
  assert.ok(cashMovementSource.includes("type(op) <- withdrawPaymentType();"));
  assert.ok(cashMovementSource.includes("session(op) <- openedSession(p);"));
  assert.ok(cashMovementSource.includes("PROPERTIES(p)  deposit DRAW ip TOOLBAR"));
  assert.ok(cashMovementSource.includes("PROPERTIES(p)  withdraw DRAW op TOOLBAR"));
});

test("la aceptación CI de depósitos y retiros concilia ambos ledgers, espejos y sesión", () => {
  assert.ok(nativeSalesFixtureSource.includes("rubrovaPrepareCITestCashTransfersApi"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaTestCashTransferStateApi"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaCITestCentralOpeningPayment"));
  assert.ok(uiSmokeSource.includes('activate_cash_transfer_grid("ip", "Ingresos de efectivo")'));
  assert.ok(uiSmokeSource.includes('activate_cash_transfer_grid("op", "Retiros de efectivo")'));
  assert.ok(uiSmokeSource.includes('GRID({grid_id})'));
  assert.ok(nativeSalesFixtureSource.includes("Invoicing.incomingPayment(op) = rubrovaCITestDeposit()"));
  assert.ok(nativeSalesFixtureSource.includes("Invoicing.outgoingPayment(ip) = rubrovaCITestWithdraw()"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaCITestDepositMirror()"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaCITestWithdrawMirror()"));
  assert.equal(nativeSalesFixtureSource.includes("Invoicing.outgoingPayment(rubrovaCITestDeposit())"), false);
  assert.equal(nativeSalesFixtureSource.includes("Invoicing.incomingPayment(rubrovaCITestWithdraw())"), false);

  assert.ok(nativeSalesFixtureSource.includes("depositMirrorActiveCount"));
  assert.ok(nativeSalesFixtureSource.includes("depositNumber = Invoicing.number(rubrovaCITestDeposit())"));
  assert.ok(nativeSalesFixtureSource.includes("depositMirrorNumber = Invoicing.number(rubrovaCITestDepositMirror())"));
  assert.ok(nativeSalesFixtureSource.includes("withdrawNumber = Invoicing.number(rubrovaCITestWithdraw())"));
  assert.ok(nativeSalesFixtureSource.includes("withdrawMirrorNumber = Invoicing.number(rubrovaCITestWithdrawMirror())"));
  assert.ok(uiSmokeSource.includes("if len(set(numbers.values())) != len(numbers):"));
  assert.ok(uiSmokeSource.includes("if missing:"));
  assert.ok(uiSmokeSource.includes("Dos documentos de transferencia comparten número"));
  assert.ok(uiSmokeSource.includes("Las transferencias no recibieron numerador nativo"));
  const restartTransferBlock = uiSmokeSource
    .split("cash_transfers = fetch_restart_api_payload(")[1]
    ?.split("verify_cumulative_refunds_persistence(context, url)")[0] ?? "";
  for (const expected of [
    '"centralBalance": 97000',
    '"cashBalance": 3199',
    '"combinedBalance": 100199',
    '"depositMirrorCount": 1',
    '"depositMirrorActiveCount": 1',
    '"withdrawMirrorCount": 1',
    '"withdrawMirrorActiveCount": 1',
    '"withdrawSessionMatches": 1',
    '"sessionStatus") != "CLOSED"'
  ]) assert.ok(restartTransferBlock.includes(expected), "Falta reconciliación después del reinicio: " + expected);
  assert.match(uiSmokeSource, /def _cash_transfer_document_numbers\(/);
  assert.ok(uiSmokeSource.includes("UI_CASH_TRANSFER_DOCUMENTS="));
  assert.ok(uiSmokeSource.includes("UI_RESTART_PERSISTENCE_CASH_TRANSFER_DOCUMENTS="));
  assert.ok(nativeSalesFixtureSource.includes("withdrawMirrorActiveCount"));
  assert.ok(nativeSalesFixtureSource.includes("combinedBalance"));
  assert.match(uiSmokeSource, /def verify_cash_transfer_workflow\(/);
  assert.ok(uiSmokeSource.includes('complete_native_cash_amount("deposit(p)", "Ingreso de efectivo", "5000")'));
  assert.ok(uiSmokeSource.includes('complete_native_cash_amount("withdraw(p)", "Retiro de efectivo", "2000")'));
  assert.ok(uiSmokeSource.includes("inputMoneyPressC()"));
  assert.ok(uiSmokeSource.includes('PROPERTY(formOk())'));
  assert.ok(uiSmokeSource.includes("UI_CASH_DEPOSIT_COMPLETED=true"));
  assert.ok(uiSmokeSource.includes("UI_CASH_WITHDRAWAL_COMPLETED=true"));
  assert.ok(uiSmokeSource.includes("UI_CASH_TRANSFERS_RECONCILED=true"));
  assert.ok(uiSmokeSource.includes("UI_RESTART_PERSISTENCE_CASH_TRANSFERS=true"));
  assert.ok(uiSmokeSource.includes("verify_cash_transfer_workflow(context, url, page, screenshot_path)"));
});

test("los reportes Retail separan venta, devolución, cobro, gasto, existencia y valoración", () => {
  // Ventas y notas de crédito comparten el ledger comercial. La nota de crédito usa signo negativo.
  assert.match(salesLedgerInvoiceSource, /WHERE active\(invoice\(InvoiceLine line\)\)/);
  assert.ok(salesLedgerInvoiceSource.includes("quantity(InvoiceSalesLedger l) += quantity(line(l));"));
  assert.match(salesLedgerBillSource, /WHERE active\(bill\(BillLine line\)\) AND isCreditNote\(bill\(line\)\)/);
  assert.ok(salesLedgerBillSource.includes("quantity(BillSalesLedger l) += -quantity(line(l));"));
  assert.ok(salesLedgerBillSource.includes("amount(BillSalesLedger l) += -amount(line(l));"));

  // El resumen gráfico y el detalle usan SalesLedger; su markup no se certifica como utilidad neta.
  assert.ok(salesSummaryReportSource.includes("OBJECTS sw 'Sales by week' = SalesLedger PIVOT 'Line Chart'"));
  assert.ok(salesSummaryReportSource.includes("markupAmount MEASURE, amount MEASURE"));
  assert.ok(salesSummaryReportSource.includes("PROPERTIES(sls) READONLY year, week, nameLocation COLUMN, amount MEASURE"));
  assert.ok(salesSummaryReportSource.includes("@defineDateFilterForm(salesSummary, sw);"));
  assert.match(salesLedgerReportSource, /quantity, costAmount, markupAmount, untaxedAmount, taxAmount, amount/);
  assert.ok(salesLedgerReportSource.includes("@defineDateFilterForm(salesLedgerReport, l);"));
  assert.match(salesLedgerCoreSource, /costAmount\s+\(SalesLedger l\)\s*\+=\s*NUMERIC\[14,2\]\s*\(quantity\(l\) \* cost\(item\(l\), date\(l\)\)\);/);
  assert.match(salesLedgerCoreSource, /markupAmount 'Markup' \(SalesLedger l\) = untaxedAmount\(l\) \(-\) costAmount\(l\);/);
  assert.ok(salesLedgerCoreSource.includes("100.0 * markupAmount(l) / costAmount(l)"));
  assert.ok(salesLedgerCoreSource.includes("costAmount 'Cost' (SalesLedger l) = ABSTRACT VALUE NUMERIC[14,2] (SalesLedger) MATERIALIZED;"));
  assert.ok(invoiceShipmentInitialSourceForReporting.includes("shipmentType(InvoiceType t) <- shipmentType('shipment') WHERE id(t) = 'invoice' OR id(t) = 'retail';"));
  assert.ok(invoiceShipmentSourceForReporting.includes("createShipment 'Create Shipment' (Invoice b)"));
  assert.match(invoiceShipmentSourceForReporting, /AND autoCreateShipment\(type\(i\)\) AND countProductLines\(i\) DO\s+newShipment\(i\);/);
  // La factura normal admite despacho manual; sólo Retail crea despacho automáticamente por defecto.

  // El costo de ventas debe venir de las líneas de despacho enlazadas; no suponerlo por la factura.
  assert.ok(invoiceShipmentInitialSourceForReporting.includes("autoCreateShipment(InvoiceType t) <- TRUE WHERE id(t) = 'retail';"));
  assert.ok(invoiceShipmentSourceForReporting.includes("location(r) <- location(i);"));
  assert.ok(invoiceShipmentSourceForReporting.includes("immediate(r) <- TRUE;"));
  assert.ok(invoiceShipmentSourceForReporting.includes("done(r) <- TRUE;"));
  assert.ok(invoiceShipmentSourceForReporting.includes("invoiceLine(rl) <- l;"));
  assert.ok(salesLedgerInvoiceShipmentSource.includes("REQUIRE SalesLedgerInvoice, InvoiceShipment, ShipmentCost;"));
  assert.ok(salesLedgerInvoiceShipmentSource.includes("GROUP SUM amount(outCostLedger(ShipmentLine sl)) IF invoiceLine(sl) = line(l);"));
  assert.ok(shipmentCostSourceForReporting.includes("WHERE done(ShipmentLine line) AND active(shipment(line))"));
  assert.ok(shipmentCostSourceForReporting.includes("NOT costLocation(location(shipment(line))) = costLocation(toLocation(shipment(line)))"));

  // La valoración y el stock físico usan ledgers diferentes.
  assert.ok(inventoryReportSourceForReporting.includes("PROPERTIES(l, p) SHOWIF NOT dt IS DATETIME READONLY expected, reserved, available"));
  assert.ok(inventoryReportSourceForReporting.includes("PROPERTIES SHOWIF NOT dt IS DATETIME READONLY MEASURE expected(ll, rp), reserved(ll, rp), available(ll, rp)"));
  assert.ok(inventoryReportSourceForReporting.includes("IF dt IS DATETIME THEN TRUE ELSE expected(l, p)"));
  assert.ok(inventoryReportSourceForReporting.includes("IF dt IS DATETIME THEN TRUE ELSE reserved(l, p)"));
  assert.ok(inventoryReportSourceForReporting.includes("IF dt IS DATETIME THEN TRUE ELSE available(l, p)"));
  assert.ok(inventoryReportSourceForReporting.includes("onHand, onHandRec"));
  assert.ok(inventoryReportSourceForReporting.includes("onHand 'On hand' = IF dt IS DATETIME THEN onHandA(ll, rp, dt)"));
  assert.ok(inventoryValuationSourceForReporting.includes("costQuantity, costPrice, costAmount, lastCostPrice"));
  assert.ok(costLedgerReportSourceForReporting.includes("signedQuantity, signedAmount"));
  assert.ok(costProductSourceForReporting.includes("CostingMethod.fifo"));

  // Pagos de turno y gastos RCE tienen poblaciones distintas.
  assert.match(sessionPaymentSource, /paid 'Paid' \(Session s, PaymentMethod pm\) =/);
  assert.ok(sessionPaymentSource.includes("paidInvoice(s, pm) (-) paidBill(s, pm);"));
  assert.ok(retailCashExpensesSource.includes("Invoicing.type(ew) = rubrovaRetailCashExpenseType()"));
  assert.ok(retailCashExpensesSource.includes("Invoicing.done(ew), NOT Invoicing.canceled(ew)"));
  assert.ok(retailCashExpensesSource.includes("Invoicing.type(ec) = rubrovaRetailCashExpenseType()"));
});

test("la documentación mantiene la aceptación runtime de transferencias y sus límites", () => {
  assert.ok(cashManagementPassportSource.includes("CASH-01, CASH-02 y CASH-06"));
  assert.ok(cashManagementPassportSource.includes("VNV/000001"));
  assert.ok(cashManagementPassportSource.includes("CDI/000001"));
  assert.ok(cashManagementPassportSource.includes("UI_RESTART_PERSISTENCE_CASH_TRANSFERS_LEDGER_RECONCILED=true"));
  assert.ok(retailReportingMapSource.includes("R1: primera aceptación operativa en #795 y #801"));
  assert.ok(retailReportingMapSource.includes("CASH-01/CASH-02/CASH-06 (depósito ARS 5.000, retiro ARS 2.000"));
  assert.ok(retailReportingMapSource.includes("No construir aún un panel de rentabilidad"));
});

test("el glosario inicial tiene claves únicas, no vacías y necesarias para el POS", () => {
  const entries = parseProperties(bundle);
  const required = [
    "Cash", "Cash_register", "Open_session", "Close_session", "Session",
    "Payment_method", "Payments", "To_pay", "Change", "Customer",
    "Barcode", "Product", "Quantity", "Price", "Total", "Inventory",
    "On_hand", "Purchase", "Purchase_order", "Invoice", "Return",
    "Sales", "Vendor", "Date", "Search", "Cancel", "Confirm",
    "rubrova.pos.title", "rubrova.pos.cash_register", "rubrova.pos.to_pay",
    "rubrova.pos.payment_title", "rubrova.pos.amount_due", "rubrova.pos.refunds",
    "rubrova.pos.return_payment_title", "rubrova.pos.previous_payment",
    "rubrova.pos.refund_by_method", "rubrova.pos.refund_remaining", "rubrova.pos.confirm_return",
    "rubrova.payment.method_title",
    "rubrova.ticket.print", "rubrova.ticket.auto_print", "rubrova.ticket.copy", "rubrova.ticket.internal",
    "Attributes", "Companies", "Partners", "Countries", "Configuration", "Reporting",
    "Images", "Operations", "Manufacturing", "Retail", "sales", "Settings",
    "Employees", "Units_of_measure", "Contracts", "Positions", "Currencies",
    "Exchange_rates", "Projects", "Human_resources", "Activities", "Fleet",
    "Documentation", "New_receipt"
  ];
  for (const key of required) assert.ok(entries.has(key), "Falta traducción obligatoria: " + key);
  assert.ok(entries.size >= 70, "Glosario inicial demasiado pequeño: " + entries.size);
  const customIds = [...moduleSource.matchAll(/\{(rubrova\.[^}]+)\}/g), ...retailCashReconciliationSource.matchAll(/\{(rubrova\.[^}]+)\}/g), ...customerTicketSource.matchAll(/\{(rubrova\.[^}]+)\}/g)].map((match) => match[1]);
  for (const id of customIds) assert.ok(entries.has(id), "Falta traducción del caption Rubrova: " + id);
  assert.equal(entries.get("Retail"), "Comercio");
  assert.equal(entries.get("Reporting"), "Informes");
  assert.equal(entries.get("By_order"), "Por pedido");
  assert.equal(entries.get("Name_full_"), "Nombre completo");
  assert.equal(entries.get("Discount_p"), "Descuento, %");
  assert.equal(entries.get("Date"), "Fecha");
  assert.equal(entries.get("Reference"), "Referencia");
  assert.equal(entries.get("Deposit_cash"), "Ingreso de efectivo");
  assert.equal(entries.get("Withdraw_cash"), "Retiro de efectivo");
  assert.equal(entries.get("rubrova.pos.cash_deposits"), "Ingresos de efectivo");
  assert.equal(entries.get("rubrova.pos.cash_withdrawals"), "Retiros de efectivo");
  assert.equal(entries.get("New_receipt"), "Nueva venta");
  const upstreamEntries = parseProperties(upstreamBundle);
  const translatedUpstreamKeys = [...upstreamEntries.keys()].filter((key) => entries.has(key));
  const changedUpstreamValues = translatedUpstreamKeys.filter((key) => entries.get(key) !== upstreamEntries.get(key));
  const unchangedUpstreamValues = translatedUpstreamKeys.filter((key) => entries.get(key) === upstreamEntries.get(key));
  const rubrovaSpecificEntries = [...entries.keys()].filter((key) => !upstreamEntries.has(key));
  assert.equal(lock.extension.translationCoverage.sourceEntries, upstreamEntries.size);
  assert.equal(lock.extension.translationCoverage.localeEntries, entries.size);
  assert.equal(lock.extension.translationCoverage.upstreamKeysPresent, translatedUpstreamKeys.length);
  assert.equal(lock.extension.translationCoverage.upstreamValuesChanged, changedUpstreamValues.length);
  assert.equal(lock.extension.translationCoverage.upstreamValuesUnchanged, unchangedUpstreamValues.length);
  assert.equal(lock.extension.translationCoverage.upstreamKeysMissing, upstreamEntries.size - translatedUpstreamKeys.length);
  assert.equal(lock.extension.translationCoverage.rubrovaSpecificEntries, rubrovaSpecificEntries.length);
  assert.ok(moduleSource.includes("FOR MasterData.id(MasterData.Individual i) = 'unknown' DO {"));
  assert.ok(!moduleSource.includes("FOR MasterData.Individual i WHERE"));
  assert.ok(!moduleSource.includes("FOR MasterData.Individual i DO {"));
  assert.ok(!moduleSource.includes("IF MasterData.id(i) = 'unknown' THEN"));
  assert.ok(moduleSource.includes("MasterData.lastName(i) <- 'Consumidor final'"));
  assert.equal(entries.get("rubrova.pos.search_price"), "Precio");
  assert.equal(entries.get("rubrova.pos.line_short"), "Nº");
  assert.equal(entries.get("rubrova.pos.quantity_short"), "Cant.");
  assert.equal(entries.get("rubrova.pos.discount_short"), "Desc.");
  assert.equal(entries.get("rubrova.pos.discount_percent_short"), "Desc. %");
  assert.equal(entries.get("rubrova.pos.discount_price_short"), "P. c/desc.");
  assert.equal(entries.get("rubrova.pos.available_short"), "Disp.");
  for (const key of ["Retail", "Manufacturing", "Human_resources", "Projects", "Fleet", "Documentation"]) {
    assert.ok(entries.get(key), "Falta traducción de navegación: " + key);
  }
  assert.equal(lock.extension.locale, "es_AR");
  assert.match(lock.extension.translationStatus, /partial/);
});

test("los scripts de despliegue configuran el módulo y conservan backups", () => {
  const shell = read("scripts/platform/deploy-mycompany-6.2.sh");
  const powershell = read("scripts/platform/deploy-mycompany-6.2.ps1");
  assert.match(shell, /"logics\.topModule": "RubrovaCustom"/);
  assert.match(shell, /"user\.setLanguage": "es"/);
  assert.match(shell, /"user\.setCountry": "AR"/);
  assert.match(shell, /compose\.rubrova\.override\.yaml/);
  assert.match(shell, /OVERRIDE_SOURCE/);
  assert.match(deploySmokeSource, /cmp -s/);
  assert.match(deploySmokeSource, /RubrovaRetailCashReconciliation\.lsf/);
  assert.match(deploySmokeSource, /resilience_backup_count/);
  assert.match(deploySmokeSource, /override_backup_count/);
  assert.match(shell, /"user\.setLanguage": "es"/);
  assert.match(shell, /"user\.setCountry": "AR"/);
  assert.match(shell, /docker-server/);
  assert.match(shell, /RubrovaPOSLocalization\.lsf/);
  assert.match(shell, /RubrovaRetailCashReconciliation\.lsf/);
  assert.match(shell, /RubrovaIntegrationResilience\.lsf/);
  assert.match(shell, /systemctl restart lsfusion6-server|systemctl start lsfusion6-server/);
  assert.match(powershell, /"logics\.topModule" = "RubrovaCustom"/);
  assert.match(powershell, /"user\.setLanguage" = "es"/);
  assert.match(powershell, /"user\.setCountry" = "AR"/);
  assert.match(powershell, /"user\.setLanguage" = "es"/);
  assert.match(powershell, /"user\.setCountry" = "AR"/);
  assert.match(powershell, /RubrovaPOSLocalization\.lsf/);
  assert.match(powershell, /RubrovaRetailCashReconciliation\.lsf/);
  assert.match(powershell, /RubrovaIntegrationResilience\.lsf/);
  assert.match(powershell, /rubrova-backup/);
  assert.match(powershell, /lsFusion 6 Server/);
});

test("las inspecciones Playwright nativas usan un watchdog compartido en POS, reinicio y demo", () => {
  assert.equal(
    nativeSmokeSource.split('run_playwright_with_watchdog "$').length - 1,
    3,
    "Las tres pasadas Playwright del smoke nativo deben usar el watchdog común."
  );
  assert.equal(
    nativeSmokeSource.split("run_playwright_with_watchdog() {").length - 1,
    1,
    "El watchdog debe tener una única implementación compartida."
  );
  assert.ok(
    nativeSmokeSource.includes('command = [sys.argv[1], "-u", *sys.argv[2:]]'),
    "El wrapper debe invocar el script Playwright sin buffering y transmitir todos sus argumentos."
  );
  for (const phase of ["POS_ACCEPTANCE", "RESTART_PERSISTENCE", "LOCAL_DEMO"]) {
    assert.ok(nativeSmokeSource.includes("RUBROVA_NATIVE_UI_PHASE=" + phase), `Falta identificar la fase protegida por watchdog: ${phase}`);
  }
  assert.equal(
    runtimeSmokeSource.split('"$RUBROVA_PLAYWRIGHT_PYTHON" -u "$SCRIPT_DIR/inspect-mycompany-ui.py"').length - 1,
    2,
    "Las dos pasadas del smoke Docker deben ejecutar Python sin buffering."
  );
  for (const marker of [
    "RUBROVA_NATIVE_PHASE=POS_ACCEPTANCE_START",
    "RUBROVA_NATIVE_PHASE=RESTART_PERSISTENCE_START",
    "RUBROVA_NATIVE_PHASE=LOCAL_DEMO_START",
  ]) assert.ok(nativeSmokeSource.includes(marker), `Falta marcador de fase nativa: ${marker}`);
  for (const marker of [
    "RUBROVA_DOCKER_PHASE=POS_ACCEPTANCE_START",
    "RUBROVA_DOCKER_PHASE=RESTART_PERSISTENCE_START",
  ]) assert.ok(runtimeSmokeSource.includes(marker), `Falta marcador de fase Docker: ${marker}`);
  assert.equal(
    runtimeWorkflowSource.split('PYTHONUNBUFFERED: "1"').length - 1,
    2,
    "Los dos jobs que ejecutan Playwright deben mantener stdout/stderr sin buffering."
  );
});

test("el lock distingue la imagen MyCompany AMD64 de server/client multi-arquitectura", () => {
  assert.deepEqual(lock.dockerImages.mycompany.platforms, ["linux/amd64"]);
  assert.equal(lock.dockerImages.mycompany.arm64Available, false);
  assert.ok(lock.dockerImages.server.platforms.includes("linux/arm64"));
  assert.ok(lock.dockerImages.client.platforms.includes("linux/arm64"));
  assert.match(lock.artifacts.dockerCompose.url, /solutions\/mycompany-docker\/6\.2\/compose\.yaml$/);
});

test("la prueba de resiliencia inyecta timeout, verifica recuperación y persiste la incidencia", () => {
  assert.equal(
    runtimeSmokeSource.split('"$SCRIPT_DIR/inspect-mycompany-ui.py"').length - 1,
    2,
    "Se espera una pasada para vender/cerrar y otra pasada de sólo lectura tras reiniciar."
  );
  assert.equal(
    runtimeSmokeSource.split('RUBROVA_UI_VERIFY_PERSISTED_ONLY="true"').length - 1,
    1,
    "La segunda pasada debe estar limitada a verificar datos persistidos, sin abrir otro turno."
  );
  assert.equal(
    runtimeSmokeSource.split("8/10 Inspeccionando el login y la pantalla autenticada con Chromium").length - 1,
    1,
    "La aceptación visual/venta inicial debe ocurrir una sola vez."
  );
  assert.equal(
    uiSmokeSource.split('click_exact_action(page, "Abrir turno")').length - 1,
    1,
    "El navegador no debe intentar abrir un segundo turno en la comprobación de persistencia."
  );
  assert.equal(
    runtimeSmokeSource.split("4.1/7 El servidor usa directamente mock-provider:").length - 1,
    1,
    "El servidor debe acceder directamente al simulador HTTP dentro de la red interna."
  );
  const timeoutEndpoint = runtimeSmokeSource.split("rubrovaTestHttpTimeout () {")[1]?.split("} @@api;")[0] || "";
  const rateLimitEndpoint = runtimeSmokeSource.split("rubrovaTestHttpRateLimit () {")[1]?.split("} @@api;")[0] || "";
  assert.ok(!timeoutEndpoint.includes("incidentRetryAfterPersisted"), "La persistencia de Retry-After no pertenece al endpoint de timeout.");
  assert.ok(rateLimitEndpoint.includes("incidentRetryAfterPersisted = rubrovaHttp429RetryAfterIncidentCount() = 1"), "El endpoint HTTP 429 debe exponer la comprobación del encabezado persistido.");
  assert.match(runtimeSmokeSource, /mock-integration-provider[.]py/);
  assert.match(runtimeSmokeSource, /rubrova\/mock-provider:6[.]2-/);
  assert.match(runtimeSmokeSource, /FROM python:3[.]13-alpine/);
  assert.match(runtimeSmokeSource, /internal: true/);
  assert.match(runtimeSmokeSource, /RUBROVA_RUNTIME_EXTERNAL_EGRESS=blocked/);
  assert.doesNotMatch(runtimeSmokeSource, /host[.]docker[.]internal:host-gateway/);
  assert.match(runtimeSmokeSource, /MOCK_PROVIDER_URL="http:\/\/mock-provider:\$MOCK_PROVIDER_PORT"/);
  assert.match(runtimeSmokeSource, /mock-provider:[^\n]+within the internal network|4[.]1\/7 El servidor usa directamente mock-provider/);
  assert.doesNotMatch(runtimeSmokeSource, /toxiproxy|TOXIPROXY|18474|rubrova_ci_normal/i);
  assert.doesNotMatch(runtimeSmokeSource, /rubrova_ci_timeout|drop-response|MOCK_PROVIDER_TIMEOUT_URL/);
  assert.match(runtimeSmokeSource, /\/slow\?delay=5/);
  assert.match(runtimeSmokeSource, /rubrovaTestHttpTimeout/);
  assert.ok(runtimeSmokeSource.includes("userMessage = rubrovaHttpFailureMessage()"));
  assert.match(runtimeSmokeSource, /rubrovaTestHttpRecovery/);
  assert.match(runtimeSmokeSource, /rubrovaTestHttpRateLimit/);
  assert.ok(runtimeSmokeSource.includes("retryAfter = rubrovaHttpRetryAfter()"));
  assert.ok(runtimeSmokeSource.includes("retryAfterHeader(i) = '2'"));
  assert.ok(runtimeSmokeSource.includes("incidentRetryAfterPersisted = rubrovaHttp429RetryAfterIncidentCount() = 1"));
  assert.match(uiSmokeSource, /incidentRetryAfterPersisted/);
  assert.match(runtimeSmokeSource, /rubrovaTestHttpTransientStatus/);
  assert.ok(runtimeSmokeSource.includes("rubrovaHttp408IncidentCount() = GROUP SUM 1"));
  assert.ok(runtimeSmokeSource.includes("incidentCount = rubrovaHttp408IncidentCount()"));
  assert.ok(runtimeSmokeSource.includes("incidentRetryable = safeToRetry(IntegrationIncident i)"));
  assert.match(runtimeSmokeSource, /rubrovaTestHttpServerError/);
  assert.ok(runtimeSmokeSource.includes("retryable = rubrovaHttpCanRetry(),"), "Los endpoints transitorios deben exponer la decisión local de reintento.");
  assert.match(runtimeSmokeSource, /rubrovaTestHttp400/);
  assert.match(runtimeSmokeSource, /rubrovaTestHttp401/);
  assert.match(runtimeSmokeSource, /rubrovaTestHttp403/);
  assert.match(runtimeSmokeSource, /rubrovaTestHttp409/);
  assert.ok(mockProviderSource.includes('if request.path == "/status/400":'));
  assert.ok(mockProviderSource.includes('if request.path == "/status/401":'));
  assert.ok(mockProviderSource.includes('if request.path == "/status/403":'));
  assert.ok(mockProviderSource.includes('if request.path == "/status/409":'));
  assert.match(runtimeSmokeSource, /rubrovaTestIncidentCountApi/);
  assert.match(runtimeSmokeSource, /rubrovaTestPosConfigurationApi/);
  assert.ok(nativeSalesFixtureSource.includes("priceType(Invoicing.invoiceType('retail')) <- priceType('retail')"));
  assert.ok(nativeSalesFixtureSource.includes("Invoicing.currency(Invoicing.invoiceType('retail')) <- MasterData.defaultCurrency()"));
  assert.match(uiSmokeSource, /UI_POS_EFFECTIVE_CONFIGURATION/);
  assert.match(uiSmokeSource, /def wait_for_payment_dialog\(page: Any, timeout_seconds: int = 20\)/);
  assert.ok(uiSmokeSource.includes("def click_exact_action(page: Any, label: str, *, require_spanish: bool = False) -> bool"));
  assert.match(uiSmokeSource, /page[.]get_by_role\("button", name=candidate_label, exact=True\)/);
  assert.doesNotMatch(uiSmokeSource, /def wait_for_exact_link\(/);
  assert.ok(uiSmokeSource.includes('search_tab.click(no_wait_after=True)'));
  assert.ok(uiSmokeSource.includes('UI_ITEM_SEARCH_TAB_CLICKED=true'));
  assert.doesNotMatch(uiSmokeSource, /search_tab[.]click\(no_wait_after=True\)\\s*\n\\s*page[.]wait_for_timeout\(750\)/);
  assert.match(uiSmokeSource, /button[.]click\(no_wait_after=True\)/);
  assert.doesNotMatch(uiSmokeSource, /page[.]locator\(selector\)[.]nth\(index\)[.]click/);
  assert.match(uiSmokeSource, /NAVIGATOR_CONTAINER_BY_LABEL = \{/);
  assert.match(uiSmokeSource, /"Comercio": "Retail[.]retail"/);
  assert.match(uiSmokeSource, /"Punto de venta": "Retail[.]posDashboard"/);
  assert.ok(uiSmokeSource.includes("page.locator(f'a[lsfusion-container=\"{container}\"]')"));
  assert.match(uiSmokeSource, /UI_NAV_LINK_.*_MATCH_COUNT/);
  assert.match(uiSmokeSource, /navigator_diagnostics\(page\)/);
  assert.doesNotMatch(uiSmokeSource, /page[.]get_by_role\("link", name=candidate_label, exact=True\)/);
  assert.match(uiSmokeSource, /submenu_label: str \| None = None/);
  assert.match(uiSmokeSource, /container_id: str \\| None = None/);
  assert.match(uiSmokeSource, /submenu_container_id: str \\| None = None/);
  assert.ok(uiSmokeSource.includes('submenu_container_id="Retail.rubrovaRetailReports"'));
  assert.ok(uiSmokeSource.includes('container_id="Retail.rubrovaRetailReports"'));
  assert.ok(uiSmokeSource.includes('submenu_container_id="Retail.rubrovaRetailCashExpenseReport"'));
  assert.ok(uiSmokeSource.includes('container_id="Retail.rubrovaRetailCashExpenseReport"'));
  assert.ok(uiSmokeSource.includes('submenu_container_id="Inventory.reporting"'));
  assert.ok(uiSmokeSource.includes('container_id="Inventory.reporting"'));
  assert.ok(uiSmokeSource.includes('submenu_container_id="Inventory.inventoryReport"'));
  assert.ok(uiSmokeSource.includes('click_exact_link(\n        page,\n        "Inventario",'));
  assert.ok(uiSmokeSource.includes('click_exact_link(\n        page,\n        "Comercio",'));
  assert.match(uiSmokeSource, /UI_NAV_LINK_.*_CLICKED=true/);
  assert.match(uiSmokeSource, /def click_navigator_anchor\(/);
  assert.ok(uiSmokeSource.includes("document.createTreeWalker(element, NodeFilter.SHOW_TEXT)"),
    "La navegación debe calcular el área real del texto visible, no el centro de un anchor que puede cubrir todo el formulario.");
  assert.ok(uiSmokeSource.includes("page.mouse.click(x, y)"));
  assert.ok(uiSmokeSource.includes('link.evaluate("(element) => element.click()")'),
    "Si un overlay de formulario intercepta el punto visible, sólo se permite accionar el anchor exacto ya identificado.");
  assert.ok(uiSmokeSource.includes("UI_NAV_LINK_{label.upper().replace(' ', '_')}_CLICK_METHOD={method}"));
  assert.match(uiSmokeSource, /def activate_open_form_tab\(/);
  assert.ok(uiSmokeSource.includes(".forms-container .tab-bar .nav-item.nav-link"),
    "El formulario debe seleccionarse a través del tab-bar propio de FormsController, nunca desde el navegador lateral.");
  assert.ok(uiSmokeSource.includes('item.classList.contains("active")'),
    "La selección debe verificarse mediante la clase active que aplica FlexTabBar.");
  assert.ok(uiSmokeSource.includes("UI_CASH_EXPENSE_REPORT_FORM_TAB_ACTIVE=true"));
  const formTabHelperStart = uiSmokeSource.indexOf("def activate_open_form_tab(");
  const formTabHelperEnd = uiSmokeSource.indexOf("\ndef find_unique_visible_native_action(", formTabHelperStart);
  assert.ok(formTabHelperStart >= 0 && formTabHelperEnd > formTabHelperStart);
  const formTabHelperSource = uiSmokeSource.slice(formTabHelperStart, formTabHelperEnd);
  assert.ok(formTabHelperSource.includes("page.mouse.click(x, y)"));
  assert.ok(formTabHelperSource.includes('if hit.get("belongsToTarget"):'));
  assert.ok(formTabHelperSource.includes("UI_FORM_TAB_{marker}_POINTER_CLICK_SKIPPED=true"));
  assert.ok(formTabHelperSource.includes("UI_FORM_TAB_{marker}_POINTER_INTERCEPTED=true"));
  assert.ok(formTabHelperSource.includes("target_tab.focus()"));
  assert.ok(formTabHelperSource.includes('focus_state.get("focused")'));
  assert.ok(
    formTabHelperSource.indexOf("target_tab.focus()") < formTabHelperSource.indexOf('page.keyboard.press("Space")'),
    "El fallback sólo pulsa Space después de enfocar el tab exacto resuelto."
  );
  assert.doesNotMatch(
    formTabHelperSource,
    /if not hit\.get\("belongsToTarget"\):\s*visible_snapshot/,
    "Un overlay de GWT no debe abortar antes del fallback de teclado verificado."
  );
  assert.ok(formTabHelperSource.includes('page.keyboard.press("Space")'));
  assert.ok(formTabHelperSource.includes("activeLabelCount === 1 && paneVisible"));
  assert.ok(formTabHelperSource.includes('target_tab = tabs.nth(int(target["index"]))'));
  assert.ok(formTabHelperSource.includes("UI_FORM_TAB_SELECTED_{marker}=true"));
  assert.match(uiSmokeSource, /def wait_until_cash_expense_report_ready\(/);
  assert.ok(uiSmokeSource.includes('.forms-container > .tab-pane .tab-bar .nav-item.nav-link'),
    "Las pestañas Evolución/Categorías/Detalle deben resolverse dentro del panel de formulario actualmente visible.");
  assert.ok(uiSmokeSource.includes("UI_CASH_EXPENSE_REPORT_LOADING_INDICATOR_ABSENT=true"),
    "La aceptación visual espera que el panel activo deje de mostrar Cargando.");
  assert.ok(flexTabBarSource.includes('GwtClientUtils.addClassName(this, "tab-bar")'));
  assert.ok(flexTabBarSource.includes('"nav-item"'));
  assert.ok(flexTabBarSource.includes('"nav-link"'));
  assert.ok(flexTabBarSource.includes('GwtClientUtils.addClassName(widget, "active")'),
    "El contrato de active debe corresponder al FlexTabBar vendorizado.");
  assert.ok(flexTabbedPanelSource.includes('GwtClientUtils.addClassName(this, "tab-panel")'));
  assert.ok(flexTabbedPanelSource.includes('GwtClientUtils.addClassName(w, "tab-pane")'));
  assert.ok(formsControllerSource.includes('GwtClientUtils.addClassName(tabsPanel, "forms-container")'));
  assert.ok(formsControllerSource.includes("tabsPanel.addTab(contentWidget, index, header);"));
  assert.ok(uiSmokeSource.includes("page.mouse.click(x, y)"),
    "El tab-bar GWT debe recibir un click físico en el rectángulo del texto visible.");
  assert.ok(uiSmokeSource.includes("=== label"),
    "El hit-test del tab debe comparar contra la etiqueta exacta que se intenta activar.");
  assert.ok(uiSmokeSource.includes("const contentPanes = tabPanel"),
    "La selección de una pestaña interna debe correlacionarse con el panel hermano del mismo FlexTabbedPanel.");
  assert.ok(uiSmokeSource.includes("def selected_state() -> dict[str, Any]:"));
  assert.ok(uiSmokeSource.includes("activeLabelCount === 1 && paneVisible"),
    "La aceptación exige que la pestaña exacta esté activa y que su panel hermano sea visible.");
  assert.ok(uiSmokeSource.includes('target_tab = tab_items.nth(int(target["index"]))'),
    "La espera debe observar el candidato visible identificado, no sumar pestañas homónimas de formularios ocultos.");
  assert.doesNotMatch(uiSmokeSource, /def selected_count\(\)/,
    "No se permite volver a contar globalmente pestañas homónimas de formularios ocultos.");
  assert.ok(flexTabBarSource.includes("case Event.ONMOUSEDOWN:"),
    "FlexTabBar selecciona por mouse down, no mediante el click DOM posterior.");
  assert.ok(flexTabBarSource.includes("case Event.ONKEYDOWN:"));
  assert.ok(flexTabBarSource.includes("GKeyStroke.isSpaceKeyEvent(event)"),
    "El fallback de teclado debe corresponder al handler Space de FlexTabBar.");
  assert.ok(flexTabbedPanelSource.includes("oldWidget.setVisible(false)"));
  assert.ok(flexTabbedPanelSource.includes("visibleWidget.setVisible(true)"),
    "El test debe observar el panel que FlexTabbedPanel muestra/oculta, no sólo el foco del label.");
  assert.ok(uiSmokeSource.includes('page.keyboard.press("Space")'),
    "El test debe usar el fallback de teclado soportado por FlexTabBar cuando el clic no selecciona.");
  assert.ok(uiSmokeSource.includes("UI_CASH_EXPENSE_REPORT_TAB_SELECTED_{label.upper()}=true"),
    "La evidencia de selección sólo se emite después de observar el estado active real.");
  assert.doesNotMatch(uiSmokeSource, /arguments\[0\]/,
    "Los callbacks de page.evaluate usan argumentos explícitos, no arguments lexicales en arrow functions.");
  assert.ok(uiSmokeSource.includes("UI_CASH_EXPENSE_REPORT_TAB_CLICKED_{label.upper()}=true"));
  assert.ok(uiSmokeSource.includes('click_exact_link(page, "Comercio", submenu_label="Punto de venta")'));
  assert.match(uiSmokeSource, /UI_PAYMENT_FORM_RENDERED=true/);
  assert.match(uiSmokeSource, /wait_for_payment_dialog\(page, timeout_seconds=20\)/);
  assert.doesNotMatch(uiSmokeSource, /page[.]wait_for_timeout\(1200\)\\s*\n\\s*payment_text/);
  assert.ok(uiSmokeSource.includes('UI_INTEGRATION_{status_code}_CLASSIFIED=true'));
  assert.match(uiSmokeSource, /rubrovaTestPosConfigurationApi/);
  assert.match(uiSmokeSource, /UI_INTEGRATION_TIMEOUT_CAPTURED=true/);
  assert.match(uiSmokeSource, /UI_INTEGRATION_TIMEOUT_BOUNDARY_PROVEN=true/);
  assert.match(uiSmokeSource, /timeout_elapsed < 0[.]75/);
  assert.match(uiSmokeSource, /UI_INTEGRATION_TIMEOUT_MESSAGE=true/);
  assert.match(mockProviderSource, /time[.]sleep\(delay\)/);
  assert.match(uiSmokeSource, /UI_INTEGRATION_408_CLASSIFIED=true/);
  assert.match(uiSmokeSource, /UI_INTEGRATION_408_INCIDENT_PERSISTED=true/);
  assert.match(uiSmokeSource, /incident_count != 1/);
  assert.match(uiSmokeSource, /incidentRetryable/);
  assert.match(uiSmokeSource, /UI_INTEGRATION_429_CLASSIFIED=true/);
  assert.match(uiSmokeSource, /UI_INTEGRATION_503_CLASSIFIED=true/);
  assert.match(uiSmokeSource, /UI_INTEGRATION_RECOVERY_SUCCEEDED=true/);
  assert.match(uiSmokeSource, /UI_INTEGRATION_INCIDENT_PERSISTED=true/);
  assert.match(mockProviderSource, /ThreadingHTTPServer/);
  assert.ok(mockProviderSource.includes('if request.path == "/slow":'));
  assert.ok(mockProviderSource.includes('if request.path == "/ok":'));
  assert.ok(mockProviderSource.includes('if request.path == "/status/408":'));
});

test("el timeout HTTP también se propaga y se aplica en el navegador GWT", () => {
  const httpClientActionSource = read("vendor/platform/api/src/main/java/lsfusion/interop/session/HttpClientAction.java");
  const gHttpClientActionSource = read("vendor/platform/web-client/src/main/java/lsfusion/gwt/client/action/GHttpClientAction.java");
  const clientActionConverterSource = read("vendor/platform/web-client/src/main/java/lsfusion/gwt/server/convert/ClientActionToGwtConverter.java");
  const gwtDispatcherSource = read("vendor/platform/web-client/src/main/java/lsfusion/gwt/client/controller/dispatch/GwtActionDispatcher.java");

  assert.match(httpClientActionSource, /public Long timeout/);
  assert.match(gHttpClientActionSource, /public Long timeout/);
  assert.match(clientActionConverterSource, /action[.]timeout/);
  assert.match(gwtDispatcherSource, /Math[.]min\(action[.]timeout == null \? 10_000L : action[.]timeout, 60_000L\)/);
  assert.match(gwtDispatcherSource, /timeoutTimer[.]schedule\(timeoutMillis\)/);
  assert.match(gwtDispatcherSource, /request[.]abort\(\)/);
  assert.match(gwtDispatcherSource, /request[.]clearOnReadyStateChange\(\)/);
  assert.match(gwtDispatcherSource, /completed[.]compareAndSet\(false, true\)/);
  assert.match(gwtDispatcherSource, /xhr[.]getReadyState\(\) == XMLHttpRequest[.]DONE/);
  assert.match(gwtDispatcherSource, /"Request timed out"/);
  assert.match(gwtDispatcherSource, /new GExternalHttpResponse\(null, null,/);
  assert.match(gwtDispatcherSource, /xhr[.]getStatus\(\) == 0 \? null/);
});

test("el cierre de Session exige un conteo físico confirmado y vigente", () => {
  const closeGuard = retailCashReconciliationSource
    .split("rubrovaCashCountCloseControlState (Session s) =")[1]
    ?.split("\nFORM rubrovaCashDenominations", 1)[0] ?? "";
  assert.ok(closeGuard.length > 0, "Falta la política de cierre de caja.");
  for (const state of ["PENDING", "MISSING", "INCOMPLETE", "UNCONFIRMED", "ACCOUNT_MISMATCH", "BALANCE_CHANGED", "READY"]) {
    assert.ok(closeGuard.includes("'" + state + "'"), "Falta el estado de cierre " + state);
  }
  assert.ok(closeGuard.includes("rubrovaCashCountObservedLedger(rubrovaLastCashCount(s))"));
  assert.ok(closeGuard.includes("Invoicing.balance(cashAccount(pos(s)))"));
  assert.ok(closeGuard.includes("rubrovaCashCountCompany(rubrovaLastCashCount(s))"));
  assert.ok(closeGuard.includes("company(pos(s))"));
  assert.ok(closeGuard.includes("rubrovaCashCountCurrency(rubrovaLastCashCount(s))"));
  assert.ok(closeGuard.includes("Invoicing.currency(cashAccount(pos(s)))"));
  assert.ok(closeGuard.includes("beforeClose(Session s) + {"));
  assert.ok(closeGuard.includes("breakSession() <- TRUE;"));
  assert.ok(closeGuard.includes("Antes de cerrar el turno, registrá y confirmá un conteo físico de efectivo"));
  assert.ok(closeGuard.includes("Realizá un nuevo conteo antes de cerrar"));
  assert.ok(closeGuard.includes("INCOMPLETE"));
  assert.ok(closeGuard.includes("El último conteo tiene denominaciones sin cargar"));
  assert.ok(!closeGuard.includes("Invoicing.IncomingPayment"));
  assert.ok(!closeGuard.includes("Invoicing.OutgoingPayment"));
  assert.ok(!closeGuard.includes("Invoicing.done("),
    "El control de cierre no debe crear pagos ni alterar el ledger.");
  assert.ok(nativeSalesFixtureSource.includes(
    "cashCountCloseControlState = Retail.rubrovaCashCountCloseControlState(rubrovaCITestSession())"
  ));
});

test("el conteo distingue cantidades vacías de ceros explícitos", () => {
  assert.ok(retailCashReconciliationSource.includes(
    "AND NOT rubrovaCashCountLineQuantity(l)"
  ), "El contador debe detectar NULL sin confundirlo con cero.");
  assert.ok(retailCashReconciliationSource.includes(
    "rubrovaCashCountUncountedLineCount (RubrovaCashCount c) = (OVERRIDE"
  ));
  assert.ok(retailCashReconciliationSource.includes(
    "ELSE IF rubrovaCashCountUncountedLineCount(c) > 0 THEN"
  ));
  assert.ok(retailCashReconciliationSource.includes(
    "AND rubrovaCashCountReviewed(c)\n    AND rubrovaCashCountUncountedLineCount(c) > 0"
  ), "El servidor debe bloquear la revisión directa del conteo incompleto.");
  assert.ok(retailCashReconciliationSource.includes(
    "AND rubrovaCashCountStatus(c) = 'CONFIRMED'\n    AND rubrovaCashCountUncountedLineCount(c) > 0"
  ), "El servidor debe bloquear CONFIRMED cuando falten cantidades.");
  assert.ok(nativeSalesFixtureSource.includes(
    "uncountedLineCount = Retail.rubrovaCashCountUncountedLineCount(rubrovaCITestCashCount())"
  ));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaSetCITestCashCountZeroLinesApi () {"));
  assert.ok(nativeSalesFixtureSource.includes("zeroQuantityLineCount = (OVERRIDE (GROUP SUM 1"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaAttemptIncompleteCashCountReviewApi () {"));
  assert.ok(nativeSalesFixtureSource.includes(
    "Retail.rubrovaCashCountReviewed(rubrovaCITestCashCount()) <- TRUE;"
  ));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_INCOMPLETE_DIRECT_REVIEW_REJECTED=true"));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_INCOMPLETE_DENOMINATIONS_REJECTED=true"));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_EMPTY_IS_NOT_ZERO=true"));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_EXPLICIT_ZERO_IS_VALID=true"));
  assert.ok(uiSmokeSource.includes('"uncountedLineCount": 0'));
  assert.ok(uiSmokeSource.includes(
    'incomplete_state, "uncountedLineCount", "incomplete denomination guard"'
  ));
});

test("el cierre del turno acepta el CONFIRM GWT original y concilia la sesión", () => {
  assert.ok(nativeSalesFixtureSource.includes("rubrovaCITestSession() = GROUP MAX Retail.Session"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaTestSessionCloseApi"));
  assert.ok(nativeSalesFixtureSource.includes("Retail.closingDateTime(rubrovaCITestSession())"));
  assert.ok(nativeSalesFixtureSource.includes("sessionStatus = CASE WHEN Retail.opened(rubrovaCITestSession()) THEN 'OPEN' ELSE 'CLOSED'"));
  assert.ok(nativeSalesFixtureSource.includes("Retail.countInvoices(rubrovaCITestSession())"));
  assert.ok(nativeSalesFixtureSource.includes("Retail.paid(rubrovaCITestSession(), Retail.cashPaymentMethod())"));
  assert.ok(nativeSalesFixtureSource.includes("cashCountCloseControlState = Retail.rubrovaCashCountCloseControlState(rubrovaCITestSession())"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaSetCITestCashClosingCountLinesApi () {"));
  assert.ok(uiSmokeSource.includes("def verify_cash_count_final_close("));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_CLOSE_GUARD_REJECTED_STALE=true"));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_CLOSE_GATE_READY=true"));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_CLOSE_NO_LEDGER_ADJUSTMENT=true"));
  assert.ok(
    uiSmokeSource.indexOf("verify_cash_transfer_workflow(context, url, page, screenshot_path)")
      < uiSmokeSource.indexOf("verify_cash_count_final_close(admin_context, url, screenshot_path)"),
    "El conteo final debe ocurrir después de los últimos depósitos/retiros, no antes."
  );
  const finalCashCountCall = uiSmokeSource.lastIndexOf(
    "verify_cash_count_final_close(admin_context, url, screenshot_path)"
  );
  const finalSessionCloseCall = uiSmokeSource.lastIndexOf(
    'if not click_exact_action(page, "Cerrar turno")'
  );
  assert.ok(finalCashCountCall >= 0 && finalCashCountCall < finalSessionCloseCall,
    "El conteo final debe completarse antes del cierre principal del turno.");
  assert.ok(uiSmokeSource.includes('"Cerrar turno": "PROPERTY(close(s))"'));
  assert.ok(uiSmokeSource.includes("STABLE_SELECTOR_HIDDEN=true"));
  assert.ok(uiSmokeSource.includes('page.get_by_role("button", name=candidate_label, exact=True)'));
  assert.ok(uiSmokeSource.includes('input[type="submit"][value='));
  assert.ok(uiSmokeSource.includes("Nunca se usa un índice DOM"));
  assert.ok(uiSmokeSource.includes('("Nueva venta", "Nueva venta (shift F12)")\n        if require_spanish and label == "Nueva venta"'));
  assert.ok(uiSmokeSource.includes("def accept_ls_fusion_confirmation"));
  assert.ok(uiSmokeSource.includes('page.locator(".modal.show")'));
  assert.ok(uiSmokeSource.includes('modal.locator(".modal-footer button.btn-primary")'));
  assert.ok(uiSmokeSource.includes('affirmative_label != "Sí"'));
  assert.ok(uiSmokeSource.includes("UI_GWT_CONFIRMATION_ACCEPTED=true"));
  const closeMessageHelperStart = uiSmokeSource.indexOf("def dismiss_ls_fusion_message");
  const closeMessageHelperEnd = uiSmokeSource.indexOf("def activate_open_form_tab", closeMessageHelperStart);
  assert.ok(closeMessageHelperStart >= 0 && closeMessageHelperEnd > closeMessageHelperStart);
  const closeMessageHelper = uiSmokeSource.slice(closeMessageHelperStart, closeMessageHelperEnd);
  assert.ok(closeMessageHelper.includes("def inspect_matching_modals() -> dict[str, Any]:"));
  assert.ok(closeMessageHelper.includes('document.querySelectorAll(".modal.show")'));
  assert.ok(closeMessageHelper.includes('document.querySelectorAll("body *")'));
  assert.ok(closeMessageHelper.includes("const messageElements ="));
  assert.ok(closeMessageHelper.includes("const closeCandidates ="));
  assert.ok(closeMessageHelper.includes("const pairs = []"));
  assert.ok(closeMessageHelper.includes("root.contains(messageElement)"));
  assert.ok(closeMessageHelper.includes("rootCloseButtons.length !== 1"));
  assert.ok(closeMessageHelper.includes('kind: "generic"'));
  assert.ok(closeMessageHelper.includes("messageCandidateCount"));
  assert.ok(closeMessageHelper.includes("closeCandidateCount"));
  assert.ok(closeMessageHelper.includes("buttonHit(button)"));
  assert.ok(closeMessageHelper.includes('modal.querySelectorAll(".modal-body")'));
  assert.ok(closeMessageHelper.includes('modal.querySelectorAll(".modal-footer button")'));
  assert.ok(closeMessageHelper.includes("const cssVisible = element =>"));
  assert.ok(closeMessageHelper.includes('style.display === "none"'));
  assert.ok(closeMessageHelper.includes("const box = element =>"));
  assert.ok(closeMessageHelper.includes("const hasOwnBox = rect => rect.width > 0 && rect.height > 0"));
  assert.ok(closeMessageHelper.includes("document.elementFromPoint(rect.centerX, rect.centerY)"));
  assert.ok(closeMessageHelper.includes("text.includes(expectedText)"));
  assert.ok(closeMessageHelper.includes("matches.push({"));
  assert.ok(!closeMessageHelper.includes("current.getBoundingClientRect()"),
    "Un ancestro sin caja propia no debe ocultar por sí solo un descendiente que se dibuja por overflow.");
  assert.ok(closeMessageHelper.includes("if len(matching_modals) > 1:"));
  assert.ok(closeMessageHelper.includes("if len(matching_modals) == 1:"));
  assert.ok(closeMessageHelper.includes("confirmed_state = inspect_matching_modals()"));
  assert.ok(closeMessageHelper.includes("confirmed_buttons = ["));
  assert.ok(closeMessageHelper.includes('confirmed_buttons[0]["text"] != "Cerrar"'));
  assert.ok(closeMessageHelper.includes('"receivesPointer"'));
  assert.ok(closeMessageHelper.includes("page.mouse.click(x, y)"));
  assert.ok(closeMessageHelper.includes("after_click = inspect_matching_modals()"));
  assert.ok(closeMessageHelper.includes('modal_candidates = page.locator(".modal.show")'));
  assert.ok(!closeMessageHelper.includes("candidate_body.is_visible()"));
  assert.ok(closeMessageHelper.includes("UI_CASH_EXPENSE_CLOSE_BLOCK_MESSAGE_BUTTON=Cerrar"));
  assert.ok(closeMessageHelper.includes("UI_CASH_EXPENSE_CLOSE_BLOCK_MESSAGE_DISMISSED=true"));
  assert.ok(!closeMessageHelper.includes('modal.locator(".modal-footer button.btn-primary")'),
    "El MESSAGE neutral sólo debe cerrarse con su botón Cerrar, no como un CONFIRM Sí/No.");
  assert.ok(!uiSmokeSource.includes('page.once("dialog", accept_session_close_dialog)'));
  assert.ok(uiSmokeSource.includes('page.get_by_text("Turno", exact=True)'));
  assert.ok(uiSmokeSource.includes("visible_session_tabs"));
  assert.ok(uiSmokeSource.includes("UI_SESSION_TAB_VISIBLE_MATCHES="));
  assert.ok(uiSmokeSource.includes("UI_SESSION_TAB_CANDIDATES="));
  const posSessionReadyHelper = uiSmokeSource
    .split("def wait_until_pos_session_ready(")[1]
    ?.split("\ndef select_pos_register(", 1)[0] ?? "";
  assert.ok(posSessionReadyHelper.includes("visibleSessionNumberLabels"));
  assert.ok(posSessionReadyHelper.includes("visibleSessionCloseActions"));
  assert.ok(posSessionReadyHelper.includes("visibleCashBalanceLabels"));
  assert.match(
    posSessionReadyHelper,
    /locator = page\.get_by_text\(exact_text,\s*exact=True\)/,
    "El contador debe usar coincidencia de texto exacta."
  );
  assert.match(
    posSessionReadyHelper,
    /if locator\.nth\(index\)\.is_visible\(\)/,
    "El contador debe excluir nodos que existen en el DOM pero no son visibles."
  );
  assert.match(
    posSessionReadyHelper,
    /last_state\["visibleSessionNumberLabels"\]\s*=\s*visible_exact_text_count\(\s*"Número de turno"\s*\)/,
    "El número de turno debe alimentar el marcador visible correspondiente."
  );
  assert.match(
    posSessionReadyHelper,
    /last_state\["visibleSessionCloseActions"\]\s*=\s*visible_exact_text_count\(\s*"Cerrar turno"\s*\)/,
    "La acción de cierre debe alimentar el marcador visible correspondiente."
  );
  assert.match(
    posSessionReadyHelper,
    /last_state\["visibleCashBalanceLabels"\]\s*=\s*visible_exact_text_count\(\s*"Efectivo disponible"\s*\)/,
    "El saldo disponible debe alimentar el marcador visible correspondiente."
  );
  assert.ok(!posSessionReadyHelper.includes("h6.caption-panel-header"),
    "La aceptación debe comprobar los controles visibles reales, no un encabezado ausente en el panel POS.");
  assert.ok(posSessionReadyHelper.includes("is_loading"));
  assert.ok(posSessionReadyHelper.includes("stable_reads >= 2"));
  assert.ok(posSessionReadyHelper.includes('visible_session_tabs = visible_tab_bar_items(page, "Turno")'));
  assert.ok(posSessionReadyHelper.includes("visible_session_tabs"));
  assert.ok(posSessionReadyHelper.includes("session_tab.click(no_wait_after=True)"));
  assert.ok(posSessionReadyHelper.includes("session_tab_activated = True"));
  assert.ok(posSessionReadyHelper.includes("SESSION_TAB_ACTIVATED=true"));
  assert.ok(posSessionReadyHelper.includes("SESSION_PANEL_MARKERS_READY"));
  assert.ok(posSessionReadyHelper.includes("len(visible_session_tabs) > 1"),
    "El retorno al POS debe fallar de forma explícita si hay más de una pestaña Turno visible.");
  assert.ok(uiSmokeSource.includes('wait_until_pos_session_ready(page, "UI_CASH_EXPENSE_REPORT_POS")'));
  assert.ok(uiSmokeSource.includes('print("UI_CASH_EXPENSE_REPORT_POS_SESSION_READY=true")'));
  assert.ok(
    uiSmokeSource.indexOf('wait_until_pos_session_ready(page, "UI_CASH_EXPENSE_REPORT_POS")') <
      uiSmokeSource.indexOf('print("UI_CASH_EXPENSE_REPORT_RETURNED_TO_POS=true")'),
    "El smoke no debe declarar el retorno al POS antes de que el panel nativo esté listo."
  );
  assert.ok(uiSmokeSource.includes("UI_SESSION_TAB_ACTIVATED=true"));
  assert.ok(uiSmokeSource.includes('activate_open_form_tab(page, "Ventas del turno")'));
  assert.ok(!uiSmokeSource.includes('sales_list_tab = page.get_by_text("Ventas del turno", exact=True)'));
  assert.ok(uiSmokeSource.includes('page.locator(".forms-container .tab-bar .nav-item.nav-link")'));
  assert.ok(uiSmokeSource.includes("item.exactText && item.visible && item.tabBarFound"));
  assert.ok(uiSmokeSource.includes('GRID(si)'));
  assert.ok(uiSmokeSource.includes('sales_grids = page.locator(\'[lsfusion-container="GRID(si)"]\')'));
  assert.ok(uiSmokeSource.includes('for grid_index in range(sales_grid_match_count):'));
  assert.ok(uiSmokeSource.includes('sales_grids.nth(grid_index).is_visible()'));
  assert.ok(uiSmokeSource.includes('sales_grid = sales_grids.nth(sales_grid_index)'));
  assert.ok(uiSmokeSource.includes('UI_SESSION_SALES_GRID_VISIBLE_INDEXES='));
  assert.ok(uiSmokeSource.includes('PROPERTY(return(s,si))'));
  assert.ok(!uiSmokeSource.includes('PROPERTY(return(s, si))'));
  assert.ok(uiSmokeSource.includes('sales_grid.locator("tr.data-grid-row.table-active")'));
  assert.ok(uiSmokeSource.includes("page.wait_for_function("));
  assert.ok(uiSmokeSource.includes("return rows.length === 1 && selectedRows.length === 1;"));
  assert.ok(uiSmokeSource.includes("sales_row_count = sales_rows.count()"));
  assert.ok(uiSmokeSource.includes("selected_row_count = selected_rows.count()"));
  assert.ok(uiSmokeSource.includes("La grilla nativa del turno no se estabilizó"));
  assert.ok(uiSmokeSource.includes("action.is_enabled()"));
  assert.ok(uiSmokeSource.includes("UI_SESSION_RETURN_ACTION_FOUND=true"));
  assert.ok(uiSmokeSource.includes("UI_SESSION_RETURN_ACTION_VISIBLE=true"));
  assert.ok(uiSmokeSource.includes("UI_SESSION_RETURN_ACTION_ENABLED=true"));
  assert.ok(uiSmokeSource.includes("UI_RETURN_ACTION_DOM_INSPECTED=true"));
  assert.ok(uiSmokeSource.includes("def verify_native_return_draft("));
  assert.ok(uiSmokeSource.includes('page, "PROPERTY(return(s,si))", "Devolver", snapshot_label'));
  assert.ok(uiSmokeSource.includes("def find_unique_visible_native_action("));
  assert.ok(uiSmokeSource.includes("import re"), "El normalizador requiere el módulo estándar re.");
  assert.ok(uiSmokeSource.includes('marker = re.sub(r"[^A-Z0-9]+", "_", expected_label.upper()).strip("_")'));
  assert.ok(uiSmokeSource.includes('"PROPERTY(close(s))"'));
  assert.ok(uiSmokeSource.includes('"Cerrar turno"'));
  assert.ok(uiSmokeSource.includes('find_unique_visible_native_action(\n                    page,\n                    "PROPERTY(close(s))",'));
  assert.ok(uiSmokeSource.includes("visible_stable_indexes"));
  assert.ok(uiSmokeSource.includes("len(visible_stable_indexes) == 1"));
  assert.ok(uiSmokeSource.includes("AMBIGUOUS_VISIBLE_STABLE_ACTION=true"));
  assert.ok(uiSmokeSource.includes("def find_unique_visible_return_action(page: Any, snapshot_label: str)"));
  assert.ok(uiSmokeSource.includes("action.is_visible()"));
  assert.ok(uiSmokeSource.includes("action.is_enabled()"));
  assert.ok(uiSmokeSource.includes("len(visible_indexes) != 1"));
  assert.ok(uiSmokeSource.includes('find_unique_visible_return_action(\n                    page, "UI_SESSION_RETURN_ACTION_NOT_UNIQUE"'));
  assert.ok(uiSmokeSource.includes('find_unique_visible_return_action(\n        page, "UI_RETURN_DRAFT_ACTION_NOT_AVAILABLE"'));
  assert.ok(uiSmokeSource.includes('UI_NATIVE_ACTION_{marker}_VISIBLE_INDEXES='));
  assert.ok(uiSmokeSource.includes("actual_label != expected_label"));
  assert.ok(uiSmokeSource.includes("or \"is-readonly\" in action_class"));
  assert.ok(uiSmokeSource.includes('button[lsfusion-container="PROPERTY(posPayment(s,b))"]'));
  assert.ok(uiSmokeSource.includes("UI_RETURN_ACTION_CLICKED=true"));
  assert.ok(uiSmokeSource.includes("UI_RETURN_DRAFT_GRID_RENDERED=true"));
  assert.ok(uiSmokeSource.includes("UI_RETURN_DRAFT_PAYMENT_ACTION_PRESENT=true"));
  assert.ok(uiSmokeSource.includes('page, "posPayment(s,b)", "Pago devolución"'));
  assert.ok(uiSmokeSource.includes('payment_grid_candidates = page.locator(\'[lsfusion-container="GRID(pm)"]\')'));
  assert.ok(uiSmokeSource.includes("UI_RETURN_PAYMENT_DIALOG_ROWS="));
  assert.ok(uiSmokeSource.includes('cash_rows = payment_grid.locator('));
  assert.ok(uiSmokeSource.includes('cash_row.locator("td").all_inner_texts()'));
  assert.ok(uiSmokeSource.includes('page, "posPaymentReturnPressC(pm)", "Limpiar importe de reintegro"'));
  assert.ok(uiSmokeSource.includes('f"posPaymentReturnPress{digit}(pm)"'));
  assert.ok(uiSmokeSource.includes("UI_RETURN_PAYMENT_KEYPAD_AMOUNT_ENTERED=true"));
  assert.ok(uiSmokeSource.includes('page, "overFormOk", "Confirmar reintegro"'));
  assert.ok(uiSmokeSource.includes("UI_RETURN_PAYMENT_CONFIRM_ACTION_CLICKED=true"));
  assert.ok(uiSmokeSource.includes("UI_NATIVE_RETURN_PAYMENT_RECONCILIATION="));
  assert.ok(uiSmokeSource.includes("UI_NATIVE_RETURN_LEDGER_RECONCILED=true"));
  assert.ok(uiSmokeSource.includes("UI_NATIVE_RETURN_STOCK_REENTERED=true"));
  assert.ok(uiSmokeSource.includes("UI_NATIVE_RETURN_COMPLETED_END_TO_END=true"));
  assert.ok(uiSmokeSource.includes('"-return-payment-filled"'));
  assert.ok(uiSmokeSource.includes('"-return-payment-confirmed"'));
  const restoredReceiptBlock = uiSmokeSource
    .split('print("UI_NATIVE_RETURN_PAYMENT_RECONCILED=true")')[1]
    ?.split('after = read_session_state("after")')[0] ?? "";
  assert.ok(restoredReceiptBlock.includes("receipt_grid_candidates = page.locator("));
  assert.ok(restoredReceiptBlock.includes("header_context = ("));
  assert.ok(restoredReceiptBlock.includes("candidate.evaluate("));
  assert.ok(restoredReceiptBlock.includes("for (let depth = 0; node && depth <= 5; depth += 1"));
  assert.ok(restoredReceiptBlock.includes('["qty", "cant.", "cantidad"].some(marker => folded.includes(marker))'));
  assert.ok(restoredReceiptBlock.includes('["price", "precio"].some(marker => folded.includes(marker))'));
  assert.ok(restoredReceiptBlock.includes("if (hasItem && hasQuantity && hasPrice)"));
  assert.ok(restoredReceiptBlock.includes('"headerSource": header_source'));
  assert.ok(restoredReceiptBlock.includes("has_item_column"));
  assert.ok(restoredReceiptBlock.includes('("qty", "cant.", "cantidad")'));
  assert.ok(restoredReceiptBlock.includes('"price" in header_folded or "precio" in header_folded'));
  assert.ok(restoredReceiptBlock.includes("has_quantity_column"));
  assert.ok(restoredReceiptBlock.includes("has_price_column"));
  assert.ok(restoredReceiptBlock.includes("UI_NATIVE_RETURN_RECEIPT_GRID_SELECTED_BY_COLUMNS=true"));
  assert.ok(!restoredReceiptBlock.includes("receipt_grid = page.locator('[lsfusion-container=\"GRID(l)\"]')"));
  assert.ok(uiSmokeSource.includes('"returnsCount": 0'));
  assert.ok(uiSmokeSource.includes('"returnsCount": 1'));
  assert.ok(uiSmokeSource.includes("UI_SESSION_CLOSE_BUTTON_VISIBLE=true"));
  assert.ok(uiSmokeSource.includes("UI_SESSION_CLOSE_ACTION_CLICKED=true"));
  assert.ok(uiSmokeSource.includes('closed_session_payload.get("sessionStatus") == "CLOSED"'));
  assert.ok(uiSmokeSource.includes('closed_session_payload.get("sessionStatus") != "CLOSED"'));
  assert.ok(uiSmokeSource.includes("UI_SESSION_CLOSE_TIMESTAMP_PERSISTED=true"));
  assert.ok(uiSmokeSource.includes("UI_SESSION_CLOSED=true"));
  assert.ok(uiSmokeSource.includes("UI_SESSION_SALES_RECONCILED=true"));
  assert.ok(uiSmokeSource.includes("UI_SESSION_CASH_RECONCILED=true"));
  assert.ok(uiSmokeSource.includes("UI_SESSION_CLOSED_SCREENSHOT"));

  // In lsFusion 6.2, CONFIRM becomes a MessageBox; YES is the unique primary button.
  assert.ok(dialogBoxHelperSource.includes("new MessageBox(caption, contents, timeout, closeCallback, options[initialValue], options)"));
  assert.ok(dialogBoxHelperSource.includes("option.isPrimary() ? FormButton.ButtonStyle.PRIMARY : FormButton.ButtonStyle.SECONDARY"));
  assert.ok(modalWindowSource.includes('GwtClientUtils.addClassName(modal, "show")'));
  assert.ok(formButtonSource.includes('GwtClientUtils.addClassName(this, "btn-primary")'));
});

test("la factura normal sin despacho mide el fallback real de SalesLedger a ItemCost", () => {
  assert.ok(noShipmentFixtureSource.includes("Invoicing.type(noShipmentInvoice) <- Invoicing.invoiceType('invoice');"));
  assert.ok(noShipmentFixtureSource.includes("Invoicing.ready(noShipmentInvoice) <- TRUE;"));
  assert.ok(noShipmentFixtureSource.includes("rubrovaCreateNoShipmentCostFallbackApi () {"));
  assert.ok(noShipmentFixtureSource.includes("rubrovaNoShipmentCostFallbackReconciliationApi () {"));
  const sourceInvoiceDeclarationIndex = noShipmentFixtureSource.indexOf("rubrovaCITestInvoice() = GROUP MAX Invoicing.Invoice i");
  const noShipmentApiIndex = noShipmentFixtureSource.indexOf("rubrovaCreateNoShipmentCostFallbackApi () {");
  assert.ok(sourceInvoiceDeclarationIndex >= 0 && noShipmentApiIndex > sourceInvoiceDeclarationIndex,
    "La factura de origen debe estar declarada antes del API que la clona; lsFusion no admite esta referencia adelantada.");
  assert.ok(noShipmentUiSource.includes("verify_no_shipment_cost_fallback(context, url)"));
  assert.ok(noShipmentUiSource.includes("UI_RESTART_PERSISTENCE_NO_SHIPMENT_COST_FALLBACK=true"));
  assert.ok(nativeSmokeSource.includes('"UI_NO_SHIPMENT_COST_FALLBACK=passed"'));
  assert.ok(nativeSmokeSource.includes('"UI_RESTART_PERSISTENCE_NO_SHIPMENT_COST_FALLBACK=true"'));
});
test("un Shipment Done sin movimientos de CostLedger por CostLocation compartida usa ItemCost", () => {
  assert.ok(nativeSalesFixtureSource.includes("rubrovaCreateSameCostLocationShipmentCostFallbackApi () {"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaSameCostLocationShipmentCostFallbackReconciliationApi () {"));
  assert.ok(nativeSalesFixtureSource.includes("Inventory.calcCost(rubrovaCISameCostRoot()) <- TRUE;"));
  assert.doesNotMatch(nativeSalesFixtureSource, /Inventory[.]parent\(sameCostRoot\)\s*<-/,
    "el root de costos compartido debe permanecer fuera del árbol del depósito general de la fixture");
  assert.ok(nativeSalesFixtureSource.includes("Inventory.parent(sameCostSource) <- rubrovaCISameCostRoot();"));
  assert.ok(nativeSalesFixtureSource.includes("Inventory.parent(sameCostDestination) <- rubrovaCISameCostRoot();"));
  const sameCostLocationNames = nativeSalesFixtureSource.split("\n")
    .filter(line => line.includes("Inventory.name(sameCost"))
    .map(line => { const start = line.indexOf("<- '"); const end = line.lastIndexOf("';"); return start >= 0 && end > start ? line.slice(start + 4, end) : null; });
  assert.equal(sameCostLocationNames.length, 3);
  assert.ok(sameCostLocationNames.every(name => name && [...name].length <= 30), "las ubicaciones de prueba deben respetar el límite Inventory.name de 30 caracteres");
  assert.ok(nativeSalesFixtureSource.includes("Inventory.location(sameCostSeed) <- rubrovaCISameCostSource();"));
  assert.ok(nativeSalesFixtureSource.includes("Inventory.location(sameCostSeedLine) <- rubrovaCISameCostSource();"));
  assert.ok(nativeSalesFixtureSource.includes("Inventory.shipmentType('transfer')"));
  assert.ok(nativeSalesFixtureSource.includes("Inventory.done(sameCostShipmentLine) <- 1;"));
  assert.ok(nativeSalesFixtureSource.includes("Invoicing.invoiceLine(sameCostShipmentLine) <- rubrovaCISameCostInvoiceLine();"));
  assert.ok(nativeSalesFixtureSource.includes("Inventory.outCostLedger(sl)"));
  assert.ok(nativeSalesFixtureSource.includes("Inventory.inCostLedger(sl)"));
  assert.ok(nativeSalesFixtureSource.includes(
    "Inventory.amount(Inventory.outCostLedger(Inventory.ShipmentLine sl))\n    IF Inventory.shipment(sl)"
  ));
  assert.ok(nativeSalesFixtureSource.includes(
    "Inventory.amount(Inventory.inCostLedger(Inventory.ShipmentLine sl))\n    IF Inventory.shipment(sl)"
  ));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaCISameCostSalesLedgerCostAmount()"));
  assert.ok(shipmentCostSourceForReporting.includes(
    "NOT costLocation(location(shipment(line))) = costLocation(toLocation(shipment(line)))"
  ));
  assert.ok(uiSmokeSource.includes("verify_same_cost_location_shipment_cost_fallback(context, url)"));
  assert.ok(uiSmokeSource.includes("UI_SAME_COST_LOCATION_SHIPMENT_FALLBACK=passed"));
  assert.ok(uiSmokeSource.includes("UI_RESTART_PERSISTENCE_SAME_COST_LOCATION_SHIPMENT_FALLBACK=true"));
  assert.ok(nativeSmokeSource.includes('"UI_SAME_COST_LOCATION_SHIPMENT_FALLBACK=passed"'));
  assert.ok(nativeSmokeSource.includes('"UI_RESTART_PERSISTENCE_SAME_COST_LOCATION_SHIPMENT_FALLBACK=true"'));
});

test("GWT resuelve SimpleBeanEditorDriver con validation-api binaria y fuentes", () => {
  const validationDependencies = webClientPomSource
    .split("<dependency>").slice(1)
    .map(dependency => dependency.split("</dependency>", 1)[0])
    .filter(dependency => dependency.includes("<groupId>javax.validation</groupId>")
      && dependency.includes("<artifactId>validation-api</artifactId>"));
  assert.equal(validationDependencies.length, 2, "GWT debe recibir el JAR binario y el JAR de fuentes.");
  assert.ok(validationDependencies.every(dependency => dependency.includes("<version>${validation.api.version}</version>")));
  assert.ok(webClientPomSource.includes("<validation.api.version>1.0.0.GA</validation.api.version>"),
    "GWT 2.10 debe compilar con Bean Validation 1.0: su validador cliente no es compatible con 1.1.");
  assert.ok(validationDependencies.every(dependency => dependency.includes("<scope>provided</scope>")),
    "El classpath de GWT debe usar API 1.0 y ninguna de esas dependencias debe copiarse al WAR.");
  const runtimeValidationCopyIndex = webClientPomSource.indexOf("<id>validation-api-runtime-copy</id>");
  const warPluginIndex = webClientPomSource.indexOf('<artifactId>maven-war-plugin</artifactId>');
  assert.ok(runtimeValidationCopyIndex >= 0 && runtimeValidationCopyIndex < warPluginIndex);
  const runtimeValidationCopy = webClientPomSource.slice(runtimeValidationCopyIndex, warPluginIndex);
  assert.ok(runtimeValidationCopy.includes("<phase>prepare-package</phase>"));
  assert.ok(runtimeValidationCopy.includes("<version>1.1.0.Final</version>"));
  assert.ok(runtimeValidationCopy.includes("<outputDirectory>${project.build.directory}/validation-api-runtime</outputDirectory>"),
    "La API 1.1 debe copiarse a staging fuera del directorio que el plugin WAR reconstruye.");
  assert.ok(!runtimeValidationCopy.includes("${war.explodedDir}/WEB-INF/lib"),
    "La ejecución de copia no debe escribir directamente en el directorio temporal del WAR.");
  assert.ok(webClientPomSource.includes('<artifactId>maven-war-plugin</artifactId>'));
  assert.ok(webClientPomSource.includes('<goal>war</goal>'));
  const warResourcesStart = webClientPomSource.indexOf("<webResources>", warPluginIndex);
  const warResourcesEnd = webClientPomSource.indexOf("</webResources>", warResourcesStart);
  assert.ok(warResourcesStart > warPluginIndex && warResourcesEnd > warResourcesStart,
    "El plugin WAR debe incorporar explícitamente el staging al artefacto final.");
  const warResources = webClientPomSource.slice(warResourcesStart, warResourcesEnd);
  assert.ok(warResources.includes("<directory>${project.build.directory}/validation-api-runtime</directory>"));
  assert.ok(warResources.includes("<targetPath>WEB-INF/lib</targetPath>"));
  assert.ok(warResources.includes("<filtering>false</filtering>"));
  assert.ok(warResources.includes("<include>validation-api-1.1.0.Final.jar</include>"));
});
test("el cliente GWT compila la variante española y expone Sí/No", () => {
  assert.ok(gwtModuleSource.includes('<extend-property name="locale" values="ru,en,be,uk,es"/>'));
  assert.ok(gwtModuleSource.includes('<set-property name="locale" value="ru,en,be,uk,es"/>'));
  const messages = parseProperties(spanishGwtMessagesSource);
  assert.equal(messages.get("yes"), "Sí");
  assert.equal(messages.get("no"), "No");
  assert.ok(sourcePatch.includes("GWT_MESSAGES_SOURCE"));
  assert.ok(sourcePatch.includes("GWT_MESSAGES_TARGET"));
});

test("los botones de confirmación del cliente GWT están localizados al español", () => {
  const entries = parseProperties(spanishGwtMessagesSource);
  assert.equal(entries.get("yes"), "Sí");
  assert.equal(entries.get("no"), "No");
  assert.equal(entries.get("ok"), "Aceptar");
  assert.equal(entries.get("cancel"), "Cancelar");
  for (const [key, value] of [
    ["formGridExport", "Exportar"],
    ["formGridPreferences", "Preferencias de la grilla"],
    ["busyDialogLoading", "Cargando"],
    ["formFilterAddCondition", "Agregar condición"],
    ["rmiConnectionLost", "Conexión perdida"]
  ]) assert.equal(entries.get(key), value, "Traducción GWT incorrecta: " + key);
  assert.deepEqual(
    parseProperties(spanishGwtMessagesVendor),
    entries,
    "El bundle español generado dentro del cliente GWT debe coincidir con la fuente Rubrova."
  );
  assert.ok(sourcePatch.includes("GWT_MESSAGES_SOURCE"));
  assert.ok(sourcePatch.includes("GWT_MESSAGES_TARGET"));
});

test("los mensajes críticos del motor servidor están localizados al español", () => {
  const entries = parseProperties(spanishServerMessagesSource);
  assert.deepEqual(
    parseProperties(spanishServerMessagesVendor),
    entries,
    "El bundle español generado para el servidor debe coincidir con la fuente Rubrova."
  );
  assert.equal(entries.get("form.instance.do.you.really.want.to.take.action"), "¿Confirma que desea ejecutar la acción");
  assert.equal(entries.get("form.instance.do.you.really.want.to.edit.property"), "¿Confirma que desea editar la propiedad");
  assert.equal(entries.get("form.instance.changes.saved"), "Los cambios se guardaron correctamente...");
  assert.equal(entries.get("form.do.you.really.want.to.undo.changes"), "¿Desea deshacer los cambios?");
  for (const [key, value] of [
    ["logics.delete", "Eliminar"],
    ["navigator.account", "Cuenta"],
    ["navigator.administration", "Administración"],
    ["navigator.pin.mode", "Fijar paneles de navegación"],
    ["authentication.color.theme", "Tema de color"],
    ["reflection.find.navigator", "Buscar"],
    ["service.setting", "Configuración"],
    ["master.data.master.data", "Datos maestros"],
    ["system.group.base", "Atributos"],
    ["system.events.design", "Diseño"],
    ["system.events.auto.mode", "Tema automático"],
    ["system.events.navigator.pin.navbar", "Fijar barra de navegación"],
    ["messenger.chat", "Mensajes"]
  ]) assert.equal(entries.get(key), value, "Traducción incorrecta: " + key);
  assert.ok(sourcePatch.includes("SERVER_MESSAGES_SOURCE"));
  assert.ok(sourcePatch.includes("SERVER_MESSAGES_TARGET"));
});

test("la pantalla de acceso y los errores web usan el bundle español ServerMessages", () => {
  const entries = parseProperties(spanishWebMessagesSource);
  assert.deepEqual(
    parseProperties(spanishWebMessagesVendor),
    entries,
    "El bundle español incluido en el cliente web debe coincidir con su fuente Rubrova."
  );
  for (const [key, value] of [
    ["sign.in", "Ingresar"],
    ["sign.in.title", "Ingresar"],
    ["login", "Usuario"],
    ["password", "Contraseña"],
    ["password.forgot", "¿Olvidaste tu contraseña?"],
    ["register", "Registrarse"],
    ["run.desktop.client", "Abrir cliente de escritorio"],
    ["app.server.unavailable", "El servidor de aplicación no está disponible"],
    ["internal.server.error", "Error interno del servidor"]
  ]) assert.equal(entries.get(key), value, "Mensaje web sin traducción: " + key);
  assert.ok(serverMessagesClass.includes('LocalizeUtils.getBundle("ServerMessages", locale)'));
  assert.ok(sourcePatch.includes("SERVER_TEXT_MESSAGES_SOURCE"));
  assert.ok(sourcePatch.includes("SERVER_TEXT_MESSAGES_TARGET"));
});

test("el POS separa la cuenta central del cajón y aísla las cuentas del fixture de reintegros", () => {
  assert.ok(paymentMethodSource.includes("CONSTRAINT account(Pos p) = cashAccount(p)"));
  assert.ok(paymentMethodSource.includes("La cuenta central de caja no puede ser la misma que la cuenta de efectivo"));
  assert.ok(paymentMethodSource.includes("cashBalance 'Cash at the checkout' (Pos p) = balance(cashAccount(p));"));
  assert.ok(sourcePatch.includes("CASH_ACCOUNT_REQUIRED_MARKER"));
  assert.ok(sourcePatch.includes("CASH_ACCOUNT_ANCHOR"));
  assert.ok(runtimeSmokeSource.includes("centralCashAccountName = Retail.nameAccount"));
  assert.ok(uiSmokeSource.includes("UI_POS_CASH_ACCOUNTS_DISTINCT=true"));
  assert.ok(runtimeWorkflowSource.includes("CONSTRAINT account(Pos p) = cashAccount(p)"));
  const bankScopeStart = nativeRetailFixtureSource.indexOf("NEW bankCI = Bank {");
  const cardAccountScopeStart = nativeRetailFixtureSource.indexOf("NEW cardAccountCI = BankAccount {");
  const cashRegisterScopeStart = nativeRetailFixtureSource.indexOf("NEW cashRegisterCI = Pos {");
  const refundCentralScopeStart = nativeRetailFixtureSource.indexOf("NEW refundCentralAccountCI = CashAccount {");
  const refundCashScopeStart = nativeRetailFixtureSource.indexOf("NEW refundCashAccountCI = CashAccount {");
  const refundCardScopeStart = nativeRetailFixtureSource.indexOf("NEW refundCardAccountCI = BankAccount {");
  const refundRegisterScopeStart = nativeRetailFixtureSource.indexOf("NEW refundCashRegisterCI = Pos {");
  assert.ok(
    bankScopeStart >= 0 && cardAccountScopeStart > bankScopeStart &&
    cashRegisterScopeStart > cardAccountScopeStart && refundCentralScopeStart > cashRegisterScopeStart &&
    refundCashScopeStart > refundCentralScopeStart && refundCardScopeStart > refundCashScopeStart &&
    refundRegisterScopeStart > refundCardScopeStart,
    "La caja principal debe crearse primero y la cadena de reintegros después, manteniendo los ámbitos anidados."
  );
  const bankBodyDepth = braceDepthAt(nativeRetailFixtureSource, bankScopeStart) + 1;
  for (const [declaration, expectedDepth] of [
    ["NEW cardAccountCI = BankAccount {", bankBodyDepth],
    ["NEW cashRegisterCI = Pos {", bankBodyDepth + 1],
    ["NEW refundCentralAccountCI = CashAccount {", bankBodyDepth],
    ["NEW refundCashAccountCI = CashAccount {", bankBodyDepth + 1],
    ["NEW refundCardAccountCI = BankAccount {", bankBodyDepth + 2],
    ["NEW refundCashRegisterCI = Pos {", bankBodyDepth + 3]
  ]) {
    const declarationStart = nativeRetailFixtureSource.indexOf(declaration);
    assert.ok(declarationStart >= 0, "Falta " + declaration);
    assert.equal(
      braceDepthAt(nativeRetailFixtureSource, declarationStart),
      expectedDepth,
      declaration + " debe quedar anidada en el NEW que declara los parámetros que consume."
    );
  }
  assert.ok(nativeRetailFixtureSource.includes("account(refundCashRegisterCI) <- refundCentralAccountCI;"));
  assert.ok(nativeRetailFixtureSource.includes("account(refundCashRegisterCI, PaymentMethod pm) <- refundCashAccountCI WHERE pm = cashPaymentMethod();"));
  assert.ok(nativeRetailFixtureSource.includes("account(refundCashRegisterCI, PaymentMethod pm) <- refundCardAccountCI WHERE id(pm) = 'card';"));
  assert.ok(!nativeRetailFixtureSource.includes("account(refundCashRegisterCI, PaymentMethod pm) <- cashAccountCI"));
  assert.ok(!nativeRetailFixtureSource.includes("account(refundCashRegisterCI, PaymentMethod pm) <- cardAccountCI"));
});

test("MyCompany guarda cambios pendientes antes de abrir NEWSESSION en acciones documentales", () => {
  const expectedPaths = [
    "vendor/mycompany/src/main/lsfusion/crm/leads/Lead.lsf",
    "vendor/mycompany/src/main/lsfusion/fleet/vehicles/service/VehicleService.lsf",
    "vendor/mycompany/src/main/lsfusion/inventory/receipts/Receipt.lsf",
    "vendor/mycompany/src/main/lsfusion/inventory/receipts/ReceiptScrap.lsf",
    "vendor/mycompany/src/main/lsfusion/inventory/receipts/shipment/ReceiptShipment.lsf",
    "vendor/mycompany/src/main/lsfusion/inventory/scraps/Scrap.lsf",
    "vendor/mycompany/src/main/lsfusion/inventory/shipments/Shipment.lsf",
    "vendor/mycompany/src/main/lsfusion/inventory/shipments/receipt/ShipmentReceipt.lsf",
    "vendor/mycompany/src/main/lsfusion/invoicing/bills/Bill.lsf",
    "vendor/mycompany/src/main/lsfusion/invoicing/invoices/Invoice.lsf",
    "vendor/mycompany/src/main/lsfusion/manufacturing/bom/Bom.lsf",
    "vendor/mycompany/src/main/lsfusion/manufacturing/orders/ManufacturingOrder.lsf",
    "vendor/mycompany/src/main/lsfusion/manufacturing/orders/scrap/ManufacturingOrderScrap.lsf",
    "vendor/mycompany/src/main/lsfusion/masterdata/items/products/Product.lsf",
    "vendor/mycompany/src/main/lsfusion/masterdata/items/services/ServiceP.lsf",
    "vendor/mycompany/src/main/lsfusion/projectManagement/timeEntries/TimeEntry.lsf",
    "vendor/mycompany/src/main/lsfusion/purchase/orders/PurchaseOrder.lsf",
    "vendor/mycompany/src/main/lsfusion/purchase/pricelists/PurchasePricelist.lsf",
    "vendor/mycompany/src/main/lsfusion/region/pl/invoicing/ksef/invoices/KSeFInvoiceSend.lsf",
    "vendor/mycompany/src/main/lsfusion/sales/orders/SalesOrder.lsf",
    "vendor/mycompany/src/main/lsfusion/sales/pricelists/SalesPricelist.lsf"
  ];
  assert.equal(expectedPaths.length, 21);
  assert.ok(sourcePatch.includes("NEWSESSION_GUARD_TARGETS"));
  assert.ok(sourcePatch.includes("def apply_newsession_guards()"));
  assert.ok(sourcePatch.includes("remainder.startswith(expected_guard)"));
  for (const path of expectedPaths) assert.ok(sourcePatch.includes(path), "Falta el backport: " + path);
  assert.ok(sourcePatch.includes("9dca1499bd4e2615d34983fe77c2927560fd5f9b"));
});

test("las búsquedas de cuenta de caja restringen la clase CashAccount", () => {
  assert.ok(cashAccountSource.includes("WHERE a IS CashAccount AND holder(a) = p IF countCashAccount(p) = 1"));
  assert.ok(cashAccountSource.includes("WHERE a IS CashAccount AND holder(a) = legalEntity(e) AND responsible(a) = e"));
  assert.ok(sourcePatch.includes("CASH_ACCOUNT_QUERY_REPLACEMENTS"));
  assert.ok(sourcePatch.includes("def apply_cash_account_query_filters()"));
});

test("la búsqueda de cuenta bancaria restringe la clase BankAccount", () => {
  assert.ok(bankAccountSource.includes("WHERE a IS BankAccount AND holder(a) = p IF countBankAccount(p) = 1;"));
  assert.ok(sourcePatch.includes("BANK_ACCOUNT_QUERY_REPLACEMENTS"));
  assert.ok(sourcePatch.includes("a IS BankAccount AND holder(a) = p IF countBankAccount(p) = 1;"));
  assert.ok(sourcePatch.includes("def apply_bank_account_query_filters()"));
  assert.ok(sourcePatch.includes("if not apply_bank_account_query_filters():"));
});

test("el historial de facturas y compras registra los cambios de impuestos por línea", () => {
  assert.ok(billSource.includes("@defineDocHistoryLineProperty(bill, BillLine, untaxedAmount, '{Amount}', nameItem);"));
  assert.ok(invoiceSource.includes("@defineDocHistoryLineProperty(invoice, InvoiceLine, untaxedAmount, '{Amount}', nameItem);"));
  assert.ok(sourcePatch.includes("TAX_HISTORY_TARGETS"));
  assert.ok(sourcePatch.includes("@defineDocHistoryLineProperty(bill, BillLine, taxes, 'Taxes', nameItem);"));
  assert.ok(sourcePatch.includes("@defineDocHistoryLineProperty(invoice, InvoiceLine, taxes, 'Taxes', nameItem);"));
  assert.ok(sourcePatch.includes("def apply_tax_history_line_tracking()"));
  assert.ok(sourcePatch.includes("if not apply_tax_history_line_tracking():"));
});

test("el navegador de atributos usa el caption español y Numerators se traduce desde el motor", () => {
  assert.ok(itemAttributeSource.includes("FORM attributes '{Attributes}'"));
  assert.ok(!itemAttributeSource.includes("FORM attributes 'Attributes'"));
  assert.ok(sourcePatch.includes("ITEM_ATTRIBUTE_NAVIGATION_TARGET"));
  assert.ok(sourcePatch.includes("def apply_item_attribute_navigation_caption()"));
  assert.ok(sourcePatch.includes("if not apply_item_attribute_navigation_caption():"));
  assert.equal(parseProperties(bundle).get("Attributes"), "Atributos");
  const serverEntries = parseProperties(spanishServerMessagesSource);
  assert.equal(serverEntries.get("numerator.numerators"), "Numeradores");
  assert.equal(serverEntries.get("numerator.numerator"), "Numerador");
});

test("los gastos de caja reutilizan OutgoingPayment sin duplicar transferencias ni ledger", () => {
  assert.ok(outgoingPaymentTypeSource.includes("interpay 'Internal payment' = DATA BOOLEAN (OutgoingPaymentType);"));
  assert.ok(outgoingPaymentTypeSource.includes("cash 'Cash account' = DATA BOOLEAN (OutgoingPaymentType);"));
  assert.ok(outgoingPaymentTypeSource.includes("bank 'Bank account' = DATA BOOLEAN (OutgoingPaymentType);"));
  assert.ok(outgoingPaymentSource.includes("companyAccount = DATA Account (OutgoingPayment);"));
  assert.match(outgoingPaymentSource, /companyAccount\(OutgoingPayment p\) IS CashAccount AND NOT cash\(type\(p\)\)/);
  assert.match(outgoingPaymentSource, /companyAccount\(OutgoingPayment p\) IS BankAccount AND NOT bank\(type\(p\)\)/);
  assert.ok(outgoingPaymentDoneSource.includes("markAsDoneDraft = markAsDone"));
  assert.ok(outgoingPaymentDoneSource.includes("markAsDoneReady = markAsDone"));
  assert.ok(outgoingPaymentCanceledSource.includes("(ready(s) OR done(s)) AND NOT canceled(s)"));
  assert.ok(outgoingPaymentLedgerSource.includes("signedAmount (OutgoingPayment p) += -amount(p);"));
  assert.ok(paymentLedgerSource.includes("IF companyAccount(p) = a AND active(p) MATERIALIZED"));
  assert.match(outgoingPaymentIncomingSource, /autoCreateIncomingPayment 'Automatically create incoming payment' = DATA BOOLEAN \(OutgoingPaymentType\);/);
  assert.match(outgoingPaymentIncomingSource, /AND autoCreateIncomingPayment\(type\(op\)\) DO\s+newIncomingPayment\(op\);/);
  assert.ok(outgoingPaymentAnalyticSource.includes("@definePaymentTypeAnalytic(outgoing);"));
  assert.ok(outgoingPaymentAnalyticSource.includes("@definePaymentAnalytic(outgoing);"));
  assert.ok(analyticAccountSource.includes("WHEN LOCAL CHANGED(type(###pay###Payment p)) AND countAnalyticAccount(type(p)) = 1 DO"));
  assert.ok(analyticAccountSource.includes("The analytic account must correspond to the type of payment"));
  assert.ok(cashMovementSource.includes("session = DATA Session (OutgoingPayment) INDEXED;"));
  assert.ok(cashMovementSource.includes("session(op) <- openedSession(p);"));
  assert.ok(sessionPaymentSource.includes("paymentMethod = DATA PaymentMethod (Bill, OutgoingPayment);"));
  assert.ok(sessionPaymentSource.includes("IF session(b) = s"));
  assert.ok(posPaymentSource.includes("FOR am = (amount(PaymentMethod ppm) (-) (change(i) IF isCash(ppm))) DO NEW p = IncomingPayment {"));
  assert.ok(cashManagementPassportSource.includes("Retail.session(OutgoingPayment)"));
  assert.ok(cashManagementPassportSource.includes("no se debe volver a restar el vuelto"));
  assert.ok(cashManagementPassportSource.includes("un pago en estado **Ready ya reduce el saldo**"));
  assert.ok(cashManagementPassportSource.includes("una corrección posterior al pago necesita un movimiento compensatorio"));
  assert.ok(cashManagementPassportSource.includes("snapshot inmutable"));
  assert.ok(cashManagementPassportSource.includes("no debe generar por sí mismo un \`IncomingPayment\` ni \`OutgoingPayment\`"));
});

test("los movimientos de caja usan la clave española de fecha en lugar de un caption literal", () => {
  assert.ok(incomingPaymentSource.includes("dateTime '{Date}' = DATA DATETIME (IncomingPayment) NONULL IN id;"));
  assert.ok(outgoingPaymentSource.includes("dateTime '{Date}' = DATA DATETIME (OutgoingPayment) NONULL IN id;"));
  assert.ok(!incomingPaymentSource.includes("dateTime 'Date' = DATA DATETIME"));
  assert.ok(!outgoingPaymentSource.includes("dateTime 'Date' = DATA DATETIME"));
  assert.ok(sourcePatch.includes("CASH_MOVEMENT_DATE_CAPTION_TARGETS"));
  assert.ok(sourcePatch.includes("def apply_cash_movement_date_captions()"));
  assert.ok(sourcePatch.includes("if not apply_cash_movement_date_captions():"));
  assert.ok(bundle.includes("Date=Fecha"));
});

test("el ensamblado del runtime omite sólo los JAR de fuentes auxiliares upstream", () => {
  assert.match(sourcePatch, /SHADED_SOURCE_POM_TARGETS/);
  assert.match(sourcePatch, /SHADED_SOURCE_JAR_ENABLED/);
  assert.match(sourcePatch, /SHADED_SOURCE_JAR_DISABLED/);
  assert.match(sourcePatch, /def apply_optional_shaded_sources_guard\(\)/);
  assert.match(sourcePatch, /if not apply_optional_shaded_sources_guard\(\):/);
  assert.match(sourcePatcherTestsSource, /class ShadedSourcesPackagingGuardTests/);
  assert.match(sourcePatcherTestsSource, /test_running_shaded_sources_guard_twice_is_idempotent/);
  const platformPatchPosition = runtimeWorkflowSource.indexOf("python3 scripts/platform/apply-rubrova-source-patches.py");
  const platformBuildPosition = runtimeWorkflowSource.indexOf("mvn -B -ntp -f build/rubrova/pom.xml");
  assert.ok(platformPatchPosition >= 0 && platformBuildPosition > platformPatchPosition,
    "La plataforma debe aplicar el patcher antes de compilar.");

  const vendorPatchPosition = vendorSourceWorkflowSource.indexOf("python3 scripts/platform/apply-rubrova-source-patches.py");
  const vendorCommitPosition = vendorSourceWorkflowSource.indexOf("git add vendor/");
  assert.ok(vendorPatchPosition >= 0 && vendorCommitPosition > vendorPatchPosition,
    "La incorporación de fuentes debe versionar los ajustes Rubrova después de aplicarlos.");

  for (const relativePath of [
    "vendor/platform/build/assemble/pom.xml",
    "vendor/platform/build/platform-assemble/pom.xml"
  ]) {
    const pom = read(relativePath);
    assert.equal(
      pom.split("<createSourcesJar>false</createSourcesJar>").length - 1,
      1,
      "El snapshot Rubrova debe contener una única configuración de fuentes auxiliares desactivada."
    );
    assert.equal(
      pom.split("<createSourcesJar>true</createSourcesJar>").length - 1,
      0,
      "No se deben versionar fuentes sombreadas habilitadas después de aplicar el patcher."
    );
  }
});

test("todas las llamadas HTTP heredadas tienen un límite global efectivo", () => {
  const callHttpSource = read("vendor/platform/server/src/main/java/lsfusion/server/physics/dev/integration/external/to/CallHTTPAction.java");
  assert.match(callHttpSource, /RUBROVA_DEFAULT_EXTERNAL_HTTP_TIMEOUT_MS = 10_000L/);
  assert.match(callHttpSource, /RUBROVA_MAX_EXTERNAL_HTTP_TIMEOUT_MS = 60_000L/);
  assert.match(callHttpSource, /Math\.min\(configuredTimeout, RUBROVA_MAX_EXTERNAL_HTTP_TIMEOUT_MS\)/);
  assert.match(callHttpSource, /return RUBROVA_DEFAULT_EXTERNAL_HTTP_TIMEOUT_MS/);
  assert.match(sourcePatch, /10_000L/);
  assert.match(sourcePatch, /60_000L/);
  assert.match(sourcePatch, /REPLACEMENTS/);
  assert.match(sourcePatch, /No se aplicó el parche/);

  const sourceRoots = [
    path.join(root, "vendor/mycompany/src/main/lsfusion"),
    path.join(root, "extensions/lsfusion")
  ];
  const sourceFiles = [];
  const walk = (directory) => {
    for (const entry of readdirSync(directory, { withFileTypes: true })) {
      const fullPath = path.join(directory, entry.name);
      if (entry.isDirectory()) walk(fullPath);
      else if (entry.isFile() && entry.name.endsWith(".lsf")) sourceFiles.push(fullPath);
    }
  };
  for (const directory of sourceRoots) {
    if (existsSync(directory)) walk(directory);
  }
  const numericOverrides = [];
  let externalHttpCalls = 0;
  for (const file of sourceFiles) {
    const source = readFileSync(file, "utf8");
    externalHttpCalls += (source.match(/EXTERNAL HTTP/g) || []).length;
    for (const match of source.matchAll(/timeoutHttp\(\)\s*<-\s*(\d+)\s*;/g)) {
      numericOverrides.push({ file, value: Number(match[1]) });
    }
  }
  assert.ok(externalHttpCalls > 0, "No se inspeccionaron llamadas HTTP de los módulos integrados.");
  const unsafe = numericOverrides.filter(item => item.value < 1 || item.value > 60_000);
  assert.deepEqual(unsafe, [], "Hay módulos que exceden el máximo global de timeout HTTP.");
});


test("la API nativa de reposición sólo exporta hechos MyCompany y conserva magnitudes distintas", () => {
  assert.match(replenishmentExportSource, /^MODULE RubrovaReplenishmentExport;/m);
  assert.match(replenishmentExportSource, /^REQUIRE MyCompany;/m);
  assert.match(replenishmentExportSource, /rubrovaExportReplenishmentSource/);
  assert.match(replenishmentExportSource, /} @@api;/);
  const replenishmentApiActions = [
    ...replenishmentExportSource.matchAll(/^\w+\s+'[^']+'\s+\(\)\s*\{([\s\S]*?)^\}\s*@@api;/gm)
  ];
  assert.equal(
    replenishmentApiActions.length,
    4,
    "La exportación y las tres sondas deben seguir siendo endpoints autenticados independientes."
  );
  for (const [index, action] of replenishmentApiActions.entries()) {
    assert.match(
      action[1],
      /^\s*EXPORT JSON FROM/m,
      "El endpoint MyCompany " + (index + 1) + " debe usar EXPORT JSON FROM compatible con lsFusion 6.2."
    );
    assert.doesNotMatch(
      action[1],
      /^\s*RETURN JSON FROM/m,
      "RETURN JSON FROM no es sintaxis del RETURN sin expresión de lsFusion 6.2."
    );
  }
  for (const field of [
    "Inventory.onHand(l, p)",
    "Inventory.available(l, p)",
    "onHandNative = Inventory.onHand(l, p)",
    "availableNative = Inventory.available(l, p)",
    "OVERRIDE Inventory.available(l, p)",
    "OVERRIDE Inventory.planned(l, p)",
    "Inventory.planned(l, p)",
    "Sales.toShip(ol)",
    "Sales.order(Sales.OrderLine ol)",
    "Sales.index(ol)",
    "Sales.shippedProduct(ol)",
    "Sales.scheduledDateTime(Sales.order(ol))",
    "Sales.index(ol)",
    "Inventory.index(Inventory.line(rr))",
    "Purchase.index(Purchase.orderLine(Inventory.line(rr)))",
    "sourceLineId = (CONCAT",
    "lineId = (CONCAT",
    "Inventory.scheduledDateTime(Inventory.receipt(Inventory.line(rr)))",
    "Inventory.expected(l, p)",
    "Inventory.reserved(l, p)",
    "Inventory.ShipmentLine sl",
    "Sales.orderLine(sl)",
    "Inventory.reserved(sl)",
    "Inventory.ledgerReserved(sl)",
    "Inventory.toReserve(Inventory.shipment(sl))",
    "Inventory.ReceiptResLedger",
    "Inventory.increaseAvailableStock",
    "expectedReservationSigned = Inventory.reserved(rr)",
    "Inventory.ready(Inventory.receipt(Inventory.line(rr)))",
    "NOT Inventory.done(Inventory.receipt(Inventory.line(rr)))",
    "NOT Inventory.canceled(Inventory.receipt(Inventory.line(rr)))"
  ]) {
    assert.ok(replenishmentExportSource.includes(field), "La extracción debe incluir " + field);
  }
  assert.doesNotMatch(replenishmentExportSource, /fillAuto\s*\(/);
  assert.doesNotMatch(replenishmentExportSource, /NEW\s+\w+\s*=|DELETE\s+/);
  assert.match(replenishmentExportSource, /snapshotType = 'mycompany-replenishment-source-export'/);
  assert.match(replenishmentExportSource, /quantityPrecision = 3/);
  assert.match(replenishmentExportSource, /readOnly = TRUE/);
  assert.match(replenishmentExportSource, /asOfDateTime = currentDateTime\(\)/);
  assert.match(replenishmentExportSource, /emptyAggregatePolicy =/);
  assert.match(replenishmentExportSource, /emptyCollectionPolicy = 'collection counts are authoritative/);
  for (const countField of ["inventoryCount", "outgoingCommitmentsCount", "outgoingReservationsCount", "receiptsCount"]) {
    assert.ok(
      replenishmentExportSource.includes(countField + " = (OVERRIDE"),
      countField + " debe usar un conteo agregado con fallback explícito."
    );
    assert.ok(
      replenishmentExportSource.split(countField + " =").length - 1 >= 2,
      countField + " debe existir tanto en la exportación completa como en su sonda aislada."
    );
  }
  assert.ok(uiSmokeSource.includes("def _native_collection("));
  assert.ok(uiSmokeSource.includes("expected_count == 0"));
  assert.ok(uiSmokeSource.includes("outgoingReservationsCount"));
  assert.ok(uiSmokeSource.includes("reserveEligible"));
  assert.ok(uiSmokeSource.includes("reservedQuantityNative"));
  assert.ok(uiSmokeSource.includes("ledgerReservedQuantityNative"));
  assert.ok(uiSmokeSource.includes("Emit the exact source facts before semantic validation"));
  assert.ok(uiSmokeSource.includes("len(rows) != expected_count"));
  assert.ok(uiSmokeSource.includes("UI_REPLENISHMENT_PROBE_OUTGOING_COMMITMENTS_ROWS_JSON="));
  assert.ok(uiSmokeSource.includes("reserved > commitments_by_id[line_id] + 0.001"));
  const outgoingExportQuery = replenishmentExportSource.split("outgoingCommitments = (JSON FROM")[1]?.split("outgoingReservations = (JSON FROM")[0] ?? "";
  assert.ok(outgoingExportQuery.includes("openQuantity = Sales.toShip(ol)"));
  assert.doesNotMatch(outgoingExportQuery, /effectiveReserved|Sales\.reserved\(ol\)/,
    "La fila de Sales.OrderLine no debe calcular reservas agregadas dentro de JSON FROM.");
  const outgoingExportReservationsQuery = replenishmentExportSource.split("outgoingReservations = (JSON FROM")[1]?.split("        receipts = (JSON FROM")[0] ?? "";
  for (const field of [
    "Sales.orderLine(Inventory.ShipmentLine sl)",
    "Inventory.reserved(sl)",
    "Inventory.ledgerReserved(sl)",
    "Inventory.toReserve(Inventory.shipment(sl))",
    "reserveEligible = Inventory.toReserve(Inventory.shipment(sl))",
    "shipmentLineId = (CONCAT"
  ]) {
    assert.ok(outgoingExportReservationsQuery.includes(field), "La API debe exportar el hecho nativo " + field);
  }
  assert.doesNotMatch(outgoingExportReservationsQuery, /GROUP SUM|Sales\.reserved\(|Inventory\.lineReserved\(sl\)/,
    "La colección de reservas expone filas nativas sin agregación correlacionada.");
  const outgoingProbeQuery = replenishmentExportSource.split("rubrovaProbeOutgoingCommitments")[1]?.split("rubrovaProbeReceipts")[0] ?? "";
  assert.ok(outgoingProbeQuery.includes("outgoingReservations = (JSON FROM"));
  assert.ok(outgoingProbeQuery.includes("Inventory.reserved(sl)"));
  assert.ok(outgoingProbeQuery.includes("Inventory.ledgerReserved(sl)"));
  assert.doesNotMatch(outgoingProbeQuery, /effectiveReserved =|Sales\.reserved\(ol\)/);
  assert.equal(
    (replenishmentExportSource.match(/outgoingReservations = \(JSON FROM/g) ?? []).length,
    2,
    "Exportación y sonda deben incluir ambas las líneas nativas de reserva."
  );
  assert.equal(
    (outgoingExportQuery.match(/Sales\.OrderLine ol/g) ?? []).length,
    1,
    "Sales.OrderLine debe declararse una sola vez en la consulta de compromisos; el resto de campos reutiliza ol."
  );
  assert.ok(
    !replenishmentExportSource.includes("BPSTRING[10]"),
    "Los índices de línea deben conservar su fuente de conjunto y no quedar ocultos tras BPSTRING."
  );
  assert.match(replenishmentExportSource, /reservedQuantityNative = \(OVERRIDE Inventory\.reserved\(sl\), 0\)/);
  assert.match(replenishmentExportSource, /ledgerReservedQuantityNative = \(OVERRIDE Inventory\.ledgerReserved\(sl\), 0\)/);
  assert.doesNotMatch(replenishmentExportSource, /Inventory\.lineReserved\(sl\)/);
  assert.match(
    nativeReplenishmentFixtureSource,
    /NEWSESSION\s*\{\s*Inventory\.precheckAvailability\(rubrovaCIOutgoingShipment\(\)\);\s*APPLY;\s*\}/s,
    "El fixture debe persistir el precheck nativo en una sesión independiente antes de validar la exportación."
  );
  assert.match(replenishmentExportSource, /Inventory\.ready\(Inventory\.receipt\(Inventory\.line\(rr\)\)\)/);
  assert.match(replenishmentExportSource, /NOT Inventory\.done\(Inventory\.receipt\(Inventory\.line\(rr\)\)\)/);
  assert.match(replenishmentExportSource, /NOT Inventory\.canceled\(Inventory\.receipt\(Inventory\.line\(rr\)\)\)/);
  assert.doesNotMatch(replenishmentExportSource, /<>/);
  assert.equal(
    (replenishmentExportSource.match(/(?:sourceLineId|lineId|purchaseOrderLineId) = \(CONCAT /g) ?? []).length,
    8,
    "Todos los identificadores compuestos deben agrupar CONCAT dentro de JSON FROM para conservar los límites de columnas."
  );
  assert.doesNotMatch(
    replenishmentExportSource,
    /(?:sourceLineId|lineId|purchaseOrderLineId) = CONCAT\b/,
    "No se permite CONCAT sin paréntesis en columnas de JSON FROM."
  );
  assert.doesNotMatch(replenishmentExportSource, /(?:Sales|Purchase)\.id\(/);
  assert.doesNotMatch(replenishmentExportSource, /Inventory\.id\(Inventory\.line\(/);
  assert.doesNotMatch(replenishmentExportSource, /LONG\((?:ol|Sales\.order|Inventory\.line|Inventory\.receipt|Purchase\.order|Purchase\.orderLine)/);
  assert.match(replenishmentExportSource, /outgoingIdentity = 'Sales\.number\(Order\) \+ Sales\.index\(OrderLine\)'/);
  assert.match(replenishmentExportSource, /incomingIdentity = 'Receipt\.number \+ ReceiptLine\.index'/);
  assert.match(replenishmentExportSource, /expectedReservationSigned = Inventory\.reserved\(rr\)/);
  assert.match(replenishmentExportSource, /Inventory\.expected\(l, p\) != 0/);
  assert.match(uiSmokeSource, /verify_replenishment_source_export\(context, url\)/);
  for (const probe of [
    "rubrovaProbeInventory",
    "rubrovaProbeOutgoingCommitments",
    "rubrovaProbeReceipts"
  ]) {
    assert.ok(replenishmentExportSource.includes(probe), "Falta la sonda de diagnóstico " + probe);
    assert.ok(uiSmokeSource.includes(probe), "El smoke debe ejecutar la sonda " + probe);
  }
  assert.ok(uiSmokeSource.includes("probe_replenishment_source_sections(context, url)"));
  assert.ok(uiSmokeSource.includes("UI_REPLENISHMENT_CI_RESERVATION_DIAGNOSTICS="));
  assert.ok(uiSmokeSource.includes("UI_REPLENISHMENT_SOURCE_EXPORT_OUTGOING_ROWS="));
  for (const fragment of [
    "outgoingLinkedShipmentLineCount",
    "outgoingLinkedReservedQuantity",
    "outgoingLinkedPositiveReservedQuantity",
    "outgoingLinkedReservableReservedQuantity",
    "outgoingLinkedEffectiveReservedQuantity",
    "outgoingNativeSalesReservedQuantity",
    "outgoingNativeLedgerReservedQuantity",
    "linkedToFixtureOrder"
  ]) {
    assert.ok(!replenishmentExportSource.includes(fragment),
      "Los diagnósticos deben quedar aislados en el fixture temporal de CI.");
    assert.ok(read("scripts/platform/fixtures/RubrovaCIReplenishmentFixture.lsf").includes(fragment),
      "Falta evidencia temporal del vínculo de reserva: " + fragment);
  }
  assert.match(uiSmokeSource, /UI_REPLENISHMENT_SOURCE_EXPORT_VERIFIED=true/);
});

test("el puente nativo bloquea snapshots cuando las magnitudes MyCompany no concilian", () => {
  for (const fragment of [
    "from decimal import Decimal",
    "def _milli(",
    "if available != on_hand - planned:",
    "plannedNetReservationMilli",
    "expectedInboundMilli",
    "outgoing_reservations",
    "receipt_quantities",
    "increaseAvailableStock=true",
    "Falta una política de planificación explícita",
    "adapt_snapshot(snapshot)"
  ]) {
    assert.ok(replenishmentBridgeSource.includes(fragment), "El puente debe validar " + fragment);
  }
  for (const forbidden of ["psycopg", "psycopg2", "sqlalchemy", "requests.", "urllib."]) {
    assert.equal(replenishmentBridgeSource.includes(forbidden), false, "El puente no debe conectarse directamente a bases o servicios externos.");
  }
  assert.ok(replenishmentBridgeTestsSource.includes("test_unmodeled_planned_reservations_block_planning_even_when_available_matches"));
  assert.ok(replenishmentBridgeTestsSource.includes("test_unrepresented_negative_reservations_block_planning"));
  assert.ok(replenishmentBridgeTestsSource.includes("test_quantities_with_more_than_three_decimals_are_rejected_not_rounded"));
  assert.ok(
    uiSmokeSource.includes("\"outgoingEffectiveReservation\": \"SUM((reservedQuantityNative - ledgerReservedQuantityNative) > 0 where reserveEligible = true, grouped by sourceLineId)\","),
    "El inspector debe validar la agregación de hechos ShipmentLine por sourceLineId."
  );
  assert.ok(uiSmokeSource.includes("def _outgoing_reservation_totals("));
  assert.ok(uiSmokeSource.includes("UI_REPLENISHMENT_SOURCE_EXPORT_OUTGOING_EFFECTIVE_TOTALS="));
  assert.equal(nativeReplenishmentFixture.snapshotType, "mycompany-replenishment-source-export");
  assert.equal(nativeReplenishmentFixture.schemaVersion, 2);
  assert.equal(
    nativeReplenishmentFixture.sourceSemantics.outgoingEffectiveReservation,
    "SUM((reservedQuantityNative - ledgerReservedQuantityNative) > 0 where reserveEligible = true, grouped by sourceLineId)"
  );
  assert.ok(
    replenishmentBridgeSource.includes("SUM((reservedQuantityNative - ledgerReservedQuantityNative) > 0 where reserveEligible = true, grouped by sourceLineId)"),
    "El puente debe agregar hechos ShipmentLine por sourceLineId con el filtro reserveEligible."
  );
  assert.equal(nativeReplenishmentFixture.readOnly, true);
  assert.ok(nativeReplenishmentFixture.inventory.length > 0);
  assert.equal(replenishmentPolicyFixture.schemaVersion, 1);
  assert.equal(replenishmentPolicyFixture.policies.length, nativeReplenishmentFixture.inventory.length);
});

test("el modelo de terminales se carga desde el punto de entrada y el lock", () => {
  assert.ok(entrypointSource.includes("RubrovaPaymentTerminals"));
  assert.ok(entrypointSource.includes("RubrovaReplenishmentExport"));
  assert.ok(entrypointSource.includes("RubrovaRetailReturns"));
  const terminalModule = lock.extension.modules.find((item) => item.name === "RubrovaPaymentTerminals");
  assert.ok(terminalModule, "El módulo debe estar incluido en el lock reproducible.");
  const customModule = lock.extension.modules.find((item) => item.name === "RubrovaCustom");
  assert.ok(customModule.requires.includes("RubrovaIntegrationResilience"));
  assert.ok(customModule.requires.includes("RubrovaPaymentTerminals"));
  const localizationModule = lock.extension.modules.find((item) => item.name === "RubrovaPOSLocalization");
   assert.ok(localizationModule, "La localización debe estar incluida en el lock reproducible.");
   assert.deepEqual(localizationModule.requires, ["MyCompany", "RubrovaRetailRefundLimits", "RubrovaRetailCashExpenses", "RubrovaRetailCashReconciliation"]);
   const retailReturnsModule = lock.extension.modules.find((item) => item.name === "RubrovaRetailReturns");
  const retailRefundLimitsModule = lock.extension.modules.find((item) => item.name === "RubrovaRetailRefundLimits");
  assert.ok(retailReturnsModule, "El cálculo del remanente de devoluciones debe estar en el lock reproducible.");
  assert.deepEqual(retailReturnsModule.requires, ["CreditNote", "OutgoingPaymentDebt"]);
  assert.ok(customModule.requires.includes("RubrovaRetailReturns"));
  assert.ok(retailRefundLimitsModule, "El límite acumulado debe estar incluido en el lock reproducible.");
  assert.deepEqual(retailRefundLimitsModule.requires, ["CreditNote", "SessionPayment", "IncomingPaymentDebt", "RubrovaRetailReturns"]);
  assert.ok(customModule.requires.includes("RubrovaRetailRefundLimits"));
  const auditTrailModule = lock.extension.modules.find((item) => item.name === "RubrovaAuditTrail");
  assert.ok(auditTrailModule, "El historial propio debe estar incluido en el lock reproducible.");
  assert.deepEqual(auditTrailModule.requires, ["MyCompany"]);
  assert.ok(customModule.requires.includes("RubrovaAuditTrail"));
  const cashExpenseModule = lock.extension.modules.find((item) => item.name === "RubrovaRetailCashExpenses");
  assert.ok(cashExpenseModule);
  assert.deepEqual(cashExpenseModule.requires, ["MyCompany", "Numerator"]);
  const cashReconciliationModule = lock.extension.modules.find(item => item.name === "RubrovaRetailCashReconciliation");
  assert.ok(cashReconciliationModule);
  assert.deepEqual(cashReconciliationModule.requires, ["MyCompany"]);
  const replenishmentModule = lock.extension.modules.find((item) => item.name === "RubrovaReplenishmentExport");
  assert.ok(replenishmentModule, "La exportación nativa debe estar incluida en el lock reproducible.");
  assert.ok(customModule.requires.includes("RubrovaReplenishmentExport"));
  assert.deepEqual(terminalModule.requires, ["MyCompany"]);
  assert.doesNotMatch(paymentTerminalSource, /rubrovaHttpGet|rubrovaRecordIntegrationIncident/);
  for (const entity of [
    "PaymentProviderAccount",
    "PaymentTerminal",
    "PaymentTerminalAssignment",
    "PaymentTerminalIntent",
    "PaymentTerminalAttempt",
    "PaymentProviderEvent",
    "PaymentRefund",
    "PaymentSettlement",
    "PaymentSettlementLine"
  ]) {
    assert.ok(paymentTerminalSource.includes("CLASS " + entity), "Falta entidad " + entity);
  }
  assert.ok(paymentTerminalSource.includes("credentialReference"));
  assert.ok(paymentTerminalSource.includes("attemptIdempotencyKey"));
  assert.ok(paymentTerminalSource.includes("intentIdempotencyKey"));
  assert.ok(paymentTerminalSource.includes("providerEventKey"));
  assert.ok(paymentTerminalSource.includes("refundIdempotencyKey"));
  assert.ok(paymentTerminalSource.includes("settlementLineIncomingPayment"));
  assert.ok(paymentTerminalSource.includes("attemptNeedsReconciliation"));
  assert.ok(paymentTerminalSource.includes("providerEventSignatureVerified"));
  assert.ok(paymentTerminalSource.includes("settlementNetAmount"));
  assert.match(paymentTerminalSource, /NEW FOLDER paymentConfiguration 'Configuración de pagos'/);
  assert.match(paymentTerminalSource, /NEW FOLDER paymentOperations 'Operaciones de pago'/);
  assert.doesNotMatch(paymentTerminalSource, /^\\s*(settings|operations)\\s*\\{/m);

});

test("el módulo de terminales no contiene credenciales ni datos sensibles de tarjeta", () => {
  assert.ok(paymentTerminalSource.includes("credentialReference"));
  assert.ok(paymentTerminalSource.includes("Deliberadamente no existe una columna para guardar el cuerpo HTTP completo."));
  assert.ok(!paymentTerminalSource.includes("cardNumber"));
  assert.ok(!paymentTerminalSource.includes("cardholderData"));
  assert.ok(!paymentTerminalSource.includes("trackData"));
  assert.ok(!paymentTerminalSource.includes("rawPayload"));
});

test("la configuración de terminales se despliega en todas las rutas de ejecución", () => {
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.sh").includes("RubrovaPaymentTerminals.lsf"));
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.sh").includes("RubrovaReplenishmentExport.lsf"));
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.sh").includes("RubrovaRetailReturns.lsf"));
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.sh").includes("RubrovaRetailRefundLimits.lsf"));
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.sh").includes("RubrovaRetailCashExpenses.lsf"));
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.sh").includes("RubrovaAuditTrail.lsf"));
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.sh").includes("RubrovaCustomerTicket.lsf"));
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.sh").includes("RubrovaRetailRoles.lsf"));
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.sh").includes("Retail_printRubrovaCustomerTicket.jrxml"));
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.ps1").includes("RubrovaPaymentTerminals.lsf"));
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.ps1").includes("RubrovaReplenishmentExport.lsf"));
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.ps1").includes("RubrovaRetailReturns.lsf"));
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.ps1").includes("RubrovaRetailRefundLimits.lsf"));
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.ps1").includes("RubrovaRetailCashExpenses.lsf"));
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.ps1").includes("RubrovaAuditTrail.lsf"));
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.ps1").includes("RubrovaCustomerTicket.lsf"));
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.ps1").includes("RubrovaRetailRoles.lsf"));
  assert.ok(read("scripts/platform/deploy-mycompany-6.2.ps1").includes("Retail_printRubrovaCustomerTicket.jrxml"));
  assert.ok(nativePreviewSource.includes("RubrovaPaymentTerminals.lsf"));
  assert.ok(nativePreviewSource.includes("RubrovaReplenishmentExport.lsf"));
  assert.ok(nativePreviewSource.includes("RubrovaRetailReturns.lsf"));
  assert.ok(nativePreviewSource.includes("RubrovaRetailRefundLimits.lsf"));
  assert.ok(nativePreviewSource.includes("RubrovaRetailCashExpenses.lsf"));
  assert.ok(nativePreviewSource.includes("RubrovaAuditTrail.lsf"));
  assert.ok(nativePreviewSource.includes("RubrovaCustomerTicket.lsf"));
  assert.ok(nativePreviewSource.includes("RubrovaRetailRoles.lsf"));
  assert.ok(nativePreviewSource.includes("Retail_printRubrovaCustomerTicket.jrxml"));
  assert.ok(runtimeSmokeSource.includes("RubrovaPaymentTerminals.lsf"));
  assert.ok(runtimeSmokeSource.includes("RubrovaReplenishmentExport.lsf"));
  assert.ok(runtimeSmokeSource.includes("RubrovaRetailReturns.lsf"));
  assert.ok(runtimeSmokeSource.includes("RubrovaRetailRefundLimits.lsf"));
  assert.ok(runtimeSmokeSource.includes("RubrovaAuditTrail.lsf"));
  assert.ok(runtimeSmokeSource.includes("RubrovaCustomerTicket.lsf"));
  assert.ok(runtimeSmokeSource.includes("RubrovaRetailRoles.lsf"));
  assert.ok(runtimeSmokeSource.includes("Retail_printRubrovaCustomerTicket.jrxml"));
  assert.ok(runtimeSmokeSource.includes("EXPECTED_TOTAL_MODULES=$((EXPECTED_UPSTREAM_MODULES + 15))"));
  assert.ok(runtimeSmokeSource.includes("11 módulos propios de Rubrova + 4 fixtures temporales de CI"));
  assert.ok(runtimeSmokeSource.includes("RubrovaCIReplenishmentFixture.lsf"));
  assert.ok(runtimeSmokeSource.includes("RUBROVA_CI_REPLENISHMENT_LOG_EVIDENCE"));
  assert.ok(runtimeSmokeSource.includes("RubrovaCIReplenishmentFixture"));
  assert.ok(runtimeSmokeSource.includes("RubrovaCICostLedgerFixture.lsf"));
  assert.ok(runtimeSmokeSource.includes("RUBROVA_CI_COST_LEDGER_LOG_EVIDENCE"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaReturnSafetyApi () {"));
  assert.ok(nativeSalesFixtureSource.includes("retailReturnQuantityGuardEnabled = Invoicing.checkReturnedQuantity"));
  assert.ok(nativeReplenishmentFixtureSource.includes("rubrovaTestPurchaseReceiptCancellationReservationApi"));
  assert.ok(nativeReplenishmentFixtureSource.includes("rubrovaTestPurchaseReceiptCancellationReservationApi"));
  assert.ok(deploySmokeSource.includes("RubrovaPaymentTerminals.lsf"));
  assert.ok(deploySmokeSource.includes("RubrovaReplenishmentExport.lsf"));
  assert.ok(deploySmokeSource.includes("RubrovaAuditTrail.lsf"));
  assert.ok(deploySmokeSource.includes("RubrovaCustomerTicket.lsf"));
  assert.ok(deploySmokeSource.includes("RubrovaRetailRoles.lsf"));
  assert.ok(deploySmokeSource.includes("Retail_printRubrovaCustomerTicket.jrxml"));
  assert.ok(deploySmokeSource.includes("replenishment_export_backup_count"));
  assert.ok(deploySmokeSource.includes("payment_terminal_backup_count"));
});

test("la arquitectura de terminales documenta los tres modos, diagramas y límites de red", () => {
  for (const diagram of ["flowchart TD", "sequenceDiagram", "erDiagram"]) {
    assert.ok(paymentArchitectureSource.includes(diagram), "Falta diagrama " + diagram);
  }
  for (const mode of ["Terminal autónoma", "Integración local", "Integración cloud-to-cloud"]) {
    assert.ok(paymentArchitectureSource.includes(mode), "Falta modalidad " + mode);
  }
  for (const rule of ["idempotente", "resultado incierto", "liquidación acreditada", "127.0.0.1"]) {
    assert.ok(paymentArchitectureSource.toLowerCase().includes(rule.toLowerCase()), "Falta regla " + rule);
  }
  assert.ok(paymentArchitectureSource.includes("No hay todavía un adaptador productivo homologado"));
});


test("las devoluciones parciales calculan importes después de los eventos locales y diagnostican respuestas no JSON", () => {
  const helperStart = nativeSalesFixtureSource.indexOf("rubrovaCreateCIReturn");
  const helperEnd = nativeSalesFixtureSource.indexOf("rubrovaTestPartialReturnsApi", helperStart);
  assert.ok(helperStart >= 0 && helperEnd > helperStart);
  const helper = nativeSalesFixtureSource.slice(helperStart, helperEnd);
  assert.ok(helper.indexOf("Invoicing.create(b, i)") < helper.indexOf("executeLocalEvents()"));
  assert.ok(helper.lastIndexOf("executeLocalEvents()") < helper.indexOf("NEW p = Invoicing.OutgoingPayment"));
  assert.ok(helper.includes("Invoicing.amount(p) <- Invoicing.amount(b)"));
  assert.match(uiSmokeSource, /UI_PARTIAL_RETURNS_RESPONSE_CONTENT_TYPE=/);
  assert.match(uiSmokeSource, /UI_PARTIAL_RETURNS_RESPONSE_BODY=/);
  assert.match(uiSmokeSource, /json[.]loads\(response_body\)/);
});



test("el conteo nativo distingue cero de NULL, propaga las hojas y persiste tras reinicio", () => {
  assert.match(adjustmentListSource, /WHEN SETCHANGED\(listRealQuantity/);
  assert.ok(sourcePatch.includes("STOCKTAKE_LIST_AGGREGATE_BEFORE"));
  assert.ok(sourcePatch.includes("STOCKTAKE_LIST_AGGREGATE_AFTER"));
  assert.match(sourcePatch, /GROUP MAX 0[.]000 IF realQuantity\(AdjustmentListLine l\)/);
  assert.match(sourcePatch, /OVERRIDE listRealQuantitySum\(a, p, loc\), listRealQuantityZeroFallback\(a, p, loc\)/);
  assert.ok(sourcePatch.includes("if not apply_stocktake_list_zero_aware_aggregate():"));
  assert.match(nativeSalesFixtureSource, /rubrovaTestStocktakeBarcodeZeroApi/);
  assert.match(nativeSalesFixtureSource, /rubrovaTestStocktakeBarcodeNullApi/);
  assert.match(nativeSalesFixtureSource, /rubrovaTestStocktakeBarcodePositiveApi/);
  assert.match(nativeSalesFixtureSource, /Inventory[.]setRealQuantity\(rubrovaCIStocktakeList\(\), rubrovaCITestProduct\(\), rubrovaCITestLocation\(\), 0\)/);
  assert.match(nativeSalesFixtureSource, /Inventory[.]setRealQuantity\(rubrovaCIStocktakeList\(\), rubrovaCITestProduct\(\), rubrovaCITestLocation\(\), NULL\)/);
  assert.match(nativeSalesFixtureSource, /Inventory[.]useList\(stocktakeCI\) <- TRUE/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIStocktakeListLineQuantity/);
  assert.match(nativeSalesFixtureSource, /Inventory[.]realQuantity\(rubrovaCIStocktakeListLine\(\)\)/);
  assert.doesNotMatch(nativeSalesFixtureSource, /Inventory[.]realQuantity\(rubrovaCIStocktakeList\(\),/);
  assert.match(nativeSalesFixtureSource, /adjustmentQuantityIsNull = NOT Inventory[.]realQuantity\(rubrovaCIStocktakeAdjustmentLine\(\)\)/);
  assert.doesNotMatch(nativeSalesFixtureSource, /\bIS NULL\b/);
  assert.match(nativeSalesFixtureSource, /onHand = Inventory[.]onHand\(rubrovaCITestLocation\(\), rubrovaCITestProduct\(\)\)/);
  assert.match(uiSmokeSource, /[Ee]l conteo descartable alteró el stock físico/);
  assert.match(uiSmokeSource, /adjustmentQuantityIsNull/);
  assert.ok(uiSmokeSource.includes('_stocktake_number(state, "onHand", "restart") - 10.0'));
  assert.ok(uiSmokeSource.includes("después de la venta y las devoluciones POS:"));
  assert.match(nativeSalesFixtureSource, /rubrovaCIStocktakeListLineCount\(\) = \(OVERRIDE/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIStocktakeAdjustmentLineCount\(\) = \(OVERRIDE/);
  assert.match(uiSmokeSource, /def verify_stocktake_barcode_semantics\(/);
  assert.match(uiSmokeSource, /def verify_stocktake_persistence\(/);
  const persistedOnlyBranch = uiSmokeSource.indexOf(
    'if os.environ.get("RUBROVA_UI_VERIFY_PERSISTED_ONLY", "false").lower() == "true":'
  );
  const persistedHistoricalReport = uiSmokeSource.indexOf(
    "verify_inventory_report_historical_cut_ui(context, url, page, screenshot_path)",
    persistedOnlyBranch
  );
  const persistedRestartCheck = uiSmokeSource.indexOf(
    "verify_restarted_persistence(context, url)",
    persistedOnlyBranch
  );
  const replenishmentFixtureCheck = uiSmokeSource.indexOf(
    "verify_replenishment_source_export(context, url)",
    persistedOnlyBranch
  );
  const stocktakeFixtureCheck = uiSmokeSource.indexOf(
    "verify_stocktake_barcode_semantics(context, url)",
    persistedOnlyBranch
  );
  assert.ok(
    persistedOnlyBranch >= 0 &&
      persistedHistoricalReport > persistedOnlyBranch &&
      persistedRestartCheck > persistedHistoricalReport &&
      replenishmentFixtureCheck > persistedRestartCheck &&
      stocktakeFixtureCheck > replenishmentFixtureCheck,
    "La pasada de persistencia debe limpiar primero el fixture histórico y no repetir pruebas descartables."
  );
  assert.match(uiSmokeSource, /UI_STOCKTAKE_BARCODE_ZERO_PRESERVED=true/);
  assert.match(uiSmokeSource, /UI_STOCKTAKE_BARCODE_NULL_CLEARED=true/);
  assert.match(uiSmokeSource, /UI_STOCKTAKE_BARCODE_AGGREGATE_RECONCILED=true/);
  assert.match(uiSmokeSource, /UI_RESTART_PERSISTENCE_STOCKTAKE=true/);
  assert.match(nativeSmokeSource, /UI_STOCKTAKE_BARCODE_ZERO_PRESERVED=true/);
  assert.match(nativeSmokeSource, /UI_STOCKTAKE_BARCODE_NULL_CLEARED=true/);
  assert.match(nativeSmokeSource, /UI_STOCKTAKE_BARCODE_AGGREGATE_RECONCILED=true/);
  assert.match(nativeSmokeSource, /UI_RESTART_PERSISTENCE_STOCKTAKE=true/);
});

test("los reintegros mixtos respetan el cupo acumulado y las confirmaciones concurrentes", () => {
  assert.match(retailRefundLimitsSource, /rubrovaOriginalPaidByMethod/);
  assert.match(retailRefundLimitsSource, /Invoicing[.]active\(p\)/);
  assert.match(retailRefundLimitsSource, /rubrovaOriginalInvoiceForReturn/);
  assert.match(retailRefundLimitsSource, /rubrovaOriginalPaidForReturn/);
  assert.match(retailRefundLimitsSource, /Invoicing[.]paid\(Invoicing[.]IncomingPayment p, originalInvoice\)/);
  assert.match(retailRefundLimitsSource, /rubrovaRefundedByMethod/);
  assert.match(retailRefundLimitsSource, /rubrovaRefundedBefore/);
  assert.match(retailRefundLimitsSource, /rubrovaRefundRemaining/);
  assert.equal((retailRefundLimitsSource.match(/Invoicing[.]in\(originalInvoice, Invoicing[.]Bill previousBill\)/g) || []).length, 2);
  assert.match(retailRefundLimitsSource, /paymentMethod\(previousBill, p\) = pm/);
  assert.match(retailRefundLimitsSource, /Invoicing[.]active\(p\)/);
  assert.ok(retailReturnsSource.includes("rubrovaOutgoingLedgerAmount (OutgoingPayment p) = amount[Debt](p);"));
  assert.doesNotMatch(retailRefundLimitsSource, /rubrovaOutgoingLedgerAmount \(OutgoingPayment/);
  assert.match(retailRefundLimitsSource, /GROUP SUM Invoicing[.]rubrovaOutgoingLedgerAmount\(Invoicing[.]OutgoingPayment p\)/);
  assert.match(retailRefundLimitsSource, /Saldo reintegrable/);
  assert.match(retailRefundLimitsSource, /CONSTRAINT SET\(rubrovaRefundedByMethod/);
  assert.match(retailRefundLimitsSource, /El total reintegrado por medio de pago supera el importe cobrado originalmente/);
  assert.ok(sourcePatch.includes("RETURN_PAYMENT_INVALID_BEFORE"));
  assert.ok(sourcePatch.includes("RETURN_PAYMENT_INVALID_AFTER"));
  assert.ok(sourcePatch.includes("RETURN_PAYMENT_FORM_AFTER"));
  assert.ok(sourcePatch.includes("RETURN_PAYMENT_DESIGN_BEFORE"));
  assert.ok(sourcePatch.includes("RETURN_PAYMENT_DESIGN_AFTER"));
  assert.ok(sourcePatch.includes("RETURN_PAYMENT_DESIGN_AFTER = chr(10).join(("));
  assert.ok(sourcePatch.includes("if RETURN_PAYMENT_DESIGN_BEFORE in source:"));
  assert.ok(returnPaymentSource.includes("PROPERTY(rubrovaOriginalPaidForReturn(b, pm)) { fontSize = 24; }"));
  assert.ok(returnPaymentSource.includes("PROPERTY(rubrovaRefundRemaining(b, pm)) { fontSize = 24; }"));
  assert.doesNotMatch(returnPaymentSource, /PROPERTY\(invoicePaid\(b, pm\)\)/);
  assert.ok(sourcePatch.includes("rubrovaOriginalPaidForReturn(b, pm)"));
  assert.ok(sourcePatch.includes("RETURN_PAYMENT_APPLY_BEFORE"));
  assert.ok(sourcePatch.includes("RETURN_PAYMENT_APPLY_AFTER"));
  assert.ok(sourcePatch.includes("RETURN_PAYMENT_CLEANUP_BEFORE"));
  assert.ok(sourcePatch.includes("RETURN_PAYMENT_CLEANUP_AFTER"));
  assert.ok(sourcePatch.includes("legacy_replacements = replacements[:-1]"));
  assert.ok(returnPaymentSource.includes("DELETE OutgoingPayment p WHERE SET(p IS OutgoingPayment) AND paymentMethod(b, p);"));
  assert.doesNotMatch(returnPaymentSource, /DELETE IncomingPayment p WHERE SET\(p IS IncomingPayment\)/);
  assert.match(
    returnPaymentSource,
    /IF canceled\(\) THEN \{\s*DELETE OutgoingPayment p WHERE SET\(p IS OutgoingPayment\) AND paymentMethod\(b, p\);\s*ready\(b\) <- NULL;/,
    "El flujo nativo debe limpiar egresos pendientes antes de devolver la nota a borrador.",
  );
  assert.match(sourcePatch, /RETURN_PAYMENT_CLEANUP_AFTER = "DELETE OutgoingPayment p WHERE SET\(p IS OutgoingPayment\) AND paymentMethod\(b, p\);"/);
  assert.ok(sourcePatch.includes("RETURN_PAYMENT_CLEANUP_LEGACY_BROAD"));
  assert.match(sourcePatch, /APPLY SERIALIZABLE/);
  assert.match(sourcePatch, /def apply_cumulative_refund_guard\(/);
  assert.ok(sourcePatch.includes("if not apply_cumulative_refund_guard():"));
  assert.match(
    nativeSalesFixtureSource,
    /rubrovaCIMixedOverLimitMessageLocal\(\) <- applyMessage\(\);\s*DELETE Invoicing[.]OutgoingPayment p WHERE SET\(p IS Invoicing[.]OutgoingPayment\) AND Retail[.]paymentMethod\(b, p\);\s*Invoicing[.]ready\(b\) <- NULL;\s*APPLY;\s*IF canceled\(\) THEN RETURN;/,
    "Un APPLY rechazado debe limpiar OutgoingPayment y devolver la nota a borrador antes de reaplicar.",
  );
  // customerbank exige BankAccount; customercash admite CashAccount.
  assert.match(retailPaymentMethodInitialSource, /incomingPaymentType\(p\) <- incomingPaymentType\('customerbank'\)/);
  assert.match(retailPaymentMethodInitialSource, /outgoingPaymentType\(p\) <- outgoingPaymentType\('customerbank'\)/);
  assert.match(incomingPaymentInitialSource, /id\(i\) <- 'customerbank';\s*bank\(i\) <- TRUE;/);
  assert.match(incomingPaymentInitialSource, /id\(i\) <- 'customercash';\s*cash\(i\) <- TRUE;/);
  assert.match(outgoingPaymentInitialSource, /id\(i\) <- 'customerbank';\s*bank\(i\) <- TRUE;/);
  assert.match(outgoingPaymentInitialSource, /id\(i\) <- 'customercash';\s*cash\(i\) <- TRUE;/);
  assert.match(incomingPaymentSource, /companyAccount\(IncomingPayment p\) IS CashAccount AND NOT cash\(type\(p\)\)/);
  assert.match(outgoingPaymentSource, /companyAccount\(OutgoingPayment p\) IS CashAccount AND NOT cash\(type\(p\)\)/);
  assert.match(bankAccountSource, /number 'Account number' = DATA STRING\[30\] \(BankAccount\) IN id NONULL/);
  assert.match(bankAccountSource, /bank 'Bank' = DATA Bank \(BankAccount\) NONULL/);
  assert.match(nativeRetailFixtureSource, /NEW cardAccountCI = BankAccount/);
  assert.match(nativeRetailFixtureSource, /number\(cardAccountCI\) <- '000000000001'/);
  assert.match(nativeRetailFixtureSource, /bank\(cardAccountCI\) <- bankCI/);
  assert.doesNotMatch(nativeRetailFixtureSource, /NEW cardAccountCI = CashAccount/);
  assert.match(nativeLocalDemoRetailSource, /NEW cardAccountDemo = BankAccount/);
  assert.match(nativeLocalDemoRetailSource, /number\(cardAccountDemo\) <- '000000000099'/);
  assert.match(nativeLocalDemoRetailSource, /bank\(cardAccountDemo\) <- bankDemo/);
  assert.ok(
    nativeLocalDemoRetailSource.indexOf("NEW bankDemo = Bank {") <
      nativeLocalDemoRetailSource.indexOf("NEW cardAccountDemo = BankAccount {"),
  );
  assert.ok(
    nativeLocalDemoRetailSource.indexOf("NEW cardAccountDemo = BankAccount {") <
      nativeLocalDemoRetailSource.indexOf("NEW cashRegisterDemo = Pos {"),
  );
  assert.match(nativeLocalDemoRetailSource, /account\(pos\('rubrova-demo'\), PaymentMethod pm\) <- rubrovaDemoCardAccount\(\)/);
  assert.doesNotMatch(nativeLocalDemoRetailSource, /NEW cardAccountDemo = CashAccount/);
  assert.match(nativeRetailFixtureSource, /rubrova-ci-refund/);
  // Los fondos independientes evitan que el constraint de saldo de cuenta
  // enmascare el límite acumulado de reintegros por factura y medio de pago.
  assert.match(incomingPaymentInitialSource, /id\(i\) <- 'initial';[\s\S]*?bank\(i\) <- TRUE;[\s\S]*?cash\(i\) <- TRUE;/);
  assert.match(paymentLedgerSource, /balance 'Balance' \(Account a\) = GROUP SUM signedAmount\(Payment p\)/);
  assert.match(paymentLedgerSource, /CONSTRAINT balance\(Account a\) < 0 AND NOT allowNegative\(a\)/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIMixedOpeningCashPayment = DATA Invoicing[.]IncomingPayment/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIMixedOpeningCardPayment = DATA Invoicing[.]IncomingPayment/);
  assert.match(nativeSalesFixtureSource, /incomingPaymentType\('initial'\)/);
  assert.match(nativeSalesFixtureSource, /rubrova-ci-opening-cash/);
  assert.match(nativeSalesFixtureSource, /rubrova-ci-opening-card/);
  assert.match(nativeSalesFixtureSource, /Invoicing[.]amount\(openingCash\) <- 1000/);
  assert.match(nativeSalesFixtureSource, /Invoicing[.]amount\(openingCard\) <- 1000/);
  assert.match(nativeSalesFixtureSource, /cashAccountBalance = Invoicing[.]balance/);
  assert.match(nativeSalesFixtureSource, /cardAccountBalance = Invoicing[.]balance/);
  const openingBalanceSource = nativeSalesFixtureSource.slice(
    nativeSalesFixtureSource.indexOf("rubrovaEnsureCIMixedOpeningBalances"),
    nativeSalesFixtureSource.indexOf("rubrovaEnsureCIMixedSale"),
  );
  assert.doesNotMatch(openingBalanceSource, /Invoicing[.]paid|Retail[.]paymentMethod\((?:openingCash|openingCard),/);
  assert.match(uiSmokeSource, /"cashAccountBalance": 1300/);
  assert.match(uiSmokeSource, /"cardAccountBalance": 1450/);
  assert.match(uiSmokeSource, /"cashAccountBalance": 1000/);
  assert.match(uiSmokeSource, /"cardAccountBalance": 1000/);
  assert.match(uiSmokeSource, /not in rejection_message/);
  assert.match(nativeSalesFixtureSource, /rubrovaTestCumulativeRefundsApi/);
  assert.match(nativeSalesFixtureSource, /Retail[.]beforeOpen\(mixedSession\)/);
  assert.ok(nativeSalesFixtureSource.includes("IF Retail.session(Invoicing.Bill b) = rubrovaCITestSession()"));
  assert.ok(nativeSalesFixtureSource.includes("IF Retail.session(Invoicing.Bill b) = rubrovaCIMixedSession()"));
  assert.match(nativeSalesFixtureSource, /Retail[.]afterOpen\(mixedSession\)/);
  assert.match(nativeSalesFixtureSource, /NEWSESSION \{[\s\S]*Retail[.]beforeOpen\(mixedSession\)/);
  assert.match(nativeSalesFixtureSource, /rubrovaTestCumulativeRefundRaceAApi/);
  assert.match(nativeSalesFixtureSource, /rubrovaTestCumulativeRefundRaceBApi/);
  assert.match(nativeSalesFixtureSource, /rubrovaTestCumulativeRefundBillCancelApi/);
  assert.match(nativeSalesFixtureSource, /rubrovaTestCumulativeRefundReleaseApi/);
  assert.match(nativeSalesFixtureSource, /rubrovaCumulativeRefundsReconciliationApi/);
  assert.match(nativeSalesFixtureSource, /Retail[.]paid\(rubrovaCIMixedInvoice\(\), Retail[.]cashPaymentMethod\(\)\)/);
  assert.match(nativeSalesFixtureSource, /Retail[.]paid\(rubrovaCIMixedInvoice\(\), Retail[.]paymentMethod\('card'\)\)/);
  assert.match(nativeSalesFixtureSource, /Invoicing[.]cancel\(rubrovaCIMixedFirstRefundBill\(\)\)/);
  assert.match(nativeSalesFixtureSource, /originalBillCanceled = Invoicing[.]canceled/);
  assert.match(nativeSalesFixtureSource, /originalBillReady = Invoicing[.]ready/);
  assert.match(nativeSalesFixtureSource, /originalBillActivityState = CASE WHEN Invoicing[.]active/);
  assert.match(uiSmokeSource, /cancelled_payload[.]get\("originalBillCanceled"\) is not True/);
  assert.match(uiSmokeSource, /cancelled_payload[.]get\("originalBillActivityState"\) != "inactive"/);
  assert.match(uiSmokeSource, /released_payload[.]get\("originalBillCanceled"\) is not True/);
  assert.match(uiSmokeSource, /state[.]get\("originalBillCanceled"\) is not True/);
  assert.doesNotMatch(uiSmokeSource, /cancelled_payload[.]get\("originalBillActive"\) is not False/);
  assert.match(nativeSalesFixtureSource, /Invoicing[.]cancel\(p\)/);
  assert.match(nativeSalesFixtureSource, /APPLY SERIALIZABLE/);
  assert.match(uiSmokeSource, /def verify_cumulative_refunds\(context: Any, url: str, browser: Any\)/);
  assert.match(uiSmokeSource, /ThreadPoolExecutor\(max_workers=2/);
  assert.match(uiSmokeSource, /UI_CUMULATIVE_REFUNDS_OVER_LIMIT_REJECTED=true/);
  assert.match(uiSmokeSource, /UI_CUMULATIVE_REFUNDS_REJECTED_APPLY_CLEANED_UP=true/);
  assert.ok(nativeSmokeSource.includes("UI_CUMULATIVE_REFUNDS_REJECTED_APPLY_CLEANED_UP=true"));
  assert.match(uiSmokeSource, /UI_CUMULATIVE_REFUNDS_CONCURRENT_SERIALIZED=true/);
  assert.match(uiSmokeSource, /UI_CUMULATIVE_REFUNDS_BILL_CANCEL_DOES_NOT_RELEASE_CAP=true/);
  assert.match(uiSmokeSource, /UI_CUMULATIVE_REFUNDS_PAYMENT_CANCEL_RELEASES_CAP=true/);
  assert.match(uiSmokeSource, /UI_CUMULATIVE_REFUNDS_RECONCILED=true/);
  assert.match(uiSmokeSource, /UI_RESTART_PERSISTENCE_CUMULATIVE_REFUNDS=true/);
  for (const marker of [
    "UI_CUMULATIVE_REFUNDS_OVER_LIMIT_REJECTED=true",
    "UI_CUMULATIVE_REFUNDS_REJECTED_APPLY_CLEANED_UP=true",
    "UI_CUMULATIVE_REFUNDS_CONCURRENT_SERIALIZED=true",
    "UI_CUMULATIVE_REFUNDS_BILL_CANCEL_DOES_NOT_RELEASE_CAP=true",
    "UI_CUMULATIVE_REFUNDS_PAYMENT_CANCEL_RELEASES_CAP=true",
    "UI_CUMULATIVE_REFUNDS_RECONCILED=true",
    "UI_RESTART_PERSISTENCE_CUMULATIVE_REFUNDS=true",
  ]) assert.ok(nativeSmokeSource.includes(marker), "Falta exigir el marcador " + marker);
});

test("el visor Markdown no bloquea el inicio POS ni requiere CDN para abrir el turno", () => {
  const markdownViewerIsUpstream =
    markdownViewerSource.includes("onWebClientLoad() +") &&
    markdownViewerSource.includes("https://cdn.jsdelivr.net/npm/marked/marked.min.js");
  const markdownViewerIsAlreadyPatched =
    !markdownViewerSource.includes("onWebClientLoad() +") &&
    markdownViewerSource.includes("marked@18.3.0/lib/marked.umd.js") &&
    markdownViewerSource.includes("marked-gfm-heading-id@4.1.4/lib/index.umd.js");
  assert.ok(
    markdownViewerIsUpstream || markdownViewerIsAlreadyPatched,
    "El visor debe ser la versión upstream conocida o la versión Rubrova de carga diferida."
  );
  assert.ok(sourcePatch.includes("MARKDOWN_VIEWER_TARGET"));
  assert.ok(sourcePatch.includes("MARKDOWN_VIEWER_CDN_BLOCK"));
  assert.ok(sourcePatch.includes("def apply_markdown_viewer_lazy_load()"));
  assert.ok(sourcePatch.includes("marked@18.3.0/lib/marked.umd.js"));
  assert.ok(sourcePatch.includes("marked-gfm-heading-id@4.1.4/lib/index.umd.js"));
  assert.ok(sourcePatch.includes("if not apply_markdown_viewer_lazy_load():"));
  assert.match(uiSmokeSource, /"markdown_requests": \[\]/);
  assert.match(uiSmokeSource, /UI_MARKDOWN_DEPENDENCIES_LAZY_LOADED=true/);
  assert.match(nativeSmokeSource, /UI_MARKDOWN_DEPENDENCIES_LAZY_LOADED=true/);
});


test("el preflight rápido se comparte entre el equipo y los workflows CI", () => {
  assert.match(localPreflightSource, /--platform/);
  assert.match(localPreflightSource, /--replenishment/);
  assert.match(localPreflightSource, /--all/);
  assert.match(localPreflightSource, /validate-mycompany-extension[.]test[.]mjs/);
  assert.match(localPreflightSource, /test_adapt_mycompany_native_export[.]py/);
  assert.ok(runtimeWorkflowSource.includes("bash scripts/platform/local-preflight.sh --platform"));
  assert.ok(plannerWorkflowSource.includes("bash scripts/platform/local-preflight.sh --replenishment"));
  assert.match(runtimeWorkflowSource, /native-runtime-smoke-macos-arm64:/);
  const workflowLines = runtimeWorkflowSource.split(String.fromCharCode(10));
  const macosJobLine = workflowLines.indexOf("  native-runtime-smoke-macos-arm64:");
  assert.ok(macosJobLine >= 0, "Debe existir un job nativo específico para macOS ARM64.");
  const nextJobLine = workflowLines.findIndex((line, index) => index > macosJobLine && /^  [a-z][a-z0-9-]*:$/.test(line));
  const macosJobSource = workflowLines.slice(macosJobLine, nextJobLine < 0 ? undefined : nextJobLine).join(String.fromCharCode(10));
  assert.match(macosJobSource, /runs-on: macos-26/);
  assert.match(macosJobSource, /^    if: github[.]event_name == 'workflow_dispatch' && inputs[.]run_macos_smoke == true$/m,
    "El smoke macOS ARM64 debe ser optativo y requiere confirmación explícita.");
  assert.match(macosJobSource, /test "\$\(uname -m\)" = "arm64"/,
    "La prueba macOS debe verificar que el runner es Apple Silicon.");

  const linuxJobLine = workflowLines.indexOf("  native-runtime-smoke:");
  assert.ok(linuxJobLine >= 0, "Debe existir el smoke nativo obligatorio de Linux.");
  const nextLinuxJobLine = workflowLines.findIndex((line, index) => index > linuxJobLine && /^  [a-z][a-z0-9-]*:$/.test(line));
  const linuxJobSource = workflowLines.slice(linuxJobLine, nextLinuxJobLine < 0 ? undefined : nextLinuxJobLine).join(String.fromCharCode(10));
  assert.match(linuxJobSource, /runs-on: ubuntu-24[.]04/);
  assert.match(linuxJobSource, /timeout-minutes: 30/);
  assert.doesNotMatch(linuxJobSource, /^    if:/m,
    "El smoke nativo Linux debe ejecutarse automáticamente.");
  assert.doesNotMatch(linuxJobSource, /continue-on-error: true/,
    "El smoke nativo Linux debe bloquear si encuentra un fallo funcional.");
  assert.match(linuxJobSource, /RUBROVA_BLOCK_EGRESS: "true"/);
  assert.ok(linuxJobSource.includes("python3 scripts/platform/run_with_process_tree_timeout.py"));
  assert.ok(linuxJobSource.includes("--timeout-seconds 1080 --grace-seconds 20 --heartbeat-seconds 30"));
  assert.ok(linuxJobSource.includes("-- bash scripts/platform/test-runtime-native-smoke.sh"));
});


test("las devoluciones parciales usan el documento original y sólo permiten el remanente", () => {
  assert.match(entrypointSource, /RubrovaRetailReturns/);
  assert.match(retailReturnsSource, /^MODULE RubrovaRetailReturns;/m);
  assert.match(retailReturnsSource, /^NAMESPACE Invoicing;/m);
  assert.doesNotMatch(retailReturnsSource, /^NAMESPACE Retail;/m);
  assert.match(retailRefundLimitsSource, /^MODULE RubrovaRetailRefundLimits;/m);
  assert.match(retailRefundLimitsSource, /^NAMESPACE Retail;/m);
  assert.match(retailRefundLimitsSource, /^REQUIRE CreditNote, SessionPayment, IncomingPaymentDebt, RubrovaRetailReturns;/m);
  assert.match(retailReturnsSource, /^REQUIRE CreditNote, OutgoingPaymentDebt;/m);
  assert.match(retailReturnsSource, /fill \(BillLine currentLine, InvoiceLine originalLine\) \+/);
  assert.match(creditNoteSource, /fill ABSTRACT LIST \(BillLine, InvoiceLine\)/);
  assert.match(retailReturnsSource, /type\(invoice\(originalLine\)\) = invoiceType\('retail'\)/);
  assert.match(retailReturnsSource, /invoiceLine\(previousLine\) = originalLine/);
  assert.match(retailReturnsSource, /bill\(previousLine\) != currentBill/);
  assert.match(retailReturnsSource, /active\(bill\(previousLine\)\)/);
  assert.match(retailReturnsSource, /max\(quantity\(invoiceLine\(currentLine\)\) \(-\)/);
  assert.match(retailReturnsSource, /DELETE currentLine/);
  assert.match(creditNoteSource, /@defineDocLineRelation\(invoice, bill, 'Invoice', 'Return', i, b\)/);
  assert.match(creditNoteSource, /returned 'Returned' \(InvoiceLine il\) =/);
  assert.match(creditNoteSource, /CONSTRAINT SET\(returned\(InvoiceLine il\) > OVERRIDE quantity\(il\), 0[.]0\) AND checkReturnedQuantity\(type\(il\)\)/);
  assert.match(creditNoteReceiptInitialSource, /autoCreateReceipt\(BillType t\) <- TRUE WHERE id\(t\) = 'retailreturn'/);
  assert.match(returnPaymentSource, /invalidAmount\(Bill b, PaymentMethod pm\) = amount\(pm\) > rubrovaRefundRemaining\(b, pm\);/);
  assert.match(returnPaymentSource, /done\(p\) <- TRUE/);
  assert.match(cashMovementSource, /session\(ip\) <- openedSession\(p\)/);
  assert.match(cashMovementSource, /session\(op\) <- openedSession\(p\)/);
  assert.match(nativeSalesFixtureSource, /rubrovaTestPartialReturnsApi/);
  assert.match(nativeSalesFixtureSource, /explicitQuantity/);
  assert.match(nativeSalesFixtureSource, /Invoicing[.]quantity\(bl\) <- 0[.]7/);
  assert.match(nativeSalesFixtureSource, /Invoicing[.]amount\(p\) <- Invoicing[.]amount\(b\)/);
  assert.match(nativeSalesFixtureSource, /Invoicing[.]paid\(b, p\) <- Invoicing[.]amount\(b\)/);
  assert.match(nativeSalesFixtureSource, /rubrovaOverReturnRejected = DATA BOOLEAN/);
  assert.match(nativeSalesFixtureSource, /rubrovaOverReturnRejectedLocal = DATA LOCAL NESTED BOOLEAN/);
  assert.match(nativeSalesFixtureSource, /rubrovaOverReturnRejected\(\) <- NULL/);
  assert.match(nativeSalesFixtureSource, /IF canceled\(\) THEN rubrovaOverReturnRejectedLocal\(\) <- TRUE/);
  assert.match(nativeSalesFixtureSource, /IF rubrovaOverReturnRejectedLocal\(\) THEN/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIReturnCount\(\) = OVERRIDE Retail[.]countBills/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIReturnAmount\(\) = OVERRIDE Retail[.]totalAmountBill/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIReturnedQuantity\(\) = OVERRIDE Invoicing[.]returned/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIReturnCashPaymentCount\(\) = OVERRIDE/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIReturnCashPaymentAmount\(\) = OVERRIDE/);
  assert.match(nativeSalesFixtureSource, /sourceInvoiceFound = CASE WHEN rubrovaCITestInvoice\(\) THEN 1 ELSE 0/);
  assert.match(nativeSalesFixtureSource, /sourceInvoiceLineFound = CASE WHEN rubrovaCITestInvoiceLine\(\) THEN 1 ELSE 0/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIReturnedQuantity\(\)/);
  assert.match(nativeSalesFixtureSource, /rubrovaPartialReturnsReconciliationApi/);
  assert.match(nativeSalesFixtureSource, /BillSalesLedger sl/);
  assert.match(nativeSalesFixtureSource, /returnSalesLedgerCostAmount = rubrovaCIReturnSalesLedgerCostAmount\(\)/);
  assert.match(nativeSalesFixtureSource, /returnSalesLedgerPlannedCostAmount = rubrovaCIReturnSalesLedgerPlannedCostAmount\(\)/);
  assert.match(nativeSalesFixtureSource, /returnReceiptCostLedgerAmount = rubrovaCIReturnReceiptCostLedgerAmount\(\)/);
  assert.match(nativeSalesFixtureSource, /returnReceiptCostLedgerCount = rubrovaCIReturnReceiptCostLedgerCount\(\)/);
  const returnCostProbeSource = nativeSalesFixtureSource
    .split("rubrovaCIReturnSalesLedgerRowCount() =")[1]
    ?.split("rubrovaCIMainOpenSessionCount() = OVERRIDE")[0] ?? "";
  assert.ok(returnCostProbeSource.length > 0);
  assert.match(returnCostProbeSource, /Retail[.]pos\(Retail[.]session\(bill\(line\(sl\)\)\)\) = Retail[.]pos\('rubrova-ci'\)/);
  assert.doesNotMatch(returnCostProbeSource, /rubrovaCITestSession\(\)/);
  assert.match(uiSmokeSource, /double_cost_reversal/);
  assert.match(uiSmokeSource, /UI_SALES_LEDGER_RETURN_COST_SOURCE_SEMANTICS=/);
  assert.match(uiSmokeSource, /UI_SALES_LEDGER_RETURN_COST_DIAGNOSTIC_CAPTURED=true/);
  assert.match(nativeSmokeSource, /UI_SALES_LEDGER_RETURN_COST_DIAGNOSTIC_CAPTURED=true/);
  const nativePosAcceptanceSequence = uiSmokeSource
    .split('UI_SALE_STOCK_DEDUCTED=true')[1]
    ?.split('UI_SALE_SCREENSHOT=')[0] ?? "";
  assert.match(nativePosAcceptanceSequence, /verify_native_return_draft\(context, url, page, screenshot_path\)/);
  assert.doesNotMatch(nativePosAcceptanceSequence, /verify_partial_returns\(context, url\)/);
  assert.match(uiSmokeSource, /UI_NATIVE_RETURN_COMPLETED_END_TO_END=true/);
  assert.match(uiSmokeSource, /"returnBillCount": 1/);
  assert.match(uiSmokeSource, /"cashRefundPaymentCount": 1/);
  // El circuito nativo principal se valida antes; tras el segundo POS se concilian ambos ledgers.
  assert.match(uiSmokeSource, /"incomingQuantity": 11/);
  assert.match(uiSmokeSource, /"outgoingQuantity": 1/);
  const restartedInventoryPersistenceBlock = uiSmokeSource
    .split("def verify_restarted_persistence(")[1]
    ?.split('print("UI_RESTART_PERSISTENCE_STOCK_RECONCILED=true")')[0] ?? "";
  assert.match(restartedInventoryPersistenceBlock, /"incomingQuantity": 12/);
  assert.match(restartedInventoryPersistenceBlock, /"outgoingQuantity": 2/);
  assert.match(restartedInventoryPersistenceBlock, /"onHand": 10/);
  assert.match(uiSmokeSource, /"returnsCount": 1/);
  assert.match(uiSmokeSource, /UI_RESTART_PERSISTENCE_NATIVE_RETURN=true/);
  assert.match(nativeSmokeSource, /UI_NATIVE_RETURN_COMPLETED_END_TO_END=true/);
  assert.match(nativeSmokeSource, /UI_RESTART_PERSISTENCE_NATIVE_RETURN=true/);
  assert.doesNotMatch(nativeSmokeSource, /UI_RETURN_DRAFT_DISCARDED=true/);
  assert.doesNotMatch(nativeSmokeSource, /UI_PARTIAL_RETURNS_RECONCILED=true/);
});

test("la fixture inicializa todos los booleanos con NULL y el smoke extrae ubicaciones sin confundir timestamps", () => {
  assert.match(nativeSalesFixtureSource, /rubrovaCIMixedOverLimitRejected = DATA BOOLEAN/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIMixedOverLimitRejected\(\) <- NULL/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIMixedOverLimitRejectedLocal = DATA LOCAL NESTED BOOLEAN/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIMixedOverLimitRejectedLocal\(\) <- NULL/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIMixedRaceAAccepted = DATA LOCAL NESTED BOOLEAN/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIMixedRaceAAccepted\(\) <- NULL/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIMixedRaceBAccepted = DATA LOCAL NESTED BOOLEAN/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIMixedRaceBAccepted\(\) <- NULL/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIMixedBillCancelRejectedLocal = DATA LOCAL NESTED BOOLEAN/);
  assert.match(nativeSalesFixtureSource, /rubrovaCIMixedBillCancelRejectedLocal\(\) <- NULL/);
  assert.doesNotMatch(nativeSalesFixtureSource, /<-\s*FALSE\s*;/,
    "Las fixtures lsFusion deben limpiar los booleanos con NULL y no asignar FALSE.");
  assert.match(nativeSmokeSource, /report_native_startup_failure\(\)/);
  assert.match(nativeSmokeSource, /record_failed_native_supervisor_exit\(\)/);
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_FAILURE_KIND=lsfusion_logic_initialization/);
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_SOURCE_LOCATION=/);
  assert.match(nativeSmokeSource, /RUBROVA_NATIVE_SUPERVISOR_EXIT_CODE=/);
  assert.ok(nativeSmokeSource.includes("grep -Eo '[[:alpha:]_][[:alnum:]_]*:[0-9]+:[0-9]+'"),
    "La extracción de módulo:línea:columna no debe aceptar horas HH:MM:SS.");
  assert.match(nativeSmokeSource, /Exception while starting logics instance/);
});


test("la referencia vendorReference del fixture de factura delivered respeta el límite MyCompany", () => {
  const match = nativeReplenishmentFixtureSource.match(/Purchase\.vendorReference\(billLifecycleOrderCI\)\s*<-\s*'([^']+)'/);
  assert.ok(match, "No se encontró el vendorReference del pedido Bill delivered");
  assert.equal(match[1], "rubrova-ci-bill-delivered");
  assert.ok(Buffer.byteLength(match[1], "utf8") <= 30,
    "vendorReference excede el límite de 30 caracteres de MyCompany");
  assert.equal((nativeReplenishmentFixtureSource.match(/rubrova-ci-bill-delivered/g) || []).length, 2,
    "La referencia corta debe coincidir en la creación y búsqueda del pedido");
});

test("la recepción Done concilia ubicación principal, hija, put-away, costo y reemplazo", () => {
  for (const fragment of [
    "rubrova-ci-done-location",
    "rubrova-ci-done-child-location",
    "rubrova-ci-done-putaway",
    "rubrova-ci-done-no-putaway",
    "Inventory.done(rubrovaCIDonePutOriginalLine()) <- 2",
    "Inventory.validate(rubrovaCIDonePutOriginal())",
    "NEW donePutAwayCI = Inventory.ReceiptPutAway",
    "Inventory.markAsPutAway(rubrovaCIDonePutOriginal())",
    "Inventory.cancel(rubrovaCIDonePutOriginal())",
    "Inventory.done(rubrovaCIDonePlainOriginalLine()) <- 4",
    "Inventory.validate(rubrovaCIDonePlainOriginal())",
    "Inventory.cancel(rubrovaCIDonePlainOriginal())",
    "rubrovaCIDonePutCanceledMain() <- (OVERRIDE Inventory.onHand(rubrovaCIDoneLocation(), Sales.rubrovaCITestProduct()), 0)",
    "rubrovaCIDonePlainCanceledMain() <- (OVERRIDE Inventory.onHand(rubrovaCIDoneLocation(), Sales.rubrovaCITestProduct()), 0)",
    "putCanceledMain = rubrovaCIDonePutCanceledMain()",
    "plainCanceledMain = rubrovaCIDonePlainCanceledMain()",
    "Inventory.costAmount(rubrovaCIDonePutOriginal())",
    "Inventory.costAmount(rubrovaCIDonePlainOriginal())",
    "rubrovaCIDoneReceiptRun() <- TRUE"
  ]) assert.ok(nativeReplenishmentFixtureSource.includes(fragment), "Falta paso Receipt Done: " + fragment);
  assert.match(uiSmokeSource, /def verify_purchase_receipt_done_cancellation\(/);
  assert.match(uiSmokeSource, /verify_purchase_receipt_done_cancellation\(context, url\)/);
  assert.match(uiSmokeSource, /persisted_only = os[.]environ[.]get\("RUBROVA_UI_VERIFY_PERSISTED_ONLY"/);
  assert.match(uiSmokeSource, /"persistedMain": 12 if persisted_only else 10/);
  assert.match(uiSmokeSource, /"putCanceledMain": 10/);
  assert.match(uiSmokeSource, /"plainCanceledMain": 10/);
  assert.match(nativeSmokeSource, /UI_REPLENISHMENT_RECEIPT_DONE_CANCELLATION_VERIFIED=true/);
  const putCancelAt = nativeReplenishmentFixtureSource.indexOf("Inventory.cancel(rubrovaCIDonePutOriginal())");
  const putCaptureAt = nativeReplenishmentFixtureSource.indexOf("rubrovaCIDonePutCanceledMain() <-");
  const putReplacementAt = nativeReplenishmentFixtureSource.indexOf("rubrovaCIDonePutReplacement() <- Purchase.reserveReceipt");
  assert.ok(putCancelAt >= 0 && putCancelAt < putCaptureAt && putCaptureAt < putReplacementAt,
    "La medición de cancelación con put-away debe capturarse antes del siguiente escenario.");
  const plainCancelAt = nativeReplenishmentFixtureSource.indexOf("Inventory.cancel(rubrovaCIDonePlainOriginal())");
  const plainCaptureAt = nativeReplenishmentFixtureSource.indexOf("rubrovaCIDonePlainCanceledMain() <-");
  const plainReplacementAt = nativeReplenishmentFixtureSource.indexOf("rubrovaCIDonePlainReplacement() <- Purchase.reserveReceipt");
  assert.ok(plainCancelAt >= 0 && plainCancelAt < plainCaptureAt && plainCaptureAt < plainReplacementAt,
    "La medición sin put-away debe capturarse antes de exportar el estado final.");
  assert.match(nativeReplenishmentFixtureSource, /rubrovaPrepareSupplierBillDeliveredReceiptApi/);
  assert.match(nativeReplenishmentFixtureSource, /rubrovaPrepareSupplierBillDeliveredCancellationApi/);
  assert.match(nativeReplenishmentFixtureSource, /rubrovaTestSupplierBillDeliveredCancellationApi/);
  assert.match(nativeReplenishmentFixtureSource, /rubrovaCIBillLifecycleCancellationPrepared = DATA BOOLEAN/);
  assert.doesNotMatch(nativeReplenishmentFixtureSource, /Invoicing[.]cancel\(rubrovaCIBillLifecycleOriginal\(\)\)/,
    "La cancelación de Bill debe ejecutarse por el control UI nativo.");
  assert.match(uiSmokeSource, /click_exact_action\(page, "Cancelar factura"\)/);
  assert.match(uiSmokeSource, /UI_SUPPLIER_BILL_DELIVERED_CANCEL_ACTION_CLICKED=true/);
  assert.match(uiSmokeSource, /rubrovaPrepareSupplierBillDeliveredCancellationApi/);
  assert.match(nativeReplenishmentFixtureSource, /rubrovaCIBillLifecycleLineDoneAfterAssignment/);
  assert.match(nativeReplenishmentFixtureSource, /rubrovaCIBillLifecycleLineDoneAfterValidate/);
  assert.match(nativeReplenishmentFixtureSource, /rubrovaCIBillLifecycleReceiptOriginal = DATA Inventory[.]Receipt/);
  assert.match(nativeReplenishmentFixtureSource, /rubrovaCIBillLifecycleReceiptLineOriginal = DATA Inventory[.]ReceiptLine/);
  assert.match(nativeReplenishmentFixtureSource, /rubrovaCIBillLifecycleReceiptReplacement\(\) <-/);
  assert.match(nativeReplenishmentFixtureSource, /Purchase[.]toBillShipped\(rubrovaCIBillLifecycleOrder\(\)\)/);
  assert.match(uiSmokeSource, /"replacementReceiptDemand": 1[.]0/);
  assert.match(uiSmokeSource, /receiptDoneAfterValidate/);
  assert.match(uiSmokeSource, /UI_SUPPLIER_BILL_DELIVERED_PREPARE_RAW/);
  assert.match(nativeReplenishmentFixtureSource, /Invoicing[.]autoCreateReceipt\(Invoicing[.]billType\(\x27bill\x27\)\) <- NULL/);
  assert.doesNotMatch(nativeReplenishmentFixtureSource, /autoCreateReceipt\(Invoicing[.]billType\(\x27bill\x27\)\) <- FALSE/);
  assert.doesNotMatch(nativeReplenishmentFixtureSource, /Purchase[.]createBill\(rubrovaCIBillLifecycleOrder\(\)\)/,
    "Purchase.createBill abre un formulario y debe ejecutarse desde la sesión UI, nunca por @@api.");
  assert.match(uiSmokeSource, /def open_supplier_bill_order_and_create_delivered_bill\(/);
  assert.match(uiSmokeSource, /click_exact_link\(page, "Compras", submenu_label="Órdenes de compra"\)/);
  assert.match(uiSmokeSource, /click_exact_link\(page, "Órdenes de compra"\)/);
  assert.match(uiSmokeSource, /PROPERTY\(createBill\(o\)\)/);
  assert.match(uiSmokeSource, /click_exact_action\(page, "Crear factura"\)/);
  assert.match(uiSmokeSource, /UI_SUPPLIER_BILL_FORM_OPENED=true/);
  assert.match(uiSmokeSource, /page[.]get_by_role\("button", name="Guardar", exact=True\)/);
  assert.match(uiSmokeSource, /page[.]get_by_text\("Guardar", exact=True\)/);
  assert.match(uiSmokeSource, /UI_SUPPLIER_BILL_SAVE_TEXT_FALLBACK=true/);
  assert.match(uiSmokeSource, /UI_SUPPLIER_BILL_SAVE_TEXT_DIAGNOSTICS/);
  assert.match(uiSmokeSource, /visible_save_indexes/);
  assert.match(uiSmokeSource, /UI_SUPPLIER_BILL_NATIVE_SAVE_CLICKED=true/);
  assert.match(uiSmokeSource, /UI_SUPPLIER_BILL_NATIVE_SAVE_DISPATCHED=true/);
  assert.doesNotMatch(uiSmokeSource, /UI_SUPPLIER_BILL_NATIVE_SAVED=true/);
  assert.match(uiSmokeSource, /persistence_deadline = time[.]monotonic\(\) \+ 45[.]0/);
  assert.match(uiSmokeSource, /timeout=8_000/);
  assert.match(uiSmokeSource, /page[.]wait_for_timeout\(1000\)/);
  assert.match(uiSmokeSource, /UI_SUPPLIER_BILL_COST_PREPARE_POLL_COUNT=/);
  assert.match(uiSmokeSource, /UI_SUPPLIER_BILL_PERSISTED_AND_LINKED=true/);
  assert.doesNotMatch(uiSmokeSource, /RUB-CI-DELIVERED-001|bill_number_field[.]fill|PROPERTY\(number\(b\)\)/,
    "La numeración y el precio deben provenir del ciclo nativo, nunca de escritura UI/API.");
  assert.match(uiSmokeSource, /bill_prepare_payload.get\("billVendorReference"\) != "rubrova-ci-bill-delivered"/);
  assert.match(uiSmokeSource, /bill_prepare_payload.get\("billBelongsToOrder"\) is not True/);
  assert.match(uiSmokeSource, /bill_prepare_payload.get\(field\)/);
  assert.match(uiSmokeSource, /order_count = bill_prepare_payload[.]get\("billByOrderCount", 0\)/);
  assert.match(uiSmokeSource, /reference_count = bill_prepare_payload[.]get\("billByVendorReferenceCount", 0\)/);
  assert.match(uiSmokeSource, /order_count > 1/);
  assert.match(uiSmokeSource, /reference_count > 1/);
  assert.match(uiSmokeSource, /order_count == 1/);
  assert.match(uiSmokeSource, /reference_count == 1/);
  assert.match(uiSmokeSource, /if actual != 1:/);
  assert.match(nativeReplenishmentFixtureSource, /Invoicing[.]vendorReference\(Invoicing[.]Bill b\)/);
  assert.match(nativeReplenishmentFixtureSource, /billVendorReference = Invoicing[.]vendorReference/);
  assert.match(nativeReplenishmentFixtureSource, /billBelongsToOrder = Purchase[.]in\([\s\S]*?\) > 0/);
  const billPreparationApiSource = nativeReplenishmentFixtureSource.slice(
    nativeReplenishmentFixtureSource.indexOf("rubrovaPrepareSupplierBillDeliveredCancellationApi () {"),
    nativeReplenishmentFixtureSource.indexOf("rubrovaTestSupplierBillDeliveredCancellationApi () {")
  );
  assert.match(
    billPreparationApiSource,
    /GROUP MAX Invoicing[.]Bill b\s+IF Purchase[.]in\(rubrovaCIBillLifecycleOrder\(\), b\)\s+AND Invoicing[.]active\(b\)/s,
    "La factura se identifica por el vínculo documental nativo, no por una referencia textual."
  );
  assert.match(billPreparationApiSource, /billTypeCount = Invoicing[.]countBillType\(\)/);
  assert.match(billPreparationApiSource, /orderBillTypeName = Purchase[.]nameBillType/);
  assert.match(billPreparationApiSource, /orderBillTypeNumeratorName = Invoicing[.]nameNumerator\(/);
  assert.match(billPreparationApiSource, /defaultBillTypeNumeratorName = Invoicing[.]nameNumerator\(Invoicing[.]defaultBillType\(\)\)/);
  assert.match(billPreparationApiSource, /billByOrderCount = rubrovaCIBillLifecycleBillByOrderCount\(\)/);
  assert.match(billPreparationApiSource, /billByVendorReferenceCount = rubrovaCIBillLifecycleBillByVendorReferenceCount\(\)/);
  assert.match(
    billPreparationApiSource,
    /rubrovaCIBillLifecycleCancellationPrepared\(\) <- TRUE;[\s\S]*?APPLY;\s*IF canceled\(\) THEN RETURN;/,
    "La identidad de Bill y el estado diagnóstico deben confirmarse para que el endpoint posterior, en otra petición, pueda leerlos."
  );
  assert.match(billPreparationApiSource, /billTypeNumeratorName = Invoicing[.]nameNumerator\(Invoicing[.]type\(/);
  assert.match(nativeReplenishmentFixtureSource, /Invoicing[.]vendorReference\(Invoicing[.]Bill b\)/);
  assert.match(nativeReplenishmentFixtureSource, /billLineReceiptLinked = Invoicing[.]billLine/);
  assert.match(uiSmokeSource, /bill_prepare_payload.get\(field\) is not True/);
  assert.match(uiSmokeSource, /"billLineOrderLineMatches", "billLineReceiptLinked"/);
  const cancellationApiSource = nativeReplenishmentFixtureSource.slice(
    nativeReplenishmentFixtureSource.indexOf("rubrovaTestSupplierBillDeliveredCancellationApi () {")
  );
  assert.match(cancellationApiSource, /billVendorReference = Invoicing[.]vendorReference/);
  assert.match(cancellationApiSource, /billBelongsToOrder = Purchase[.]in/);
  assert.match(cancellationApiSource, /billLineOrderLineMatches = Purchase[.]orderLine/);
  assert.match(cancellationApiSource, /billLineReceiptLinked = Invoicing[.]billLine/);
  assert.ok(cancellationApiSource.includes(
    "billBelongsToOrder = Purchase.in(rubrovaCIBillLifecycleOrder(), rubrovaCIBillLifecycleOriginal()) > 0"
  ), "La sonda post-cancelación debe exportar la relación Order-Bill como booleano, no como conteo.");
  assert.ok(uiSmokeSource.includes('bill_active_after_cancel = payload.get("billActiveAfterCancel")'));
  assert.ok(uiSmokeSource.includes("bill_active_after_cancel not in (None, False)"),
    "El booleano falso de lsFusion se representa como NULL; canceled=true se exige por separado.");
  assert.ok(uiSmokeSource.includes("UI_SUPPLIER_BILL_DELIVERED_REISSUE_AVAILABLE=true"));
  assert.ok(uiSmokeSource.includes("UI_SUPPLIER_BILL_DELIVERED_REISSUE_BLOCKED=true"));
  assert.ok(nativeSmokeSource.includes("UI_SUPPLIER_BILL_DELIVERED_REISSUE_AVAILABLE=true"));
  assert.ok(nativeSmokeSource.includes("UI_SUPPLIER_BILL_DELIVERED_REISSUE_BLOCKED=true"));
  assert.ok(nativeSmokeSource.includes("RESTART_UI_LOG_FILE"));
  assert.match(uiSmokeSource, /persisted_bill_number/);
  assert.match(uiSmokeSource, /payload.get\("billVendorReference"\) != "rubrova-ci-bill-delivered"/);
  assert.doesNotMatch(nativeReplenishmentFixtureSource,
    /Invoicing[.]price\(rubrovaCIBillLifecycleOriginalLine\(\)\)\s*<-/,
    "La prueba no debe modificar el precio de una Bill Ready de sólo lectura.");
  assert.match(uiSmokeSource, /rubrovaPrepareSupplierBillDeliveredReceiptApi/);
  assert.match(bundle, /^Create_bill=Crear factura$/m);
  assert.doesNotMatch(nativeReplenishmentFixtureSource, /Invoicing[.]cancel\(rubrovaCIBillLifecycleOriginal\(\)\)/,
    "La cancelación se realiza en la sesión UI y no desde @@api.");
  assert.match(nativeReplenishmentFixtureSource, /rubrovaCIBillLifecycleReceiptCostAfterCancel/);
  assert.match(uiSmokeSource, /def verify_supplier_bill_delivered_cancellation\(/);
  assert.match(uiSmokeSource, /rubrovaTestSupplierBillDeliveredCancellationApi/);
  assert.match(cancellationApiSource, /billCanceledObserved = Invoicing[.]canceled/);
  assert.match(cancellationApiSource, /billExistsObserved = IF rubrovaCIBillLifecycleOriginal[\\(\\)]* THEN TRUE ELSE NULL/);
  assert.doesNotMatch(cancellationApiSource, /billExistsObserved = IF [^\n]* ELSE FALSE/,
    "lsFusion 6.2 usa NULL como ausencia; FALSE no es un literal booleano válido.");
  assert.match(cancellationApiSource, /billActiveObserved = Invoicing[.]active/);
  assert.match(cancellationApiSource, /billLineReceiptLinkedObserved = Invoicing[.]billLine/);
  assert.match(cancellationApiSource, /receiptCostObserved = \(OVERRIDE/);
  assert.match(uiSmokeSource, /cancellation_deadline = time[.]monotonic\(\) \+ 25[.]0/);
  assert.match(uiSmokeSource, /UI_SUPPLIER_BILL_CANCELLATION_POLL_COUNT=/);
  assert.match(uiSmokeSource, /payload[.]get\("billCanceledObserved"\) is True/);
  assert.ok(uiSmokeSource.includes("no confirmó canceled(Bill)=true"),
    "El smoke debe informar claramente que la lectura independiente no confirmó la cancelación.");
  assert.match(uiSmokeSource, /UI_SUPPLIER_BILL_DELIVERED_CANCELLATION_DIAGNOSTICS_CAPTURED=true/);
  assert.match(nativeSmokeSource, /UI_SUPPLIER_BILL_DELIVERED_CANCELLATION_DIAGNOSTICS_CAPTURED=true/);
});

test("la sonda de recepción Done guarda el pendiente inmediatamente después de recibir", () => {
  assert.match(nativeReplenishmentFixtureSource, /rubrovaCIDonePutReceivedPending\(\) <- \(OVERRIDE Purchase[.]toReceive/);
  assert.match(nativeReplenishmentFixtureSource, /rubrovaCIDonePlainReceivedPending\(\) <- \(OVERRIDE Purchase[.]toReceive/);
  assert.match(uiSmokeSource, /"putReceivedPending": 1/);
  assert.match(uiSmokeSource, /"putCanceledPending": 3/);
  assert.match(uiSmokeSource, /"plainReceivedPending": 0/);
  assert.match(uiSmokeSource, /"plainCanceledPending": 4/);
});

 
test("la reemisión delivered protege AutoReceipt y los contratos de CostLedger", () => {
  assert.ok(
    nativeReplenishmentFixtureSource.includes("Invoicing.autoCreateReceipt(Invoicing.billType('bill')) <- NULL;"),
    "La fixture Purchase→Receipt→Bill debe desactivar AutoReceipt para no crear una segunda recepción física."
  );
  assert.ok(billReceiptSource.includes("AND autoCreateReceipt(type(b)) AND countProductLines(b) DO"));
  assert.ok(billReceiptSource.includes("newReceipt(b);"));
  assert.ok(billReceiptSource.includes("immediate(r) <- TRUE;"));
  assert.ok(billReceiptSource.includes("done(r) <- TRUE;"));
  assert.ok(receiptCostSource.includes("CLASS ReceiptCostLedger 'Receipt' : InCostLedger;"));
  assert.ok(receiptCostSource.includes("costLedger = AGGR ReceiptCostLedger WHERE done(ReceiptLine line) AND active(receipt(line));"));
  assert.ok(receiptCostSource.includes("calcAmount (ReceiptCostLedger l) += cost(line(l));"));
  assert.ok(costLedgerSource.includes("amount '{Amount}' (InCostLedger l) = OVERRIDE dataAmount(l), calcAmount(l) MATERIALIZED;"));
  assert.ok(billReceiptCostSource.includes("AND NOT dataCost(l) THEN"));
  assert.ok(billReceiptCostServiceSource.includes("extraCost (ReceiptLine rl) += NUMERIC[14,2](costAllocated(billLine(rl)));"));
});


test("la reemisión conserva la historia tipada y reutiliza el historial documental sin depender de él", () => {
  assert.ok(objectUtilsHistorySource.includes("META defineHistoryProperty(obj, prop, capt, nameProp)"));
  assert.ok(objectUtilsHistorySource.includes("AND NOT disableHistory() DO"));
  assert.ok(objectUtilsHistorySource.includes("user(l) <- currentUser();"));
  assert.ok(objectUtilsHistorySource.includes("computer(l) <- currentComputer();"));
  assert.ok(objectUtilsHistorySource.includes("PREV(nameProp(let))"));
  assert.ok(docHistorySource.includes("META defineDocHistoryLineProperty(doc, docLine, prop, capt, descrProp)"));
  assert.ok(docHistorySource.includes("AND NOT status(d) = ###doc##Status.draft AND NOT disableHistory() DO"));
  assert.ok(docHistorySource.includes("PREV(prop(l)), prop(l)"));
  assert.ok(receiptHistorySource.includes("@defineDocHistory(receipt, r, product, scheduledDateTime);"));
  assert.ok(receiptHistorySource.includes("@defineDocHistoryLineProperty(receipt, ReceiptLine, initialDemand, 'Initial demand', nameProduct);"));
  assert.ok(passportSourceForReissue.includes("BillLine anterior"));
  assert.ok(passportSourceForReissue.includes("disableHistory=true"));
  assert.ok(passportSourceForReissue.includes("NOT immediate(receipt(rl))"));
});


test("la reemisión conserva el ciclo nativo createBill y la sesión del formulario", () => {
  assert.ok(purchaseOrderBillSource.includes("toBill = ABSTRACT VALUE BOOLEAN (Order);"));
  assert.ok(purchaseOrderBillSource.includes("fill ABSTRACT LIST (Bill, Order);"));
  const createBillStart = purchaseOrderBillSource.indexOf("createBill 'Create Bill' (Order o) {");
  const createBillEnd = purchaseOrderBillSource.indexOf("\n}\n\nFORM orderBillShow", createBillStart);
  assert.ok(createBillStart >= 0 && createBillEnd > createBillStart, "Debe encontrarse el bloque nativo completo createBill.");
  const createBill = purchaseOrderBillSource.slice(createBillStart, createBillEnd);
  const sequence = [
    "APPLY;",
    "IF canceled() THEN RETURN;",
    "NEWSESSION {",
    "NEW nb = Bill {",
    "fill(nb, o);",
    "executeLocalEvents();",
    "SHOW bill OBJECTS b = nb DOCKED;",
  ];
  let previous = -1;
  for (const statement of sequence) {
    const current = createBill.indexOf(statement);
    assert.ok(current > previous, "El ciclo nativo debe mantener el orden: " + sequence.join(" → "));
    previous = current;
  }
  assert.ok(billCanceledSource.includes("canceled(b) <- TRUE;"));
  assert.doesNotMatch(billCanceledSource, /billLine\s*\(\s*ReceiptLine[^\n]*<-\s*NULL/);
  assert.ok(passportSourceForReissue.includes("## 17. Ciclo nativo de sesión"));
  assert.ok(passportSourceForReissue.includes("SHOW bill OBJECTS b = nb DOCKED"));
  assert.ok(passportSourceForReissue.includes("RI-13b"));
});


test("la creación nativa de Bill no debe presumirse SERIALIZABLE", () => {
  const createBillStart = purchaseOrderBillSource.indexOf("createBill 'Create Bill' (Order o) {");
  const createBillEnd = purchaseOrderBillSource.indexOf("\n}\n\nFORM orderBillShow", createBillStart);
  assert.ok(createBillStart >= 0 && createBillEnd > createBillStart);
  const createBill = purchaseOrderBillSource.slice(createBillStart, createBillEnd);
  assert.ok(createBill.includes("APPLY;"));
  assert.doesNotMatch(createBill, /APPLY\s+SERIALIZABLE/,
    "El APPLY inicial guarda la orden; no prueba el aislamiento del formulario Bill DOCKED.");
  assert.ok(sourcePatch.includes("APPLY SERIALIZABLE"),
    "Rubrova ya usa serialización explícita en el circuito concurrente de reintegros POS.");
  assert.ok(passportSourceForReissue.includes("RI-14b"));
  assert.ok(passportSourceForReissue.includes("el aislamiento predeterminado de la base"));
  assert.ok(passportSourceForReissue.includes("`APPLY BEFORE`"));
  assert.ok(passportSourceForReissue.includes("antes de iniciar la transacción"));
  assert.ok(passportSourceForReissue.includes("el Guardar estándar del formulario DOCKED no declara explícitamente SERIALIZABLE"));
  assert.ok(passportSourceForReissue.includes("No se desarrollará ahora un Guardar alternativo"));
  assert.ok(passportSourceForReissue.includes("ni una interceptación de APPLY BEFORE"));
  assert.ok(passportSourceForReissue.includes("vuelve a invocarse recursivamente"));
  assert.ok(passportSourceForReissue.includes("UPDATE_CONFLICT"));
  assert.ok(passportSourceForReissue.includes("TRANSACTTIMEOUT"));
  assert.ok(passportSourceForReissue.includes("TooMuchRetryAttempts"));
  assert.ok(passportSourceForReissue.includes("efectos externos irreversibles"));
  assert.ok(passportSourceForReissue.includes("SQLConflictException"));
  assert.ok(passportSourceForReissue.includes("SQLTimeoutException"));
  assert.ok(passportSourceForReissue.includes("SQLRetryException"));
  assert.ok(applyActionSourceForReissue.includes("context.apply("));
  assert.ok(applyActionSourceForReissue.includes("serializable"));
  assert.ok(dataSessionSourceForReissue.includes("repeatApply(sql, getOwner(), SQLSession.getAttemptCountSum(attemptCountMap))"));
  assert.ok(dataSessionSourceForReissue.includes("return transactApply(BL, stack, serializable"));
  assert.ok(sqlHandledExceptionSourceForReissue.includes("boolean repeatApply(SQLSession sql, OperationOwner owner, int attempts)"));
  assert.ok(sqlHandledExceptionSourceForReissue.includes("return true;"));
  assert.ok(sqlConflictExceptionSourceForReissue.includes("UPDATE_CONFLICT"));
  assert.ok(sqlConflictExceptionSourceForReissue.includes("DEAD_LOCK"));
  assert.ok(sqlTimeoutExceptionSourceForReissue.includes("return type == Type.TRANSACTTIMEOUT || type == Type.TIMEOUT;"));
  assert.ok(sqlTimeoutExceptionSourceForReissue.includes("type == Type.CANCEL"));
  assert.ok(sqlRetryExceptionSourceForReissue.includes("getTooMuchRetryAttempts()"));
  assert.match(billSource, /FORM bill[\s\S]*EDIT Bill OBJECT b\s*;/);
  assert.ok(passportSourceForReissue.includes("System.formApply"));
  assert.ok(passportSourceForReissue.includes("RI-14e"));
  assert.doesNotMatch(passportSourceForReissue, /interceptar APPLY BEFORE y ejecutar serializable/);
});


test("las pestañas POS distinguen la navegación real de tooltips y paneles retenidos", () => {
  assert.ok(uiSmokeSource.includes("def visible_tab_bar_items(page: Any, label: str) -> list[Any]:"));
  assert.ok(uiSmokeSource.includes('page.locator(".tab-bar label.nav-item.nav-link")'));
  assert.ok(uiSmokeSource.includes('candidate.inner_text(timeout=1_000).strip() == label'));
  assert.equal(
    uiSmokeSource.split('visible_tab_bar_items(page, "Turno")').length - 1,
    9,
    "Todos los flujos que seleccionan la pestaña Turno deben usar el selector de navegación, incluido el cierre sin conteo."
  );
});

test("el diagnóstico Docker usa las mismas fixtures canónicas de Retail, Sales, abastecimiento y costos que CI nativo", () => {
  assert.ok(runtimeSmokeSource.includes('cp "$SCRIPT_DIR/fixtures/RubrovaCIRetailFixture.lsf"'));
  assert.ok(runtimeSmokeSource.includes('cp "$SCRIPT_DIR/fixtures/RubrovaCISalesFixture.lsf"'));
  assert.ok(runtimeSmokeSource.includes('cp "$SCRIPT_DIR/fixtures/RubrovaCIReplenishmentFixture.lsf"'));
  assert.ok(runtimeSmokeSource.includes('cp "$SCRIPT_DIR/fixtures/RubrovaCICostLedgerFixture.lsf"'));
  assert.ok(runtimeSmokeSource.includes('RubrovaRetailRefundLimits, RubrovaAuditTrail, RubrovaCustomerTicket, RubrovaRetailRoles, RubrovaCIRetailFixture, RubrovaCISalesFixture, RubrovaCIReplenishmentFixture, RubrovaCICostLedgerFixture;'));
  assert.ok(runtimeSmokeSource.includes('RubrovaCIRetailFixture.lsf RubrovaCISalesFixture.lsf RubrovaCIReplenishmentFixture.lsf RubrovaCICostLedgerFixture.lsf'));
  assert.ok(runtimeSmokeSource.includes('EXPECTED_TOTAL_MODULES=$((EXPECTED_UPSTREAM_MODULES + 15))'));
  assert.ok(runtimeSmokeSource.includes('RUBROVA_CI_COST_LEDGER_LOG_EVIDENCE=false'));
  assert.ok(runtimeSmokeSource.includes('RUBROVA_CI_COST_LEDGER_LOG_EVIDENCE" != "true"'));
  assert.ok(!runtimeSmokeSource.includes('cat >> "$COMPOSE_DIR/docker-server/RubrovaPOSLocalization.lsf"'),
    "Docker no debe sembrar un POS paralelo antes de la fixture Retail canónica.");
  assert.doesNotMatch(runtimeSmokeSource,
    /id\(cashRegisterCI\) <- 'rubrova-ci';/,
    "El POS principal se crea exclusivamente desde RubrovaCIRetailFixture.");
  assert.ok(nativeRetailFixtureSource.includes("id(cashRegisterCI) <- 'rubrova-ci';"));
  assert.ok(nativeRetailFixtureSource.includes("id(refundCashRegisterCI) <- 'rubrova-ci-refund';"),
    "La misma inicialización canónica debe crear también la caja aislada de reintegros.");
  assert.ok(runtimeSmokeSource.includes("id(refundCashRegisterCI) <- 'rubrova-ci-refund';"));
  assert.ok(runtimeSmokeSource.includes("No volver a sembrar el POS principal desde POSLocalization"));
  assert.ok(runtimeSmokeSource.includes("RUBROVA_CI_RETAIL_LOG_EVIDENCE"));
  assert.ok(runtimeSmokeSource.includes("RUBROVA_CI_SALES_LOG_EVIDENCE"));
  assert.ok(runtimeSmokeSource.includes("RUBROVA_CI_REPLENISHMENT_LOG_EVIDENCE"));
  assert.ok(runtimeWorkflowSource.includes("El smoke funcional Docker/Linux terminó con fallo"));
  assert.ok(runtimeWorkflowSource.includes("no se contabiliza como aceptación Docker"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaTestStocktakeBarcodeZeroApi"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaTestStocktakeBarcodeNullApi"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaTestStocktakeBarcodePositiveApi"));
  assert.ok(nativeRetailFixtureSource.includes("Caja de prueba Rubrova"));
});


test("la seguridad Retail reutiliza identidad y RBAC nativos y separa los roles de negocio", () => {
  const authentication = read("vendor/platform/server/src/main/lsfusion/system/Authentication.lsf");
  const reflection = read("vendor/platform/server/src/main/lsfusion/system/Reflection.lsf");
  const security = read("vendor/platform/server/src/main/lsfusion/system/Security.lsf");
  const securityPolicyJava = read("vendor/platform/server/src/main/java/lsfusion/server/physics/admin/authentication/security/policy/SecurityPolicy.java");
  const roleSecurityPolicyJava = read("vendor/platform/server/src/main/java/lsfusion/server/physics/admin/authentication/security/policy/RoleSecurityPolicy.java");
  const elementSecurityPolicyJava = read("vendor/platform/server/src/main/java/lsfusion/server/physics/admin/authentication/security/policy/ElementSecurityPolicy.java");
  const employee = read("vendor/mycompany/src/main/lsfusion/masterdata/partners/employees/Employee.lsf");
  const design = read("docs/SECURITY_AND_AUDIT.md");
  const rolesPassport = read("docs/platform-audit/modules/RubrovaRetailRoles.md");
  const ciSalesFixture = read("scripts/platform/fixtures/RubrovaCISalesFixture.lsf");
  const localDemoRetailFixture = read("scripts/platform/fixtures/RubrovaLocalDemoRetail.lsf");

  assert.ok(authentication.includes("CLASS ABSTRACT User"));
  assert.ok(authentication.includes("CLASS CustomUser"));
  assert.ok(authentication.includes("currentUser = NATIVE User ();"));
  assert.ok(reflection.includes("CLASS PropertyGroup"));
  assert.ok(reflection.includes("CLASS NavigatorElement"));
  assert.ok(reflection.includes("CLASS ABSTRACT ActionOrProperty"));
  assert.ok(reflection.includes("TABLE formPropertyDraw (Form, PropertyDraw);"));
  assert.ok(reflection.includes("canonicalName") && reflection.includes("(NavigatorElement);"));
  assert.ok(reflection.includes("parent") && reflection.includes("= DATA NavigatorElement (NavigatorElement);"));
  assert.ok(security.includes("CLASS UserRole"));
  assert.ok(security.includes("TREE navigatorElements te = NavigatorElement PARENT parent(te)"));
  assert.ok(security.includes("TREE properties tprs = PropertyGroup PARENT parent(tprs), prs = ActionOrProperty"));
  assert.ok(reflectionStartupXmlSource.includes('<property name="initTask" ref="initReflectionTask"/>'));
  const syncNavigatorParentsTask = reflectionStartupXmlSource.split(
    '<bean id="syncNavigatorElementParentsTask"',
  )[1].split("</bean>", 1)[0];
  assert.ok(syncNavigatorParentsTask.includes('<ref bean="syncNavigatorElementsTask"/>'));
  const syncNavigatorElementsTask = reflectionStartupXmlSource.split(
    '<bean id="syncNavigatorElementsTask"',
  )[1].split("</bean>", 1)[0];
  assert.ok(syncNavigatorElementsTask.includes('<ref bean="syncPropertyEntitiesTask"/>'));
  const syncPropertyDrawsTask = reflectionStartupXmlSource.split(
    '<bean id="syncPropertyDrawsTask"',
  )[1].split("</bean>", 1)[0];
  assert.ok(syncPropertyDrawsTask.includes('<ref bean="syncPropertyEntitiesTask"/>'),
    "PropertyDraw synchronization must wait for ActionOrProperty entities used by its native mapping.");
  const reflectionManagerSource = read("vendor/platform/server/src/main/java/lsfusion/server/physics/admin/reflection/controller/manager/ReflectionManager.java");
  assert.ok(reflectionManagerSource.includes("drawEntity.getReflectionActionOrProperty()"));
  assert.ok(reflectionManagerSource.includes("reflectionLM.actionOrPropertyPropertyDraw.getMapping(keyPropertyDraw)"));
  const prereadSecurityPoliciesTask = reflectionStartupXmlSource.split(
    '<bean id="prereadSecurityPoliciesTask"',
  )[1].split("</bean>", 1)[0];
  assert.ok(prereadSecurityPoliciesTask.includes('<ref bean="syncNavigatorElementParentsTask"/>'));
  const initReflectionTask = reflectionStartupXmlSource.split(
    '<bean id="initReflectionTask"',
  )[1].split("</bean>", 1)[0];
  assert.ok(initReflectionTask.includes('<ref bean="prereadSecurityPoliciesTask"/>'));
  assert.ok(nativeReflectionSyncTaskSource.includes('!SystemProperties.lightStart || runInDebug()'));

  assert.ok(security.includes("TABLE customUserRole (CustomUser, UserRole);"));
  assert.ok(security.includes("mainRole = DATA UserRole (User);"));
  assert.ok(security.includes("mainRole (CustomUser user) = mainRole[User](user) IF user IS CustomUser;"));
  assert.ok(security.includes("overIn(User user, UserRole role) += mainRole(user) == role;"));
  assert.ok(security.includes("has '{security.in}' (User user, UserRole role) = in(user, role) OR overIn(user, role) MATERIALIZED;"));
  assert.ok(security.includes("in '{security.in}' = DATA BOOLEAN (CustomUser, UserRole);"));
  const customUserMembershipForm = security.slice(
    security.indexOf("EXTEND FORM customUser"),
    security.indexOf("// ------------------- User permissions"),
  );
  assert.ok(customUserMembershipForm.includes("PROPERTIES(u, ur) in"));
  assert.ok(employee.includes("PROPERTIES(e,ur) in"));
  assert.ok(security.includes("permit '{security.permit}'"));
  assert.ok(security.includes("forbid '{security.forbid}'"));
  assert.ok(security.includes("permission###type (UserRole ur, PropertyGroup g) = OVERRIDE dataPermission###type(ur, g), nearestParentPermission###type(ur, g);"));
  assert.ok(security.includes("permission###type (UserRole ur, ActionOrProperty p) = OVERRIDE dataPermission###type(ur, p), nearestParentPermission###type(ur, parent(p));"));
  assert.ok(security.includes("permission (UserRole ur, NavigatorElement e) = OVERRIDE dataPermission(ur, e), nearestParentPermission(ur, e);"));
  assert.ok(security.includes("(GROUP MAX has(u, UserRole ur) AND permission(ur, ne) == Permission.permit AND NOT disableRole(ur)) OR NOT"));
  assert.ok(securityPolicyJava.includes("boolean result = true;"));
  assert.ok(securityPolicyJava.includes("if(permission)\n                    return true;\n                else\n                    result = false;"));
  assert.ok(securityPolicyJava.includes("return result;"));
  assert.ok(roleSecurityPolicyJava.includes("if(changePermission != null && !changePermission)"));
  assert.ok(roleSecurityPolicyJava.includes("changeAction.ignoreChangeSecurityPolicy"));
  assert.ok(roleSecurityPolicyJava.includes("return null;"));
  assert.ok(elementSecurityPolicyJava.includes("return permission.get(obj);"));
  assert.ok(security.includes("TABLE userRoleActionOrProperty (UserRole, ActionOrProperty);"));
  assert.ok(employee.includes("CLASS Employee 'Employee' : Individual, CustomUser;"));
  assert.ok(employee.includes("OBJECTS ur = UserRole"));
  assert.ok(ciSalesFixture.includes("rubrovaCITestMainRoleOnly() = customUserLogin('rubrova-ci-main-role-only');"));
  assert.ok(ciSalesFixture.includes("mainRole[User](rubrovaCITestMainRoleOnly()) <- userRoleSID('rubrova_gerente');"));
  assert.ok(ciSalesFixture.includes("MODULE RubrovaCISalesFixture;"));
  assert.ok(ciSalesFixture.includes("REQUIRE MyCompany, Reflection,"));
  assert.ok(ciSalesFixture.includes("rubrovaTestMainRoleMembershipResolutionApi () {"));
  assert.ok(ciSalesFixture.includes("effectiveHasManagerRole = CASE WHEN has("));
  assert.ok(ciSalesFixture.includes("rubrovaTestCashExpenseReportAllowedRolesApi () {"));
  assert.ok(ciSalesFixture.includes("rubrovaTestCashExpenseReportCompanyIsolationApi () {"));
  assert.ok(ciSalesFixture.includes("rubrovaTestCashExpenseReportDeniedRolesApi () {"));
  for (const apiName of [
    "rubrovaTestSecurityPolicyCatalogApi () {",
    "rubrovaTestSecurityPropertyGroupsApi () {",
    "rubrovaTestSecurityRoleNavigatorPolicyApi () {",
    "rubrovaTestSecurityRoleGroupPolicyApi () {",
    "rubrovaTestSecurityRoleElementPolicyApi () {",
    "rubrovaTestSecurityPropertyRowsApi () {",
    "rubrovaTestSecurityActionRowsApi () {",
    "rubrovaTestSecurityRetailFormDrawsApi () {",
  ]) assert.ok(ciSalesFixture.includes(apiName), apiName);

  const reflectionCatalogApi = ciSalesFixture.slice(
    ciSalesFixture.indexOf("rubrovaTestSecurityPolicyCatalogApi () {"),
    ciSalesFixture.indexOf("} @@api;", ciSalesFixture.indexOf("rubrovaTestSecurityPolicyCatalogApi () {")),
  );
  assert.ok(reflectionCatalogApi.includes("navigatorTree ="));
  assert.equal(reflectionCatalogApi.includes("propertyGroupTree"), false);
  assert.equal((reflectionCatalogApi.match(/GROUP CONCAT/g) || []).length, 1);
  assert.equal(reflectionCatalogApi.includes("nativePropertyEntityCount"), false);

  const propertyGroupsApiStart = ciSalesFixture.indexOf("rubrovaTestSecurityPropertyGroupsApi () {");
  const propertyGroupsApiEnd = ciSalesFixture.indexOf("} @@api;", propertyGroupsApiStart);
  const propertyGroupsApi = ciSalesFixture.slice(propertyGroupsApiStart, propertyGroupsApiEnd);
  assert.ok(propertyGroupsApi.includes("Reflection.SID[Reflection.PropertyGroup](Reflection.PropertyGroup pg) + '|' +"));
  assert.ok(propertyGroupsApi.includes("Reflection.caption[Reflection.PropertyGroup](pg)"));
  assert.ok(propertyGroupsApi.includes("Reflection.parent[Reflection.PropertyGroup](pg)"));
  assert.ok(propertyGroupsApi.includes("Reflection.SID[Reflection.PropertyGroup](Reflection.parent[Reflection.PropertyGroup](pg))"));
  assert.ok(propertyGroupsApi.includes("ORDER Reflection.SID[Reflection.PropertyGroup](pg)"));
  assert.equal((propertyGroupsApi.match(/GROUP CONCAT/g) || []).length, 1);

  const roleNavigatorPolicyStart = ciSalesFixture.indexOf("rubrovaTestSecurityRoleNavigatorPolicyApi () {");
  const roleNavigatorPolicyEnd = ciSalesFixture.indexOf("} @@api;", roleNavigatorPolicyStart);
  const roleNavigatorPolicyApi = ciSalesFixture.slice(roleNavigatorPolicyStart, roleNavigatorPolicyEnd);
  assert.ok(roleNavigatorPolicyApi.includes("Security.dataPermission[Security.UserRole,Reflection.NavigatorElement]"));
  assert.ok(roleNavigatorPolicyApi.includes("Security.permission[Security.UserRole,Reflection.NavigatorElement]"));
  assert.ok(roleNavigatorPolicyApi.includes("Reflection.canonicalName[Reflection.NavigatorElement](Reflection.NavigatorElement ne)"));
  assert.ok(roleNavigatorPolicyApi.includes("Reflection.parent[Reflection.NavigatorElement](ne)"));
  assert.ok(roleNavigatorPolicyApi.includes("Security.sid[Security.UserRole](ur) = 'rubrova_auditor'"));
  assert.ok(roleNavigatorPolicyApi.includes("ORDER Security.sid[Security.UserRole](ur)"));
  assert.equal((roleNavigatorPolicyApi.match(/GROUP CONCAT/g) || []).length, 1);
  assert.ok(uiSmokeSource.includes("rubrovaTestSecurityRoleNavigatorPolicyApi"));
  assert.ok(uiSmokeSource.includes("expected_role_navigator_pairs"));
  assert.ok(uiSmokeSource.includes("nativeRoleNavigatorPolicyExplicitRuleCount"));
  assert.ok(uiSmokeSource.includes("UI_SECURITY_POLICY_ROLE_NAVIGATOR_BASELINE_VERIFIED=true"));

  const roleGroupPolicyStart = ciSalesFixture.indexOf("rubrovaTestSecurityRoleGroupPolicyApi () {");
  const roleGroupPolicyEnd = ciSalesFixture.indexOf("} @@api;", roleGroupPolicyStart);
  const roleGroupPolicyApi = ciSalesFixture.slice(roleGroupPolicyStart, roleGroupPolicyEnd);
  assert.ok(roleGroupPolicyApi.includes("Security.dataPermissionView[Security.UserRole,Reflection.PropertyGroup]"));
  assert.ok(roleGroupPolicyApi.includes("Security.permissionView[Security.UserRole,Reflection.PropertyGroup]"));
  assert.ok(roleGroupPolicyApi.includes("Security.dataPermissionChange[Security.UserRole,Reflection.PropertyGroup]"));
  assert.ok(roleGroupPolicyApi.includes("Security.permissionChange[Security.UserRole,Reflection.PropertyGroup]"));
  assert.ok(roleGroupPolicyApi.includes("Security.dataPermissionEditObjects[Security.UserRole,Reflection.PropertyGroup]"));
  assert.ok(roleGroupPolicyApi.includes("Security.permissionEditObjects[Security.UserRole,Reflection.PropertyGroup]"));
  assert.ok(roleGroupPolicyApi.includes("Security.dataPermissionGroupChange[Security.UserRole,Reflection.PropertyGroup]"));
  assert.ok(roleGroupPolicyApi.includes("Security.permissionGroupChange[Security.UserRole,Reflection.PropertyGroup]"));
  assert.equal((roleGroupPolicyApi.match(/GROUP CONCAT/g) || []).length, 1);

  const roleElementPolicyStart = ciSalesFixture.indexOf("rubrovaTestSecurityRoleElementPolicyApi () {");
  const roleElementPolicyEnd = ciSalesFixture.indexOf("} @@api;", roleElementPolicyStart);
  const roleElementPolicyApi = ciSalesFixture.slice(roleElementPolicyStart, roleElementPolicyEnd);
  assert.ok(roleElementPolicyApi.includes("Reflection.canonicalName[Reflection.ActionOrProperty](Reflection.ActionOrProperty aop)"));
  assert.ok(roleElementPolicyApi.includes("Reflection.isProperty(aop)"));
  assert.ok(roleElementPolicyApi.includes("Reflection.parent[Reflection.ActionOrProperty](aop)"));
  for (const dimension of ["View", "Change", "EditObjects", "GroupChange"]) {
    assert.ok(roleElementPolicyApi.includes("Security.dataPermission" + dimension + "[Security.UserRole,Reflection.ActionOrProperty]"));
    assert.ok(roleElementPolicyApi.includes("Security.permission" + dimension + "[Security.UserRole,Reflection.ActionOrProperty]"));
  }
  assert.ok(roleElementPolicyApi.includes("Security.sid[Security.UserRole](ur) = 'rubrova_auditor'"));
  assert.ok(roleElementPolicyApi.includes("Security.dataPermissionGroupChange[Security.UserRole,Reflection.ActionOrProperty](ur, aop)"));
  assert.ok(roleElementPolicyApi.includes("ORDER Security.sid[Security.UserRole](ur)"));
  assert.ok(roleElementPolicyApi.includes("), '\\n'"), "La exportación usa un separador de fila real");
  assert.equal((roleElementPolicyApi.match(/GROUP CONCAT/g) || []).length, 1);
  assert.ok(uiSmokeSource.includes("rubrovaTestSecurityRoleGroupPolicyApi"));
  assert.ok(uiSmokeSource.includes("expected_role_group_pairs"));
  assert.ok(uiSmokeSource.includes("nativeRoleGroupPolicyExplicitRuleCount"));
  assert.ok(uiSmokeSource.includes("rubrovaTestSecurityRoleElementPolicyApi"));
  assert.ok(uiSmokeSource.includes("nativeRoleElementPolicyExplicitRuleCount"));
  assert.ok(uiSmokeSource.includes("nativeRoleElementPolicyConfigured"));
  assert.ok(uiSmokeSource.includes("UI_SECURITY_POLICY_ROLE_ELEMENT_BASELINE_VERIFIED=true"));
  assert.ok(uiSmokeSource.includes('"schemaVersion": 11'));
  assert.equal(reflectionCatalogApi.includes("nativeSecurityPropertyRows"), false);
  assert.equal(reflectionCatalogApi.includes("Reflection.PropertyDraw"), false);
  assert.equal(reflectionCatalogApi.includes("canonicalNameActionOrProperty"), false);
  assert.equal(reflectionCatalogApi.includes("Reflection.caption[Reflection.ActionOrProperty]"), false);

  const propertyRowsApiStart = ciSalesFixture.indexOf("rubrovaTestSecurityPropertyRowsApi () {");
  const propertyRowsApiEnd = ciSalesFixture.indexOf("} @@api;", propertyRowsApiStart);
  const propertyRowsApi = ciSalesFixture.slice(propertyRowsApiStart, propertyRowsApiEnd);
  assert.ok(propertyRowsApi.includes("Reflection.canonicalName[Reflection.Property](Reflection.Property propRow) + '||'"));
  assert.ok(propertyRowsApi.includes("IF propRow, '\\n'"));
  assert.ok(propertyRowsApi.includes("ORDER Reflection.canonicalName[Reflection.Property](propRow)"));
  assert.equal((propertyRowsApi.match(/GROUP CONCAT/g) || []).length, 1);
  assert.equal(propertyRowsApi.includes("Reflection.caption["), false);

  const actionRowsApiStart = ciSalesFixture.indexOf("rubrovaTestSecurityActionRowsApi () {");
  const actionRowsApiEnd = ciSalesFixture.indexOf("} @@api;", actionRowsApiStart);
  const actionRowsApi = ciSalesFixture.slice(actionRowsApiStart, actionRowsApiEnd);
  assert.ok(actionRowsApi.includes("Reflection.canonicalName[Reflection.Action](Reflection.Action actRow) + '||'"));
  assert.ok(actionRowsApi.includes("IF actRow, '\\n'"));
  assert.ok(actionRowsApi.includes("ORDER Reflection.canonicalName[Reflection.Action](actRow)"));
  assert.equal((actionRowsApi.match(/GROUP CONCAT/g) || []).length, 1);
  assert.equal(actionRowsApi.includes("Reflection.caption["), false);

  const retailFormDrawApiStart = ciSalesFixture.indexOf("rubrovaTestSecurityRetailFormDrawsApi () {");
  const retailFormDrawApiEnd = ciSalesFixture.indexOf("} @@api;", retailFormDrawApiStart);
  const retailFormDrawApi = ciSalesFixture.slice(retailFormDrawApiStart, retailFormDrawApiEnd);
  assert.ok(retailFormDrawApi.includes("Reflection.PropertyDraw pd"));
  assert.ok(retailFormDrawApi.includes("Reflection.nameForm(pd)"));
  assert.ok(retailFormDrawApi.includes("Reflection.sid[Reflection.PropertyDraw](pd)"));
  assert.ok(retailFormDrawApi.includes("Reflection.actionOrProperty(pd)"));
  assert.ok(retailFormDrawApi.includes("Reflection.canonicalNameActionOrProperty(pd)"));
  assert.ok(retailFormDrawApi.includes("Reflection.parent[Reflection.ActionOrProperty]"));
  assert.ok(retailFormDrawApi.includes("Reflection.groupObject(pd)"));
  assert.ok(retailFormDrawApi.includes("Reflection.sid[Reflection.GroupObject](Reflection.groupObject(pd))"));
  assert.equal(retailFormDrawApi.includes("Reflection.SID[Reflection.GroupObject]"), false,
    "GroupObject exposes lowercase Reflection.sid; an uppercase SID selector does not exist.");
  assert.ok(reflection.includes("groupObject '{reflection.group.object.property.draw}' = DATA GroupObject (PropertyDraw);"));
  assert.ok(reflection.includes("sid '{reflection.sid.group.object}' = DATA STRING[100] (GroupObject)"));
  assert.ok(retailFormDrawApi.includes("'Retail.posDashboard'"));
  assert.ok(retailFormDrawApi.includes("'Retail.rubrovaCashCounts'"));
  assert.ok(retailFormDrawApi.includes("'Retail.rubrovaRetailCashExpenseReport'"));
  assert.ok(retailFormDrawApi.includes("ORDER Reflection.nameForm(pd)"));
  assert.equal((retailFormDrawApi.match(/GROUP CONCAT/g) || []).length, 1);
  assert.ok(uiSmokeSource.includes("rubrovaTestSecurityRetailFormDrawsApi"));
  assert.ok(uiSmokeSource.includes("expected_retail_form_names"));
  assert.ok(uiSmokeSource.includes("required_retail_form_names"));
  assert.ok(uiSmokeSource.includes("actionOrPropertyCanonicalName"));
  assert.ok(uiSmokeSource.includes("UI_SECURITY_POLICY_FORM_DRAWS_VERIFIED=true"));
  assert.ok(uiSmokeSource.includes("retailFormPropertyDrawMappedRows"));
  assert.ok(uiSmokeSource.includes("retailFormPropertyDrawUnmappedRows"));
  assert.ok(uiSmokeSource.includes('parts = row.split("|", 6)'));
  assert.ok(uiSmokeSource.includes("group_object_sid = group_object_sid or None"));
  assert.equal(uiSmokeSource.includes("PropertyDraw sin GroupObject nativo"), false);
  assert.ok(uiSmokeSource.includes('"groupObjectSid": group_object_sid'));
  assert.ok(uiSmokeSource.includes("missing_group_object_form_draw_details"));
  assert.ok(uiSmokeSource.includes("retailFormPropertyDrawMissingGroupObjectRows"));
  assert.ok(uiSmokeSource.includes("formPropertyDrawsWithoutGroupObject"));
  assert.ok(uiSmokeSource.includes("unmappedFormPropertyDraws"));
  assert.ok(uiSmokeSource.includes("unmappedByGroupObject"));
  assert.ok(uiSmokeSource.includes('key=lambda value: value or ""'));
  assert.ok(uiSmokeSource.includes("groupObjectSid"));
  assert.ok(uiSmokeSource.includes('"schemaVersion": 11'));

  const navigatorTreeQuery = reflectionCatalogApi.slice(
    reflectionCatalogApi.indexOf("navigatorTree ="),
    reflectionCatalogApi.indexOf("} @@api;"),
  );
  assert.ok(navigatorTreeQuery.includes("Reflection.NavigatorElement ne"));
  assert.ok(navigatorTreeQuery.includes("Reflection.parent[Reflection.NavigatorElement](ne)"));
  assert.ok(navigatorTreeQuery.includes("Reflection.canonicalName[Reflection.NavigatorElement](Reflection.parent[Reflection.NavigatorElement](ne))"));
  assert.ok(navigatorTreeQuery.includes("IF ne, '\\n'"));
  assert.ok(uiSmokeSource.includes("unknown_navigator_parents"));
  assert.ok(navigatorTreeQuery.includes("ORDER Reflection.canonicalName[Reflection.NavigatorElement](ne)"));
  assert.equal((navigatorTreeQuery.match(/GROUP CONCAT/g) || []).length, 1);
  assert.equal(navigatorTreeQuery.includes("Reflection.NavigatorAction"), false);
  assert.equal(navigatorTreeQuery.includes("Reflection.NavigatorFolder"), false);
  assert.equal(uiSmokeSource.includes("rubrovaTestSecurityPropertyCountApi"), false);
  assert.equal(uiSmokeSource.includes("rubrovaTestSecurityActionCountApi"), false);
  assert.ok(uiSmokeSource.includes("rubrovaTestSecurityPropertyGroupsApi"));
  assert.ok(uiSmokeSource.includes('"propertyGroups"] <= 0'));
  assert.ok(uiSmokeSource.includes("System_propertyPolicy"));
  assert.ok(uiSmokeSource.includes('if not any(item["parent"] for item in parsed_property_groups.values()):'));
  assert.ok(uiSmokeSource.includes("unknown_property_group_parents"));
  assert.ok(uiSmokeSource.includes('"schemaVersion": 11'));
  assert.ok(uiSmokeSource.includes("rubrovaTestSecurityPropertyRowsApi"));
  assert.ok(uiSmokeSource.includes("rubrovaTestSecurityActionRowsApi"));
  assert.ok(uiSmokeSource.includes("classAggregationsIsolated"));
  assert.ok(uiSmokeSource.includes('"propertiesWithCanonicalName": len(property_rows)'));
  assert.ok(uiSmokeSource.includes('"actionsWithCanonicalName": len(action_rows)'));
  assert.ok(uiSmokeSource.includes("countSemantics"));
  assert.ok(uiSmokeSource.includes("UI_SECURITY_POLICY_RUNTIME_CATALOG_VERIFIED=true"));
  assert.ok(uiSmokeSource.includes("security-policy-runtime-catalog.json"));
  assert.ok(uiSmokeSource.includes("UI_SECURITY_POLICY_RUNTIME_CATALOG_ARTIFACT="));
  assert.ok(retailRolesSource.includes("rubrovaEmployeePrimaryCompanyMatches(User u, MasterData.Company c) ="));
  assert.ok(retailRolesSource.includes("rubrovaEmployeePrimaryCompanyMatches(u, c)"));
  assert.ok(retailRolesSource.includes("rubrovaEmployeePrimaryCompanyMatches(u, rubrovaStoreCompany(s))"));
  assert.ok(retailRolesSource.includes("rubrovaEmployeePrimaryCompanyMatches(u, company(p))"));
  assert.ok(retailRolesSource.includes("rubrovaEmployeePrimaryCompanyMatches(approver, company(pos(s)))"));
  assert.ok(retailRolesSource.includes("rubrovaEmployeePrimaryCompanyMatches(operator, company(pos(s)))"));


  for (const marker of [
    "Matriz inicial de roles de Rubrova Retail",
    "Propietario",
    "Gerente",
    "Encargado / supervisor",
    "Cajero / vendedor",
    "Depósito / compras",
    "Preparación / cocina",
    "Auditor",
    "el rol técnico `admin` de lsFusion no debe equivaler automáticamente a gerente de negocio",
    "Por eso `mainRole(User)` también puede satisfacer las comprobaciones `has()`",
    "no se ha completado un inventario exhaustivo de todos los puntos de escritura de `mainRole`",
    "se inspeccionaron 115 archivos LSF",
    "Cobertura del guard estático en CI — HEAD",
    "un total de **868 archivos LSF**",
    "`mainRole[User](...)`",
    "no un parser completo de LSF ni una barrera server-side",
    "15 concesiones directas por SID en tres archivos",
    "RubrovaCISalesFixture.lsf",
    "RubrovaLocalDemoRetail.lsf",
    "Alcance de roles y empresas — decisión vigente para el primer escenario",
    "La decisión para el alcance inicial es **no crear una relación paralela",
    "Los predicados de un argumento",
    "Decisión de arquitectura: reutilizar Security y Authentication de lsFusion 6.2",
    "No construir un RBAC paralelo.",
    "`onFinallyStarted()`",
    "Alternativa condicional para roles diferentes por empresa (no aprobada ni implementada)",
    "`rubrovaEmployeeCompanyRole(Employee, Company, UserRole)`",
    "Acceso adicional no equivale a rol",
    "La asignación, revocación y transferencia se valida en servidor y transacción.",
    "Proteger al último propietario",
    "quien la inició nunca puede aprobar su propia solicitud",
    "El servidor verifica rol de negocio",
    "workflow #1289",
    "UI_CASH_COUNT_SCOPE_SESSION_REVOCATION_VERIFIED=true",
    "UI_CASH_COUNT_SCOPE_POS_REVOCATION_VERIFIED=true",
    "UI_RESTART_PERSISTENCE_CASH_SCOPE_REVOCATION=true",
    "Revalidación integral de caja y alcance — workflow #1326",
    "UI_CASH_COUNT_ROLE_MATRIX_VERIFIED=true",
    "UI_CASH_COUNT_SCOPED_AUTH_VERIFIED=true",
    "UI_CASH_DENOMINATION_COMPANY_SCOPE_VERIFIED=true",
    "No ampliar esta evidencia específica a “RBAC general aceptado”",
    "RUBROVA_NATIVE_POSTGRES_BACKUP_RESTORE=passed",
  ]) {
    assert.ok(design.includes(marker), "Falta una regla de seguridad Retail: " + marker);
  }
  assert.ok(rolesPassport.includes("Run [#1289 / `49788208402`]"), "El pasaporte de roles debe conservar la evidencia runtime de revocación POS/turno.");
  assert.ok(rolesPassport.includes("run #1311 — validación de plataforma"), "El pasaporte de roles debe conservar la revalidación runtime del 16/12/2026.");
  assert.ok(rolesPassport.includes("La ejecución [#1326 / `49851486598`]"), "El pasaporte de roles debe registrar la ejecución nativa #1326.");
  for (const marker of [
    "UI_CASH_COUNT_ROLE_MATRIX_VERIFIED=true",
    "UI_CASH_COUNT_SCOPED_AUTH_VERIFIED=true",
    "UI_CASH_DENOMINATION_COMPANY_SCOPE_VERIFIED=true",
    "UI_CASH_COUNT_SCOPE_SESSION_REVOCATION_VERIFIED=true",
    "UI_CASH_COUNT_SCOPE_POS_REVOCATION_VERIFIED=true",
    "UI_RESTART_PERSISTENCE_CASH_SCOPE_REVOCATION=true",
    "UI_RESTART_PERSISTENCE_CASH_COUNT_STALE=true",
    "RUBROVA_NATIVE_POSTGRES_BACKUP_RESTORE=passed",
  ]) assert.ok(rolesPassport.includes(marker), "Falta evidencia #1326 en el pasaporte: " + marker);
  for (const marker of [
    "UI_RESTART_PERSISTENCE_CASH_COUNT_STALE=true",
    "UI_RESTART_PERSISTENCE_CASH_SCOPE_REVOCATION=true",
    "RUBROVA_NATIVE_RESTART_PERSISTENCE=passed",
    "RUBROVA_NATIVE_SMOKE=passed",
  ]) assert.ok(rolesPassport.includes(marker), "Falta evidencia del smoke #1311 en el pasaporte: " + marker);
  assert.ok(ciSalesFixture.includes("in(rubrovaCITestOwner(), userRoleSID('rubrova_propietario')) <- TRUE;"), "El inventario debe contemplar la asignación de roles en la fixture CI.");
  assert.ok(localDemoRetailFixture.includes("in(rubrovaLocalDemoOwner(), userRoleSID('rubrova_propietario')) <- TRUE;"), "El inventario debe contemplar el propietario de la demo aislada.");
  for (const marker of [
    "UI_CASH_COUNT_SCOPE_SESSION_REVOCATION_VERIFIED=true",
    "UI_CASH_COUNT_SCOPE_POS_REVOCATION_VERIFIED=true",
    "UI_RESTART_PERSISTENCE_CASH_SCOPE_REVOCATION=true",
  ]) assert.ok(rolesPassport.includes(marker), "Falta evidencia de revocación POS/turno en el pasaporte: " + marker);
});

test("los escritores directos de membresías UserRole quedan inventariados en CI", () => {
  const scanRoots = [
    "extensions/lsfusion",
    "vendor/platform/server/src/main/lsfusion",
    "vendor/mycompany/src/main/lsfusion",
    "scripts/platform/fixtures",
  ];

  function collectLsfFiles(relativeDirectory) {
    const absoluteDirectory = path.join(root, relativeDirectory);
    if (!existsSync(absoluteDirectory)) return [];
    return readdirSync(absoluteDirectory, { withFileTypes: true }).flatMap((entry) => {
      const relativePath = path.posix.join(relativeDirectory, entry.name);
      const absolutePath = path.join(root, ...relativePath.split("/"));
      if (entry.isDirectory()) return collectLsfFiles(relativePath);
      return entry.isFile() && entry.name.endsWith(".lsf") ? [relativePath] : [];
    });
  }

  const lsfFiles = scanRoots.flatMap(collectLsfFiles).sort();
  const membershipWrites = [];
  const mainRoleWrites = [];

  const unclassifiedRoleMembershipWrites = [];

  for (const file of lsfFiles) {
    const source = read(file);
    const userRoleVariables = findUserRoleVariables(source);

    for (const assignment of findLsfAssignedCalls(source, "in")) {
      const [, roleArgument = ""] = splitLsfArguments(assignment.arguments);
      const sid = roleArgument.match(/userRoleSID\s*\(\s*'([^']+)'\s*\)/)?.[1];
      const roleVariable = roleArgument.match(/^([A-Za-z_][A-Za-z0-9_]*)$/)?.[1];

      if (sid) {
        membershipWrites.push({ file, line: assignment.line, sid });
      } else if (roleVariable && userRoleVariables.has(roleVariable)) {
        unclassifiedRoleMembershipWrites.push({ file, line: assignment.line, roleVariable });
      }
    }

    for (const assignment of findLsfAssignedCalls(source, "mainRole")) {
      mainRoleWrites.push({ file, line: assignment.line });
    }
  }

  const multilineScannerFixture = [
    "/* in(ignored, userRoleSID('comment')) <- TRUE; */",
    'const note = "mainRole(user) <- fake;";',
    "in(",
    "  demoUser(),",
    "  userRoleSID('rubrova_gerente')",
    ") <- TRUE;",
    "mainRole(",
    "  demoUser()",
    ") <- userRoleSID('rubrova_propietario');",
    "mainRole[User](demoUser()) <- userRoleSID('rubrova_gerente');",
  ].join("\n");
  assert.deepEqual(
    findLsfAssignedCalls(multilineScannerFixture, "in").map((assignment) => ({
      line: assignment.line,
      sid: assignment.arguments.match(/userRoleSID\s*\(\s*'([^']+)'\s*\)/)?.[1] ?? "unknown",
    })),
    [{ line: 3, sid: "rubrova_gerente" }],
    "El inventario debe detectar asignaciones multilinea y omitir comentarios.",
  );
  assert.deepEqual(
    findLsfAssignedCalls(multilineScannerFixture, "mainRole").map((assignment) => assignment.line),
    [7, 10],
    "El inventario debe detectar escrituras multilinea y tipadas de mainRole, y omitir cadenas.",
  );

  const dynamicRoleScannerFixture = [
    "UserRole assignedRole;",
    "OBJECTS anotherRole = UserRole",
    "UserRole",
    "in(demoUser(), assignedRole) <- TRUE;",
    "in(demoUser(), anotherRole) <- TRUE;",
  ].join("\n");
  const dynamicRoleVariables = findUserRoleVariables(dynamicRoleScannerFixture);
  assert.deepEqual(
    [...dynamicRoleVariables].sort(),
    ["anotherRole", "assignedRole"],
    "El escáner debe reconocer variables declaradas de tipo UserRole.",
  );
  assert.deepEqual(
    findLsfAssignedCalls(dynamicRoleScannerFixture, "in")
      .map((assignment) => {
        const [, roleArgument = ""] = splitLsfArguments(assignment.arguments);
        const roleVariable = roleArgument.match(/^([A-Za-z_][A-Za-z0-9_]*)$/)?.[1];
        return roleVariable && dynamicRoleVariables.has(roleVariable) ? roleVariable : null;
      }),
    ["assignedRole", "anotherRole"],
    "El escáner debe detectar concesiones mediante variables UserRole, no sólo SIDs literales.",
  );


  const expectedWriters = [
    "extensions/lsfusion/RubrovaRetailRoles.lsf",
    "scripts/platform/fixtures/RubrovaCISalesFixture.lsf",
    "scripts/platform/fixtures/RubrovaLocalDemoRetail.lsf",
    "vendor/platform/server/src/main/lsfusion/system/Security.lsf",
  ];
  assert.deepEqual(
    [...new Set(membershipWrites.map((write) => write.file))].sort(),
    expectedWriters.sort(),
    "Un nuevo archivo que conceda roles por SID requiere revisión de seguridad y actualización del inventario.",
  );
  assert.deepEqual(
    unclassifiedRoleMembershipWrites,
    [],
    "Una concesión a UserRole mediante variable requiere revisión y clasificación explícita.",
  );
  assert.equal(
    membershipWrites.length,
    17,
    "Los writes esperados son bootstrap técnico (3), alta productiva del primer propietario (1), CI (11), intento de escalada denegado en CI (1) y demo aislada (1).",
  );
  assert.deepEqual(
    membershipWrites.map((write) => write.sid).sort(),
    [
      "admin",
      "default",
      "selfRegister",
      "rubrova_administrador",
      "rubrova_auditor",
      "rubrova_cajero",
      "rubrova_cocina",
      "rubrova_contador",
      "rubrova_contador",
      "rubrova_deposito",
      "rubrova_encargado",
      "rubrova_gerente",
      "rubrova_propietario",
      "rubrova_vendedor",
      "rubrova_propietario",
      "rubrova_propietario",
      "rubrova_propietario",
    ].sort(),
    "Cada concesión directa por SID debe quedar explícitamente identificada.",
  );
  assert.deepEqual(
    [...new Set(mainRoleWrites.map((write) => write.file))].sort(),
    ["scripts/platform/fixtures/RubrovaCISalesFixture.lsf"],
    "La única escritura mainRole permitida es la sonda efímera de CI; producción no debe asignar mainRole sin revisión.",
  );
  assert.equal(
    mainRoleWrites.length,
    3,
    "Las únicas escrituras mainRole identificadas son la sonda positiva y dos intentos adversariales de CI; producción no debe escribirlo fuera de una ruta autorizada.",
  );
  assert.ok(nativeSalesFixtureSource.includes(
    "mainRole[User](rubrovaCITestMainRoleOnly()) <- userRoleSID('rubrova_gerente');"
  ));
});

test("la revocación de turno y caja se prueba por separado y persiste con auditoría", () => {
  for (const api of [
    "rubrovaTestRevokeCashCountSessionScopeApi () {",
    "rubrovaTestRevokeCashCountPosScopeApi () {",
    "rubrovaTestCashCountScopeRevocationStateApi () {",
  ]) {
    assert.ok(nativeSalesFixtureSource.includes(api), "Falta el endpoint de aceptación de revocación: " + api);
  }
  const firstRevocationApi = nativeSalesFixtureSource.indexOf(
    "rubrovaTestRevokeCashCountSessionScopeApi () {"
  );
  assert.ok(firstRevocationApi >= 0, "Falta el endpoint de revocación del turno");
  for (const counter of [
    "rubrovaCITestCashierPosScopeRevocationAuditCount() =",
    "rubrovaCITestCashierSessionScopeRevocationAuditCount() =",
  ]) {
    const definition = nativeSalesFixtureSource.indexOf(counter);
    assert.ok(
      definition >= 0 && definition < firstRevocationApi,
      "El contador de auditoría debe declararse antes de los endpoints que lo usan: " + counter
    );
  }
  for (const marker of [
    "EMPLOYEE_POS_SCOPE_CHANGED",
    "EMPLOYEE_SESSION_SCOPE_CHANGED",
    "Rubrova.outcome(e) = 'REVOKED'",
    "Rubrova.sourceAction(e) = 'rubrovaEmployeePosAccess'",
    "Rubrova.sourceAction(e) = 'rubrovaEmployeeSessionAccess'",
    "cashierPosScopeRestricted",
    "cashierSessionScopeRestricted",
    "cashierCanAccessPos",
    "cashierCanAccessSession",
    "cashierCanRequestScopedSession",
    "managerCannotApproveRevokedCashierSession",
  ]) {
    assert.ok(nativeSalesFixtureSource.includes(marker), "Falta cobertura de auditoría o denegación: " + marker);
  }
  assert.ok(retailRolesSource.includes("WHEN CHANGED(rubrovaEmployeePosAccess(MasterData.Employee e, Pos p)) DO"));
  assert.ok(retailRolesSource.includes("WHEN CHANGED(rubrovaEmployeeSessionAccess(MasterData.Employee e, Session s)) DO"));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_SCOPE_SESSION_REVOCATION_VERIFIED=true"));
  assert.ok(uiSmokeSource.includes("UI_CASH_COUNT_SCOPE_POS_REVOCATION_VERIFIED=true"));
  assert.ok(uiSmokeSource.includes("UI_RESTART_PERSISTENCE_CASH_SCOPE_REVOCATION=true"));
  assert.ok(nativeSmokeSource.includes('"UI_CASH_COUNT_SCOPE_SESSION_REVOCATION_VERIFIED=true"'));
  assert.ok(nativeSmokeSource.includes('"UI_CASH_COUNT_SCOPE_POS_REVOCATION_VERIFIED=true"'));
  assert.ok(nativeSmokeSource.includes('"UI_RESTART_PERSISTENCE_CASH_SCOPE_REVOCATION=true"'));
});

test("el arqueo de mercadería conserva Adjustment y sus ledgers nativos", () => {
  const adjustment = read("vendor/mycompany/src/main/lsfusion/inventory/adjustments/Adjustment.lsf");
  const adjustmentDone = read("vendor/mycompany/src/main/lsfusion/inventory/adjustments/AdjustmentDone.lsf");
  const adjustmentList = read("vendor/mycompany/src/main/lsfusion/inventory/adjustments/lists/AdjustmentList.lsf");
  const adjustmentCanceled = read("vendor/mycompany/src/main/lsfusion/inventory/adjustments/AdjustmentCanceled.lsf");
  const adjustmentInv = read("vendor/mycompany/src/main/lsfusion/inventory/adjustments/AdjustmentInv.lsf");
  const design = read("docs/SECURITY_AND_AUDIT.md");

  assert.ok(adjustment.includes("prevOnHandB(location(l), product(l), dateTime(adjustment(l)))"));
  assert.ok(adjustmentList.includes("realQuantity 'Real quantity' = DATA NUMERIC[16,3] (AdjustmentListLine);"));
  assert.ok(adjustmentDone.includes("difference 'Difference' (AdjustmentLine l) = realQuantity(l) (-) theoreticalQuantity(l);"));
  assert.ok(adjustmentDone.includes("AND done(adjustment(line)) MATERIALIZED"));
  assert.ok(adjustmentDone.includes("quantity '{Quantity}' (InvAdjustment a) = difference(line(a));"));
  assert.ok(adjustmentCanceled.includes("canceled(a) <- TRUE;"));
  assert.ok(adjustmentInv.includes("EXTEND CLASS InvAdjustment : InvLedger;"));
  assert.ok(adjustmentInv.includes("fromLocation(InvAdjustment a) += location(a) IF NOT quantity(a) > 0;"));
  assert.ok(adjustmentInv.includes("quantity(InvAdjustment a) += abs(quantity(a));"));

  for (const marker of [
    "pantalla de conteo ciego",
    "existencia teórica cero",
    "reconteo independiente",
    "Sólo gerente/propietario autoriza la diferencia",
    "Un conteo nunca actualiza existencias por sí mismo",
    "InvLedger, CostLedger",
  ]) {
    assert.ok(design.includes(marker), "Falta una protección de arqueo de mercadería: " + marker);
  }
});


test("las salidas sin venta reutilizan Scrap, ScrapType, InvLedger y CostLedger", () => {
  const scrap = read("vendor/mycompany/src/main/lsfusion/inventory/scraps/Scrap.lsf");
  const scrapType = read("vendor/mycompany/src/main/lsfusion/inventory/scraps/ScrapType.lsf");
  const scrapInitial = read("vendor/mycompany/src/main/lsfusion/inventory/scraps/ScrapInitial.lsf");
  const scrapDone = read("vendor/mycompany/src/main/lsfusion/inventory/scraps/ScrapDone.lsf");
  const scrapCanceled = read("vendor/mycompany/src/main/lsfusion/inventory/scraps/ScrapCanceled.lsf");
  const scrapInv = read("vendor/mycompany/src/main/lsfusion/inventory/scraps/ScrapInv.lsf");
  const scrapCost = read("vendor/mycompany/src/main/lsfusion/inventory/scraps/ScrapCost.lsf");
  const design = read("docs/SECURITY_AND_AUDIT.md");

  assert.ok(scrap.includes("CLASS Scrap 'Scrap';"));
  assert.ok(scrap.includes("type 'Type' = DATA ScrapType (Scrap) NONULL;"));
  assert.ok(scrap.includes("quantity 'Qty' = DATA NUMERIC[16,3] (ScrapLine);"));
  assert.ok(scrapType.includes("id '{ID}' = DATA STRING[20] (ScrapType);"));
  assert.ok(scrapType.includes("defaultLocation = DATA Location (ScrapType);"));
  assert.ok(scrapInitial.includes("id(r) <- r'scrap';"));
  assert.ok(scrapDone.includes("done(s) <- TRUE;"));
  assert.ok(scrapCanceled.includes("canceled(s) <- TRUE;"));
  assert.ok(scrapInv.includes("EXTEND CLASS ScrapLine : InvLedger;"));
  assert.ok(scrapInv.includes("quantity(ScrapLine l) += quantity(l);"));
  assert.ok(scrapCost.includes("CLASS ScrapCostLedger 'Scrap' : OutCostLedger;"));
  assert.ok(scrapCost.includes("active(scrap(line))"));

  for (const marker of [
    "Salidas no comerciales: reutilizar primero Scrap",
    "cortesía a cliente",
    "consumo de personal",
    "degustación/muestra",
    "destinatario",
    "ScrapInv",
    "ScrapCost",
    "No se activa aún como política final",
  ]) {
    assert.ok(design.includes(marker), "Falta el control de salida no comercial: " + marker);
  }
});


test("las devoluciones POS protegen el commit conjunto de CreditNote y OutgoingPayment", () => {
  const invoiceCanceled = read("vendor/mycompany/src/main/lsfusion/invoicing/invoices/InvoiceCanceled.lsf");
  const creditNote = read("vendor/mycompany/src/main/lsfusion/invoicing/invoices/creditnotes/CreditNote.lsf");
  const posReturn = read("vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/return/PosDashboardReturn.lsf");
  const returnPayment = read("vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/return/PosDashboardReturnPayment.lsf");
  const billDebt = read("vendor/mycompany/src/main/lsfusion/invoicing/bills/BillDebt.lsf");
  const outgoingPaymentDebt = read("vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentDebt.lsf");
  const design = read("docs/SECURITY_AND_AUDIT.md");

  assert.ok(invoiceCanceled.includes("canceled(i) <- TRUE;"));
  assert.ok(creditNote.includes("@defineDocLineRelation(invoice, bill"));
  assert.ok(creditNote.includes("addCreditNote 'Return' (Invoice i)"));
  assert.ok(posReturn.includes("create(b, i);"));

  const flowStart = returnPayment.indexOf("posPayment 'Payment' (Session s, Bill b) {");
  const flowEnd = returnPayment.indexOf("\n} CHANGEKEY", flowStart);
  assert.ok(flowStart >= 0 && flowEnd > flowStart, "Debe existir el flujo POS de reintegro completo.");
  const flow = returnPayment.slice(flowStart, flowEnd);
  for (const statement of [
    "done(p) <- TRUE;",
    "paid(b, p) <- am;",
    "ready(b) <- TRUE;",
    "APPLY SERIALIZABLE;",
    "DELETE OutgoingPayment p",
    "ready(b) <- NULL;",
  ]) {
    assert.ok(flow.includes(statement), "Falta un paso del commit de devolución: " + statement);
  }

  assert.ok(billDebt.includes("EXTEND CLASS Bill : IncomingDebt;"));
  assert.ok(outgoingPaymentDebt.includes("EXTEND CLASS OutgoingPayment : OutgoingDebt;"));

  for (const marker of [
    "Puntos transaccionales que deben protegerse",
    "canceled(Invoice)",
    "ready(Bill)",
    "done(OutgoingPayment)",
    "paid(Bill, OutgoingPayment)",
    "No basta con ocultar el botón",
    "CHECKED BY",
    "APPLY SERIALIZABLE",
  ]) {
    assert.ok(design.includes(marker), "Falta la protección de la devolución/cancelación: " + marker);
  }
});


test("RubrovaCustomerTicket conserva una foto histórica detallada de la compra y genera un ticket comercial interno", () => {
  assert.match(customerTicketSource, /^MODULE RubrovaCustomerTicket;/m);
  assert.match(customerTicketSource, /^REQUIRE MyCompany, RubrovaAuditTrail;$/m);
  assert.match(customerTicketSource, /^NAMESPACE Retail;/m);
  assert.ok(entrypointSource.includes("RubrovaAuditTrail, RubrovaCustomerTicket, RubrovaRetailRoles, RubrovaRetailDocumentLocks;"));
  assert.ok(lock.extension.modules.some((item) =>
    item.name === "RubrovaCustomerTicket" &&
    item.path === "extensions/lsfusion/RubrovaCustomerTicket.lsf" &&
    item.requires.includes("MyCompany") &&
    item.requires.includes("RubrovaAuditTrail")
  ));

  for (const expected of [
    "CLASS RubrovaRetailStore",
    "rubrovaStore 'Local / sucursal' = DATA RubrovaRetailStore (Pos)",
    "rubrovaCreateDefaultRetailStore",
    "rubrovaRetailStoreName",
    "rubrovaStoreAddressLines",
    "rubrovaStorePhone",
    "rubrovaStoreEmail",
    "rubrovaTicketCapturedAt 'Ticket capturado el'",
    "rubrovaTicketBranchName 'Local / sucursal'",
    "rubrovaTicketBranchCode 'Código del local'",
    "rubrovaTicketBranchCode(i) <- rubrovaRetailStoreId(rubrovaStore(pos(session(i))))",
    "rubrovaTicketPosName 'Caja'",
    "rubrovaTicketSessionNumber 'Turno'",
    "rubrovaTicketCashierName(i) <- IF name(currentUser()) THEN name(currentUser()) ELSE currentUserLogin();",
    "rubrovaTicketCashierName 'Atendido por'",
    "rubrovaTicketPaymentSummary 'Medios de pago'",
    "rubrovaTicketCashReceived 'Efectivo recibido'",
    "rubrovaTicketCashChange 'Vuelto'",
    "rubrovaTicketGrossSubtotal 'Subtotal antes de descuentos'",
    "rubrovaTicketDiscountTotal 'Descuentos'",
    "rubrovaTicketNetSubtotal 'Subtotal sin impuestos'",
    "rubrovaTicketTaxAmount 'Impuestos'",
    "rubrovaTicketTotal 'Total de la compra'",
    "rubrovaTicketPaidAtSale 'Pagado al emitir el ticket'",
    "rubrovaTicketBalanceAtSale 'Saldo pendiente al emitir el ticket'",
    "CLASS RubrovaCustomerTicketLine",
    "rubrovaTicketItemName 'Artículo'",
    "rubrovaTicketItemCode 'Código'",
    "rubrovaTicketBarcode 'Código de barras'",
    "rubrovaTicketQuantity 'Cantidad'",
    "rubrovaTicketUnitPrice 'Precio unitario'",
    "rubrovaTicketLineDiscount 'Descuento del renglón'",
    "rubrovaTicketLineTotal 'Importe del renglón'",
    "WHEN SETCHANGED(Invoicing.ready(Invoicing.Invoice i))",
    "rubrovaTicketPaymentSummary(i) <- GROUP CONCAT",
    "paid(i, cashPaymentMethod())",
    "rubrovaTicketCashReceived(i) <- (OVERRIDE paid(i, cashPaymentMethod()), 0) + (OVERRIDE change(i), 0)",
    "Rubrova.rubrovaAppendAuditEvent",
    "PRINT printRubrovaCustomerTicket OBJECTS i = i NOPREVIEW",
    "rubrovaTicketPrintCount(i)",
    "afterPosPayment(Invoicing.Invoice i) +",
    "FORM printRubrovaCustomerTicket",
    "FORM rubrovaRetailStores",
    "CONSTRAINT DROPPED(RubrovaCustomerTicketLine",
    "CONSTRAINT PREV(l IS RubrovaCustomerTicketLine)",
  ]) {
    assert.ok(customerTicketSource.includes(expected), "Falta contrato de ticket: " + expected);
  }
  const printFormPosition = customerTicketSource.indexOf("FORM printRubrovaCustomerTicket");
  const printActionPosition = customerTicketSource.indexOf("PRINT printRubrovaCustomerTicket OBJECTS i = i NOPREVIEW");
  assert.ok(
    printFormPosition >= 0 && printActionPosition > printFormPosition,
    "El formulario del ticket debe declararse antes de su primera referencia PRINT."
  );
  assert.ok(customerTicketSource.includes(
    "CONSTRAINT SETCHANGED(Invoicing.ready(Invoicing.Invoice i)) AND"
  ), "Una venta POS no puede confirmarse si la caja carece de sucursal.");
  assert.ok(
    customerTicketSource.includes("rubrovaTicketCashierName(i) <- IF name(currentUser()) THEN name(currentUser()) ELSE currentUserLogin();"),
    "El ticket debe conservar el nombre del empleado y usar el login como respaldo si el nombre no está informado."
  );
  assert.ok(customerTicketSource.includes("name(pos(session(i)))"));
  assert.ok(
    customerTicketSource.indexOf("rubrovaStore 'Local / sucursal' = DATA RubrovaRetailStore (Pos);") <
    customerTicketSource.indexOf("loadDefaultData () +"),
    "La relación caja/sucursal debe declararse antes de usarse en loadDefaultData."
  );
  const printActionSource = customerTicketSource.slice(
    customerTicketSource.indexOf("rubrovaPrintCustomerTicket '{rubrova.ticket.print}'"),
    customerTicketSource.indexOf("rubrovaAutoPrintTicket '{rubrova.ticket.auto_print}'")
  );
  const printCopyLabelIndex = printActionSource.indexOf("rubrovaTicketPrintCopyLabel(i) <-");
  const printCountIndex = printActionSource.indexOf("rubrovaTicketPrintCount(i) <-");
  const printAuditIndex = printActionSource.indexOf("Rubrova.rubrovaAppendAuditEvent(");
  const printApplyIndex = printActionSource.indexOf("APPLY;");
  const printDispatchIndex = printActionSource.indexOf("PRINT printRubrovaCustomerTicket OBJECTS i = i NOPREVIEW;");
  assert.ok(
    printCopyLabelIndex >= 0 &&
    printCopyLabelIndex < printCountIndex &&
    printCountIndex < printAuditIndex &&
    printAuditIndex < printApplyIndex &&
    printApplyIndex < printDispatchIndex,
    "La solicitud y la auditoría deben confirmarse antes de generar el PDF, conservando ORIGINAL en el primer ejemplar."
  );
  assert.ok(customerTicketSource.includes(
    "rubrovaTicketPrintCopyLabel 'Tipo de copia al imprimir' = DATA ISTRING[10] (Invoicing.Invoice);"
  ));
  assert.ok(customerTicketSource.includes("PROPERTIES(i) READONLY rubrovaTicketPrintCopyLabel, rubrovaTicketCompanyName,"));
  assert.ok(customerTicketJrxmlSource.includes('<field name="rubrovaTicketPrintCopyLabel(i)" class="java.lang.String"/>'));
  assert.ok(customerTicketJrxmlSource.includes('$F{rubrovaTicketPrintCopyLabel(i)} + " | Caja: "'));
  const ticketPdfCaptureSource = uiSmokeSource.slice(
    uiSmokeSource.indexOf("def request_ticket_pdf("),
    uiSmokeSource.indexOf("def wait_for_ticket_print_count(")
  );
  assert.ok(ticketPdfCaptureSource.includes('context.on("response", capture_pdf_response)'));
  assert.ok(ticketPdfCaptureSource.includes('context.remove_listener("response", capture_pdf_response)'));
  assert.ok(ticketPdfCaptureSource.includes('captured_pdf["body"] = response.body()'));
  assert.ok(ticketPdfCaptureSource.includes('captured_pdf["body_source"] = "response_event"'));
  assert.ok(ticketPdfCaptureSource.includes("except Exception as error:"));
  assert.ok(ticketPdfCaptureSource.includes("context.request.get("));
  assert.ok(ticketPdfCaptureSource.includes("fallback_response.body()"));
  assert.ok(ticketPdfCaptureSource.includes('captured_pdf["body_source"] = "context_request"'));
  assert.ok(ticketPdfCaptureSource.includes("deadline = time.monotonic() + 60"));
  assert.ok(ticketPdfCaptureSource.includes('"/file/temp/" in response.url'));
  assert.ok(ticketPdfCaptureSource.includes('captured_pdf["status"] = response.status'));
  assert.ok(ticketPdfCaptureSource.includes('pdf_bytes.startswith(b"%PDF-")'));
  assert.doesNotMatch(ticketPdfCaptureSource, /^\s*finish_error\s*=\s*response[.]finished\(\)/m);
  const pdfHandlerIndex = ticketPdfCaptureSource.indexOf("def capture_pdf_response(");
  const pdfBodyCaptureIndex = ticketPdfCaptureSource.indexOf('captured_pdf["body"] = response.body()');
  const pdfListenerAttachIndex = ticketPdfCaptureSource.indexOf('context.on("response", capture_pdf_response)');
  const pdfActionClickIndex = ticketPdfCaptureSource.indexOf("if not click_lsfusion_property_action(");
  const pdfListenerRemoveIndex = ticketPdfCaptureSource.indexOf('context.remove_listener("response", capture_pdf_response)');
  const pdfFallbackIndex = ticketPdfCaptureSource.indexOf("fallback_response = context.request.get(");
  assert.ok(
    pdfHandlerIndex >= 0 &&
    pdfHandlerIndex < pdfBodyCaptureIndex &&
    pdfBodyCaptureIndex < pdfListenerAttachIndex &&
    pdfListenerAttachIndex < pdfActionClickIndex &&
    pdfActionClickIndex < pdfListenerRemoveIndex &&
    pdfListenerRemoveIndex < pdfFallbackIndex,
    "El callback debe intentar leer el cuerpo antes del clic; si no puede, se recupera después por el cliente autenticado del contexto."
  );
  assert.doesNotMatch(ticketPdfCaptureSource, /pdf_response[.]value/);
  assert.equal(
    ticketPdfCaptureSource.split('captured_pdf["body"] = response.body()').length - 1,
    1,
    "La respuesta de Chromium se lee una vez dentro del callback; la recuperación usa APIRequestContext."
  );
  assert.ok(ticketPdfCaptureSource.includes("captured_pdf[\"body\"] = fallback_response.body()"));
  assert.ok(ticketPdfCaptureSource.includes('f"UI_CUSTOMER_TICKET_{stage}_PDF_BODY_SOURCE="'));
  assert.ok(uiSmokeSource.includes('request_ticket_pdf("Imprimir ticket comercial original", "ORIGINAL")'));
  assert.ok(uiSmokeSource.includes('request_ticket_pdf("Reimprimir ticket comercial", "REPRINT")'));
  assert.ok(uiSmokeSource.includes('print(f"UI_CUSTOMER_TICKET_{stage}_PDF_DELIVERED=true")'));
  assert.ok(nativeSmokeSource.includes("UI_CUSTOMER_TICKET_ORIGINAL_PDF_DELIVERED=true"));
  assert.ok(nativeSmokeSource.includes("UI_CUSTOMER_TICKET_REPRINT_PDF_DELIVERED=true"));
  assert.ok(customerTicketSource.includes("number(session(i))"));
  assert.ok(customerTicketSource.includes("Invoicing.fullNameCompany(i)"));
  assert.ok(customerTicketSource.includes("Invoicing.emailCompany(i)"));
  assert.ok(customerTicketSource.includes("Invoicing.fullNameCustomer(i)"));
  assert.ok(customerTicketSource.includes("Sales.fullAmount(l)"));
  assert.ok(customerTicketSource.includes("Sales.fullAmount(l) (-) Invoicing.amount(l)"));
  assert.ok(customerTicketSource.includes("rubrovaTicketDiscountTotal(i) <- (OVERRIDE Sales.discountAmount(i), 0.0);"));
  assert.ok(customerTicketSource.includes("rubrovaTicketNetSubtotal(i) <- (OVERRIDE Invoicing.nettoAmount(i), 0.0);"));
  assert.ok(customerTicketSource.includes("rubrovaTicketTaxAmount(i) <- (OVERRIDE Invoicing.taxAmount(i), 0.0);"));
  assert.ok(customerTicketSource.includes("rubrovaTicketPaidAtSale(i) <- (OVERRIDE Invoicing.paid(i), 0.0);"));
  assert.ok(customerTicketSource.includes("rubrovaTicketBalanceAtSale(i) <- (OVERRIDE Invoicing.left(i), 0.0);"));
  assert.ok(uiSmokeSource.includes("if raw_value is None:"));
  assert.doesNotMatch(customerTicketSource, /rubrovaTicketNetSubtotal\(i\) <- Invoicing\.untaxedAmount\(i\)/);
  assert.doesNotMatch(customerTicketSource, /EXTERNAL HTTP|@@api|AFIP|ARCA/);

  assert.match(customerTicketJrxmlSource, /pageWidth="226"/);
  assert.match(customerTicketJrxmlSource, /name="rubrovaTicketCapturedAt\(i\)"/);
  assert.match(customerTicketJrxmlSource, /name="rubrovaTicketPaidAtSale\(i\)"/);
  assert.match(customerTicketJrxmlSource, /name="rubrovaTicketBalanceAtSale\(i\)"/);
  assert.match(customerTicketJrxmlSource, /name="rubrovaTicketBranchCode\(i\)"/);
  assert.ok(customerTicketJrxmlSource.includes("EAN: "));
  assert.ok(customerTicketJrxmlSource.includes("Impuesto: "));
  assert.ok(customerTicketJrxmlSource.includes('<band height="71" splitType="Stretch">'));
  assert.match(customerTicketJrxmlSource, /name="rubrovaTicketPaymentSummary\(i\)"/);
  assert.match(customerTicketJrxmlSource, /TOTAL DE LA COMPRA/);
  assert.match(customerTicketJrxmlSource, /Pagado al emitir el ticket/);
  assert.match(customerTicketJrxmlSource, /Saldo pendiente al emitir el ticket/);
  assert.match(customerTicketJrxmlSource, /DETALLE DE LA COMPRA/);
  assert.match(customerTicketJrxmlSource, /PRECIO UNIT[.]/);
  assert.match(customerTicketJrxmlSource, /IMPORTE/);
  assert.ok(customerTicketJrxmlSource.includes("Subtotal sin impuestos"));
  assert.match(customerTicketJrxmlSource, /Impuestos .*incluidos/);
  assert.match(customerTicketJrxmlSource, /Registro comercial interno[.] No es comprobante fiscal ni voucher del medio de pago/);
  assert.doesNotMatch(customerTicketJrxmlSource, /<textElement[^>]*style=/);

  const deployShell = read("scripts/platform/deploy-mycompany-6.2.sh");
  const deployPowerShell = read("scripts/platform/deploy-mycompany-6.2.ps1");
  const deploySmoke = read("scripts/platform/test-deploy-mycompany-6.2.sh");
  const nativePreview = read("scripts/platform/run-local-native-preview.py");
  const nativePreviewTests = read("scripts/platform/test_runtime_native_preview.py");
  const runtimeSmoke = read("scripts/platform/test-runtime-smoke.sh");
  const routeCli = moduleRouteSource;
  for (const source of [deployShell, deployPowerShell, deploySmoke, nativePreview]) {
    assert.ok(source.includes("RubrovaCustomerTicket.lsf"));
    assert.ok(source.includes("Retail_printRubrovaCustomerTicket.jrxml"));
  }
  assert.ok(nativePreviewTests.includes("RubrovaCustomerTicket.lsf"));
  assert.ok(nativePreviewTests.includes("Retail_printRubrovaCustomerTicket.jrxml"));
  assert.ok(runtimeSmoke.includes("RUBROVA_CUSTOMER_TICKET_LOG_EVIDENCE"));
  assert.match(nativeSalesFixtureSource, /rubrovaTestCustomerTicketSnapshotApi/);
  assert.match(nativeSalesFixtureSource, /ticketBranchCode = Retail[.]rubrovaTicketBranchCode/);
  assert.match(nativeSalesFixtureSource, /ticketTotal = Retail[.]rubrovaTicketTotal/);
  assert.match(nativeSalesFixtureSource, /ticketPaidAtSale = Retail[.]rubrovaTicketPaidAtSale/);
  assert.match(nativeSalesFixtureSource, /ticketBalanceAtSale = Retail[.]rubrovaTicketBalanceAtSale/);
  assert.match(nativeSalesFixtureSource, /ticketPrintCount = [(]OVERRIDE Retail[.]rubrovaTicketPrintCount/);
  assert.match(nativeSalesFixtureSource, /ticketCopyLabel = Retail[.]rubrovaTicketCopyLabel/);
  assert.match(nativeSalesFixtureSource, /ticketPrintAuditCount = rubrovaCITestTicketPrintAuditCount/);
  assert.match(uiSmokeSource, /rubrovaPrintCustomerTicket\(si\)/);
  assert.match(uiSmokeSource, /UI_CUSTOMER_TICKET_PRINT_ORIGINAL_REQUESTED=true/);
  assert.match(uiSmokeSource, /UI_CUSTOMER_TICKET_REPRINT_REQUESTED=true/);
  assert.match(uiSmokeSource, /UI_CUSTOMER_TICKET_REPRINT_MARKED_COPY=true/);
  assert.match(uiSmokeSource, /UI_CUSTOMER_TICKET_PRINT_AUDITED=true/);
  assert.match(uiSmokeSource, /UI_CUSTOMER_TICKET_PRINT_NO_LEDGER_EFFECT=true/);
  assert.match(uiSmokeSource, /ticketPrintAuditCount/);
  assert.match(uiSmokeSource, /sales_after_ticket_print/);
  assert.match(uiSmokeSource, /salesLedgerQuantity/);
  assert.match(uiSmokeSource, /salesLedgerCostAmount/);
  assert.match(uiSmokeSource, /rubrovaTestCustomerTicketSnapshotApi/);
  assert.match(uiSmokeSource, /UI_CUSTOMER_TICKET_CAPTURED=true/);
  assert.match(uiSmokeSource, /rubrovaTestCustomerTicketSnapshotApi/);
  assert.match(uiSmokeSource, /ticket_net \+ ticket_tax - ticket_total/);
  const nativeSmoke = read("scripts/platform/test-runtime-native-smoke.sh");
  for (const marker of [
    "UI_CUSTOMER_TICKET_CAPTURED=true",
    "UI_CUSTOMER_TICKET_TOTAL_RECONCILED=true",
    "UI_CUSTOMER_TICKET_PAID_BALANCE_RECONCILED=true",
    "UI_CUSTOMER_TICKET_CONTEXT_COMPLETE=true",
    "UI_CUSTOMER_TICKET_PRINT_ORIGINAL_REQUESTED=true",
    "UI_CUSTOMER_TICKET_REPRINT_REQUESTED=true",
    "UI_CUSTOMER_TICKET_REPRINT_MARKED_COPY=true",
    "UI_CUSTOMER_TICKET_PRINT_AUDITED=true",
    "UI_CUSTOMER_TICKET_PRINT_NO_LEDGER_EFFECT=true",
  ]) assert.ok(nativeSmoke.includes(marker), "El smoke nativo debe exigir " + marker);
  assert.ok(routeCli.includes("RubrovaCustomerTicket"));
});

test("RubrovaAuditTrail registra eventos fuera del interruptor nativo y los protege contra cambios", () => {
  const audit = read("extensions/lsfusion/RubrovaAuditTrail.lsf");
  const root = read("extensions/lsfusion/RubrovaCustom.lsf");

  assert.match(audit, /^MODULE RubrovaAuditTrail;/m);
  assert.match(audit, /^REQUIRE MyCompany;/m);
  assert.ok(root.includes("RubrovaRetailRefundLimits, RubrovaAuditTrail, RubrovaCustomerTicket, RubrovaRetailRoles, RubrovaRetailDocumentLocks;"));
  assert.ok(audit.includes("CLASS RubrovaAuditEvent"));
  assert.ok(audit.includes("eventAt 'Fecha y hora'"));
  assert.ok(audit.includes("actor 'Usuario' = DATA User"));
  assert.ok(audit.includes("actorRolesSnapshot 'Roles al momento'"));
  assert.ok(audit.includes("computerNameSnapshot 'Equipo (nombre al momento)'"));
  assert.ok(audit.includes("subjectObject 'Entidad' = DATA System.Object"));
  assert.ok(audit.includes("beforeSnapshot 'Estado anterior (saneado)'"));
  assert.ok(audit.includes("afterSnapshot 'Estado posterior (saneado)'"));
  assert.ok(audit.includes("reason 'Motivo'"));
  assert.ok(audit.includes("approvalReference 'Referencia de autorización'"));
  assert.ok(audit.includes("correlationId 'Correlación de operación'"));
  assert.ok(audit.includes("businessScope 'Negocio'"));
  assert.ok(audit.includes("branchScope 'Sucursal'"));
  assert.ok(audit.includes("cashRegisterScope 'Caja'"));
  assert.ok(audit.includes("shiftScope 'Turno'"));

  const appendStart = audit.indexOf("rubrovaAppendAuditEvent 'Registrar evento de historial'");
  const appendEnd = audit.indexOf("\n}\n\n// El evento es append-only", appendStart);
  assert.ok(appendStart >= 0 && appendEnd > appendStart, "Debe existir el helper de escritura del evento.");
  const append = audit.slice(appendStart, appendEnd);
  assert.ok(append.includes("actor(e) <- currentUser();"));
  assert.ok(append.includes("actorRolesSnapshot(e) <- userRoles(currentUser());"));
  assert.ok(append.includes("computer(e) <- currentComputer();"));
  assert.ok(append.includes("computerNameSnapshot(e) <- hostname(currentComputer());"));
  assert.ok(append.includes("subjectObject(e) <- subjectValue;"));
  assert.ok(append.includes("System.Object subjectValue"));
  assert.ok(append.includes("beforeSnapshot(e) <- beforeValue;"));
  assert.ok(append.includes("afterSnapshot(e) <- afterValue;"));
  assert.ok(!append.includes("NEWSESSION"), "El evento de negocio debe compartir la sesión/commit de su operación.");
  assert.ok(!append.includes("APPLY"), "El helper no debe confirmar una transacción por separado.");
  assert.ok(!append.includes("disableHistory"), "El nuevo historial no puede depender del interruptor heredado.");

  assert.ok(audit.includes("CONSTRAINT DROPPED(RubrovaAuditEvent e IS RubrovaAuditEvent)"));
  assert.ok(audit.includes("CONSTRAINT PREV(e IS RubrovaAuditEvent)"));
  assert.ok(audit.includes("CHANGED(beforeSnapshot(e))"));
  assert.ok(audit.includes("CHANGED(afterSnapshot(e))"));
  assert.ok(audit.includes("CONSTRAINT Utils.disableHistory()"));
  assert.ok(audit.includes("REMOVE PROPERTY(disableHistory())"));
  assert.ok(audit.includes("onStarted() +"));
  assert.ok(audit.includes("Utils.disableHistory() <- NULL;"));
  assert.ok(audit.includes("FORM rubrovaAuditEvents"));
  assert.ok(audit.includes("PROPERTIES(e) READONLY"));

  assert.doesNotMatch(audit, /NOT\s+disableHistory\(\)/);
  assert.doesNotMatch(audit, /DELETE\s+RubrovaAuditEvent/);
});

test("la fixture comercial califica las propiedades de identidad desde MasterData", () => {
  for (const property of ["firstName", "lastName", "email"]) {
    assert.ok(
      nativeSalesFixtureSource.includes("MasterData." + property + "("),
      "La fixture debe resolver " + property + " mediante MasterData para evitar colisiones de nombres."
    );
  }
  assert.doesNotMatch(
    nativeSalesFixtureSource,
    /(^|[^.\w])(?:firstName|lastName|email)\s*\(/m,
    "La fixture no debe dejar setters de identidad sin calificar."
  );
});

test("Rubrova reutiliza Security nativo y documenta la semántica real de permisos", () => {
  assert.match(nativeSecuritySource, /^CLASS UserRole/m);
  assert.match(nativeSecuritySource, /mainRole = DATA UserRole \(User\)/);
  assert.match(nativeSecuritySource, /has '\{security[.]in\}' \(User user, UserRole role\) = in\(user, role\) OR overIn\(user, role\)/);

  const navigatorPermissionStart = nativeSecuritySource.indexOf("permit (User u, NavigatorElement ne) =");
  const navigatorPermissionEnd = nativeSecuritySource.indexOf(";", navigatorPermissionStart);
  assert.ok(
    navigatorPermissionStart >= 0 && navigatorPermissionEnd > navigatorPermissionStart,
    "La política nativa de navegación debe seguir siendo localizable para auditar su precedencia."
  );
  const navigatorPermission = nativeSecuritySource.slice(navigatorPermissionStart, navigatorPermissionEnd);
  assert.match(navigatorPermission, /Permission[.]permit/);
  assert.match(navigatorPermission, /OR NOT/);
  assert.match(navigatorPermission, /Permission[.]forbid/);
  assert.match(navigatorPermission, /NOT disableRole\(ur\)/);

  assert.match(retailRolesSource, /createSystemUserRoles\(\)/);
  assert.match(retailRolesSource, /userRoleSID\('rubrova_cajero'\)/);
  assert.ok(retailRolesSource.includes("rubrovaRoleMembershipSeedMode = DATA LOCAL BOOLEAN ();"));
  assert.ok(retailRolesSource.includes("rubrovaInitialOwnerAssigned = DATA BOOLEAN (MasterData.Company);"));
  assert.ok(retailRolesSource.includes("CONSTRAINT CHANGED(in(CustomUser cu, UserRole r))"));
  assert.ok(retailRolesSource.includes("CONSTRAINT CHANGED(mainRole(User u))"));
  assert.ok(retailRolesSource.includes("Sólo el administrador de plataforma puede asignar roles técnicos como rol principal"));
  assert.ok(retailRolesSource.includes("NOT has(currentUser(), userRoleSID('admin'))"));
  assert.ok(retailRolesSource.includes("rubrovaCanManageEmployeeRoles(currentUser(), cu)"));
  assert.ok(retailRolesSource.includes("rubrovaCanBootstrapFirstOwner(currentUser(), cu)"));
  assert.ok(retailRolesSource.includes("rubrovaEmployeeActiveForRoleManagement(MasterData.Employee e) =\n    rubrovaEmployeeIsActive(e);"));
  assert.ok(retailRolesSource.includes("rubrovaCanManageCompanyForRoleManagement(User actor, MasterData.Company c) =\n    rubrovaCanManageCompanyScope(actor, c);"));
  assert.ok(retailRolesSource.includes("rubrovaInitialOwnerNotAssigned(MasterData.Company c) =\n    NOT rubrovaInitialOwnerAssigned(c);"));
  assert.ok(retailRolesSource.includes("rubrovaRoleMembershipSeedModeEnabled() =\n    rubrovaRoleMembershipSeedMode();"));
  assert.doesNotMatch(retailRolesSource, /\bFALSE\b/, "lsFusion Boolean debe usar NULL como valor falso/no asignado.");

  assert.ok(retailRolesSource.includes("rubrovaOtherActiveOwnerCount"));
  assert.ok(retailRolesSource.includes("rubrovaBootstrapFirstOwner"));
  assert.ok(retailRolesSource.includes("APPLY SERIALIZABLE;"));
  assert.doesNotMatch(retailRolesSource, /PREV\(rubrovaIsOwner\(/,
    "PREV debe aplicarse a las propiedades persistidas in/mainRole, no a un predicado calculado sobre UserRole.");
  assert.doesNotMatch(retailRolesSource, /PREV\(rubrovaActiveOwnerCount\(/,
    "El bootstrap no debe aplicar PREV a un agregado calculado de propietarios.");
  assert.ok(retailRolesSource.includes("PREV(in(cu, userRoleSID('rubrova_propietario')))"));
  assert.ok(retailRolesSource.includes("PREV(mainRole[User](cu)) = userRoleSID('rubrova_propietario')"));
  assert.ok(retailRolesSource.includes("PREV(in(e, userRoleSID('rubrova_propietario')))"));
  assert.ok(retailRolesSource.includes("PREV(mainRole[User](e)) = userRoleSID('rubrova_propietario')"));
  assert.doesNotMatch(retailRolesSource, /PREV\(mainRole\((?:cu|e)\)\)/,
    "El historial debe leer mainRole[User] persistido, no la sobrecarga calculada de CustomUser.");
  assert.ok(retailRolesSource.includes("EMPLOYEE_RETAIL_ROLE_CHANGED"));
  assert.ok(retailRolesSource.includes("EMPLOYEE_RETAIL_MAIN_ROLE_CHANGED"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaTestAdminCannotGrantRetailRoleApi () {"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaTestBootstrapFirstOwnerApi () {"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaCIOtherCompanyOwnerRoleAuditCount() ="));
  assert.ok(uiSmokeSource.includes("UI_RETAIL_FIRST_OWNER_BOOTSTRAP_VERIFIED=true"));
  assert.ok(nativeSmokeSource.includes('"UI_RETAIL_FIRST_OWNER_BOOTSTRAP_VERIFIED=true"'));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaTestAdminCannotChangeRetailMainRoleApi () {"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaTestCashierCannotBecomeTechnicalAdminApi () {"));
  assert.ok(uiSmokeSource.includes("UI_RETAIL_MAIN_ROLE_TECHNICAL_ESCALATION_DENIED=true"));
  assert.ok(nativeSmokeSource.includes('"UI_RETAIL_MAIN_ROLE_TECHNICAL_ESCALATION_DENIED=true"'));
  assert.ok(uiSmokeSource.includes("UI_RETAIL_ROLE_MEMBERSHIP_ADMIN_DENIED=true"));
  assert.ok(uiSmokeSource.includes("UI_RETAIL_MAIN_ROLE_ADMIN_DENIED=true"));
  assert.ok(nativeSmokeSource.includes('"UI_RETAIL_ROLE_MEMBERSHIP_ADMIN_DENIED=true"'));
  assert.ok(nativeSmokeSource.includes('"UI_RETAIL_MAIN_ROLE_ADMIN_DENIED=true"'));
  assert.ok(fixtureSeedSource.includes("Retail.rubrovaRoleMembershipSeedMode() <- TRUE;"));
  assert.ok(fixtureSeedSource.includes("Retail.rubrovaRoleMembershipSeedMode() <- NULL;"));
  assert.ok(localDemoRetailSource.includes("Retail.rubrovaRoleMembershipSeedMode() <- TRUE;"));
  assert.ok(localDemoRetailSource.includes("Retail.rubrovaRoleMembershipSeedMode() <- NULL;"));

  for (const signature of [
    "rubrovaCanRequestCredit(User u, MasterData.Company c) =",
    "rubrovaCanApproveCredit(User approver, User requester, MasterData.Company c) =",
    "rubrovaCanManageCreditPolicy(User u, MasterData.Company c) =",
    "rubrovaCanManageWholesalePolicy(User u, MasterData.Company c) =",
    "rubrovaCanManageConsignment(User u, MasterData.Company c) =",
  ]) {
    assert.ok(retailRolesSource.includes(signature), "Falta autorización comercial con empresa: " + signature);
  }

  // These predicates have no production consumer yet. Keep that gap explicit:
  // the first consumer must be added with the Company-scoped signature.
  for (const folder of ["extensions/lsfusion", "scripts/platform/fixtures"]) {
    for (const filename of readdirSync(path.join(root, folder))) {
      if (!filename.endsWith(".lsf")) continue;
      if (folder === "extensions/lsfusion" && filename === "RubrovaRetailRoles.lsf") continue;
      const source = readFileSync(path.join(root, folder, filename), "utf8");
      for (const predicate of [
        "rubrovaCanRequestCredit(",
        "rubrovaCanApproveCredit(",
        "rubrovaCanManageCreditPolicy(",
        "rubrovaCanManageWholesalePolicy(",
        "rubrovaCanManageConsignment(",
      ]) {
        assert.ok(
          !source.includes(predicate),
          "Todavía no debe existir un consumidor sin alcance probado: " + filename + " / " + predicate
        );
      }
    }
  }
  assert.doesNotMatch(
    retailRolesSource,
    /dataPermission/,
    "Los roles no deben aparentar tener una matriz de permisos sembrada si aún no está configurada."
  );
  assert.doesNotMatch(
    retailRolesSource,
    /rubrovaEmployeeCompanyRole/,
    "No debe reaparecer una tabla propia de roles por empresa como arquitectura base."
  );

  assert.ok(retailRolesPassportSource.includes("Estado de la política nativa de Security"));
  assert.ok(retailRolesPassportSource.includes("concesión prevalente"));
  assert.ok(retailRolesPassportSource.includes("alternativa histórica no adoptada"));
  assert.ok(retailRolesPassportSource.includes("no carga una matriz de permisos"));
  assert.doesNotMatch(
    retailRolesPassportSource,
    /mitigación temporal mientras se implementa la asignación contextual/
  );
});

test("Security nativo combina permisos de múltiples roles con concesión prevalente en todas las superficies", () => {
  assert.match(nativeElementSecurityPolicyJavaSource, /return permission\.get\(obj\);/);
  assert.match(nativeSecurityPolicyJavaSource, /boolean result = true;/);
  assert.match(nativeSecurityPolicyJavaSource, /if\s*\(permission\)\s*return true;/);
  assert.match(nativeSecurityPolicyJavaSource, /else\s*result = false;/);
  assert.match(nativeSecurityPolicyJavaSource, /return result;/);

  for (const check of [
    "checkNavigatorPermission",
    "checkPropertyViewPermission",
    "checkPropertyChangePermission",
    "checkPropertyEditObjectsPermission",
    "checkPropertyGroupChangePermission",
  ]) {
    assert.ok(nativeSecurityPolicyJavaSource.includes(check), "SecurityPolicy debe combinar " + check);
  }

  assert.match(nativeSecurityManagerJavaSource, /hasUserRole/);
  assert.match(nativeSecurityManagerJavaSource, /disableRole[\s\S]{0,180}not\(\)/);
  assert.match(nativeSecuritySource, /in\(u, userRoleSID\('default'\)\) <- TRUE/);
  assert.match(nativeSecuritySource, /dataPermissionChange\(ur, propertyGroup\('System_root'\)\) <- Permission\.forbid/);
  assert.match(nativeSecuritySource, /dataPermission\(ur, navigatorElementCanonicalName\('System\.root'\)\) <- Permission\.forbid/);

  // The upstream securityPolicy form stores both group and direct entity rules
  // in the native model; Rubrova must not introduce a parallel permission table.
  assert.match(nativeSecuritySource, /TABLE userRoleActionOrProperty \(UserRole, ActionOrProperty\);/);
  assert.match(nativeSecuritySource, /TABLE userRolePropertyGroup \(UserRole, PropertyGroup\);/);
  assert.match(nativeSecuritySource, /TREE properties tprs = PropertyGroup PARENT parent\(tprs\), prs = ActionOrProperty/);
  assert.match(nativeSecuritySource, /OBJECTS pr = ActionOrProperty/);
  assert.match(nativeSecuritySource, /dataPermission###type = DATA Permission \(UserRole, PropertyGroup\);/);
  assert.match(nativeSecuritySource, /dataPermission###type = DATA Permission \(UserRole, ActionOrProperty\);/);
  assert.match(nativeSecuritySource, /permission###type \(UserRole ur, ActionOrProperty p\) = OVERRIDE dataPermission###type\(ur, p\), nearestParentPermission###type\(ur, parent\(p\)\);/);
  assert.match(nativeSecuritySource, /dataPermission###type\(to, ActionOrProperty property\) <- dataPermission###type\(from, property\)/);
  assert.match(nativeSecuritySource, /dataPermission###type\(to, PropertyGroup propertyGroup\) <- dataPermission###type\(from, propertyGroup\)/);
  for (const dimension of ["view", "change", "editObjects", "groupChange"]) {
    assert.ok(nativeSecuritySource.includes("@initPropertyPermission(" + dimension + ","), "Falta la dimensión Security nativa: " + dimension);
  }
  assert.match(nativeRoleSecurityPolicyJavaSource, /ignoreReadOnlyPolicy/);
  assert.match(nativeRoleSecurityPolicyJavaSource, /ignoreChangeSecurityPolicy/);

  assert.ok(
    retailSecuritySurfaceInventorySource.includes("RubrovaCashControl") ||
      retailSecuritySurfaceInventorySource.includes("rubrovaCashControl"),
    "El inventario debe mantener separadas las hojas sensibles de control de efectivo."
  );
  for (const marker of [
    "MasterData",
    "posDashboard",
    "rubrovaCashDenominations",
    "rubrovaCashCounts",
    "paymentConfiguration",
    "paymentOperations",
    "no activar todavía un bloqueo global",
  ]) {
    assert.ok(retailSecuritySurfaceInventorySource.includes(marker), "Falta superficie de seguridad: " + marker);
  }
});

test("el inventario de navegación Retail coincide con las declaraciones LSF de MyCompany y Rubrova", () => {
  const expected = [
    ["vendor/mycompany/src/main/lsfusion/masterdata/partners/employees/Employee.lsf", "MasterData", "masterData", "employees"],
    ["vendor/mycompany/src/main/lsfusion/masterdata/partners/Company.lsf", "MasterData", "masterData", "companies"],
    ["vendor/mycompany/src/main/lsfusion/retail/pos/Pos.lsf", "Retail", "settings", "poss"],
    ["vendor/mycompany/src/main/lsfusion/retail/sessions/Session.lsf", "Retail", "operations", "sessions"],
    ["vendor/mycompany/src/main/lsfusion/sales/orders/SalesOrder.lsf", "Sales", "operations", "orders"],
    ["vendor/mycompany/src/main/lsfusion/purchase/orders/PurchaseOrder.lsf", "Purchase", "operations", "orders"],
    ["vendor/mycompany/src/main/lsfusion/inventory/locations/Location.lsf", "Inventory", "settings", "locations"],
    ["vendor/mycompany/src/main/lsfusion/inventory/receipts/Receipt.lsf", "Inventory", "operations", "receipts"],
    ["vendor/mycompany/src/main/lsfusion/inventory/shipments/Shipment.lsf", "Inventory", "operations", "shipments"],
    ["vendor/mycompany/src/main/lsfusion/inventory/adjustments/Adjustment.lsf", "Inventory", "operations", "adjustments"],
    ["vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/PosDashboard.lsf", "Retail", "operations", "posDashboard"],
    ["extensions/lsfusion/RubrovaCustomerTicket.lsf", "Retail", "settings", "rubrovaRetailStores"],
  ];

  function readNavigatorBlock(relativePath) {
    const source = read(relativePath);
    const start = source.indexOf("NAVIGATOR {");
    assert.ok(start >= 0, "No se encontró NAVIGATOR en " + relativePath);
    let depth = 0;
    for (let index = start; index < source.length; index += 1) {
      if (source[index] === "{") depth += 1;
      if (source[index] === "}") {
        depth -= 1;
        if (depth === 0) return source.slice(start, index + 1);
      }
    }
    assert.fail("NAVIGATOR quedó sin cerrar en " + relativePath);
  }

  for (const [relativePath, namespace, parent, sid] of expected) {
    const source = read(relativePath);
    const nav = readNavigatorBlock(relativePath);
    assert.ok(source.includes("NAMESPACE " + namespace + ";"), "Namespace inesperado en " + relativePath);
    assert.match(nav, new RegExp("\\b" + parent + "\\s*\\{"), "Falta la carpeta " + parent + " en " + relativePath);
    assert.match(nav, new RegExp("\\bNEW\\s+" + sid + "\\b"), "Falta la entrada " + sid + " en " + relativePath);
  }

  const cashControl = readNavigatorBlock("extensions/lsfusion/RubrovaRetailCashReconciliation.lsf");
  assert.match(cashControl, /NEW FOLDER rubrovaCashControl/);
  assert.match(cashControl, /NEW rubrovaCashDenominations/);
  assert.match(cashControl, /NEW rubrovaCashCounts/);

  const cashExpenseReport = readNavigatorBlock("extensions/lsfusion/RubrovaRetailCashExpenses.lsf");
  assert.match(cashExpenseReport, /NEW FOLDER rubrovaRetailReports/);
  assert.match(cashExpenseReport, /NEW rubrovaRetailCashExpenseReport/);

  const paymentTerminal = readNavigatorBlock("extensions/lsfusion/RubrovaPaymentTerminals.lsf");
  for (const item of [
    "paymentConfiguration",
    "rubrovaPaymentProviderAccounts",
    "rubrovaPaymentTerminals",
    "rubrovaPaymentTerminalAssignments",
    "paymentOperations",
    "rubrovaPaymentIntents",
    "rubrovaPaymentAttempts",
    "rubrovaPaymentRefunds",
    "rubrovaPaymentProviderEvents",
    "rubrovaPaymentSettlements",
    "rubrovaPaymentSettlementLines",
  ]) assert.ok(paymentTerminal.includes(item), "Falta la entrada de pagos " + item);

  assert.ok(retailSecuritySurfaceInventorySource.includes("canonicalName"));
  assert.ok(retailSecuritySurfaceInventorySource.toLowerCase().includes("no es una matriz aplicada"));
});

test("FormInstance aplica Security nativo al presentar propiedades y eventos y agrega readonly como policy", () => {
  assert.match(nativeFormInstanceJavaSource, /public final SecurityPolicy securityPolicy/);
  assert.ok(nativeFormInstanceJavaSource.includes(
    "securityPolicy = securityPolicy.add(logicsInstance.getSecurityManager().getReadOnlySecurityPolicy(session));"
  ));
  assert.ok(nativeFormInstanceJavaSource.includes(
    "if (securityPolicy.checkPropertyViewPermission(propertyDrawEntity.getSecurityProperty()))"
  ));
  assert.ok(nativeFormInstanceJavaSource.includes(
    "securityPolicy.checkPropertyChangePermission(autoAction.property, autoAction.property)"
  ));
  assert.ok(securityAuditDocSource.includes("un `Permit` de otro rol puede imponerse al `Forbid` del policy `readonly`"), "La documentación debe advertir que showReadOnly no vence a todos los roles.");
  assert.ok(retailRolesPassportSource.includes("agrega el policy nativo `readonly` a la misma lista multirol"), "El pasaporte debe registrar la composición efectiva del modo showReadOnly.");
});

test("el informe de gastos de caja limita cada dataset por rol, empresa principal y sesión legible", () => {
  assert.ok(retailCashExpensesSource.includes("REQUIRE MyCompany, Numerator, RubrovaRetailRoles;"));
  const roleCountStart = retailCashExpensesSource.indexOf("rubrovaFinancialCashExpenseRoleCount(User u) =");
  const helperStart = retailCashExpensesSource.indexOf("rubrovaCanReadCashExpenseReport(User u, Invoicing.OutgoingPayment op) =");
  const helperEnd = retailCashExpensesSource.indexOf("rubrovaNewCashExpense", helperStart);
  assert.ok(roleCountStart >= 0 && helperStart > roleCountStart && helperEnd > helperStart, "Falta el predicado de autorización agregado del informe de caja.");
  const roleCount = retailCashExpensesSource.slice(roleCountStart, helperStart);
  const helper = retailCashExpensesSource.slice(helperStart, helperEnd);
  assert.ok(roleCount.includes("GROUP SUM 1 IF has(u, UserRole ur)"));
  for (const roleSid of [
    "rubrova_gerente",
    "rubrova_administrador",
    "rubrova_contador",
    "rubrova_auditor",
    "rubrova_propietario",
  ]) assert.ok(roleCount.includes("sid(ur) = '" + roleSid + "'"), "Falta el SID financiero autorizado: " + roleSid);
  assert.ok(helper.includes("rubrovaFinancialCashExpenseRoleCount(u) > 0"));
  assert.doesNotMatch(helper, /rubrovaIs(?:Manager|BusinessAdministrator|Accountant|Auditor|Owner)\(u\)/, "El filtro debe reutilizar una única agregación nativa sobre has().");
  assert.ok(helper.includes("rubrovaEmployeePrimaryCompanyMatches(u, Invoicing.company(op))"));
  assert.ok(helper.includes("Invoicing.company(op) = company(pos(session(op)))"));
  assert.ok(helper.includes("rubrovaCanReadSession(u, session(op))"));

  const reportStart = retailCashExpensesSource.indexOf("FORM rubrovaRetailCashExpenseReport");
  const reportEnd = retailCashExpensesSource.indexOf("\n;", reportStart);
  assert.ok(reportStart >= 0 && reportEnd > reportStart, "No se pudo aislar el formulario del informe.");
  const report = retailCashExpensesSource.slice(reportStart, reportEnd);
  for (const objectName of ["ew", "ec", "e"]) {
    assert.ok(
      report.includes("rubrovaCanReadCashExpenseReport(currentUser(), " + objectName + ")"),
      "El dataset " + objectName + " no usa el filtro server-side del informe."
    );
  }
  assert.equal((report.match(/rubrovaCanReadCashExpenseReport\(currentUser\(\),/g) || []).length, 3);
});

test("la fixture del informe cubre administrador de negocio y membresía mainRole", () => {
  assert.ok(nativeSalesFixtureSource.includes("businessAdministratorCanReadReport = CASE WHEN Retail.rubrovaCanReadCashExpenseReport("));
  assert.ok(nativeSalesFixtureSource.includes("mainRoleOnlyCanReadReport = CASE WHEN Retail.rubrovaCanReadCashExpenseReport("));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaCITestMainRoleOnly(), rubrovaCITestCashExpense()"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaCITestEmployee(rubrovaCITestBusinessAdministrator()), rubrovaCITestStore()"));
  assert.ok(nativeSalesFixtureSource.includes("rubrovaCITestEmployee(rubrovaCITestMainRoleOnly()), rubrovaCITestStore()"));
  assert.ok(uiSmokeSource.includes('"businessAdministratorCanReadReport": 1'));
  assert.ok(uiSmokeSource.includes('"mainRoleOnlyCanReadReport": 1'));
});

test("el inventario identifica la lista nativa de egresos como superficie financiera global pendiente", () => {
  const nativeOutgoingSource = read("vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPayment.lsf");
  assert.ok(nativeOutgoingSource.includes("NAMESPACE Invoicing;"));
  const listStart = nativeOutgoingSource.indexOf("FORM outgoingPayments");
  const listEnd = nativeOutgoingSource.indexOf(";", listStart);
  assert.ok(listStart >= 0 && listEnd > listStart, "No se encontró la lista nativa outgoingPayments.");
  const nativeListForm = nativeOutgoingSource.slice(listStart, listEnd);
  assert.match(nativeListForm, /OBJECTS p = OutgoingPayment/);
  assert.match(nativeListForm, /LIST OutgoingPayment OBJECT p/);
  assert.doesNotMatch(nativeListForm, /FILTERS/);
  assert.ok(nativeOutgoingSource.includes("company 'Company' = DATA Company (OutgoingPayment) NONULL;"));
  assert.ok(nativeOutgoingSource.includes("company(p) <- defaultCompany();"));
  assert.ok(nativeOutgoingSource.includes("CONSTRAINT companyAccount(OutgoingPayment p) AND NOT holder(companyAccount(p)) = company(p)"));
  assert.ok(outgoingPaymentLedgerSource.includes("company (OutgoingPayment p) += company(p);"));
  assert.doesNotMatch(nativeListForm, /session\s*\(/, "El pago genérico no debe exigir una sesión POS.");
  assert.ok(retailCashExpensesSource.includes("AND rubrovaCanReadSession(u, session(op));"));
  assert.ok(retailSecuritySurfaceInventorySource.includes("rubrovaEmployeeCompanyAccess"));
  assert.ok(securityAuditDocSource.includes("Una concesión de acceso adicional a otra empresa no equivale a recibir allí un rol financiero"));
  assert.ok(securityAuditDocSource.includes("permitir pagos sin sesión"));
  const navigatorStart = nativeOutgoingSource.indexOf("NAVIGATOR {");
  assert.ok(navigatorStart >= 0);
  const navigatorBlock = nativeOutgoingSource.slice(navigatorStart);
  assert.match(navigatorBlock, /NEW outgoingPayments/);
  assert.ok(retailSecuritySurfaceInventorySource.includes("La lista genérica `Invoicing.outgoingPayments`"));
  assert.ok(securityAuditDocSource.includes("OutgoingPayment.lsf"));
});

test("el smoke nativo publica un resumen SQL estructurado y probado", () => {
  assert.ok(nativeSmokeDiagnosticsSource.includes("def summarize_diagnostic_text("));
  assert.ok(nativeSmokeDiagnosticsSource.includes("def normalize_sql_template("));
  assert.ok(nativeSmokeDiagnosticsSource.includes("sqlTimeoutsByCategory"));
  assert.ok(nativeSmokeDiagnosticsSource.includes("topSqlSignatures"));
  assert.ok(nativeSmokeDiagnosticsTestsSource.includes("test_sql_categories_are_exclusive_and_cover_every_timeout"));
  assert.ok(nativeSmokeDiagnosticsTestsSource.includes("test_generated_table_numbers_and_literals_share_a_fingerprint"));
  assert.ok(localPreflightSource.includes("scripts/platform/test_native_smoke_diagnostics.py"));
  assert.ok(runtimeWorkflowSource.includes("Resumir diagnósticos SQL del smoke nativo"));
  assert.ok(runtimeWorkflowSource.includes("native-diagnostics-summary.json"));
});

test("la impresión automática del ticket exige rol administrativo y alcance de la caja", () => {
  const posExtension = customerTicketSource.split("EXTEND FORM pos")[1]?.split("\n;")[0] ?? "";
  assert.ok(posExtension.includes("PROPERTIES(p) nameRubrovaStore, rubrovaStore"));
  assert.equal(posExtension.includes("rubrovaAutoPrintTicket"), false,
    "CustomerTicket no debe exponer la configuración antes de aplicar la política comercial.");

  assert.ok(retailRolesSource.includes(
    "rubrovaCanManageCustomerTicketPrinting(User u, Pos p) =\n" +
    "    rubrovaCanAccessPos(u, p)\n" +
    "    AND rubrovaCanManageCreditPolicy(u, company(p));"
  ));
  assert.ok(retailRolesSource.includes(
    "CONSTRAINT CHANGED(rubrovaAutoPrintTicket(Pos p))\n" +
    "    AND NOT rubrovaCanManageCustomerTicketPrinting(currentUser(), p)"
  ));
  assert.ok(retailRolesSource.includes(
    "PROPERTIES(p) rubrovaAutoPrintTicket\n" +
    "        SHOWIF rubrovaCanManageCustomerTicketPrinting(currentUser(), p)"
  ));
  assert.ok(retailRolesSource.includes("CUSTOMER_TICKET_AUTO_PRINT_CHANGED"));
});
