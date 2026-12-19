# Rubrova Retail — criterio de salida punta a punta

**Actualizado:** 19 de diciembre de 2026  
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
| G1 — turno y fondo | Abrir/cerrar sesión nativa, fondo inicial conciliado y bloqueo por operaciones pendientes | Apertura y cierre nativos de MyCompany reutilizados. Gastos borrador ya bloquean cierre en RCE-01; el nuevo gate de conteo vigente se está validando en la rama actual. |
| G2 — venta y cobro | Venta desde la UI POS, efectivo y medios mixtos, precio/impuesto/descuento, factura y pagos conciliados | Hay smoke de venta/cobro e inventario con fixtures sintéticos. Debe ampliarse la cobertura de pagos mixtos y precios/impuestos de la experiencia Retail que se entregará. |
| G3 — ticket comercial | Snapshot inmutable al confirmar; imprimir y reimprimir desde Ventas del turno; copia auditada; ningún efecto sobre venta, pagos o stock | El snapshot se captura y concilia en smoke. Se agregó ahora la prueba UI de impresión/reimpresión y su auditoría; pendiente de build/smoke en el HEAD actual. La impresora térmica física requiere aceptación en equipo real. |
| G4 — inventario y compras | Orden/recepción, put-away, existencias, costos, ventas que descuentan stock, devoluciones que reingresan cantidades, ajustes y mermas | Existen pruebas específicas de ReceiptDone, put-away, costo, stock, Adjustment y Scrap, además de conciliación de venta. Falta un único escenario UI continuo desde compra hasta venta/devolución y margen. |
| G5 — devoluciones y reintegros | Devolución parcial contra factura original, cupos acumulados por renglón y medio, autorización independiente, movimientos y stock conciliados | Límites y concurrencia tienen pruebas; el smoke recorre devolución nativa y reintegros. La autorización gerencial integral y la aceptación E2E completa de todos los casos siguen pendientes. |
| G6 — caja y cierre | Gastos, depósitos/retiros, conteo completo, revisión por otra identidad, detección STALE, cierre nativo y ledger sin ajustes implícitos | Gastos y transferencias tienen escenarios. El conteo base tiene aceptación sintética previa; el nuevo gate obligatorio y los casos NULL/cero/sin conteo/STALE están en validación. |
| G7 — control y reportes | Historial por usuario/turno, consulta autorizada de ventas/caja/gastos/stock, conciliación de totales y alertas operativas | Hay módulos y reportes parciales. No hay todavía auditoría universal ni matriz general de mínimo privilegio aceptada. |
| G8 — continuidad | Reinicio, backup/restore, instalación documentada y operación con lector de barras/impresora real | Hay pruebas de persistencia y backup/restore en escenarios. Falta una instalación limpia y validación física de periféricos en un entorno representativo. |

## 3. Mapa de reutilización e integración del Retail Core

La primera versión debe usar MyCompany/lsFusion como núcleo transaccional integrado. Rubrova agrega las reglas, controles y experiencia que faltan para el comercio minorista; no reemplaza los documentos ni crea ledgers paralelos.

### 3.1 Capacidades y propietarios

| Capacidad Retail | Base MyCompany/lsFusion que se reutiliza | Integración propia de Rubrova | Situación y brecha |
|---|---|---|---|
| Empresa, empleados, socios y catálogo | MasterData, Company, Employee, Partner, Product, SKU, unidades y relaciones comerciales | Roles y alcances comerciales, sucursal Retail y auditoría de cambios de acceso | Base compuesta. Falta aceptar la configuración inicial completa, asignaciones y matriz integral de permisos. |
| Precios, descuentos y checkout | Sales, SalesPricelist, SalesPriceType, Retail POS, búsqueda, teclado/atajos y descuentos nativos | Localización POS y futuras reglas promocionales propias | La venta básica existe y tiene smoke; falta cerrar combinaciones de precios, impuestos, descuentos, pagos mixtos y experiencia limpia de alta. |
| Caja y turno | Pos, PosPaymentMethod, Session, SessionInvoice, SessionPayment y hooks de apertura/cierre | Contexto local/caja/turno, roles, controles de cierre y trazabilidad | Apertura y venta se recorren. El cierre debe aceptar en runtime el conteo completo, vigente y revisado antes de cerrar. |
| Compras y recepción | PurchaseOrder, PurchaseOrderReceipt, Receipt y ciclo ReceiptReady/Done/Inv/Res/Cost/PutAway | Escenarios y reglas de aceptación del comercio; conexión con los reportes Retail | Hay pruebas de documentos, parciales, put-away y costos. Falta el recorrido de UI continuo proveedor→recepción→stock→venta. |
| Factura de proveedor y pagos | Bill, BillReceipt, Debt, OutgoingPayment y Payment, agrupados en SupplierBillLifecycle | Reglas de conexión con recepción, egresos y costos; controles y auditoría cuando corresponda | La ruta nativa está investigada y compuesta. La aceptación debe comprobar que la factura no duplica la recepción ni registra dos veces un costo. |
| Venta y cobro | PosDashboard, Invoice/InvoiceLine, InvoiceReady, IncomingPayment, IncomingPaymentDebt, Payment y SessionPayment | Snapshot del ticket comercial, datos de sucursal/caja/operador y controles propios | La venta de CI concilia documento, pago y stock. Los pagos mixtos y todos los escenarios de precio/impuesto requieren ampliar aceptación. |
| Ticket comercial | InvoicePrint, Jasper y el contexto nativo de Invoice/Session/POS | RubrovaCustomerTicket: snapshot histórico, detalle, impresión/reimpresión, marca COPIA y auditoría | Snapshot implementado. La impresión/reimpresión UI todavía requiere un smoke completo aprobado y validación física de la impresora de 80 mm. |
| Inventario y costo | Receipt, Shipment, Adjustment, Scrap, InvLedger, ResLedger, CostLedger, InventoryReport, InventoryValuation y CostLedgerReport | Guardas de presentación/conciliación y exportación de datos para reposición | Hay escenarios de inventario y costos aceptados por partes. Falta cerrar una jornada desde compra hasta venta, devolución y margen sin mezclar stock físico, reservado y disponible. |
| Devolución y reintegro | PosDashboardReturn*, CreditNote, OutgoingPaymentDebt, Receipt y ledgers nativos | RubrovaRetailReturns y RubrovaRetailRefundLimits limitan cantidades por línea y reintegros acumulados por medio | El flujo UI de devolución y reintegro se ha ejecutado y conciliado en escenarios sintéticos; límites y concurrencia tienen pruebas. Falta aprobación independiente gerencial antes de confirmar el reintegro y aceptación ampliada. |
| Gastos y movimientos de efectivo | OutgoingPayment, IncomingPayment, Payment, PosDashboardCash y Session | RubrovaRetailCashExpenses separa gastos de transferencias; RubrovaRetailCashReconciliation conserva el conteo físico, diferencia, revisión y estado vigente | Gastos y transferencias tienen aceptación acotada; el conteo tiene escenarios previos. El smoke actual debe superar ambos bloqueos secuenciales de cierre y completar el pago del gasto antes de aceptar el circuito total. |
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

### 3.5 Secuencia estratégica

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
