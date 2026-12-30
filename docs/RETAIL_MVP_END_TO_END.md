# Rubrova Retail — criterio de salida punta a punta

**Actualizado:** 29 de diciembre de 2026  
**Producto objetivo:** primera versión operativa para kioscos, minimercados y autoservicios. La extensión de rotisería/panadería se apoya sobre este núcleo y tiene criterios propios.  
**Estado:** ingeniería y validación; todavía no es una versión lista para instalar en un comercio.

## 1. Qué significa “Retail utilizable”

No alcanza con que el POS abra, que una venta se guarde o que cada módulo tenga un test aislado. La primera versión debe poder sostener una jornada comercial sin perder trazabilidad ni desordenar los saldos.

El criterio es recorrer una operación coherente desde la preparación del comercio hasta el cierre y la recuperación:

1. Configurar empresa, local, caja, cuenta de efectivo, moneda, impuestos, medios de pago, empleados y productos.
2. Abrir un turno, registrar el fondo inicial y validar que el saldo inicial coincida con el ledger nativo.
3. Recibir mercadería de proveedor, completar recepción/ubicación y costo con los documentos nativos de MyCompany.
4. Escanear o buscar productos, formar el carrito, aplicar precios/descuentos e impuestos, cobrar con uno o varios medios y emitir el ticket comercial.
5. Comprobar que la venta disminuya el inventario y concilie factura, pagos, stock y costo.
6. Resolver una devolución parcial contra la venta original, con límites por cantidad y medio de pago; los casos que requieren aprobación no deben quedar autorizados sólo por el cajero.
7. Registrar gastos, depósitos y retiros como operaciones distintas, sin duplicar los ledgers.
8. Contar efectivo por denominación, revisar y confirmar diferencias con una segunda identidad y cerrar sólo cuando el conteo siga vigente.
9. Consultar ventas, caja, gastos e inventario del turno; reiniciar/restaurar y comprobar que los documentos históricos sigan iguales.

Cada paso debe tener evidencia desde la UI nativa y una lectura independiente de los documentos/ledgers. Una llamada de fixture por sí sola no reemplaza el recorrido de la persona que opera.

## 2. Gates del MVP

| Gate | Resultado necesario para salir | Estado comprobado / brecha |
|---|---|---|
| G0 — configuración inicial | Empresa, local, POS, caja, monedas, medios, impuestos, usuarios, productos y códigos; aislamiento por empresa y sucursal | Existe configuración base y asignación Local/POS. Falta un recorrido limpio de instalación/configuración completo, con todos los permisos de operador validados. |
| G1 — turno y fondo | Abrir/cerrar sesión nativa, fondo inicial conciliado y bloqueo por operaciones pendientes | **Aceptación nativa #1555:** sesión abierta y cerrada desde UI; venta, devolución, gasto y movimientos de efectivo conciliados; conteo confirmado con revisor distinto y conteo `STALE` por movimiento posterior; ambos estados y auditoría persistieron tras reinicio. El cierre terminó `CLOSED`. Falta repetirlo desde una instalación limpia y completar el onboarding del comercio. |
| G2 — venta y cobro | Venta desde la UI POS, efectivo y medios mixtos, precio/impuesto/descuento, factura y pagos conciliados | **Aceptación nativa #1555:** venta interna por UI de ARS 1.250, pago en efectivo conciliado, una línea de ventas y ledger de costo FIFO por ARS 400; la devolución revirtió cantidad y costo. Pagos mixtos y combinaciones completas de precios, impuestos y descuentos siguen pendientes. |
| G3 — ticket comercial | Snapshot inmutable al confirmar; imprimir y reimprimir desde Ventas del turno; copia auditada; ningún efecto sobre venta, pagos o stock | **Aceptación nativa #1555:** el cuerpo del PDF original se entregó por HTTP 200 (40.025 bytes) y el de la reimpresión también (39.895 bytes). La reimpresión quedó marcada `COPIA`, auditada y sin efectos sobre ledgers. La impresora térmica física, el papel/corte y la desconexión siguen pendientes. |
| G4 — inventario y compras | Orden/recepción, put-away, existencias, costos, ventas que descuentan stock, devoluciones que reingresan cantidades, ajustes y mermas | **Aceptación nativa #1555:** en la misma ejecución se creó `ZKP/000005` desde `Compras → Órdenes de compra`, se cargó en la grilla el producto `Producto de prueba Rubrova` (10 unidades a ARS 400) y se confirmó desde UI. MyCompany generó la recepción Ready `PIC/000005`; el operador la abrió, ejecutó `Fill done` y `Mark as Done` desde el formulario nativo. La lectura independiente confirmó 10 recibidas, costo ARS 4.000, pendiente 0 y stock 0→10. A continuación se seleccionó ese mismo artículo en la UI POS, se vendió, se devolvió y se concilió la reversión del costo FIFO, cerrando de nuevo en 10 unidades. Put-away y cancelaciones tienen escenarios separados. Los maestros base siguen siendo fixtures; el ciclo comercial de compra/recepción/venta/devolución sí se recorre desde UI. |
| G5 — devoluciones y reintegros | Devolución parcial contra factura original, cupos acumulados por renglón y medio, autorización independiente, movimientos y stock conciliados | **Aceptación nativa #1555:** devolución iniciada desde POS y reintegro en efectivo por ARS 1.250; se concilió la reversión de cantidad/costo y el reingreso de stock. La protección acumulativa y concurrente tiene pruebas específicas. La autorización gerencial integral de cada caso sensible y otros medios de pago siguen pendientes de una aceptación E2E completa. |
| G6 — caja y cierre | Gastos, depósitos/retiros, conteo completo, revisión por otra identidad, detección STALE, cierre nativo y ledger sin ajustes implícitos | **Aceptación nativa #1555:** gasto y transferencias conciliados; conteo confirmado con snapshot/ledger ARS 200, total contado ARS 190 y diferencia -ARS 10 por revisor distinto; otro conteo pasó a `STALE` al cambiar el saldo de ARS 200 a ARS 199 y conservó auditoría. El turno cerró con estado `CLOSED` y saldo conciliado ARS 3.199. |
| G7 — control y reportes | Historial por usuario/turno, consulta autorizada de ventas/caja/gastos/stock, conciliación de totales y alertas operativas | **Aceptación nativa #1555:** informe de gastos y reportes actuales/históricos de inventario con corte temporal aceptados; snapshots del ticket y eventos de caja persistidos. Siguen pendientes la auditoría universal y la matriz general de mínimo privilegio (`securityPolicy`) con pruebas de combinaciones multirol. |
| G8 — continuidad | Reinicio, backup/restore, instalación documentada y operación con lector de barras/impresora real | **Aceptación nativa #1555:** reinicio con persistencia, backup/restore PostgreSQL y demo local aislada; el smoke corrió sin salida a Internet y sin Docker. Siguen pendientes instalación limpia documentada y aceptación física de lector/impresora. |

## 2.1 Evidencia de la última aceptación nativa — 26 de diciembre de 2026

La ejecución [workflow #1555 / run `51952339887`](https://github.com/JavierGrecco/Rubrova/actions/runs/51952339887), intento 2, terminó en `success` sobre `af770bbc9ca99dddf41ecb66d780b0e167c4878c`. La validación del commit que registra esta actualización está ejecutándose en la misma rama. El smoke funcional de #1555 se ejecutó sobre runtime nativo Linux x86_64, sin Docker y con conectividad externa bloqueada.

| Comprobación | Resultado independiente |
|---|---|
| Compra/recepción | `ZKP/000005` → `PIC/000005`; 10 unidades × ARS 400; recepción Done; costo ARS 4.000; pendiente 0; stock final 10 desde 0. |
| Venta/devolución | Venta interna y pago efectivo ARS 1.250; devolución y reintegro efectivo ARS 1.250; ledger de venta FIFO ARS 400 y reversión de costo -ARS 400. |
| Ticket | PDF original 40.025 bytes y reimpresión 39.895 bytes, ambos entregados HTTP 200; copia auditada sin impacto de ledger. |
| Caja | Gasto y transferencias separados; depósito ARS 5.000, retiro ARS 2.000; saldo del turno ARS 3.199. |
| Arqueo | Conteo confirmado ARS 190 contra snapshot ARS 200 (diferencia -ARS 10); conteo posterior `STALE` al observar ARS 199; auditoría y estado persistidos. |
| Cierre y recuperación | Turno `SM/000001` en `CLOSED`; reinicio, backup/restore y demo aislada aceptados. |
| Integridad de ejecución | Smoke, POS, persistencia, demo y backup/restore aceptados; sin salida a Internet. |

Artefacto de evidencia: [rubrova-native-runtime-smoke #1555, intento 2](https://github.com/JavierGrecco/Rubrova/actions/runs/51952339887/artifacts/17915512473).

**Qué no demuestra esta prueba:** no es una instalación limpia operada íntegramente desde cero; algunos maestros/fixtures se preparan para el escenario. No acepta pagos mixtos, la totalidad de variantes de precio/impuestos/promociones, autorización gerencial integral de devoluciones, roles productivos ni todos los flujos de proveedores. Tampoco habilita a declarar Rubrova listo para instalar en un comercio.
## 2.2 Evidencia integrada más reciente — Linux nativo #1639 (29 de diciembre de 2026)

La ejecución [workflow #1639 / run `52505040328`](https://github.com/JavierGrecco/Rubrova/actions/runs/52505040328) terminó `success` sobre el SHA exacto `e1117403fb562ffa5f95e02f6ac35f8a8be178e8`. La compilación fue del mismo SHA; el smoke funcional se ejecutó en Linux x86_64, sin Docker y con la salida externa bloqueada. El job macOS ARM64 fue `skipped`. Se conserva el [artefacto nativo #1639](https://github.com/JavierGrecco/Rubrova/actions/runs/52505040328/artifacts/18139786585).

| Circuito | Evidencia observada en la ejecución |
|---|---|
| Arranque del runtime | PostgreSQL y RMI enlazados a loopback, servidor lsFusion listo, HTTP web 200 y egress externo bloqueado. El login y la navegación nativa completaron sin errores de UI. |
| Compra y recepción | El operador creó y confirmó desde UI la orden `ZKP/000005` por 10 unidades. MyCompany generó `PIC/000005`; el operador abrió la recepción, completó cantidades y ejecutó la validación nativa. La lectura posterior confirmó recepción Done, cantidad recibida 10, costo ARS 4.000, pendiente 0 y stock 0→10. |
| Venta, costo y devolución | La UI POS ejecutó una venta de ARS 1.250 en efectivo y concilió pago/saldo de caja. La devolución desde la UI generó reintegro efectivo ARS 1.250, restituyó una unidad y revirtió el costo asociado. Se validaron además asignaciones FIFO/AVCO y límites acumulados de reintegro por medio, incluida una carrera concurrente serializada. |
| Ticket | PDF original y reimpresión comercial entregados por HTTP 200; la reimpresión quedó marcada `COPIA`, auditada y sin efecto sobre ledgers. La prueba no sustituye la validación de una impresora física. |
| Caja y cierre | Depósito y retiro de efectivo completados y conciliados. El cierre se bloqueó sin conteo válido; un gerente revisó y confirmó el conteo final, el gate quedó Ready sin ajuste contable implícito y el turno cerró con ventas y efectivo conciliados. |
| Integraciones | Los escenarios HTTP 400/401/403/408/409/429/503 fueron clasificados; el camino de recuperación tuvo éxito y el incidente quedó persistido. |
| Inventario y reportes | La vista de inventario histórico y su corte temporal pasaron la aceptación desde UI; se restauraron las métricas actuales al salir del corte. La fixture histórica se limpió de forma confirmada. |
| Continuidad | Backup/restore PostgreSQL aprobado. Después del reinicio se reconciliaron venta, stock/costo, sesión cerrada, gastos, transferencias, devolución, conteo confirmado y `STALE`, revocación de alcance e incidentes. |
| Demo aislada | Segundo entorno local con configuración, puertos y base separados: login, apertura de turno y selección del producto demo desde UI aceptados. |
| Limpieza | Supervisor cerrado ordenadamente y puertos liberados. |

**Qué mejora respecto de #1555:** el ciclo de compra/recepción se volvió a conducir desde la interfaz en esta ejecución; no se limitó a abrir una orden preparada por fixture. El smoke también extendió la verificación de límites acumulados de reintegro, recuperación de integración, backup/restore y modalidad demo local aislada.

**Límites que siguen abiertos:** los maestros iniciales del escenario continúan siendo fixtures sintéticas; no es onboarding G0 limpio. No acepta instalación productiva ni migración, matriz general de mínimo privilegio, autorización gerencial integral para todos los casos de devolución, pagos mixtos de venta como circuito general, fiado, consignación, mayorista, promociones configurables, operación multi-caja offline, integración fiscal ARCA ni conectividad física de impresora/lector. La prueba de ticket valida PDF HTTP; no valida papel, corte ni hardware. Por eso esta aceptación fortalece G1–G8 pero **no cambia el estado del producto: continúa en ingeniería, no listo para instalar en un comercio**.

## 3. Mapa de reutilización e integración del Retail Core

La primera versión debe usar MyCompany/lsFusion como núcleo transaccional integrado. Rubrova agrega las reglas, controles y experiencia que faltan para el comercio minorista; no reemplaza los documentos ni crea ledgers paralelos.

### 3.1 Capacidades y propietarios

| Capacidad Retail | Base MyCompany/lsFusion que se reutiliza | Integración propia de Rubrova | Situación y brecha |
|---|---|---|---|
| Empresa, empleados, socios y catálogo | MasterData, Company, Employee, Partner, Product, SKU, unidades y relaciones comerciales | Roles y alcances comerciales, sucursal Retail y auditoría de cambios de acceso | Base compuesta. Falta aceptar la configuración inicial completa, asignaciones y matriz integral de permisos. |
| Precios, descuentos y checkout | Sales, SalesPricelist, SalesPriceType, Retail POS, búsqueda, teclado/atajos y descuentos nativos | Localización POS y futuras reglas promocionales propias | La venta básica existe y tiene smoke; falta cerrar combinaciones de precios, impuestos, descuentos, pagos mixtos y experiencia limpia de alta. |
| Caja y turno | Pos, PosPaymentMethod, Session, SessionInvoice, SessionPayment y hooks de apertura/cierre | Contexto local/caja/turno, roles, controles de cierre y trazabilidad | Smoke Linux nativo #50782639107: apertura por propietario, venta/devolución, gastos, transferencia ingreso/retiro, cierre bloqueado sin arqueo, revisión independiente, gate READY y cierre efectivo CLOSED con fecha persistida. Tras reinicio concilian gastos, transferencias, arqueos y revocaciones. Falta el onboarding/configuración inicial del comercio y recorridos adicionales de caja en instalaciones limpias. |
| Compras y recepción | PurchaseOrder, PurchaseOrderReceipt, Receipt y ciclo ReceiptReady/Done/Inv/Res/Cost/PutAway | Escenarios y reglas de aceptación del comercio; conexión con los reportes Retail | En #1555 el operador crea y confirma `PurchaseOrder` desde el formulario nativo, con artículo/cantidad/precio editados en la grilla; el hook de MyCompany genera la `Receipt` Ready vinculada. El mismo operador entra a la recepción, ejecuta `Fill done` y `Mark as Done`, y una lectura independiente confirma cantidades, costo, pendiente y stock. Luego el mismo artículo se vende y devuelve desde el POS, conciliando FIFO. La API de la fixture sólo captura/lee el estado para asertar; no crea el pedido ni ejecuta `ReceiptDone`. Se mantienen pruebas separadas de recepción parcial, put-away, cancelación Done y reposición de pendiente. |
| Factura de proveedor y pagos | Bill, BillReceipt, Debt, OutgoingPayment y Payment, agrupados en SupplierBillLifecycle | Reglas de conexión con recepción, egresos y costos; controles y auditoría cuando corresponda | En #50782639107 la UI abrió una orden preparada por fixture, ejecutó `Crear factura` y guardó la Bill nativa; se conciliaron líneas/costo y cancelación en los escenarios correspondientes. La recepción origen sigue preparada por API, y la reemisión delivered tras cancelar continúa bloqueada por el vínculo singular ReceiptLine→BillLine; falta resolver historia/match sin borrar trazabilidad y probar Bill sustituta/costo diferencial. |
| Venta y cobro | PosDashboard, Invoice/InvoiceLine, InvoiceReady, IncomingPayment, IncomingPaymentDebt, Payment y SessionPayment | Snapshot del ticket comercial, datos de sucursal/caja/operador y controles propios | En #50782639107 una venta de UI nativa creó el documento, cobró ARS 1.250 en efectivo y descontó una unidad de stock; la devolución UI reintegró ARS 1.250 y restituyó la unidad. Pagos mixtos, crédito/fiado y combinaciones de precio/impuestos todavía requieren aceptación ampliada. |
| Ticket comercial | InvoicePrint, Jasper y el contexto nativo de Invoice/Session/POS | RubrovaCustomerTicket: snapshot histórico, detalle, impresión/reimpresión, marca COPIA y auditoría; RubrovaRetailRoles: configuración de autoimpresión limitada por rol y alcance POS | Aceptado en smoke Linux #50782639107: PDF ORIGINAL HTTP 200/40.025 bytes y REPRINT HTTP 200/39.896 bytes, ambos con firma PDF; reimpresión marcada COPIA, auditoría registrada y sin efecto en ventas/pagos/stock. Sigue pendiente probar una impresora física de 80 mm, papel/corte y comportamiento ante desconexión. |
| Inventario y costo | Receipt, Shipment, Adjustment, Scrap, InvLedger, ResLedger, CostLedger, InventoryReport, InventoryValuation y CostLedgerReport | Guardas de presentación/conciliación y exportación de datos para reposición | En #1555 quedó aceptada la secuencia de UI compra → recepción Done → venta → devolución sobre el mismo artículo de prueba, con conciliación de stock y costo FIFO; el informe histórico de inventario también pasó su aceptación de corte temporal. Siguen faltando pruebas de margen de punta a punta, movimientos de reserva/disponibilidad para una jornada real, y cobertura completa de Adjustment/Scrap en el mismo recorrido. |
| Devolución y reintegro | PosDashboardReturn*, CreditNote, OutgoingPaymentDebt, Receipt y ledgers nativos | RubrovaRetailReturns y RubrovaRetailRefundLimits limitan cantidades por línea y reintegros acumulados por medio | En #50782639107 el operador abrió la devolución desde el POS, cargó el importe de efectivo en el keypad y confirmó; lectura independiente encontró un documento de devolución por ARS 1.250, reintegro de efectivo por ARS 1.250, cantidad -1 en venta/reversa y stock restituido 9→10. Falta extender aceptación a aprobación gerencial, límites acumulados bajo concurrencia y otros medios de pago. |
| Gastos y movimientos de efectivo | OutgoingPayment, IncomingPayment, Payment, PosDashboardCash y Session | RubrovaRetailCashExpenses separa gastos de transferencias; RubrovaRetailCashReconciliation conserva el conteo físico, diferencia, revisión y estado vigente | Aceptación nativa #50782639107: gasto ARS 300 y movimiento concurrente ARS 1 pagados; borrador sin impacto contable, egreso conciliado en ledger, sin espejo entrante; depósito ARS 5.000 y retiro ARS 2.000 con contrapartidas; dos arqueos (CONFIRMED y STALE) y arqueo final de cierre revisado por gerente. Reinicio conserva documentos y saldos. |
| Reportes e historial | SalesSummary, SalesLedgerReport, SessionPayment, InventoryReport, InventoryValuation y reportes de costos/pagos | Informe de gastos Retail, filtros por empresa/turno, auditoría y snapshots | Hay vistas y pruebas parciales. Falta el tablero Retail conciliado, la auditoría universal y la matriz de lectura por rol/alcance. |
| Continuidad y periféricos | Runtime local, persistencia nativa, configuración de POS y mecanismos de exportación/backup | Scripts de runtime/backup/restore, control de listeners y evidencia de instalación | Hay pruebas automatizadas de runtime y recuperación en escenarios aislados. Falta instalación limpia documentada y aceptación con lector e impresora físicos. |

Esta tabla describe qué reutilizar y qué falta probar; no convierte una función upstream en una función Rubrova aceptada sólo porque esté presente en el snapshot o en el grafo de dependencias.

### 3.2 Cómo está conectada la composición actual

La raíz `RubrovaCustom` declara MyCompany y las extensiones principales de Rubrova. El cierre transitivo incluye además:

- `RubrovaPOSLocalization` requiere `RubrovaRetailCashExpenses`, `RubrovaRetailCashReconciliation` y `RubrovaRetailRefundLimits`.
- `RubrovaRetailCashExpenses` usa `RubrovaRetailRoles`; el conteo de efectivo usa roles y `RubrovaAuditTrail`.
- `RubrovaRetailRefundLimits` extiende la ruta de `RubrovaRetailReturns`, que depende de `CreditNote` y `OutgoingPaymentDebt`.
- `RubrovaCustomerTicket` conserva el documento de venta nativo y agrega snapshots; `RubrovaRetailRoles` y los controles de caja reutilizan esa base junto con auditoría.

Por eso no hace falta crear otro POS ni un segundo circuito de caja, stock, venta o pago. La composición debe evolucionar mediante dependencias explícitas, contratos y pruebas sobre los mismos objetos de negocio.

### 3.3 Qué significa que una capacidad esté realmente conectada

Usaremos cinco niveles para evitar confundir presencia de código con disponibilidad:

| Nivel | Definición | Evidencia mínima |
|---|---|---|
| C0 — identificada | Se conoce la función upstream y sus límites. | Fuente exacta, versión y ficha de integración. |
| C1 — compuesta | Está dentro del cierre efectivo de módulos de Rubrova. | Grafo `REQUIRE`, lock y despliegue la incluyen. |
| C2 — integrada | El flujo Retail consume sus acciones, documentos, estados y ledgers nativos; las extensiones Rubrova usan puntos de extensión soportados. | Escenario funcional, contexto empresa/local/POS/turno y ausencia de segunda fuente de verdad. |
| C3 — validada | El flujo se ejecuta y concilia en runtime. | Prueba de UI más lectura independiente de documentos, importes, cantidades, permisos y ledgers; incluye errores, reversos y concurrencia aplicables. |
| C4 — operable | Un comercio puede configurarla y usarla con continuidad. | Instalación limpia, perfiles/roles, manual operativo, backup/restore y periféricos físicos cuando correspondan. |

La salida de Retail Core exige C4 para sus capacidades críticas. Una capacidad opcional puede permanecer fuera de la primera entrega, pero debe mostrarse deshabilitada o como no disponible; no se debe presentar como lista sólo porque alcance C1.

### 3.4 Reglas para integrar sin reinventar la rueda

1. **Un dueño por dato y ledger.** MyCompany conserva ventas, facturas, pagos, sesiones, stock físico, reservas y costos. Rubrova agrega controles o vistas, no copias editables.
2. **Integración nativa dentro del ERP.** Para módulos que comparten runtime y base, usar `REQUIRE`, `EXTEND FORM`, acciones, eventos, `WHEN`, `CONSTRAINT`, hooks y transacciones nativas. No añadir HTTP interno entre módulos de la misma aplicación.
3. **Adaptadores sólo en fronteras reales.** Hardware, ARCA, adquirentes, marketplaces y mensajería usan contratos/adaptadores separados cuando se aborden; no se simula que están conectados si no hay proveedor y conciliación real.
4. **Mismo contexto comercial.** Cada flujo crítico debe conservar empresa, sucursal, POS, turno, empleado, depósito/ubicación, moneda y documento de origen que le correspondan.
5. **Los perfiles componen; no duplican.** Kiosco, minimercado y autoservicio comparten Retail Core. Rotisería/panadería agregará producción y trazabilidad usando el mismo producto, stock, costos y caja; no se habilita por el mero hecho de que MyCompany tenga BOM o Manufacturing.
6. **No activar todo por disponibilidad.** El snapshot contiene muchos módulos. Se integra cada capacidad que el escenario Retail necesita; las demás permanecen fuera de la experiencia y de la composición de producto hasta tener propósito, permisos y aceptación.
7. **Pruebas por recorrido, no sólo por módulo.** Cada cambio transaccional debe probar un escenario de UI, su lectura independiente, permisos positivos y negativos, cancelación/reintento y persistencia. Un test estático o una fixture API no reemplaza la operación visible.

### 3.5 Ruta de conocimiento obligatoria antes de integrar o modificar

No se vuelve a investigar desde cero lo que ya está relevado. El punto de entrada obligatorio es el [directorio de integración por módulo](platform-audit/MYCOMPANY_6_2_MODULE_INTEGRATION_DIRECTORY.md) y su CLI:

```bash
node scripts/platform/module-integration-route.mjs --module Pos
node scripts/platform/module-integration-route.mjs --module Session
node scripts/platform/module-integration-route.mjs --module Receipt
node scripts/platform/module-integration-route.mjs --module PurchaseOrderBillReceipt
node scripts/platform/module-integration-route.mjs --module Invoice
node scripts/platform/module-integration-route.mjs --module CreditNote
node scripts/platform/module-integration-route.mjs --module InvLedger
node scripts/platform/module-integration-route.mjs --module ResLedger
node scripts/platform/module-integration-route.mjs --module CostLedger
node scripts/platform/module-integration-route.mjs --module RubrovaRetailCashReconciliation
node scripts/platform/module-integration-route.mjs --module RubrovaCustomerTicket
node scripts/platform/module-integration-route.mjs --module RubrovaRetailRoles
```

El CLI acepta también el nombre del archivo `.lsf`, la ruta exacta y `--json`. Consulta el catálogo generado desde los locks de MyCompany 6.2, lsFusion 6.2 y las extensiones de Rubrova. Para el módulo solicitado devuelve fuente y commit, namespace/dominio, estado dentro o fuera del cierre de `RubrovaCustom`, `REQUIRE` directos, consumidores directos, dependencias y consumidores transitivos con nivel, referencias no resueltas/ambiguas, declaraciones detectadas, pasaporte, dossier principal y lecturas cruzadas.

**Límite que no se debe ignorar:** `audit-lsf-source.mjs` y el router son analizadores estructurales. Detectan declaraciones LSF de nivel superior; las acciones sin palabra clave se reconocen por heurística y no se expanden las macros `META`. No determinan por sí solos la semántica del evento, precedencia de `ABSTRACT CASE`, transacción real, permiso efectivo, visibilidad del formulario ni resultado de runtime. El router lo declara expresamente y sus pruebas cubren ciclos, referencias ambiguas/no resueltas y recorridos directos/transitivos. Por eso cada cambio exige la lectura de la fuente real y del pasaporte/dossier, más las pruebas de runtime adecuadas.

### 3.6 Investigación y contratos upstream ya disponibles

Estas son las fuentes de verdad existentes que se deben reutilizar; no se debe reemplazar su análisis por resúmenes nuevos:

| Tema | Documento de investigación / contrato existente | Qué aporta al Retail |
|---|---|---|
| Composición y propiedad de módulos | [Directorio de integración](platform-audit/MYCOMPANY_6_2_MODULE_INTEGRATION_DIRECTORY.md), [composición](MODULE_COMPOSITION.md) y [arquitectura modular](DISTRIBUTED_MODULAR_ARCHITECTURE.md) | Root, dependencias, consumidores, ownership y frontera entre módulos internos y servicios externos. |
| Catálogo global de capacidades | [Mapa funcional MyCompany 6.2](platform-audit/MYCOMPANY_6_2_FUNCTIONAL_MAP.md) y [mapa de capacidades lsFusion 6.2](platform-audit/LSFUSION_6_2_CAPABILITY_MAP.md) | Inventario por dominio y semántica del lenguaje, formularios, eventos, transacciones, APIs, seguridad y despliegue. La puerta de relevamiento global sigue abierta. |
| Retail/POS | [Mapa Retail, POS, sesiones y devoluciones](platform-audit/MYCOMPANY_6_2_RETAIL_POS_SESSIONS_MAP.md) | Los 30 módulos LSF de POS, medios de pago, sesiones, devoluciones, controlador y dashboard; contratos nativos y brechas. |
| Compras y reposición | [Mapa de compras](platform-audit/MYCOMPANY_6_2_PURCHASE_REPLENISHMENT_MAP.md) y [pasaporte ReceiptLifecycle](platform-audit/modules/ReceiptLifecycle.md) | Pedido, confirmación, recepciones parciales, Ready/Done, reservas, put-away, costos, cancelación y relación con factura. |
| Factura y pago a proveedores | [Pasaporte SupplierBillLifecycle](platform-audit/modules/SupplierBillLifecycle.md) y [mapa de facturación/ledgers](platform-audit/MYCOMPANY_6_2_INVOICING_LEDGER_MAP.md) | Ordered vs. delivered, Bill/Receipt, Debt, OutgoingPayment, estados Ready/Done, imputación, saldo y riesgos de cancelación/reemisión. |
| Venta y precios | [Mapa de ventas, precios y ledger](platform-audit/MYCOMPANY_6_2_SALES_PRICING_LEDGER_MAP.md) | Pedido, listas, vigencia, descuentos, cálculo de precios, despacho, factura, ledger y APIs identificadas. |
| Inventario y costos | [Mapa de inventario y ledgers](platform-audit/MYCOMPANY_6_2_INVENTORY_LEDGER_MAP.md) y pasaportes de `InvLedger`, `ResLedger`, `CostLedger`, `Receipt` | Diferencia entre físico, reservas/esperados y costo; recepción, despacho, ajuste, Scrap, ubicaciones y valoración. |
| Datos maestros | [Relaciones de datos maestros](platform-audit/MYCOMPANY_6_2_MASTERDATA_RELATIONSHIPS_MAP.md) y pasaportes de `Product`, `Partner`, `Pos` | Producto/SKU, variantes, barcode, unidad/pack, empresa, empleado, socio, moneda y ubicación. |
| Pagos, impuestos y cuentas | [Mapa de facturación, deuda, pagos y cuentas](platform-audit/MYCOMPANY_6_2_INVOICING_LEDGER_MAP.md) | Invoice/Bill, Debt, Incoming/OutgoingPayment, Payment, moneda, cuentas e impuestos. Fiscalidad argentina requiere validación separada. |
| Caja y reportes | [Mapa de reportes Retail](platform-audit/MYCOMPANY_6_2_RETAIL_REPORTING_MAP.md), [ficha PosDashboardCash](platform-audit/modules/PosDashboardCash.md) y [ficha Session](platform-audit/modules/Session.md) | Ventas netas, pagos por medio, saldo de cuenta, depósitos/retiros, gastos, inventario y límites de rentabilidad. |
| Seguridad y separación de funciones | [Seguridad y auditoría](SECURITY_AND_AUDIT.md), [inventario de superficies Retail](RETAIL_SECURITY_SURFACE_INVENTORY.md) y ficha `RubrovaRetailRoles` | Identidad nativa, membresías, precedencia multirol, alcance empresa/sucursal/POS/turno y autorizaciones sensibles. |
| Extensiones propias | [Catálogo de autoría y procedencia](OWNERSHIP_AND_PRODUCT_CATALOG.md) más los pasaportes de gastos, conteo, ticket y roles | Responsabilidad exacta de Rubrova, dependencias y nivel de evidencia de cada extensión. |

**Cobertura real — sin exagerar:**

- El directorio contiene 86 rutas manuales. El catálogo automatizado del snapshot fijado contiene 861 declaraciones: 800 MyCompany, 49 lsFusion y 12 de Rubrova (raíz más extensiones). El artefacto de catálogo generado por CI sobre HEAD `a1f1fe1` confirma el cierre actual de `RubrovaCustom`: **724 módulos resueltos** — 688 MyCompany, 24 lsFusion y las 12 declaraciones Rubrova —, con cero dependencias no resueltas, nombres duplicados o archivos LSF sin encabezado. Quedan fuera del cierre 112 módulos MyCompany y 25 módulos lsFusion. Estos conteos describen composición, no aceptación funcional.
- La raíz upstream `Retail` tiene 21 `REQUIRE` directos y 193 dependencias transitivas en el catálogo. `PosDashboard` conecta POS, Session, Input, InvoiceReady, SessionInvoice y SalesDiscountInvoice; el pago y el efectivo se incorporan por `PosDashboardPayment` y `PosDashboardCash`; la devolución entra por `PosDashboardReturn` y `PosDashboardReturnPayment`. Esta última tiene una dependencia directa con `RubrovaRetailRefundLimits`, que impone los límites por medio de pago.
- `CashRegisterFiscal` está fuera del cierre activo de RubrovaCustom; su contrato abstracto de apertura/cierre fiscal no significa que haya un controlador fiscal configurado. La extensión de terminales de pago Rubrova tampoco acredita un adquirente bancario real.
- Las 86 rutas manuales no son 86 pasaportes completos: el directorio contabiliza 25 fichas upstream individuales y además dos pasaportes integrados de ciclos (`ReceiptLifecycle` y `SupplierBillLifecycle`).
- El dossier Retail declara lectura de las 30 fuentes LSF del dominio. Eso no significa que hardware, fiscalidad argentina, todos los permisos o cada excepción de caja estén aceptados en runtime.
- Compras (49 módulos), ventas (92), inventario (112), facturación (134), datos maestros (84) y utilidades (21) tienen mapas por dominio con distinta profundidad. Sus propios estados mantienen pendientes de lectura individual, permisos, excepciones o runtime/conciliación según el área.
- El relevamiento global de MyCompany/lsFusion sigue abierto. El objetivo de Retail no exige comprender ni activar los 861 módulos: exige conocer con suficiente profundidad cada módulo del cierre transaccional Retail y cada dependencia que ese flujo realmente consume, y no incorporar otros hasta justificarlo.

### 3.7 Contrato de trabajo por cambio

Antes de editar una fuente transaccional:

1. Ejecutar el CLI por cada `MODULE` afectado y por sus módulos upstream dueños del dato/ledger; guardar la ruta, el SHA de fuente y la salida pertinente como evidencia de investigación.
2. Leer el pasaporte individual o integrado existente. Si no existe y el cambio afecta estado, API, permiso, transacción, documento, ledger o evento, completar la plantilla [MODULE_INTEGRATION_PASSPORT_TEMPLATE](platform-audit/MODULE_INTEGRATION_PASSPORT_TEMPLATE.md) antes de dar por terminado el cambio.
3. Revisar `REQUIRE` y consumidores por separado de las relaciones de negocio. Un consumidor puede usar una propiedad sin aparecer como dependencia comercial obvia, y una relación entre documentos no implica un `REQUIRE` directo.
4. Seguir el dato desde la UI/acción hasta su documento y ledger propietario; documentar precondiciones, transiciones válidas, quién autoriza, efectos colaterales, cancelación/reversión, concurrencia y persistencia.
5. Reutilizar primero el punto de extensión nativo. Dentro del mismo ERP no introducir HTTP ni microservicios internos; mantener adaptadores externos sólo en las fronteras reales.
6. Verificar el comportamiento con prueba negativa/positiva en servidor y UI, lectura independiente de documentos/ledgers y persistencia tras reinicio. Las pruebas estáticas y el grafo no reemplazan esa aceptación.

### 3.8 Secuencia estratégica

1. **Cerrar Retail Core conectado:** configuración, catálogo/precios, POS, pagos, ticket, compras/recepción, inventario/costo, devolución, gastos/transferencias, conteo/cierre y reportes básicos.
2. **Completar seguridad y operación:** permisos por rol y alcance, autorizaciones independientes, auditoría consultable, instalación limpia, backup/restore y lector/impresora reales.
3. **Activar perfiles sobre el mismo núcleo:** supermercado; después rotisería/panadería con recetas, producción, consumo real, rendimiento, merma y costo.
4. **Añadir canales externos cuando el núcleo ya concilie:** fiado/mayorista/consignación, promociones/fidelización y luego WhatsApp/marketplaces/adquirentes/fiscalidad, cada uno con su contrato y gate.

La prioridad no es que todos los menús de MyCompany queden visibles. Es que una persona pueda completar la jornada comercial desde una única solución y que cada paso actualice el documento y el ledger correctos.

## 4. Qué debe contener la aceptación integrada

La aceptación no se divide solamente por módulo. Debe tener un escenario de jornada con identificadores y saldos que puedan seguirse de extremo a extremo.

### Escenario Retail base

- Preparar un local, una caja, una cuenta de efectivo, un turno y un pequeño catálogo con códigos de barras.
- Registrar una compra y recibir dos artículos; comprobar ubicación principal, sububicación si aplica, cantidad disponible y costo.
- Vender una unidad de un artículo; validar factura, detalle, pago, caja, sesión, ticket y disminución de stock.
- Reimprimir el ticket; comprobar que se marca COPIA y que no aparecen una nueva factura, un nuevo pago o un movimiento de stock.
- Devolver una parte de la venta; comprobar cupo restante, importe reintegrado por el medio original, stock reingresado y costo conciliado.
- Registrar un gasto operativo, un depósito y un retiro; comprobar que cada tipo de operación utiliza el documento nativo correcto.
- Contar denominaciones, documentar una diferencia y obtener revisión/confirmación de un gerente distinto del cajero.
- Intentar cerrar sin conteo y con conteo obsoleto; ambos deben ser rechazados. Confirmar el conteo final vigente y cerrar por la acción nativa.
- Consultar el resumen del turno y comparar venta neta, devoluciones, pagos, gastos, transferencias, saldo teórico y efectivo contado.
- Reiniciar y verificar persistencia sin documentos duplicados ni cambios en snapshots.

### Criterios invariantes

- MyCompany conserva la autoridad de `Invoice`, `Bill/CreditNote`, `IncomingPayment`, `OutgoingPayment`, `Payment`, `Session`, `Adjustment`, `Receipt`, `Shipment`, `Scrap`, `InvLedger` y `CostLedger`.
- Rubrova no crea un segundo POS, segundo ledger de caja ni segundo ledger de stock.
- Una impresión, consulta o reimpresión no modifica facturas, cobros, stock ni saldos.
- Una devolución no puede superar cantidades vendidas ni el importe cobrado por cada medio. Una anulación de documento no debe liberar cupos si el movimiento de dinero no fue revertido también.
- Una cantidad de denominación vacía (`NULL`) significa “no contada”; `0` significa “contada y sin unidades”.
- Ninguna diferencia de arqueo se transforma automáticamente en ingreso/gasto para forzar la conciliación.
- Las acciones sensibles registran actor, motivo y contexto; la autorización se valida en servidor, no sólo ocultando botones.
- Los números y resultados de CI con datos sintéticos no se presentan como aceptación de un comercio real.

## 5. Alcance por perfil comercial

### Retail Core — primera salida

Kiosco, minimercado y autoservicio: catálogo, precios, códigos de barras, POS, cobros, ticket comercial, compras/recepciones, stock, devolución/reintegro, gastos y caja, arqueo, reportes básicos, permisos y backup/restore.

### Perfil Rotisería / panadería — siguiente gate sectorial

Sobre el mismo núcleo: recetas/BOM, producción por tanda, consumo de ingredientes, rendimiento, porciones, lotes/fechas, merma, cortesías, transferencias a mostrador y costo real de lo elaborado. No se habilita como “listo” sólo por disponer de BOM/Manufacturing nativo: requiere su flujo Rubrova y conciliación de ingredientes/costo.

### Capacidades comerciales posteriores

Fiado/cuenta corriente con autorización y precio vigente al momento del cobro, mayoristas, consignación y promociones. Deben integrarse sobre cliente, precios, pagos y stock nativos, con pasaportes y aceptación propios. No se deben mezclar con la primera aceptación básica del checkout.

## 6. Fuera de la primera salida

No bloquear el Retail Core por funcionalidades que necesitan proveedores o marcos separados: emisión fiscal/ARCA, adquirentes bancarios homologados, marketplaces, WhatsApp, operación offline multi-caja y terminales inteligentes. Deben quedar explícitamente deshabilitadas o marcadas como no disponibles hasta contar con integración y pruebas propias.

## 7. Condiciones de liberación

Rubrova Retail no se declara utilizable para un comercio hasta que:

- Los gates G0–G8 tengan evidencia aceptada en un mismo SHA o en una cadena de cambios claramente compatible.
- El smoke integrado pase en runtime nativo Linux sin depender de Internet/Docker para ejecutar la aceptación principal.
- Los flujos críticos tengan al menos una lectura independiente que concilie documentos, pagos, cantidades, ledgers y estados.
- La matriz de permisos de cajero, vendedor, encargado, gerente y propietario esté definida y probada en servidor para las acciones sensibles.
- Se prueben en una instalación limpia un lector de códigos de barras y una impresora térmica de 80 mm; la emisión fiscal queda fuera del ticket interno.
- Existan instrucciones de instalación, configuración, apertura/cierre, respaldo y recuperación que pueda seguir un comercio sin intervenir código.

**Decisión vigente:** seguimos en ingeniería. Las pruebas existentes validan piezas importantes, pero todavía no demuestran una jornada completa de Retail con hardware y operación real. La prioridad es cerrar los gates G1–G6 y encadenarlos, luego G7–G8; no sumar módulos periféricos antes de completar ese recorrido.


## Evidencia integrada más reciente — Linux nativo #50782639107 (21 de diciembre de 2026)

El workflow [#50782639107](https://github.com/JavierGrecco/Rubrova/actions/runs/50782639107), SHA `97276545f261addb8bde3cbcce111b530959bce3`, completó prevalidación, validación Windows, compilación lsFusion 6.2/GWT/MyCompany 6.2, smoke Linux nativo sin Docker y diagnóstico Docker/Linux. El runtime nativo se ejecutó sin salida a Internet; los marcadores finales fueron `RUBROVA_NATIVE_RESTART_PERSISTENCE=passed` y `RUBROVA_NATIVE_SMOKE=passed`.

El recorrido visible incluyó apertura de turno, venta y cobro, devolución con reintegro de efectivo, impresión/reimpresión PDF, gasto, consultas del informe de gastos, depósito/retiro, control de arqueo, rechazo del cierre prematuro y cierre definitivo del turno. Las pruebas posteriores al reinicio reconciliaron gastos, transferencias, arqueo confirmado, arqueo STALE y revocaciones de alcance.

**Límite de la aceptación (actualizado por #1555):** la limitación histórica de #50782639107 sobre compra/recepción preparadas por fixture quedó superada para el ciclo comercial principal. En #1555 el operador creó y confirmó la `PurchaseOrder` desde `Compras → Órdenes de compra`, y completó la `Receipt` nativa con `Fill done` y `Mark as Done` desde la interfaz; la lectura independiente confirmó 10 unidades, costo ARS 4.000, pendiente 0 y stock 0→10. Los datos maestros iniciales (proveedor, producto, depósito y configuración base) siguen siendo fixtures sintéticas; esto no equivale al onboarding limpio G0. Put-away, cancelaciones, recepción parcial y facturación/reemisión conservan sus escenarios y brechas específicas. No se debe describir la compra principal como “sólo fixture”, ni declarar cerrado el alta inicial del comercio.

La corrida acepta un recorrido sintético integrado en runtime; no convierte todavía el producto en C4 operable. Siguen pendientes instalación limpia guiada, configuración inicial sin fixtures CI, impresora/lector físicos, resolución segura de reemisión de factura delivered y una jornada de compras íntegramente conducida por interfaz.

## Evidencia de runtime y watchdog — 26 de diciembre de 2026 (HEAD `836c045`)

El workflow [`51964921371`](https://github.com/JavierGrecco/Rubrova/actions/runs/51964921371) terminó en `success` sobre `836c04512be795f2a338d676c852d58197fab7ff`. Pasaron la prevalidación, validación Windows, compilación de lsFusion 6.2 + cliente GWT + MyCompany 6.2, smoke nativo Linux x86_64 sin Docker y diagnóstico POS Docker/Linux. La validación documental y el planificador de reposición también terminaron correctamente en los workflows asociados a ese SHA.

El bloqueo de ejecuciones largas quedó cubierto por `scripts/platform/run_with_process_tree_timeout.py`: límite interno de 1.080 s, gracia de terminación de 20 s y heartbeat cada 30 s. La prueba unitaria detecta hijos lanzados en sesiones separadas y comprueba que el timeout termine tanto al proceso raíz como a sus descendientes; el log devolvió `PROCESS_TREE_TIMEOUT_TESTS=passed`. En el smoke de esta revisión el watchdog terminó normalmente en **699 s**, con `exit_code=0`; no agotó el límite ni dejó el job esperando un proceso separado.

| Fase del smoke nativo | Resultado |
|---|---|
| Aceptación POS / caja | `RUBROVA_NATIVE_POS_ACCEPTANCE=passed`; watchdog UI completado en 288 s. |
| Persistencia tras reinicio | `RUBROVA_NATIVE_RESTART_PERSISTENCE=passed`; watchdog UI completado en 25 s. |
| Demo local aislada | `RUBROVA_NATIVE_DEMO_ACCEPTANCE=passed`; watchdog UI completado en 17 s. |
| Resultado del runtime | `RUBROVA_NATIVE_SMOKE=passed`; ejecución total del supervisor 699 s. |
| Conectividad | Egress externo bloqueado para el smoke nativo. |
| Evidencia | [Artefacto del smoke nativo #836c045](https://github.com/JavierGrecco/Rubrova/actions/runs/51964921371/artifacts/17920385048); [artefacto de capturas Docker/Linux](https://github.com/JavierGrecco/Rubrova/actions/runs/51964921371/artifacts/17919462030). |

### Diagnóstico SQL comparado con #1555

El resumen del runtime #836c045 encontró 65 `SQLTimeoutException`, 8 `UPDATE_CONFLICT`, 3 conflictos de serialización, 50 sentencias canceladas, 4 mensajes de base ya existente y 2 referencias a `dumb` inexistentes. Los 65 timeouts se clasificaron sin solapamiento:

| Categoría | #1555 | #836c045 |
|---|---:|---:|
| Pagos salientes | 27 | 5 |
| Búsqueda de iconos | 10 | 11 |
| Inventario / costos | 12 | 10 |
| Reflexión / metadatos | 9 | 14 |
| Autenticación / sesión / seguridad | 18 | 19 |
| Facturación restante | 1 | 2 |
| Otros | 2 | 4 |
| **Total** | **79** | **65** |

Los cinco timeouts de pagos salientes de #836c045 quedaron atribuidos al contexto de fixtures CI; no hubo pagos salientes sin atribución. Esto es una clasificación del log, no una prueba de que todas las consultas sean inocuas. Se mantienen abiertas la investigación de las firmas de reflexión/metadatos y seguridad, y la revisión de conflictos de actualización/serialización. No se eleva el timeout global ni se descartan conflictos por el solo hecho de que el smoke haya terminado en `success`.

La comparación entre el SHA de aceptación de compra #1555 (`af770bb`) y HEAD `836c045` muestra que los cambios posteriores se limitaron a documentación, workflow, watchdog y pruebas/diagnósticos; no cambiaron las fuentes LSF propias ni los fixtures del ciclo comercial. Por lo tanto, la prueba de compra/recepción conducida por UI de #1555 y esta nueva aceptación de runtime son evidencias compatibles, aunque fueron ejecuciones distintas y no deben presentarse como una única corrida.

**Estado de salida:** Rubrova sigue en ingeniería. Esta evidencia cierra el problema de espera del smoke y refuerza la aceptación del runtime; no cierra instalación limpia/onboarding, matriz completa de permisos, todas las variantes de pago/precio, reemisión segura de factura, put-away/cancelaciones, hardware físico ni aceptación C4 de una jornada real.
