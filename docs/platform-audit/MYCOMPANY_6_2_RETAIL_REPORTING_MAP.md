# MyCompany 6.2 — mapa de reportes y métricas Retail

**Fuente fijada:** MyCompany 6.2 · `d21ca6978717b98b6300d90267f9767db7414008`  
**Composición:** los módulos `Sales` e `Inventory` forman parte de la composición base revisada. `RubrovaRetailCashExpenses` es una extensión propia incluida en el cierre actual.  
**Estado:** InventoryReport y las secuencias documentadas de CostLedger cuentan con aceptación acotada en Linux/Docker (#862). #864 midió una venta Retail FIFO; #872 aceptó en Linux nativo una devolución UI con reintegro, reingreso de stock y reversión del costo físico después de reiniciar PostgreSQL. El fallback sin despacho y otros métodos/variantes siguen abiertos; este mapa no certifica rentabilidad integral.

## 1. Decisión de diseño

Rubrova debe reutilizar los informes nativos y agregar una capa de gestión de solo lectura. Las autoridades siguen siendo los documentos y ledgers de MyCompany:

- venta y devolución: `SalesLedger`;
- cobro y pago aplicado a documentos: `IncomingPayment`, `OutgoingPayment`, deuda y `SessionPayment`;
- movimientos de caja/banco: `Payment`;
- gastos propios del POS: `OutgoingPayment` con tipo `rubrova-cash`;
- existencia física: `InvLedger`;
- reservas y disponible: `ResLedger`;
- costo y valuación: `CostLedger`.

No se crea una segunda venta, un segundo libro de caja, una tabla editable de inventario ni un ledger paralelo de gastos. Los informes son consultas de lectura; cualquier corrección permanece en el documento nativo y en su flujo autorizado.

## 2. Ventas y devoluciones: un ledger comercial, no dos conteos aislados

### Fuentes revisadas

| Fuente | Responsabilidad demostrada |
|---|---|
| `sales/ledgers/SalesLedger.lsf` | Base común con fecha, número, artículo, cliente, ubicación, cantidad, precio, costo, base imponible, impuestos e importe |
| `sales/invoicing/invoices/ledgers/SalesLedgerInvoice.lsf` | Agrega líneas de facturas activas al ledger |
| `sales/invoicing/bills/ledgers/SalesLedgerBill.lsf` | Agrega notas de crédito activas como movimientos negativos |
| `sales/reports/SalesSummary.lsf` | Resumen semanal, por cliente, ubicación y categoría |
| `sales/reports/SalesLedgerReport.lsf` | Detalle de ledger con cantidad, costo, margen calculado, base, impuesto e importe |
| `sales/reports/SalesLedgerAccountReport.lsf` | Desglose adicional por cuenta comercial |

`InvoiceSalesLedger` sólo agrega líneas de facturas activas. `BillSalesLedger` se crea para notas de crédito activas y asigna signo negativo a cantidad, base sin impuestos, impuestos e importe. La suma del ledger permite observar ventas y devoluciones sin duplicar ventas ni tratar cada nota como una nueva venta positiva.

### Métricas que sí se pueden presentar

| Indicador | Fuente/lectura | Etiqueta recomendada |
|---|---|---|
| Importe documental total | `SalesLedger.amount`; factura positiva y nota de crédito negativa | **Ventas y devoluciones (importe con impuestos)** |
| Base sin impuestos | `SalesLedger.untaxedAmount` con los mismos signos | **Base comercial sin impuestos** |
| Impuestos | `SalesLedger.taxAmount` | **Impuestos documentados** |
| Cantidad | `SalesLedger.quantity` | **Unidades netas registradas** sólo después de validar UOM, variantes y devoluciones |
| Evolución y distribución | `SalesSummary` / `SalesLedgerReport` | Semana, cliente, ubicación, categoría y detalle |

El importe de factura no es por sí solo el cobro recibido. El cobro puede ser parcial, mixto o imputado a otra deuda. Las notas de crédito afectan al ledger comercial y también deben conciliarse con reintegros y reingreso de mercadería.

### Precaución sobre el gráfico «Income»

`SalesSummary` muestra `markupAmount` en gráficos titulados `Income`. En `SalesLedger`, el cálculo base de `markupAmount` es `untaxedAmount - costAmount`; el porcentaje `markup` se calcula como `100 * markupAmount / costAmount`, es decir, sobre costo. No equivale automáticamente a margen porcentual sobre ventas, utilidad neta ni resultado operativo.

Hasta aceptar la procedencia del costo y la definición económica, Rubrova debe mostrarlo como **margen calculado por SalesLedger**, con la advertencia de cobertura, no como ganancia neta.

## 3. Cobros por medio de pago y saldo de caja

`SessionPayment` calcula lo pagado por medio de pago en un turno como:

`paidInvoice(Session, PaymentMethod) - paidBill(Session, PaymentMethod)`

Esto describe importes imputados a facturas/notas de crédito dentro del turno. No es un resumen de todos los movimientos de caja y no incluye automáticamente gastos operativos ni transferencias internas de depósito/retiro.

`Payment.balance(Account)` suma movimientos firmados activos en cada cuenta. Por tanto, hay que presentar por separado:

1. **Ventas y devoluciones:** ledger comercial.
2. **Cobros y reintegros aplicados:** pagos por medio de pago y documentos.
3. **Efectivo esperado:** saldo de la cuenta de efectivo, que incluye cobros, reintegros, depósitos, retiros y gastos pagados.
4. **Transferencias internas:** pares de pagos espejo entre caja POS y cuenta central. Cambian la distribución del efectivo, no el gasto ni el resultado económico.

No sumar una transferencia como gasto ni volver a descontar el vuelto si `IncomingPayment` ya registra el efectivo neto que permanece en caja.

## 4. Gastos operativos del POS

La extensión `RubrovaRetailCashExpenses.lsf` ya reutiliza `OutgoingPayment`, `Retail.session(OutgoingPayment)` y `AnalyticAccount`. Su informe `rubrovaRetailCashExpenseReport` tiene tres vistas:

- evolución semanal;
- importe por categoría analítica;
- detalle de sólo lectura con fecha, número, turno, caja, categoría, descripción, estado e importe.

Las tres vistas filtran el tipo `rubrova-cash`, pagos `Done` y documentos no cancelados. Los borradores no forman parte de los totales; las transferencias de `PosDashboardCash` tampoco, porque usan tipos internos distintos.

**Aceptación observada:** en #795, Linux x86_64 y macOS ARM64 completaron el circuito UI `RCE/000001` por ARS 300, el informe Categorías/Detalle, el cierre y la persistencia tras reinicio. Esta evidencia acepta ese escenario sintético; no demuestra prorrateo de gastos compartidos, impuestos, comisiones de tarjeta ni resultado operativo completo.

## 5. Inventario físico y valoración: dos vistas distintas

| Informe nativo | Ledger | Qué muestra |
|---|---|---|
| `InventoryReport` | `InvLedger` + `ResLedger` | On hand, esperado, reservado, disponible, movimientos físicos y reservas |
| `InventoryValuation` | `CostLedger` | Cantidad valorizada, costo unitario, importe de costo, último costo y detalle de entradas/salidas |
| `CostLedgerReport` | `CostLedger` | Movimientos de entrada/salida de costo con cantidad e importe firmado |

El stock físico no debe calcularse a partir de costo; el disponible no equivale al stock físico; y la valuación no prueba por sí misma que el producto pueda venderse. Los informes deben conservar ubicación, producto, UOM y fecha de corte.

**Límite y protección del corte histórico:** `InventoryReport` calcula `onHandA(l,p,dt)` para la existencia física al corte y filtra los detalles de `InvLedger`/`ResLedger` por fecha; en cambio, `expected`, `reserved` y `available` son agregados actuales de ResLedger, sin parámetro temporal. Rubrova aplica un guard al informe nativo: oculta esos tres agregados tanto en la grilla como en el pivot cuando `dt` está informado, y hace neutrales (`TRUE`) las opciones de filtro Expected/Reserved/Available durante ese corte. Al quitar la fecha, las métricas y filtros vuelven a funcionar normalmente. Se conserva `onHandA` y el detalle de movimientos. Esta protección evita mezclar cifras actuales con una existencia pasada; **no reconstruye** reservas históricas ni permite llamar “disponible al corte” a un valor que aún no existe.

### Verificación en interfaz del guard histórico

El smoke nativo de interfaz abre `Informe de inventario` y lee los encabezados reales de `GRID(lp)` (no busca nodos `PROPERTY(...)`, que no representan columnas de la grilla). Comprueba que Expected/Reserved/Available aparezcan sin fecha, establece un corte pasado y exige que los tres encabezados desaparezcan. En la pestaña Pivot cambia la presentación a `Table` y valida el mismo estado en el componente visible del objeto `rlp`. Luego elimina el corte y comprueba que las métricas vuelvan en el pivot y en la grilla principal. Se usa el selector de fecha nativo de lsFusion o el control HTML `datetime-local`; el test no modifica ledgers ni fuerza valores mediante API. La comprobación visual se limita a la presencia/ausencia de los tres agregados; `onHandA` se conserva por el patch de fuente y sus pruebas estáticas, pero no se declara validado visualmente en este smoke.

Esta prueba valida la presentación condicional de REP-130. No demuestra todavía la selección de filas históricas de `ResLedger` para reservas a ambos lados de la fecha; esa conciliación sigue siendo un criterio funcional separado antes de cerrar R2.

### Corrección controlada del filtro histórico de reservas

La versión fijada de MyCompany 6.2 (`d21ca6978717b98b6300d90267f9767db7414008`) contiene una referencia cruzada en `InventoryReport.lsf`: el bloque de `rl = ResLedger` filtra usando `dateTime(il)`, aunque `il` es el objeto del ledger físico. La condición correcta para el detalle de reservas es `dateTime(rl) <= dt OR NOT dt`, usando la fecha del propio movimiento reservado. Para que las reservas pendientes tengan fecha, el backport normaliza además `ReceiptResLedger` y `ShipmentResLedger` a `scheduledDateTime`: `executionDateTime` sólo se completa cuando el documento pasa a Done. La fecha programada es la que corresponde a un esperado o compromiso aún no ejecutado.

Rubrova incorpora esta corrección como backport acotado en `scripts/platform/apply-rubrova-source-patches.py`; no modifica el snapshot upstream ni crea otro informe. La aplicación se ejecuta antes de compilar y falla cerrada ante una fuente distinta, incompleta o ambigua. Las pruebas del patcher cubren fuente limpia, idempotencia, estado parcial y drift.

**Límite de evidencia:** la corrección del filtro y la protección de agregados se verifican en el patcher y en los tests estáticos. La selección de fecha histórica en la pantalla nativa todavía requiere aceptación runtime con reservas anteriores y posteriores al corte, comprobando que desaparezcan las métricas actuales y se mantengan `onHandA` y los detalles correctos; no se declara aceptada sólo por compilar.

## 6. Procedencia del costo de ventas: bloqueo antes de publicar rentabilidad

La fuente presenta dos rutas que deben conciliarse:

1. `SalesLedger.costAmount` tiene un cálculo base de cantidad por costo planificado del artículo a la fecha (`ItemCost`).
2. `InvoiceShipmentInitial` asigna un tipo de despacho y activa `autoCreateShipment` para el tipo de factura `retail`.
3. `InvoiceShipment.newShipment` crea un despacho inmediato cuando no es planificado, marca el despacho y las líneas como Done, y enlaza cada `ShipmentLine` con su `InvoiceLine`.
4. `SalesLedgerInvoiceShipment` extiende el costo de la línea comercial usando los `OutCostLedger` de las líneas de despacho asociadas.
5. `ShipmentCost` crea `OutCostLedger` para líneas Done y despachos activos cuando la `CostLocation` del origen difiere de la `CostLocation` del destino. La extensión compara además la ubicación/cuenta de costo; no basta con que el documento de venta esté Done.

La aceptación del costo de una venta debe guardar y conciliar la cadena completa:

`InvoiceLine → ShipmentLine → Shipment → OutCostLedger → CostLedger`

Como mínimo registrar en la evidencia: invoice y línea, shipment y estado, línea Done y cantidad, origen/destino, ambos `CostLocation`, producto, método de valuación, importe de `OutCostLedger` y `costAmount` que llega al `SalesLedger`. También hay que demostrar que el costo planificado base y el costo de despacho no se suman ni se sustituyen incorrectamente.

### Fallback sin `OutCostLedger`: inferencia de fuente, runtime pendiente

El código permite formular una expectativa concreta, pero todavía no aceptarla como comportamiento probado:

1. `SalesLedger.lsf` declara `costAmount(SalesLedger)` como `ABSTRACT VALUE` y aporta una implementación base `quantity(l) * cost(item(l), date(l))` (costo planificado `ItemCost`).
2. `SalesLedgerInvoiceShipment.lsf` aporta una implementación más específica para `InvoiceSalesLedger`: `GROUP SUM amount(outCostLedger(ShipmentLine sl)) IF invoiceLine(sl) = line(l)`.
3. En lsFusion 6.x, `VALUE` selecciona implementaciones cuyo resultado no es `NULL`, con precedencia `OVERRIDE`; `GROUP SUM` parte de `NULL`. Si no hay `ShipmentLine` asociadas con `OutCostLedger`, el agregado no tiene filas y queda `NULL`; por contrato, la implementación específica no aporta valor y se espera que se use la implementación base por `ItemCost`.
4. `InvoiceShipmentInitial.lsf` asigna `shipmentType('shipment')` tanto a `invoice` como a `retail`, pero sólo activa `autoCreateShipment` para `retail`. El tipo `invoice` puede crear el despacho manualmente desde la acción `Create Shipment`; no lo crea automáticamente por esa configuración.
5. Aunque exista `ShipmentLine`, `ShipmentCost.lsf` sólo genera `ShipmentOutCostLedger` para líneas Done y despachos activos cuya `CostLocation` de origen sea distinta de la de destino. Si no se cumple esa condición, la extensión de costo no encuentra un ledger asociado y la expectativa de fuente vuelve a ser `ItemCost`.

**Conclusión provisional:** cuando no existe `OutCostLedger` asociado, la expectativa derivada del código es costo planificado por `ItemCost`, no costo cero. Es una inferencia de las fuentes y de las reglas del lenguaje, no un resultado de runtime. La aceptación de #864/#872 sólo cubre el camino Retail FIFO con costo físico de despacho presente.

**Matriz runtime obligatoria antes de publicar el fallback:**

- `InvoiceType='invoice'`, sin despacho manual, `ItemCost` conocido y sin `OutCostLedger`: comprobar `SalesLedger.costAmount` antes y después del reinicio.
- `InvoiceType='retail'` con despacho Done, pero origen/destino en la misma `CostLocation`: confirmar que no se genera `ShipmentOutCostLedger` y observar qué implementación queda seleccionada.
- Repetir con `CostLocation` distintas y costo FIFO físico presente: conservar el control aceptado de #864/#872.
- Añadir caso sin costo planificado disponible: el reporte debe conservar la ausencia de costo, no convertirla silenciosamente en cero ni presentar margen realizado.

Referencias del lenguaje fijado en 6.x: [ABSTRACT operator](https://docs.lsfusion.org/v6/ABSTRACT_operator/) y [Set operations](https://docs.lsfusion.org/v6/Set_operations/). Fuentes MyCompany: `SalesLedger.lsf`, `SalesLedgerInvoiceShipment.lsf`, `InvoiceShipmentInitial.lsf`, `InvoiceShipment.lsf` y `ShipmentCost.lsf`.

### Riesgos pendientes: faltantes, recálculos y procedencia de COGS

En `CostLedger.lsf`, las dos ramas de asignación FIFO tienen comentada la condición temporal `dateTime(InCostLedger) <= dateTime(OutCostLedger)`. Los escenarios #860/#861/#862 muestran el comportamiento de dos secuencias controladas, no cubren todos los órdenes de registro ni el recálculo retroactivo. Es un riesgo de fuente y cobertura que permanece abierto, no una autorización para cambiar el algoritmo sin una matriz adicional.

La reproducción diagnóstica de faltante histórico sí fue ejecutada en #860: con una entrada antigua de 5 unidades a $100, salida de 10 y entrada posterior de 10 a $200, el motor asignó 5 unidades de cada capa e importe $1.500, con saldo histórico -5 y actual +5. La limpieza dejó los ledgers sin residuos. El escenario muestra cómo MyCompany cubre un faltante con una entrada posterior, pero no define automáticamente la política contable deseada.

REP-143 quedó aceptado en #861 y repetido en #862: con stock histórico positivo, la salida de 5 unidades consumió 5 antiguas y 0 posteriores, por ARS 500. #862 también aceptó la secuencia AVCO y su limpieza (salida ARS 750, stock final 25, costo neto ARS 5.250). #864 agregó una conciliación acotada de venta FIFO con SalesLedger, descrita debajo. El diagnóstico de faltante FIFO sigue separado y no decide la política contable ante stock histórico negativo. Faltan `standardPrice`, recálculos desde distintas fechas, movimientos retroactivos, fallback de ventas sin despacho, devoluciones y cruce completo con InventoryValuation. No publicar GMROI ni ganancia bruta realizada como métricas aceptadas.

### Costo de devoluciones

`BillSalesLedger` revierte la cantidad de la nota de crédito; `SalesLedgerBillReceipt` agrega a su `costAmount` el costo negativo de la `ReceiptLine` devuelta, a partir de `ReceiptCost`. **Resultado runtime aceptado en Linux nativo, CI #872** ([run](https://github.com/JavierGrecco/Rubrova/actions/runs/47180334948), SHA `cca09457610e1552313d8e214cc6297d559c2fcc`): la devolución completada desde la UI dejó una fila `BillSalesLedger` con cantidad -1 y costo -ARS 400; el costo planificado de referencia era -ARS 70. La `ReceiptLine` reingresó +1 unidad y produjo un ledger de costo asociado (`costLedger(ReceiptLine)`) de +ARS 400. La lectura después del reinicio confirmó ambos lados.

La fuente `SalesLedgerBillReceipt.lsf` calcula `costAmount(BillSalesLedger l) += - GROUP SUM amount(costLedger(ReceiptLine rl)) IF billLine(rl) = line(l)`. Por eso el costo positivo del movimiento de recepción representa la mercadería que vuelve al inventario y la extensión lo resta del ledger de ventas como reversión de COGS. No son dos importes para sumar ni un doble costo. El marcador observado fue `physical_cost_reversed`.

Esta aceptación cubre una unidad, un producto FIFO y la ruta minorista con despacho automático, en runtime Linux nativo y con persistencia tras reinicio. No generalizar todavía a devoluciones AVCO/standardPrice, múltiples líneas, combinaciones de impuestos/monedas, otras ubicaciones, cancelaciones/reintentos ni ventas sin despacho. Cancelar una factura, reintegrar dinero y reingresar stock siguen siendo operaciones distintas; su atomicidad no se deduce de esta prueba.
### Costo de venta Retail: resultado runtime #864

La fuente fija un costo planificado base desde `ItemCost` y la extensión `SalesLedgerInvoiceShipment` relaciona el costo con `OutCostLedger` de las líneas de despacho. En #864 (run [#47174191312](https://github.com/JavierGrecco/Rubrova/actions/runs/47174191312)) se ejecutó el flujo POS real con valores deliberadamente distintos: `ItemCost` ARS 70/u. y costo FIFO físico ARS 400/u. La lectura tras reinicio encontró una fila de `InvoiceSalesLedger`, cantidad 1, costo planificado ARS 70, un `ShipmentOutCostLedger` por ARS 400 y `SalesLedger.costAmount` final ARS 400. La clasificación fue `shipment_cost_only` tanto en Linux nativo como en Docker/Linux. Esto demuestra que, para este flujo de venta minorista con despacho automático y FIFO, el costo físico prevalece y no se suma ARS 70 + ARS 400. No demuestra el fallback para ventas sin despacho, otros métodos de costo ni todos los casos de ubicación/estado. El job Docker concluyó `success`, aunque dejó mensajes de timeout SQL tardíos durante el cierre del runtime; quedan registrados como advertencia de estabilidad, no como fallo del probe.

La devolución ya tiene aceptación acotada en #872 para el escenario Retail FIFO de una unidad: el costo de `BillSalesLedger` fue -ARS 400 y `costLedger(ReceiptLine)` +ARS 400, persistidos después del reinicio. Continúan pendientes el fallback sin despacho, otros métodos de costo, ubicaciones, fechas/recálculos y conciliación completa con `InventoryValuation`; no declarar terminados R3/R4 ni publicar GMROI o ganancia bruta realizada.

## 7. Orden recomendado de implementación

| Etapa | Alcance | Criterio de salida |
|---|---|---|
| R1 — Operación básica | Ventas/devoluciones por importe y base, cobros por medio, gastos RCE y saldos de caja en vistas separadas | Conciliar factura, nota de crédito, cobro/reintegro, pago RCE y cuentas por turno |
| R2 — Inventario | On hand, reservado, esperado, disponible y movimientos con corte/ubicación | Conciliar `InvLedger` y `ResLedger` con entradas/salidas del POS y compras |
| R3 — Valuación | CostLedger, entradas, salidas, método de costo y recálculo | Aceptar standardPrice, AVCO y FIFO con pruebas de fecha/ubicación |
| R4 — Rentabilidad | Costo vendido, margen bruto y resultado operativo separados | Conciliar costos de despacho/devolución, RCE, descuentos y todos los pagos variables |
| R5 — Inteligencia | Rotación, GMROI, previsiones, marcas, contribución por canal y exportación analítica | Historial suficiente, calidad declarada, seguridad de lectura y resultado posterior medido |

**R1: primera aceptación operativa en #795 y #801.** Las ventas/devoluciones por UI y el gasto RCE con cierre/persistencia quedaron aceptados en #795; CASH-01/CASH-02/CASH-06 (depósito ARS 5.000, retiro ARS 2.000, cuatro documentos espejo, dos cuentas y persistencia tras reinicio) quedaron aceptados en #801 (Linux, macOS y diagnóstico Docker). Esto no equivale todavía a aprobar un informe integral de resultado operativo: siguen pendientes la matriz completa de cobros por medio, conciliación fiscal/tributaria, comisiones y perfiles de permisos. **Próximo paso:** R2, reutilizando `InventoryReport` para existencia física/reservas/disponibilidad y `InventoryValuation` para costo, con fecha y ubicación explícitas. No construir aún un panel de rentabilidad que dependa de un COGS no conciliado.

## 8. Fuentes exactas revisadas

Los SHAs siguientes corresponden a los archivos del snapshot fijado en el HEAD auditado:

| Fuente | SHA |
|---|---|
| `sales/reports/SalesSummary.lsf` | `466bc9bc1499ee92132f00fe7111312e68245d29` |
| `sales/reports/SalesLedgerReport.lsf` | `103567b098350fcd7fc60ea7bb8473aa4ef4875a` |
| `sales/ledgers/SalesLedger.lsf` | `f4aca902d20881b3733967b14cfa4a6fb1d12b8b` |
| `sales/invoicing/invoices/ledgers/SalesLedgerInvoice.lsf` | `55f2a5479ec4a6e7f3474b68e516619676d0276d` |
| `sales/invoicing/bills/ledgers/SalesLedgerBill.lsf` | `804f7e2f01d3e1df6f98ec03b1b89d6b2f952b55` |
| `sales/invoicing/bills/ledgers/SalesLedgerBillReceipt.lsf` | `24dd5e931a967c7245710bdc32277a47ef539bfd` |
| `sales/invoicing/inventory/shipments/SalesLedgerInvoiceShipment.lsf` | `f0094b55b5e59a3070f5a9398fbe876836e816d3` |
| `invoicing/inventory/shipments/InvoiceShipment.lsf` | `9483974413f4f2061e3bb3f14edd1e8418b01d8c` |
| `invoicing/inventory/shipments/InvoiceShipmentInitial.lsf` | `b7f03a2c1a9dfef373c9af5dfe517dda3afe920c` |
| `inventory/shipments/ShipmentCost.lsf` | `c6a1eb93ba194811d2eed644b266d86326a1d92b` |
| `inventory/ledgers/cost/CostLedger.lsf` | `a43fdc7faba64455cb7a36cab8a5eb9942faa98d` |
| `inventory/ledgers/cost/CostProduct.lsf` | `b233f23cbc1c8c9f8ea008fc9322889a1f3c0288` |
| `inventory/ledgers/cost/CostLocation.lsf` | `2145541e43dfa7ddd200cf09de1765f5c0a6c064` |
| `inventory/reporting/InventoryReport.lsf` | `b0399f474b7790ed2d07d1724b9a2ddf0f7ebf40` |
| `inventory/reporting/InventoryValuation.lsf` | `4faf9d9d52f9c52e1e81e50759ad5e5919fee7db` |
| `inventory/reporting/CostLedgerReport.lsf` | `dfb36c7b14732d8f50ffb3b0a9f88de72d40cf4c` |
| `retail/sessions/SessionPayment.lsf` | `c7bf7d5bdbd1a83e06ed4bc96b7ecee4fe5e90e6` |
| `extensions/lsfusion/RubrovaRetailCashExpenses.lsf` | `336729657c7c9063eb39180a6033ffeeb6610ccc` |

**Estado:** inventario de fuentes y semántica estática confirmados. La aceptación de reportes, conciliación íntegra de COGS y rentabilidad sigue abierta. Este mapa es una guía de reutilización y prueba, no un reporte operativo nuevo ni una certificación contable.
