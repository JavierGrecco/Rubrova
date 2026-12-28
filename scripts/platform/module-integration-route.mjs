#!/usr/bin/env node
/**
 * Busca un MODULE exacto en los snapshots fijados y devuelve la ruta de
 * integración: fuente, REQUIRE, consumidores, dossier y lecturas cruzadas.
 * El catálogo es estructural; no sustituye la ficha funcional ni runtime.
 */
import path from "node:path";
import { pathToFileURL } from "node:url";
import { buildSourceCatalog } from "./audit-lsf-source.mjs";

export const DOMAIN_GUIDES = {
  inventory: {
    path: "docs/platform-audit/MYCOMPANY_6_2_INVENTORY_LEDGER_MAP.md",
    title: "Inventario, reservas y costos",
    coverage: "Análisis de fuentes parcial; pruebas de runtime y conciliación pendientes.",
  },
  retail: {
    path: "docs/platform-audit/MYCOMPANY_6_2_RETAIL_POS_SESSIONS_MAP.md",
    title: "Retail, POS, sesiones y devoluciones",
    coverage: "Lectura de las 30 fuentes LSF retail; aceptación de runtime, hardware/fiscal y conciliación pendientes.",
  },
  sales: {
    path: "docs/platform-audit/MYCOMPANY_6_2_SALES_PRICING_LEDGER_MAP.md",
    title: "Ventas, precios y ledger comercial",
    coverage: "Análisis profundo parcial; pruebas de runtime y conciliación pendientes.",
  },
  purchase: {
    path: "docs/platform-audit/MYCOMPANY_6_2_PURCHASE_REPLENISHMENT_MAP.md",
    title: "Compras, proveedores y reposición",
    coverage: "Lectura profunda parcial; pruebas de runtime y conciliación pendientes.",
  },
  invoicing: {
    path: "docs/platform-audit/MYCOMPANY_6_2_INVOICING_LEDGER_MAP.md",
    title: "Facturación, deuda, pagos y cuentas",
    coverage: "Fuentes de ledgers, documentos/pagos e impuestos revisadas; runtime y conciliación pendientes.",
  },
  masterdata: {
    path: "docs/platform-audit/MYCOMPANY_6_2_MASTERDATA_RELATIONSHIPS_MAP.md",
    title: "Datos maestros y relaciones transversales",
    coverage: "84 módulos inventariados y fuentes principales leídas; runtime, extensiones y adecuación argentina pendientes.",
  },
  crm: {
    path: "docs/platform-audit/MYCOMPANY_6_2_CRM_LEADS_MAP.md",
    title: "CRM y leads",
    coverage: "Mapa de dominio disponible; ciclos, permisos y pruebas de runtime parciales.",
  },
  humanResources: {
    path: "docs/platform-audit/MYCOMPANY_6_2_HR_ATTENDANCE_PAYROLL_MAP.md",
    title: "RR. HH., asistencia y payroll",
    coverage: "Mapa de dominio disponible; flujos y aceptación pendientes.",
  },
  utils: {
    path: "docs/platform-audit/MYCOMPANY_6_2_UTILITY_MODULES.md",
    title: "Utilidades compartidas",
    coverage: "Lectura inicial de 21 módulos; runtime y validación de cada integración pendientes.",
  },
  region: {
    path: "docs/platform-audit/MYCOMPANY_6_2_REGIONAL_MODULES.md",
    title: "Módulos regionales",
    coverage: "Inventario inicial; revisión individual y adecuación argentina pendientes.",
  },
  projectManagement: {
    path: "docs/platform-audit/MYCOMPANY_6_2_MANUFACTURING_PROJECTS_INTEGRATION.md",
    title: "Proyectos, tiempos y fabricación integrados",
    coverage: "Fuentes principales de proyecto/tiempos/fabricación revisadas; acceso, costo laboral y aceptación E2E pendientes.",
  },
  fleet: {
    path: "docs/platform-audit/MYCOMPANY_6_2_FLEET_VEHICLE_COSTS_MAP.md",
    title: "Flota, vehículos y costos",
    coverage: "Mapa de dominio disponible; flujos y aceptación pendientes.",
  },
  manufacturing: {
    path: "docs/platform-audit/MYCOMPANY_6_2_MANUFACTURING_PROJECTS_INTEGRATION.md",
    title: "Fabricación y proyectos integrados",
    coverage: "Fuentes principales revisadas; pruebas E2E, permisos y conciliación de ledgers pendientes.",
  },
  "(raíz)": {
    path: "docs/platform-audit/MYCOMPANY_6_2_FUNCTIONAL_MAP.md",
    title: "Mapa funcional general y composición de módulos",
    coverage: "Dossier de entrada; consultar composición y mapa de dominio.",
  },
};

const LSFUSION_GUIDE = {
  path: "docs/platform-audit/LSFUSION_6_2_CAPABILITY_MAP.md",
  title: "Capacidades de lsFusion 6.2",
  coverage: "Relevamiento incompleto; puerta 9.7 abierta.",
};

const RUBROVA_GUIDE = {
  path: "docs/ARCHITECTURE.md",
  title: "Arquitectura y extensiones Rubrova",
  coverage: "Consultar también Module Composition y Source Ownership.",
};

const MODULE_PASSPORTS = {
  InvLedger: {
    path: "docs/platform-audit/modules/InvLedger.md",
    title: "Ficha de integración — InvLedger",
  },
  ResLedger: {
    path: "docs/platform-audit/modules/ResLedger.md",
    title: "Ficha de integración — ResLedger",
  },
  CostLedger: {
    path: "docs/platform-audit/modules/CostLedger.md",
    title: "Ficha de integración — CostLedger",
  },
  Receipt: {
    path: "docs/platform-audit/modules/Receipt.md",
    title: "Ficha de integración — Receipt",
  },
  SalesOrder: {
    path: "docs/platform-audit/modules/SalesOrder.md",
    title: "Ficha de integración — SalesOrder",
  },
  Session: {
    path: "docs/platform-audit/modules/Session.md",
    title: "Ficha de integración — Session",
  },
  PosDashboardCash: {
    path: "docs/platform-audit/modules/PosDashboardCash.md",
    title: "Ficha de integración — PosDashboardCash",
  },
  InvoiceDebt: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  Debt: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  DebtPartner: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  IncomingPayment: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  IncomingPaymentDebt: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  IncomingPaymentDone: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  PaymentTerms: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  PaymentTermsSales: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  PosDashboardPayment: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SessionPayment: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  InvoiceReady: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SalesOrderConfirmed: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SalesOrderDebt: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SalesOrderPricelist: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SalesOrderShipment: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SalesOrderInvoice: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SalesOrderInvoiceShipment: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SalesOrderPack: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SalesOrderDiscount: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SalesPricelist: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SalesPricelistDone: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SalesPricelistValue: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SalesPriceType: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SalesPriceTypeInitial: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SalesPricelistType: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SalesPricelistInitial: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SalesPricelistItem: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  SalesPricelistChange: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  Location: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  Shipment: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  ShipmentType: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  ShipmentInitial: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  ShipmentReady: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  ShipmentDone: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  ShipmentCanceled: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  ShipmentInv: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  ShipmentAcceptanceInv: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  ShipmentAcceptanceReceipt: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  InvoiceShipment: {
    path: "docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md",
    title: "Ficha integrada — crédito/fiado, consignación y ventas mayoristas",
  },
  RubrovaRetailRoles: {
    path: "docs/platform-audit/modules/RubrovaRetailRoles.md",
    title: "Ficha de integración — RubrovaRetailRoles",
  },
  RubrovaRetailDocumentLocks: {
    path: "docs/platform-audit/modules/RubrovaRetailDocumentLocks.md",
    title: "Ficha de integración — RubrovaRetailDocumentLocks",
  },
  RubrovaCustomerTicket: {
    path: "docs/platform-audit/modules/RubrovaCustomerTicket.md",
    title: "Ficha de integración — RubrovaCustomerTicket",
  },
  PurchaseOrder: {
    path: "docs/platform-audit/modules/PurchaseOrder.md",
    title: "Ficha de integración — PurchaseOrder",
  },
  PurchaseOrderBillReceipt: {
    path: "docs/platform-audit/modules/PurchaseOrderBillReceipt.md",
    title: "Ficha de integración — PurchaseOrderBillReceipt",
  },
  Invoice: {
    path: "docs/platform-audit/modules/Invoice.md",
    title: "Ficha de integración — Invoice",
  },
  Bill: {
    path: "docs/platform-audit/modules/Bill.md",
    title: "Ficha de integración — Bill",
  },
  Pos: {
    path: "docs/platform-audit/modules/Pos.md",
    title: "Ficha de integración — Pos",
  },
  Product: {
    path: "docs/platform-audit/modules/Product.md",
    title: "Ficha de integración — Product",
  },
  Partner: {
    path: "docs/platform-audit/modules/Partner.md",
    title: "Ficha de integración — Partner",
  },
  Bom: {
    path: "docs/platform-audit/modules/Bom.md",
    title: "Ficha de integración — Bom",
  },
  ManufacturingOrder: {
    path: "docs/platform-audit/modules/ManufacturingOrder.md",
    title: "Ficha de integración — ManufacturingOrder",
  },
  WorkCenter: {
    path: "docs/platform-audit/modules/WorkCenter.md",
    title: "Ficha de integración — WorkCenter",
  },
  WorkOrder: {
    path: "docs/platform-audit/modules/WorkOrder.md",
    title: "Ficha de integración — WorkOrder",
  },
  Project: {
    path: "docs/platform-audit/modules/Project.md",
    title: "Ficha de integración — Project",
  },
  ProjectAssignment: {
    path: "docs/platform-audit/modules/ProjectAssignment.md",
    title: "Ficha de integración — ProjectAssignment",
  },
  TimeEntry: {
    path: "docs/platform-audit/modules/TimeEntry.md",
    title: "Ficha de integración — TimeEntry",
  },
  ProjectTimeEntry: {
    path: "docs/platform-audit/modules/ProjectTimeEntry.md",
    title: "Ficha de integración — ProjectTimeEntry",
  },
  ProjectManufacturingOrder: {
    path: "docs/platform-audit/modules/ProjectManufacturingOrder.md",
    title: "Ficha de integración — ProjectManufacturingOrder",
  },
  ProjectManufacturingOrderTimeEntry: {
    path: "docs/platform-audit/modules/ProjectManufacturingOrderTimeEntry.md",
    title: "Ficha de integración — ProjectManufacturingOrderTimeEntry",
  },
  RubrovaRetailCashExpenses: {
    path: "docs/platform-audit/modules/RubrovaRetailCashExpenses.md",
    title: "Ficha de integración — RubrovaRetailCashExpenses",
  },
  RubrovaRetailCashReconciliation: {
    path: "docs/platform-audit/modules/RubrovaRetailCashReconciliation.md",
    title: "Ficha de integración — RubrovaRetailCashReconciliation",
  },
  RubrovaAuditTrail: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — historial y auditoría Rubrova",
  },
  Authentication: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — identidad, roles y auditoría",
  },
  Security: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — identidad, roles y auditoría",
  },
  Employee: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — identidad, roles y auditoría",
  },
  ObjectUtils: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — identidad, roles y auditoría",
  },
  Doc: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — identidad, roles y auditoría",
  },
  InvoiceCanceled: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — autorizaciones de operaciones Retail",
  },
  CreditNote: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — autorizaciones de operaciones Retail",
  },
  PosDashboardReturn: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — autorizaciones de operaciones Retail",
  },
  PosDashboardReturnPayment: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — autorizaciones de operaciones Retail",
  },
  RubrovaRetailReturns: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — autorizaciones de operaciones Retail",
  },
  RubrovaRetailRefundLimits: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — autorizaciones de operaciones Retail",
  },
  Adjustment: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — arqueo y ajustes de mercadería",
  },
  AdjustmentList: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — arqueo y ajustes de mercadería",
  },
  AdjustmentDone: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — arqueo y ajustes de mercadería",
  },
  AdjustmentCanceled: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — arqueo y ajustes de mercadería",
  },
  ShipmentAcceptance: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — arqueo y ajustes de mercadería",
  },
  Scrap: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — salidas no comerciales, cortesías y mermas",
  },
  ScrapType: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — salidas no comerciales, cortesías y mermas",
  },
  ScrapInitial: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — salidas no comerciales, cortesías y mermas",
  },
  ScrapDone: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — salidas no comerciales, cortesías y mermas",
  },
  ScrapCanceled: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — salidas no comerciales, cortesías y mermas",
  },
  ScrapInv: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — salidas no comerciales, cortesías y mermas",
  },
  ScrapCost: {
    path: "docs/SECURITY_AND_AUDIT.md",
    title: "Ficha integrada — salidas no comerciales, cortesías y mermas",
  },
};

const PASSPORT_OVERRIDES = {
  Inventory: "Composición del dominio; no es propietario único de todos los datos que requiere.",
  InvLedger: "§1.1 — movimientos físicos por producto/ubicación; no equivale a reserva ni costo.",
  ResLedger: "§1.2 — reserva, esperado y disponible; respetar signo y skipAvailable.",
  CostLedger: "§1.3 — valoración/costo; FIFO, AVCO y costo planificado tienen reglas distintas.",
  Receipt: "§2.1 — documento de recepción; seguir sus módulos de estado y ledgers.",
  ReceiptReady: "§2.2 — transición a listo y esperado/reserva.",
  ReceiptDone: "§2.3 — cantidad efectivamente recibida.",
  ReceiptInv: "§2.3 — contabilización del movimiento físico de recepción.",
  ReceiptRes: "§2.2 — reserva negativa de recepción/esperado.",
  ReceiptCost: "§2.5 — costo derivado de la recepción.",
  ReceiptPutAway: "§2.4 — distribución interna; evitar doble conteo entre ubicación principal y destino.",
  Shipment: "§3.1 — documento de despacho/traslado.",
  ShipmentReady: "§3.2 — disponibilidad y reserva.",
  ShipmentDone: "§3.4 — ejecución/cantidad efectiva.",
  ShipmentInv: "§3.4 — movimiento físico de salida/traslado.",
  ShipmentRes: "§3.2 — reserva asociada al despacho.",
  ShipmentAcceptance: "§3.5 — aceptación de movimiento en destino y permisos; no sustituye aprobación de ajuste.",
  Adjustment: "§4 — documento nativo de conteo/diferencia; todavía sin aprobación gerencial integrada.",
  AdjustmentList: "Captura de cantidades físicas; el formulario nativo de ajuste no garantiza conteo ciego.",
  AdjustmentDone: "§4 — confirma la diferencia y genera el movimiento físico; falta gate de aprobación previo.",
  AdjustmentCanceled: "Cancela el ajuste terminado; revisar el vínculo de auditoría y autorización de la reversión.",
  Authentication: "Identidad CustomUser, currentUser y bloqueo; usar usuarios individuales.",
  Security: "RBAC nativo: UserRole, membresías y permisos para acciones/propiedades/navegación.",
  Employee: "Conecta Employee con CustomUser y permite asignar membresías UserRole.",
  ObjectUtils: "Historial selectivo con actor/fecha/equipo; disableHistory() impide tratarlo como auditoría inmutable.",
  Doc: "Historial de estados y cambios documentales; verificar cobertura y disableHistory().",
  InvoiceCanceled: "Acción nativa de anulación sin aprobación de gerente observada en el código revisado.",
  CreditNote: "Documento nativo de devolución; separar nota, reingreso físico y reembolso.",
  PosDashboardReturn: "Flujo de devolución POS; aprobación gerencial aún no incorporada.",
  PosDashboardReturnPayment: "Reintegro nativo con límite Rubrova por medio de pago; no sustituye aprobación.",
  RubrovaRetailReturns: "Limita cantidades devueltas por línea original; no aprueba devoluciones.",
  RubrovaRetailRefundLimits: "Limita reintegros acumulados al cobro original por medio; no autoriza al operador.",
  Scrap: "§4.1 — documento de salida no comercial; revisar tipo, autorización y efectos físicos/costo.",
  ScrapType: "§4.1 — clasificación configurable por ID, nombre, numerador y ubicación predeterminada.",
  ScrapInitial: "§4.1 — carga el tipo inicial genérico; no representa todavía los motivos Rubrova.",
  ScrapDone: "§4.1 — transición a Done que activa la salida; debe tener gate de autorización.",
  ScrapCanceled: "§4.1 — cancelación de salida ya ejecutada; conservar reversión e historial.",
  ScrapInv: "§4.1 — relaciona ScrapLine con InvLedger como egreso físico.",
  ScrapCost: "§4.1 — genera OutCostLedger para el costo de la salida.",
  Location: "§§1.1, 1.3 y 5 — jerarquía, acceso y ubicación de costo.",
  SalesOrder: "§2 — pedido de venta y documento origen.",
  SalesOrderConfirmed: "§2.2 — confirmación y restricciones.",
  SalesOrderCanceled: "§2.2 — cancelación y dependencias de documentos derivados.",
  SalesOrderShipment: "§2.3 — pedido a despacho, reserva y parcialidad.",
  SalesOrderInvoice: "§2.4 — pedido a factura y facturación parcial.",
  SalesOrderPurchase: "§2.5 — compra vinculada a demanda de venta.",
  SalesOrderManufacturing: "§2.6 — pedido a fabricación/BOM.",
  PurchaseOrder: "§2 — pedido de compra y líneas.",
  PurchaseOrderReceipt: "§3 — pedido a recepción.",
  PurchaseOrderBill: "§4 — pedido a factura de proveedor.",
  PurchaseOrderBillReceipt: "§4 — facturación delivered desde ReceiptLine; preservar el match cancelado y consultar BillReceipt/ReceiptCost.",
  PurchaseOrderShipmentAuto: "§6 — reposición automática nativa por proveedor/periodo.",
  Invoice: "§2.1 — factura de venta y su relación con deuda/pagos.",
  Bill: "§2.2 — factura de proveedor y su relación con costo/deuda/pagos.",
  Debt: "§3 — ledger de deuda e imputaciones parciales.",
  Payment: "§§4–5 — ledger de cuentas y movimientos de pago.",
  IncomingPayment: "§5.1 — cobro entrante y aplicación.",
  OutgoingPayment: "§5.2 — pago/salida y aplicación.",
  Pos: "§2 — caja lógica y configuración de empresa/computadora.",
  PosPaymentMethod: "§2 — medios habilitados y cuentas por caja.",
  PaymentMethod: "§4 — tipo de cobro entrante y tipo de pago saliente para reintegros.",
  Session: "§3 — turno, apertura/cierre y hooks.",
  PosDashboardCash: "§5 — depósitos/retiros como transferencias nativas; no confundir con gastos ni arqueo.",
  SessionInvoice: "§3 — relación sesión↔factura/nota y totales.",
  SessionPayment: "§4 — conciliación de importes por medio.",
  SessionShipment: "§3 — asociación de despachos con sesión.",
  PosDashboard: "§6 — pantalla operativa y contexto de caja/sesión.",
  PosDashboardPayment: "§4 — cobro mixto, vuelto y generación de cobros.",
  PosDashboardReturn: "§8 — devolución, nota de crédito y reintegro.",
  Product: "Datos maestros §§4–6 — producto físico, unidades, variantes y barcode.",
  Item: "Datos maestros §§4–6 — maestro abstracto de artículo.",
  Partner: "Datos maestros §§2–3 — identidad común y especializaciones.",
  Bom: "Fabricación §1 — estructura, componentes, subproductos, operaciones y cantidades base.",
  ManufacturingOrder: "Fabricación §§2–4 — documento, estados, reservas, inventario, lotes y costos.",
  WorkCenter: "Fabricación §5 — maestro de centros; no implica capacidad finita.",
  WorkOrder: "Fabricación §5 — operaciones, centros, estado y duración estimada.",
  Project: "Proyectos §1 — contexto, estado, responsable, empresa y documentos relacionados.",
  ProjectAssignment: "Proyectos §2 — asignaciones, roles, vigencia y seguridad.",
  TimeEntry: "Proyectos §3 — registro base de horas por empleado/fecha/tipo.",
  ProjectTimeEntry: "Proyectos §3 — asociación de TimeEntry a Project y obligación por tipo.",
  ProjectManufacturingOrder: "Fabricación/Proyectos §6 — asociación de órdenes al proyecto y propagación desde ventas.",
  ProjectManufacturingOrderTimeEntry: "Fabricación/Proyectos §7 — parte de horas por orden, consistencia y costo laboral.",
  ProjectManufacturingOrderTimesheet: "Fabricación/Proyectos §7 — carga desde timesheet supervisor.",
  ProjectManufacturingOrderCost: "Fabricación/Proyectos §8 — salario de partes de horas imputado al costo de la orden.",
  ProjectTimeEntryPayslip: "Proyectos/Costos §8 — tarifa abstracta, salario y detalle de nómina.",
  SalesOrderManufacturing: "Ventas/Manufacturing §9 — BOM en línea y creación de órdenes desde pedidos confirmados.",
  ProjectSalesOrderManufacturing: "Ventas/Proyectos §9 — propaga Project del pedido a la orden de fabricación.",
  Company: "Datos maestros §3 — empresa propia/titular de documentos y cuentas.",
  Employee: "Datos maestros §3 — empleado/usuario y relaciones.",
  ProductSku: "Datos maestros §6 + inventario §5 — SKU, unidades y códigos.",
  Bom: "Manufacturing: mapa funcional y ventas §2.6; análisis E2E dedicado pendiente.",
  ManufacturingOrder: "Manufacturing: mapa funcional, ventas §2.6 y compras §7; análisis E2E dedicado pendiente.",
  WorkOrder: "Manufacturing: mapa funcional; análisis de operaciones/tiempos/consumo pendiente.",
};

const UTILITY_MODULES = new Set([
  "Audio", "BarCodeReader", "Call", "Color", "Comments", "Crypto", "DateUtils",
  "Doc", "DocTemplate", "Documentation", "EmailTemplate", "EmailUtils",
  "FileUtils", "GeoUtils", "Initial", "Input", "MarkdownViewer", "MetaNumerator",
  "NumericUtils", "ObjectUtils", "Selection",
]);

function sourceCollections(catalog) {
  return [
    { product: "MyCompany 6.2", key: "MyCompany", source: catalog.sources?.myCompany, modules: catalog.myCompany?.modules || [], root: "RubrovaCustom" },
    { product: "lsFusion 6.2", key: "lsFusion", source: catalog.sources?.lsFusion, modules: catalog.lsFusion?.modules || [], root: "RubrovaCustom" },
    { product: "Extensiones Rubrova", key: "Rubrova", source: null, modules: catalog.rubrovaExtensions?.modules || [], root: "RubrovaCustom" },
  ];
}

function flattenModules(catalog) {
  return sourceCollections(catalog).flatMap(collection =>
    collection.modules.map(module => ({ ...module, product: collection.product, source: collection.source })),
  );
}

function domainGuideFor(module) {
  if (module.product === "lsFusion 6.2") return LSFUSION_GUIDE;
  if (module.product === "Extensiones Rubrova") return RUBROVA_GUIDE;
  return DOMAIN_GUIDES[module.domain] || DOMAIN_GUIDES["(raíz)"];
}

function moduleIdentity(module) {
  return `${module.product}\u0000${module.moduleName}\u0000${module.path}`;
}

function moduleRouteReference(module, depth) {
  return {
    moduleName: module.moduleName,
    product: module.product,
    path: module.path,
    domain: module.domain,
    depth,
  };
}

/**
 * Recorre el grafo estático de REQUIRE en ambas direcciones.
 * BFS garantiza la distancia mínima y el conjunto visited protege frente a ciclos.
 * Las referencias ambiguas o no resueltas se informan, nunca se elige una fuente
 * arbitrariamente cuando un nombre de módulo no es único en los snapshots.
 */
function traverseModuleRelations(allModules, startModule, direction) {
  const byName = new Map();
  for (const module of allModules) {
    const matches = byName.get(module.moduleName) || [];
    matches.push(module);
    byName.set(module.moduleName, matches);
  }

  const reverse = new Map();
  const ambiguousConsumers = new Map();
  if (direction === "consumers") {
    for (const dependent of allModules) {
      for (const dependencyName of dependent.requires || []) {
        const targets = byName.get(dependencyName) || [];
        if (targets.length === 1) {
          const targetKey = moduleIdentity(targets[0]);
          const consumers = reverse.get(targetKey) || [];
          consumers.push(dependent);
          reverse.set(targetKey, consumers);
        } else if (targets.length > 1) {
          for (const target of targets) {
            const targetKey = moduleIdentity(target);
            const candidates = ambiguousConsumers.get(targetKey) || [];
            candidates.push({
              module: dependent,
              dependencyName,
            });
            ambiguousConsumers.set(targetKey, candidates);
          }
        }
      }
    }
  }

  const queue = [{ module: startModule, depth: 0 }];
  const visited = new Set([moduleIdentity(startModule)]);
  const modules = [];
  const unresolved = [];
  const ambiguous = [];

  while (queue.length > 0) {
    const current = queue.shift();
    const currentKey = moduleIdentity(current.module);
    let nextModules = [];

    if (direction === "requires") {
      for (const dependencyName of current.module.requires || []) {
        const candidates = byName.get(dependencyName) || [];
        if (candidates.length === 0) {
          unresolved.push({
            moduleName: dependencyName,
            requiredBy: current.module.moduleName,
            depth: current.depth + 1,
          });
        } else if (candidates.length > 1) {
          ambiguous.push({
            moduleName: dependencyName,
            requiredBy: current.module.moduleName,
            depth: current.depth + 1,
            candidates: candidates.map(candidate => ({
              product: candidate.product,
              path: candidate.path,
            })),
          });
        } else {
          nextModules.push(candidates[0]);
        }
      }
    } else {
      nextModules = reverse.get(currentKey) || [];
      for (const candidate of ambiguousConsumers.get(currentKey) || []) {
        ambiguous.push({
          moduleName: candidate.module.moduleName,
          product: candidate.module.product,
          path: candidate.module.path,
          dependsOn: candidate.dependencyName,
          depth: current.depth + 1,
        });
      }
    }

    nextModules
      .sort((a, b) => a.moduleName.localeCompare(b.moduleName, "en"))
      .forEach(module => {
        const key = moduleIdentity(module);
        if (visited.has(key)) return;
        visited.add(key);
        const depth = current.depth + 1;
        modules.push(moduleRouteReference(module, depth));
        queue.push({ module, depth });
      });
  }

  const sortByDepthAndName = (a, b) =>
    a.depth - b.depth ||
    a.moduleName.localeCompare(b.moduleName, "en") ||
    String(a.product || "").localeCompare(String(b.product || ""), "en");

  const uniqueBy = (items, keyFor) => [...new Map(items.map(item => [keyFor(item), item])).values()];
  return {
    modules: modules.sort(sortByDepthAndName),
    unresolved: uniqueBy(unresolved, item => `${item.requiredBy}\u0000${item.moduleName}\u0000${item.depth}`).sort(sortByDepthAndName),
    ambiguous: uniqueBy(ambiguous, item => JSON.stringify(item)).sort(sortByDepthAndName),
  };
}

function declarationSummary(module) {
  const counts = module.counts || {};
  const declarations = module.declarations || {};
  const keys = [
    ["clases", "classes"],
    ["propiedades", "properties"],
    ["acciones", "actions"],
    ["formularios", "forms"],
    ["restricciones", "constraints"],
    ["eventos WHEN", "whenEvents"],
    ["eventos ON", "onEvents"],
    ["anotaciones API", "apiAnnotations"],
  ];
  return keys.map(([label, key]) => ({
    label,
    count: counts[key] || 0,
    names: (declarations[key] || []).map(item => item.name || `línea ${item.line}`).filter(Boolean),
  }));
}

export function resolveModuleIntegrationRoute(catalog, query) {
  const value = String(query || "").trim();
  if (!value) throw new Error("Indicar un módulo con --module NombreExacto.");

  const allModules = flattenModules(catalog);
  const normalized = value.toLowerCase();
  const exact = allModules.filter(module => {
    const basename = path.basename(module.path || "");
    const basenameWithoutExtension = path.basename(module.path || "", ".lsf");
    return String(module.moduleName || "").toLowerCase() === normalized ||
      basename.toLowerCase() === normalized ||
      basenameWithoutExtension.toLowerCase() === normalized ||
      String(module.path || "").toLowerCase() === normalized;
  });

  if (exact.length === 0) {
    const suggestions = allModules
      .filter(module => String(module.moduleName || "").toLowerCase().includes(normalized))
      .slice(0, 12)
      .map(module => ({ moduleName: module.moduleName, path: module.path, product: module.product }));
    return { found: false, query: value, suggestions };
  }
  if (exact.length > 1) {
    return {
      found: false,
      ambiguous: true,
      query: value,
      matches: exact.map(module => ({ moduleName: module.moduleName, path: module.path, product: module.product })),
    };
  }

  const module = exact[0];
  const guide = domainGuideFor(module);
  const passport = MODULE_PASSPORTS[module.moduleName] || null;
  const mandatoryIntegration = ["manufacturing", "projectManagement"].includes(module.domain)
    ? {
      required: true,
      guidePath: "docs/platform-audit/MYCOMPANY_6_2_MANUFACTURING_PROJECTS_INTEGRATION.md",
      title: "Contrato obligatorio Fabricación + Proyectos",
      rules: [
        "Leer la guía integral y la ficha individual antes de modificar el módulo.",
        "Reutilizar clases, documentos, propiedades, acciones y formularios nativos; no crear recetas, órdenes, proyectos, worklogs o costos paralelos.",
        "Los módulos internos se comunican por REQUIRE, clases, propiedades, acciones, formularios y hooks lsFusion dentro del mismo ERP; no introducir HTTP o microservicios internos.",
        "InvLedger, ResLedger y CostLedger son los propietarios de los saldos físicos, reservas/esperados y valoración; nunca escribirlos directamente.",
        "Respetar APPLY/CANCEL, NEWSESSION, permisos de proyecto/empleado/ubicación y puntos de extensión upstream.",
        "Separar cantidad planificada de cantidad real; no cerrar fabricación si el runtime sólo completa cantidades planificadas.",
        "Validar composición, dependencias transitivas, impacto documental, pruebas runtime y conciliación tras reinicio antes de aceptar.",
      ],
    }
    : null;
  const requireDetails = (module.requires || []).map(name => {
    const matches = allModules.filter(candidate => candidate.moduleName === name);
    if (matches.length === 0) return { moduleName: name, path: null, product: null, domain: null, unresolved: true };
    if (matches.length > 1) {
      return {
        moduleName: name,
        path: null,
        product: null,
        domain: null,
        ambiguous: true,
        candidates: matches.map(candidate => ({ product: candidate.product, path: candidate.path })),
      };
    }
    const dependency = matches[0];
    return { moduleName: name, path: dependency.path, product: dependency.product, domain: dependency.domain };
  });
  const consumers = allModules
    .filter(candidate => (candidate.requires || []).includes(module.moduleName))
    .map(candidate => ({ moduleName: candidate.moduleName, path: candidate.path, product: candidate.product, domain: candidate.domain }))
    .sort((a, b) => a.moduleName.localeCompare(b.moduleName, "en"));

  const requirementImpact = traverseModuleRelations(allModules, module, "requires");
  const consumerImpact = traverseModuleRelations(allModules, module, "consumers");

  const utilities = (module.requires || []).filter(name => UTILITY_MODULES.has(name));
  const related = [
    { path: guide.path, title: guide.title, reason: "Dossier funcional principal del dominio/tema." },
  ];
  if (module.product === "MyCompany 6.2" && module.domain !== "masterdata" && module.domain !== "utils") {
    related.push({
      path: "docs/platform-audit/MYCOMPANY_6_2_MASTERDATA_RELATIONSHIPS_MAP.md",
      title: "Datos maestros y relaciones transversales",
      reason: "Obligatorio cuando el módulo maneja producto, socio, empresa, empleado, unidad, ubicación o identidad.",
    });
  }
  if (utilities.length > 0 || module.product === "MyCompany 6.2") {
    related.push({
      path: "docs/platform-audit/MYCOMPANY_6_2_UTILITY_MODULES.md",
      title: "Utilidades compartidas",
      reason: utilities.length > 0 ? `REQUIRE incluye utilidades compartidas: ${utilities.join(", ")}.` : "Revisar macros y mecanismos transversales antes de crear una alternativa propia.",
    });
  }
  if (!passport) {
    related.push({
      path: "docs/platform-audit/MODULE_INTEGRATION_PASSPORT_TEMPLATE.md",
      title: "Plantilla obligatoria de ficha de integración",
      reason: "No existe todavía un pasaporte individual para este módulo; completarlo cuando el cambio afecte entidades, estados, contratos, permisos o efectos.",
    });
  }
  if (module.product === "Extensiones Rubrova") {
    related.push(
      { path: "docs/MODULE_COMPOSITION.md", title: "Composición de módulos", reason: "Contrato de composición y ownership de las extensiones propias." },
      { path: "docs/SOURCE_OWNERSHIP_AND_OFFLINE_RUNTIME.md", title: "Procedencia y operación offline", reason: "Origen, patches, lock y responsabilidades de mantenimiento." },
    );
  }
  if (module.product === "MyCompany 6.2" && module.domain === "utils") {
    related.push({
      path: "docs/platform-audit/MYCOMPANY_6_2_MASTERDATA_RELATIONSHIPS_MAP.md",
      title: "Datos maestros y relaciones transversales",
      reason: "Las utilidades suelen operar sobre entidades compartidas; confirmar el propietario de los datos que reciben.",
    });
  }
  if (guide.path !== LSFUSION_GUIDE.path) {
    related.push({
      path: LSFUSION_GUIDE.path,
      title: LSFUSION_GUIDE.title,
      reason: "Capacidades de lenguaje, formularios, sesiones, transacciones y APIs cuando se cambia el contrato.",
    });
  }
  related.push({
    path: "docs/ENGINEERING_MASTER.md#b-integration",
    title: "Guía de integración lsFusion/MyCompany 6.2",
    reason: "Contratos de módulos, extensión, sesiones, transacciones y frontera de autoridad.",
  });

  const passportNote = PASSPORT_OVERRIDES[module.moduleName] || null;
  const inApplication = module.reachableFromApplicationRoot === true;
  const compositionState = inApplication
    ? "INCLUIDO EN EL CIERRE DE RubrovaCustom"
    : "FUERA DEL CIERRE DE RubrovaCustom — NO ASUMIR ACTIVO";

  return {
    found: true,
    moduleName: module.moduleName,
    product: module.product,
    path: module.path,
    namespace: module.namespace || null,
    domain: module.domain,
    compositionState,
    sourceCommit: module.source?.commit || null,
    sourceTag: module.source?.tag || null,
    requires: module.requires || [],
    requireDetails,
    consumers,
    transitiveRequires: requirementImpact.modules,
    unresolvedTransitiveRequires: requirementImpact.unresolved,
    ambiguousTransitiveRequires: requirementImpact.ambiguous,
    transitiveConsumers: consumerImpact.modules,
    ambiguousTransitiveConsumers: consumerImpact.ambiguous,
    guide,
    mandatoryIntegration,
    passport,
    passportNote,
    declarations: declarationSummary(module),
    related,
    parserLimits: module.counts?.actionDeclarationsAreHeuristic
      ? "Los conteos/nombres se extraen estáticamente; detección de acciones heurística, sin expansión META/macros. No demuestra visibilidad ni semántica runtime."
      : "El catálogo es estructural y no demuestra visibilidad, semántica ni ejecución runtime.",
  };
}

export function renderModuleIntegrationRoute(route) {
  if (!route.found) {
    const lines = [`# No se encontró el módulo: ${route.query}`, ""];
    if (route.ambiguous) {
      lines.push("La consulta coincide con más de un módulo. Usar el nombre completo o la ruta exacta.", "");
      for (const match of route.matches) lines.push(`- ${match.product}: \`${match.moduleName}\` — \`${match.path}\``);
    } else {
      lines.push("No hay coincidencia exacta en los snapshots. Posibles nombres:", "");
      for (const match of route.suggestions || []) lines.push(`- \`${match.moduleName}\` — \`${match.path}\``);
      lines.push("", "No asumir que un nombre de archivo es el nombre del MODULE. Consultar el encabezado `MODULE` en la fuente.");
    }
    return lines.join("\n");
  }

  const lines = [
    `# Ruta de integración: ${route.moduleName}`,
    "",
    `- **Origen:** ${route.product}`,
    `- **Estado:** ${route.compositionState}`,
    `- **Dominio de archivo:** ${route.domain}`,
    `- **Namespace:** ${route.namespace || "(sin namespace declarado)"}`,
    `- **Fuente exacta:** \`${route.path}\``,
    `- **Commit de origen:** ${route.sourceCommit || (route.product === "Extensiones Rubrova" ? "(fuente propia: verificar el SHA del commit bajo prueba; no asumir main)" : "(ver source-lock)") }`,
    `- **REQUIRE directos (${route.requires.length}):** ${route.requireDetails.length ? route.requireDetails.map(item => item.path ? item.moduleName + " (" + item.product + ": " + item.path + ")" : item.moduleName + " (no resuelto en el catálogo)").join("; ") : "(ninguno)" }`,
    `- **Consumidores directos detectados (${route.consumers.length}):** ${route.consumers.length ? route.consumers.map(item => item.moduleName + " (" + item.product + ": " + item.path + ")").join("; ") : "(ninguno en el catálogo estructural)" }`,
    `- **Dependencias transitivas (${route.transitiveRequires.length}):** ${route.transitiveRequires.length ? route.transitiveRequires.map(item => item.moduleName + " [nivel " + item.depth + "]").join("; ") : "(ninguna resuelta)" }`,
    `- **Consumidores transitivos (${route.transitiveConsumers.length}):** ${route.transitiveConsumers.length ? route.transitiveConsumers.map(item => item.moduleName + " [nivel " + item.depth + "]").join("; ") : "(ninguno detectado)" }`,
    `- **Dependencias no resueltas:** ${route.unresolvedTransitiveRequires.length ? route.unresolvedTransitiveRequires.map(item => item.requiredBy + " → " + item.moduleName + " [nivel " + item.depth + "]").join("; ") : "(ninguna)" }`,
    `- **Relaciones ambiguas:** ${route.ambiguousTransitiveRequires.length + route.ambiguousTransitiveConsumers.length ? [...route.ambiguousTransitiveRequires.map(item => item.requiredBy + " → " + item.moduleName + " (" + item.candidates.length + " candidatos)"), ...route.ambiguousTransitiveConsumers.map(item => item.moduleName + " depende de " + item.dependsOn + " [nivel " + item.depth + "]")].join("; ") : "(ninguna)" }`,
    "",
    "## Primera lectura obligatoria",
    route.passport ? `- **Ficha individual:** ${route.passport.path} — ${route.passport.title}` : "- **Ficha individual:** todavía no hay un pasaporte específico; no asumir que la ruta de dominio sustituye el análisis del módulo. Completar la plantilla antes de una integración que lo requiera.",
    `- **Dossier primario:** ${route.guide.path} — ${route.guide.title}`,
    `- **Cobertura conocida:** ${route.guide.coverage}`,
    route.passportNote ? `- **Nota de integración:** ${route.passportNote}` : "- **Nota de integración:** no hay override funcional específico registrado; seguir el dossier de dominio y completar la ficha del módulo si el cambio lo requiere.",
    "",
    "## Siguiente lectura",
    ...route.related.map(item => `- **${item.title}:** ${item.path} — ${item.reason}`),
    "",
    "## Declaraciones detectadas en fuente",
    ...route.declarations.map(item => `- **${item.label}:** ${item.count}${item.names.length ? ` — ${item.names.join(", ")}` : ""}`),
    "",
    "## Límite de la salida",
    route.parserLimits,
    "Esta ruta acelera la localización, pero no sustituye una ficha de integración aceptada. Antes de modificar, verificar la implementación exacta, estados, transacciones, permisos, efectos en documentos/ledgers, consumidores y pruebas runtime.",
  ];
  if (route.mandatoryIntegration) {
    const nextReadingIndex = lines.indexOf("## Siguiente lectura");
    lines.splice(
      nextReadingIndex,
      0,
      "",
      "## Contrato obligatorio de integración",
      `- **Guía obligatoria:** ${route.mandatoryIntegration.guidePath}`,
      ...route.mandatoryIntegration.rules.map(rule => `- ${rule}`),
    );
  }
  return lines.join("\n");
}

export function parseArgs(args) {
  let moduleName = null;
  let json = false;
  for (let i = 0; i < args.length; i += 1) {
    if (args[i] === "--module" || args[i] === "-m") {
      moduleName = args[i + 1];
      if (!moduleName) throw new Error("Falta el nombre después de --module.");
      i += 1;
    } else if (args[i] === "--json") {
      json = true;
    } else if (args[i] === "--help" || args[i] === "-h") {
      return { help: true };
    } else {
      throw new Error(`Argumento no reconocido: ${args[i]}`);
    }
  }
  if (!moduleName) throw new Error("Uso: node scripts/platform/module-integration-route.mjs --module NombreExacto [--json]");
  return { moduleName, json };
}

export function renderModuleIntegrationRouteJson(route) {
  return JSON.stringify(route, null, 2);
}

export function runModuleRouteCli(args = process.argv.slice(2)) {
  const options = parseArgs(args);
  if (options.help) {
    console.log("Uso: node scripts/platform/module-integration-route.mjs --module NombreExacto [--json]");
    console.log("También acepta la ruta exacta o el nombre del archivo .lsf.");
    console.log("--json devuelve el resultado estructurado para automatización.");
    return;
  }
  const catalog = buildSourceCatalog();
  const route = resolveModuleIntegrationRoute(catalog, options.moduleName);
  console.log(options.json ? renderModuleIntegrationRouteJson(route) : renderModuleIntegrationRoute(route));
  if (!route.found) process.exitCode = 2;
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  try {
    runModuleRouteCli();
  } catch (error) {
    console.error("ERROR: " + (error instanceof Error ? error.message : String(error)));
    process.exitCode = 1;
  }
}
