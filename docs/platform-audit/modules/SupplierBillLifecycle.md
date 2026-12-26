# Pasaporte de integración — pedido, factura de proveedor, deuda y pago

**Grupo funcional:** PurchaseOrderBill / Bill / OutgoingPayment lifecycle  
**Fuente fijada:** MyCompany 6.2 · commit d21ca6978717b98b6300d90267f9767db7414008  
**Plataforma:** lsFusion 6.2 · commit dd4dbe5bf9b136e73e18fe25d741253929324350  
**Composición:** módulos de Purchase, Invoicing e InvoicingInventory cargados por MyCompany; los módulos de valuación de recepción se inicializan explícitamente después de Purchase.  
**Evidencia:** lectura estática de fuentes y dependencias. La conciliación runtime de factura, deuda, pago, moneda y costo de factura sigue pendiente; no se declara aceptado ni fiscalmente homologado.

Este pasaporte reúne una única secuencia documental/financiera. Complementa [PurchaseOrder](PurchaseOrder.md), [Bill](Bill.md), [ReceiptLifecycle](ReceiptLifecycle.md), el [mapa de compras](../MYCOMPANY_6_2_PURCHASE_REPLENISHMENT_MAP.md) y el [mapa de facturación, deuda, pagos y cuentas](../MYCOMPANY_6_2_INVOICING_LEDGER_MAP.md).

## 0. Resumen de integración — lectura de 2 minutos

| Pregunta | Respuesta |
|---|---|
| Alcance de este grupo | 37 módulos MyCompany que conectan pedido, factura de proveedor, recepción originada en factura, deuda, pago y cuentas |
| Dueños de datos | Purchase es dueño de Order/OrderLine; Invoicing es dueño de Bill/BillLine y OutgoingPayment; Debt y Payment son modelos abstractos transversales |
| Política de facturación | ordered: cantidad pedida menos facturada; delivered: cantidad recibida en recepciones activas que aún no fue facturada |
| Pago | Bill extiende IncomingDebt; OutgoingPayment extiende OutgoingDebt; el importe se imputa mediante paid(IncomingDebt, OutgoingDebt) |
| Movimiento de cuenta | OutgoingPaymentLedger extiende Payment y aporta importe firmado negativo mientras el pago está activo |
| Segundo camino de recepción | BillReceipt permite crear una Receipt inmediata/Done desde líneas de producto de una factura de proveedor |
| Costo | BillReceiptCost proporciona una implementación alternativa del costo de ReceiptLine; BillReceiptCostService añade distribución de servicios |
| APIs | Este grupo no declara un endpoint HTTP propio. La comunicación es interna lsFusion mediante REQUIRE, extensiones, WHEN, acciones y relaciones documentales |
| Riesgo clave | No confundir cantidad pedida/facturada/recibida/pagada, estado Done, deuda imputada y movimiento de caja/banco |
| Decisión reuse-first | Usar Bill, PurchaseOrderBill, BillDebt, Debt, OutgoingPayment y Payment. No crear factura, deuda o pago paralelo en Rubrova |
| Aceptación actual | Fuentes revisadas; runtime E2E de facturas de proveedor, pagos y conciliación de cuentas pendiente |

## 1. Módulos del circuito y fronteras

### 1.1 Pedido de compra → factura de proveedor

| Módulo | Fuente | Responsabilidad |
|---|---|---|
| PurchaseOrderBill | [PurchaseOrderBill.lsf](../../../vendor/mycompany/src/main/lsfusion/purchase/invoicing/bills/orders/PurchaseOrderBill.lsf#L1-L152) | Relación Order↔Bill, política ordered/delivered, cantidades billed/paid y creación de factura |
| PurchaseOrderBillInitial | [PurchaseOrderBillInitial.lsf](../../../vendor/mycompany/src/main/lsfusion/purchase/invoicing/bills/orders/PurchaseOrderBillInitial.lsf) | Asigna el tipo de factura bill al tipo de pedido estándar cuyo ID es order |
| PurchaseOrderBillReceipt | [PurchaseOrderBillReceipt.lsf](../../../vendor/mycompany/src/main/lsfusion/purchase/invoicing/bills/orders/PurchaseOrderBillReceipt.lsf#L1-L38) | Construye líneas de Bill desde ReceiptLine activas y todavía no facturadas |
| PurchaseOrderBillReceiptInitial | [PurchaseOrderBillReceiptInitial.lsf](../../../vendor/mycompany/src/main/lsfusion/purchase/invoicing/bills/orders/PurchaseOrderBillReceiptInitial.lsf) | Inicializa la política delivered para los tipos de pedido |
| PurchaseOrderBillStatus | [PurchaseOrderBillStatus.lsf](../../../vendor/mycompany/src/main/lsfusion/purchase/invoicing/bills/orders/PurchaseOrderBillStatus.lsf) | Resume estados de las facturas relacionadas al pedido, excluyendo canceladas |
| PurchaseOrderBillUom | [PurchaseOrderBillUom.lsf](../../../vendor/mycompany/src/main/lsfusion/purchase/invoicing/bills/orders/PurchaseOrderBillUom.lsf) | Copia unidad de proveedor a factura y conserva cantidades/precios por unidad de socio |

### 1.2 Documento Bill, estados, deuda y extensiones

| Módulo | Fuente | Responsabilidad |
|---|---|---|
| Bill | [Bill.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/bills/Bill.lsf#L1-L346) | Factura de proveedor, cabecera, líneas, proveedor/empresa, cuentas, fecha de vencimiento, artículos/servicios, impuestos, archivos e historial |
| BillType | [BillType.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/bills/BillType.lsf) | Numerador, proveedor/artículo por defecto y política de precio con impuestos incluidos |
| BillInitial | [BillInitial.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/bills/BillInitial.lsf) | Datos iniciales del tipo de factura |
| BillSelection | [BillSelection.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/bills/BillSelection.lsf) | Acciones/listado y selección documental |
| BillReady | [BillReady.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/bills/BillReady.lsf) | Estado Ready / To pay, que habilita el efecto activo |
| BillCanceled | [BillCanceled.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/bills/BillCanceled.lsf) | Cancelación; active(Bill) queda ready AND NOT canceled |
| BillDone | [BillDone.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/bills/BillDone.lsf) | Estado Paid y acción markAsDone |
| BillDebt | [BillDebt.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/bills/BillDebt.lsf#L1-L71) | Extiende Bill como IncomingDebt, aporta saldo y auto-actualiza Done al cubrirse el importe |
| BillCost | [BillCost.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/bills/BillCost.lsf#L1-L98) | Distribución de costos de servicios hacia líneas de producto |
| BillServiceCost | [BillServiceCost.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/bills/BillServiceCost.lsf) | Define objetivos/productos y bases para repartir costos de líneas de servicio |
| BillCurrency | [BillCurrency.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/bills/BillCurrency.lsf) | Moneda del tipo/documento y cotización según fecha |
| BillTax | [BillTax.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/bills/BillTax.lsf) | Impuestos de compra según proveedor/artículo |
| BillUom | [BillUom.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/bills/BillUom.lsf) | Unidad de proveedor, cantidad y precio expresados en unidad alternativa |
| BillPayment | [BillPayment.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/bills/payments/BillPayment.lsf#L1-L65) | Acción Register Payment que crea OutgoingPayment y propone la deuda pendiente |

### 1.3 Bill → Receipt y costo de recepción

| Módulo | Fuente | Responsabilidad |
|---|---|---|
| BillReceipt | [BillReceipt.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/inventory/receipts/BillReceipt.lsf#L1-L141) | Relaciona Bill con Receipt, permite crear recepción inmediata/Done desde productos de la factura y soporta autoCreateReceipt |
| BillReceiptInitial | [BillReceiptInitial.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/inventory/receipts/BillReceiptInitial.lsf) | Asigna receiptType receipt al tipo Bill cuyo ID es bill |
| BillReceiptCost | [BillReceiptCost.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/inventory/receipts/BillReceiptCost.lsf#L1-L10) | Calcula costo desde precio de BillLine, cantidad recibida, tipo de cambio y extraCost |
| BillReceiptCostService | [BillReceiptCostService.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/inventory/receipts/BillReceiptCostService.lsf#L1-L14) | Incorpora a extraCost los servicios distribuidos a productos |

### 1.4 Pago saliente y movimiento de cuenta

| Módulo | Fuente | Responsabilidad |
|---|---|---|
| OutgoingPayment | [OutgoingPayment.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPayment.lsf#L1-L172) | Documento de pago, socio, empresa, cuentas, importe, referencia y nota |
| OutgoingPaymentType | [OutgoingPaymentType.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentType.lsf) | Tipos de pago, numerador y cuentas permitidas (banco/caja/intercompany) |
| OutgoingPaymentInitial | [OutgoingPaymentInitial.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentInitial.lsf) | Tipos iniciales de pago a proveedor por banco/caja y reintegros a clientes |
| OutgoingPaymentReady | [OutgoingPaymentReady.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentReady.lsf) | Estado To pay |
| OutgoingPaymentDone | [OutgoingPaymentDone.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentDone.lsf) | Estado Done y acción Mark as Done |
| OutgoingPaymentCanceled | [OutgoingPaymentCanceled.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentCanceled.lsf) | Cancela y retira el efecto activo |
| OutgoingPaymentDebt | [OutgoingPaymentDebt.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentDebt.lsf#L1-L75) | Extiende OutgoingPayment como OutgoingDebt, permite imputar a IncomingDebt y busca referencias automáticamente |
| OutgoingPaymentLedger | [OutgoingPaymentLedger.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentLedger.lsf) | Extiende Payment; registra salida con signo negativo |
| OutgoingPaymentCurrency | [OutgoingPaymentCurrency.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentCurrency.lsf) | Moneda por tipo/cuenta propia y cotización por fecha |
| OutgoingPaymentContract | [OutgoingPaymentContract.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentContract.lsf) | Contrato en el pago y relación con la deuda |

### 1.5 Modelos transversales

| Módulo | Fuente | Responsabilidad |
|---|---|---|
| Debt | [Debt.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/ledgers/Debt.lsf#L1-L106) | IncomingDebt/OutgoingDebt, imputaciones, saldos, conversión y vencimientos |
| Payment | [Payment.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/ledgers/Payment.lsf#L1-L102) | Movimientos firmados por cuenta, balance histórico y restricción de saldo negativo |
| PurchaseOrderDebt | [PurchaseOrderDebt.lsf](../../../vendor/mycompany/src/main/lsfusion/purchase/orders/PurchaseOrderDebt.lsf) | Muestra deuda total y vencida del proveedor en el pedido; no es una deuda propia del pedido |

**Cobertura exacta:** 37 módulos agrupados; no equivale a 37 fichas individuales. Entre las dependencias relevantes que no se deben ignorar están PurchaseOrder/Confirmed/Locked, PurchaseOrderReceipt, ReceiptCanceled/ReceiptCost, CreditNote, ShipmentReceipt, ProductSku, BillContract, Contract, Currency/ExchangeRate, Account, BankAccount, CashAccount, Partner, Company, PaymentTermsPurchase, TaxItem y MetaTax.

## 2. Autoridad de datos y qué no debe duplicarse

| Dato | Dueño | Fuente de verdad |
|---|---|---|
| Pedido y cantidad contratada | Purchase | Order / OrderLine |
| Recepción y cantidad físicamente recibida | Inventory | Receipt / ReceiptLine |
| Factura del proveedor | Invoicing | Bill / BillLine |
| Relación línea de factura↔pedido | PurchaseOrderBill | orderLine(BillLine) |
| Relación línea de factura↔recepción | PurchaseOrderBillReceipt / BillReceipt | billLine(ReceiptLine) y relación documental |
| Deuda del proveedor | Invoicing | Bill como IncomingDebt |
| Pago | Invoicing | OutgoingPayment como OutgoingDebt y Payment |
| Imputación | Invoicing | paid(IncomingDebt, OutgoingDebt) |
| Saldo de cuenta bancaria/caja | Invoicing | Payment.balance(Account) |
| Costo de inventario recibido | Inventory | ReceiptCostLedger y cost(ReceiptLine) |

No es dueño de la factura fiscal argentina, la presentación contable definitiva, el extracto bancario ni la confirmación del banco. Tampoco reemplaza las reglas de inventario de Receipt/ReceiptInv ni los ledgers de costo.

## 3. Dos políticas diferentes de facturación desde pedido

### 3.1 Ordered — cantidad pedida

PurchaseOrderBill calcula:

- billed(OrderLine): suma de cantidades de BillLine cuyo Bill está Ready y no cancelado;
- toBillOrdered(OrderLine): max(cantidad del pedido menos billed, 0);
- createBill crea una Bill Ready, copia proveedor, empresa, referencia, nota, moneda y condiciones; crea líneas ligadas a OrderLine y propone cantidad/precio.

La opción ordered factura contra el pedido sin exigir que la cantidad haya pasado por una Receipt. La fuente también cae a esta ruta cuando no hay política configurada o cuando la línea no es Product.

### 3.2 Delivered — cantidad recibida

PurchaseOrderBillReceipt calcula la cantidad pendiente a facturar a partir de ReceiptLine:

- toma sólo recepciones activas;
- toma cantidad efectivamente recibida (done);
- excluye líneas que ya tienen billLine;
- crea BillLine por la cantidad efectivamente recibida;
- enlaza la línea de factura con OrderLine y marca qué ReceiptLine fue consumida por esa factura.

El campo toBillShipped tiene ese nombre en la fuente, pero en este flujo representa cantidad recibida, no cantidad enviada al cliente.

**Riesgo de cancelación de factura — fuente revisada, runtime pendiente.** La macro `defineDocLineRelation(bill, receipt, ...)` crea `billLine = DATA BillLine (ReceiptLine)`, una referencia persistente entre líneas. `BillCanceled.cancel` sólo marca `canceled(Bill)` en una nueva sesión y no borra ese vínculo. A su vez, `PurchaseOrderBillReceipt.toBillShipped` exige `NOT billLine(ReceiptLine)`, pero no comprueba si la factura relacionada continúa activa. `PurchaseOrderBill.billed` sí excluye las facturas canceladas. La fuente muestra así una asimetría: una Bill cancelada deja de contar como facturada para el pedido, pero su ReceiptLine podría continuar excluida de la ruta `delivered` para crear una factura sustituta. No declarar defecto hasta probarlo en runtime.


PurchaseOrderBillReceiptInitial inicializa InvoicingPolicy.delivered para los tipos de pedido. PurchaseOrderBillInitial asigna el tipo de factura bill al tipo de pedido de ID order. Son datos iniciales; revisar configuración efectiva antes de crear otros tipos de pedido.

### 3.3 “Paid” por línea no es un importe pagado

PurchaseOrderBill distingue:
- billed(OrderLine): suma la cantidad de líneas en Bill Ready no canceladas;
- paid(OrderLine): suma la cantidad de líneas en Bill Done no canceladas.

Por tanto, el indicador paid en el pedido se calcula por cantidad/documento Done, no como suma monetaria de Debt. La restricción forbidLockNotFullyPaid se basa en esa cantidad por línea. BillDebt puede marcar Bill Done cuando la deuda queda totalmente imputada, pero existe también la propiedad/acción BillDone; no asumir que cualquier Bill Done demuestra una transferencia bancaria conciliada.

## 4. Dos caminos de recepción que deben mantenerse separados

### 4.1 Pedido → recepción existente → factura

Con política delivered, PurchaseOrderBillReceipt crea la factura a partir de ReceiptLine activas y marca billLine(ReceiptLine). Es la ruta que conserva la trazabilidad de la recepción ya ingresada.

### 4.2 Factura → recepción inmediata

BillReceipt permite que una factura Ready genere una Receipt inmediata y Done:
- usa el tipo de recepción configurado en BillType y la ubicación de la factura;
- crea ReceiptLine por cada línea Product;
- fija done(ReceiptLine) desde cantidad de BillLine convertida a SKU;
- liga la ReceiptLine a BillLine;
- puede crear manualmente con createReceipt o automáticamente si autoCreateReceipt(BillType) está habilitado.

La acción manual aparece cuando no hay líneas de recepción relacionadas. La automatización se dispara al establecer Ready o al cambiar el conteo de líneas de producto. Al cancelar Bill, la fuente cancela una Receipt ligada si countBill(Receipt) = 1; cambios de proveedor/cantidad/artículo también pueden actualizar esa recepción.

**Riesgo de configuración que exige prueba:** no combinar sin control el camino delivered (que reutiliza recepciones de pedido) con autoCreateReceipt (que puede generar una Receipt nueva desde Bill). La acción manual tiene un filtro por countReceiptLine, pero el trigger automático debe probarse expresamente en la composición real para descartar una segunda recepción o movimiento de stock.

## 5. De dónde sale el costo de la recepción

ReceiptCost declara cost(ReceiptLine) como ABSTRACT CASE. MyCompany incorpora al menos dos productores relevantes:
- PurchaseOrderReceiptCost: costo basado en precio de OrderLine, cantidad Done y coeficiente SKU;
- BillReceiptCost: costo basado en precio de BillLine, cantidad Done, rate1 de la factura y coeficiente SKU, más extraCost.

La raíz MyCompany requiere Purchase antes de BillReceiptCost y BillReceiptCostService; el propio comentario del módulo indica que éstos deben inicializarse después de Purchase. La documentación de lsFusion 6.x explica que ABSTRACT CASE es OVERRIDE por defecto, que FIRST añade implementaciones al comienzo de la lista y que la última implementación añadida queda seleccionada si varias coinciden. Ver [ABSTRACT operator — lsFusion 6.x](https://docs.lsfusion.org/v6/ABSTRACT_operator/) y la [composición MyCompany](../../../vendor/mycompany/src/main/lsfusion/MyCompany.lsf#L1-L15).

**Inferencia de fuente que debe confirmarse en runtime:** cuando una ReceiptLine está ligada a OrderLine y BillLine, la implementación BillReceiptCost, cargada después de Purchase, debería prevalecer sobre PurchaseOrderReceiptCost en lugar de sumar ambos costos. No tratarlo como un resultado medido hasta ejecutar un caso con precios diferentes.

BillCost y BillServiceCost permiten distribuir líneas de servicio entre líneas de producto usando bases amount, cost, salesPrice, weight, volume o quantity. BillReceiptCostService lleva esa distribución a extraCost de la recepción. La suma distribuida no puede superar el importe sin impuestos de la línea de servicio.

## 6. Deuda, imputación y estado

BillDebt extiende Bill como IncomingDebt y proyecta proveedor, empresa, contrato, moneda, importe de origen y vencimiento. OutgoingPaymentDebt extiende OutgoingPayment como OutgoingDebt.

Debt mantiene paid(IncomingDebt, OutgoingDebt) y calcula left como importe menos imputaciones:
- ambos documentos deben estar activos;
- socio y empresa deben coincidir;
- ambos saldos deben ser positivos;
- skipMatched puede excluir una pareja;
- las acciones de imputación agregan como máximo el menor saldo disponible;
- el ledger impide que el saldo pendiente positivo se vuelva negativo salvo skipCheckLeft.

El nombre de las clases IncomingDebt/OutgoingDebt es técnico. Bill (deuda con proveedor) hereda IncomingDebt y OutgoingPayment hereda OutgoingDebt. No traducir literalmente “incoming/outgoing” como entrada/salida de efectivo.

BillDebt marca done(Bill) cuando amount[Debt](Bill) = paid(Bill), salvo skipSetDone; si deja de cumplirse, revierte done. Esta condición se refiere al importe de deuda totalmente imputado. BillDone también declara estado Paid/Done; verificar permisos y posibles acciones manuales antes de usar el flag como evidencia de liquidación.

## 7. Pago saliente y saldo de cuenta

BillPayment.registerPayment:
1. exige que la factura esté Ready;
2. crea OutgoingPayment en estado Ready;
3. copia tipo de pago configurado en BillType, proveedor, empresa, cuentas y moneda;
4. propone el saldo pendiente;
5. imputa el saldo disponible;
6. abre el diálogo para ajustar importe e imputación.

OutgoingPaymentCanceled define active(payment) como (ready OR done) AND NOT canceled. OutgoingPaymentLedger extiende Payment y registra signedAmount = -amount. Payment.balance suma movimientos activos por companyAccount y no permite saldo negativo si la cuenta no admite allowNegative.

**Consecuencia de fuente:** un OutgoingPayment Ready ya participa del ledger Payment y de la lógica de deuda, aunque su estado siga siendo To pay. BillPayment lo crea Ready, no Done. Debe distinguirse saldo comprometido/propuesto de pago efectivamente ejecutado en reportes y conciliación bancaria. La fuente por sí sola no demuestra cuándo el dinero salió del banco.

OutgoingPaymentType restringe cuentas bancarias/caja y puede marcar pagos intercompany. OutgoingPaymentInitial crea tipos de pago a proveedor bancarios y en efectivo, además de tipos para reintegro a clientes; no considerar todos los tipos como pagos a proveedor.

### 7.1 Secuencia comprobada en fuente MyCompany 6.2 — `BillPayment.registerPayment`

El código fijado de MyCompany 6.2 precisa el comportamiento que debe conservar Rubrova:

1. `BillPaymentInitial` asigna `outgoingPaymentType('vendorbank')` al tipo Bill cuyo ID es `bill`; el tipo `vendorcash` existe, pero no es el predeterminado. No asumir que cualquier CashAccount es compatible con la acción estándar.
2. `registerPayment(Bill)` sólo se expone cuando el documento está Ready. La acción aplica el documento actual y, en una sesión nueva, crea `OutgoingPayment`, lo pone Ready, ejecuta `fill(p,b)` y los eventos locales.
3. `fill(p,b)` copia el tipo de pago desde BillType, proveedor, cuenta del proveedor, empresa, cuenta de la empresa y moneda. Las cuentas deben pertenecer a sus titulares y respetar el tipo bancario/de caja permitido.
4. La acción propone `sourceLeft(b)` como importe y aplica `paid(b,p) <- left(b,p)`. Luego abre el formulario nativo `outgoingPayment` en un diálogo para que el usuario ajuste el importe. Si reduce el importe, la propia acción limita la imputación a `amount[Debt](p)`.
5. `OutgoingPaymentCanceled.active` considera activos tanto Ready como Done, excepto cancelados; `OutgoingPaymentLedger` incorpora el pago al `Payment` con `signedAmount = -amount`. Por ello, el saldo de la cuenta disminuye al registrar un pago Ready, no sólo al marcarlo Done.
6. `OutgoingPaymentDone.markAsDone` cambia el estado a Done en otra sesión, pero no crea un segundo movimiento: el pago sigue siendo un único Payment activo.
7. `BillDebt` marca Bill Done/Paid cuando el importe de deuda queda totalmente imputado y revierte ese estado cuando deja de cumplirse. **Es posible, por diseño de fuente, que Bill ya figure Paid mientras el último OutgoingPayment continúa Ready**. No confundir deuda cubierta/imputada con confirmación externa del banco.
8. `Payment.balance(Account)` suma sólo Payment activos y un constraint impide saldo negativo si `allowNegative(account)` no está habilitado. Un pago que no pueda cubrirse con la cuenta de empresa debe fallar, no crear un saldo artificial.
9. En paralelo, `OutgoingPaymentDebt` puede autoimputar por coincidencia de substring entre `reference(payment)` y `number(IncomingDebt)`. Esa heurística no es conciliación bancaria ni debe usarse como sustituto de la imputación explícita que realiza `BillPayment`.

**Fuentes upstream fijadas al SHA MyCompany 6.2 `d21ca6978717b98b6300d90267f9767db7414008`:** [BillPayment](https://github.com/lsfusion-solutions/mycompany/blob/d21ca6978717b98b6300d90267f9767db7414008/src/main/lsfusion/invoicing/bills/payments/BillPayment.lsf), [BillPaymentInitial](https://github.com/lsfusion-solutions/mycompany/blob/d21ca6978717b98b6300d90267f9767db7414008/src/main/lsfusion/invoicing/bills/payments/BillPaymentInitial.lsf), [OutgoingPayment](https://github.com/lsfusion-solutions/mycompany/blob/d21ca6978717b98b6300d90267f9767db7414008/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPayment.lsf), [OutgoingPaymentCanceled](https://github.com/lsfusion-solutions/mycompany/blob/d21ca6978717b98b6300d90267f9767db7414008/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentCanceled.lsf), [OutgoingPaymentDone](https://github.com/lsfusion-solutions/mycompany/blob/d21ca6978717b98b6300d90267f9767db7414008/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentDone.lsf), [OutgoingPaymentDebt](https://github.com/lsfusion-solutions/mycompany/blob/d21ca6978717b98b6300d90267f9767db7414008/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentDebt.lsf), [OutgoingPaymentLedger](https://github.com/lsfusion-solutions/mycompany/blob/d21ca6978717b98b6300d90267f9767db7414008/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentLedger.lsf), [BillDebt](https://github.com/lsfusion-solutions/mycompany/blob/d21ca6978717b98b6300d90267f9767db7414008/src/main/lsfusion/invoicing/bills/BillDebt.lsf), [Debt](https://github.com/lsfusion-solutions/mycompany/blob/d21ca6978717b98b6300d90267f9767db7414008/src/main/lsfusion/invoicing/ledgers/Debt.lsf), [Payment](https://github.com/lsfusion-solutions/mycompany/blob/d21ca6978717b98b6300d90267f9767db7414008/src/main/lsfusion/invoicing/ledgers/Payment.lsf), [Account](https://github.com/lsfusion-solutions/mycompany/blob/d21ca6978717b98b6300d90267f9767db7414008/src/main/lsfusion/invoicing/accounts/Account.lsf), [CashAccount](https://github.com/lsfusion-solutions/mycompany/blob/d21ca6978717b98b6300d90267f9767db7414008/src/main/lsfusion/invoicing/accounts/cash/CashAccount.lsf).

**Contrato de fixture futura:** la aceptación debe pulsar la acción real `registerPayment` y trabajar con sus diálogos; no basta con insertar OutgoingPayment directamente. Crear cuentas sintéticas independientes de tipo permitido, asignarlas explícitamente a Bill/proveedor y empresa, y sembrar un saldo de apertura positivo mediante el flujo nativo. Medir antes/después el importe de la factura, `paid(Bill)`, `left(Bill)`, estado Bill, estado de cada OutgoingPayment y `Payment.balance(Account)`. En la secuencia 40 + 60 sobre una deuda de 100, el primer pago debe dejar 60 pendientes; el segundo completa la imputación y puede marcar Bill Paid aun estando Ready; pasar el segundo pago a Done no debe descontar dos veces; cancelarlo debe retirar su movimiento e imputación y hacer reaparecer la deuda, siempre que el contrato funcional permita esa cancelación. Repetir la lectura tras reinicio sin volver a ejecutar acciones.

**Estado:** lectura estática exacta de la versión fijada; la secuencia anterior es un plan de aceptación, no resultado runtime. Debe probarse primero la ruta UI nativa porque `registerPayment` abre `DIALOG`.

## 8. Coincidencia automática por referencia

OutgoingPaymentDebt observa cambios de reference, partner y active. Si la referencia contiene el número de una IncomingDebt y canBePaid se cumple, asigna el saldo pendiente automáticamente.

Es una coincidencia de texto por substring, no una conciliación bancaria ni un identificador único. Debe probarse con números que se solapan, referencias con prefijo/sufijo, dos facturas del mismo proveedor, números iguales en empresas distintas y pago que se activa/cancela. No habilitar autoimputación irrestricta sin controlar falsos positivos.

## 9. Moneda, impuestos y condiciones

- BillCurrency fija moneda por BillType/Bill y calcula rate1 por fecha del documento.
- OutgoingPaymentCurrency propone moneda desde cuenta propia o tipo de pago y calcula cotización por fecha.
- Debt conserva moneda e importe de origen y proyecta importe en moneda de cálculo con tipo de cambio fechado.
- BillTax usa reglas de impuesto de compra del proveedor y/o artículo.
- BillType controla taxIncluded, defaults, numerador y tipo de comprobante interno.
- PaymentTermsPurchase propone condiciones y vencimiento según fecha del documento.
- BillUom/PurchaseOrderBillUom mantienen unidades/precios de proveedor; comparar cantidades sólo tras normalizar SKU y unidad.

El modelo de impuestos es genérico. No acredita por sí mismo CAE, ARCA, puntos de venta, numeración fiscal argentina, percepciones/retenciones, padrones ni contingencia. Esas obligaciones requieren un proyecto separado de adecuación local.

## 10. Seguridad y validaciones encontradas

En fuente:
- Bill exige socio clasificado como proveedor;
- BillLine exige artículo apto para compra;
- cuenta del proveedor debe pertenecer al socio;
- cuenta propia debe pertenecer a la empresa;
- BillReceipt impide usar una ubicación marcada internalUse y aplica acceso por ubicación;
- OutgoingPayment valida titular de cuenta del socio/empresa y permite bancos/cajas según OutgoingPaymentType;
- interpay exige que el socio sea una Company.

Pendiente de runtime:
- usuario que intenta crear, modificar, marcar Ready/Done o cancelar factura sin acceso;
- usuario sin acceso a ubicación de recepción;
- cuenta bancaria/caja de titular incorrecto y tipo no permitido;
- doble clic/reintento de Register Payment;
- acceso a las acciones y APIs desde servidor, no sólo visibilidad en formulario;
- cancelación de factura cuando ya existe pago imputado.

## 11. Matriz de pruebas para aceptar el circuito

| Prueba | Resultado exigido |
|---|---|
| Ordered vs delivered | La factura nunca supera el saldo facturable bajo la política seleccionada |
| Parciales sucesivos | Pedido 3, recibos 2+1; facturas parciales sin volver a tomar ReceiptLine ya facturada |
| Factura sin recepción | Sólo ocurre bajo política ordered o flujo expresamente configurado |
| Factura crea Receipt | Receipt inmediata/Done y stock/costo conciliados una sola vez |
| autoCreateReceipt | Sin duplicar la ruta PurchaseOrderBillReceipt delivered |
| Cancelar Bill con Receipt ligada | Se cancela el documento vinculado según el contrato nativo; sin dejar stock/costo activo residual |
| Precio pedido distinto de factura | Comprobar qué implementación cost(ReceiptLine) prevalece y que costo no se duplique |
| Servicio/flete | Distribución por bases y extraCost de recepción reconciliados |
| Pago parcial por acción nativa | Factura 100; botón Register Payment 40; left 60; segundo 60; left 0 |
| Listo vs terminado | Pago Ready descuenta una vez del Payment ledger; cambiar a Done no duplica movimiento |
| Estado derivado de Bill | Bill pasa a Paid al cubrirse toda la deuda aunque el OutgoingPayment correspondiente siga Ready |
| Cancelación de pago | El OutgoingPayment cancelado deja de ser activo, su imputación se retira y el saldo/deuda se recalculan |
| Cuenta y permisos | Cuenta propia del titular correcto, tipo vendorbank/vendorcash permitido, fondos suficientes y rechazo si saldo negativo no autorizado |
| Un pago a varias facturas | Imputación limitada al saldo de cada factura y al monto del pago |
| Sobrepago | Constraint impide sobreimputar deuda ni crear saldo negativo no autorizado |
| Reference substring | No se imputa una factura homónima/solapada por falso positivo |
| Ready vs Done | Reportar por separado saldo de cuenta afectado por Ready y estado de documento Done; no llamarlo conciliación bancaria |
| Moneda | Tipo de cambio fechado, redondeo y edición de fecha después de imputar |
| Cancelar Bill delivered y reemitirla | La ReceiptLine vuelve a quedar facturable o la política define otro camino explícito; no debe quedar una recepción activa imposible de facturar | 
| Cancelar factura/pago | Deuda, imputaciones y cuenta se recalculan sin dejar contrapartidas activas incorrectas |
| Fiscalidad | Comprobantes e impuestos argentinos homologados por separado |

## 12. Decisión reuse-first

| Necesidad | Usar | No desarrollar en paralelo |
|---|---|---|
| Facturar pedido | PurchaseOrderBill ordered/delivered | Otra regla de facturación por cantidad |
| Recibir desde factura | BillReceipt cuando el flujo lo exige | Segundo documento de recepción propio |
| Valuar recepción | ReceiptCost + productores nativos de costo | Ledger de costo Rubrova paralelo |
| Deuda proveedor | BillDebt + Debt | Saldo de proveedor duplicado |
| Pago proveedor | BillPayment + OutgoingPayment | Nuevo documento de pago |
| Imputación parcial | Debt.paid(IncomingDebt, OutgoingDebt) | Conciliación monetaria propia |
| Saldo de cuenta | Payment + Account | Caja/banco paralelo |
| Costos de servicios | BillCost/BillServiceCost y BillReceiptCostService | Reparto propio sin comparar la base nativa |

**No escribir SQL sobre Bill, Receipt, Debt, Payment o sus ledgers.** No alterar el precio de una recepción directamente para compensar diferencias; corregir el documento/relación origen y probar el recálculo nativo.

## 13. Estado y próximos pasos

**Estado actual:** las responsabilidades y relaciones de 37 módulos MyCompany están documentadas. La recepción parcial previa a la factura está comprobada en runtime: pedido de 3 unidades a $1.000, Receipt original Done=2, reserva reemplazante Ready=1, `toBillShipped=2` y stock 10→12. El run #645 comprobó la creación nativa de Bill `PDP/000001`, sus vínculos y costo observado de $2.000. El run #654 confirmó por lectura independiente `canceled(Bill)=true`, Receipt activa/Done y stock sin cambios. También confirmó que la relación ReceiptLine→BillLine permanece, `toBillShipped=0` y la reemisión delivered queda bloqueada. **La cancelación está observada; el ciclo completo, la reemisión y la persistencia tras reinicio siguen sin aceptación.**

El [run #634](https://github.com/JavierGrecco/Rubrova/actions/runs/46188537719), SHA `67769ff4645e4db46816450d5ad5c7ad9337411f`, pasó prevalidación, validación Windows, compilación y empaquetado completos, preparación de Java 21 ARM64, PostgreSQL 18, Chromium y rutas API. El servidor nativo llegó a `Logics instance has successfully started`, la autenticación funcionó y las pruebas de exportación/recepción anteriores a Bill pasaron. La fixture de factura produjo orden `ZKP/000004`, Receipt `PIC/000001` Done=2, Receipt sustituta `PIC/000008` Ready=1 y stock 10→12.

Playwright ejecutó `Crear factura` y abrió el formulario nativo Bill: estado `A pagar`, línea qty=2 y precio=$1.000, relación con la orden visible y botón de pie `Guardar` visible en la captura. El test falló antes de pulsar Guardar porque el widget del pie de formulario no apareció como un `button` o `input[type=submit]` visible para los selectores usados. La captura confirma el control visible; no demuestra que la acción se haya ejecutado. La sonda no llegó a leer la Bill independientemente, cancelar, medir costo, reemitir ni comprobar persistencia posterior al reinicio. Se observó un `pageerror` de texto `Registration failed - permission denied`, pero no hubo requests fallidos ni errores HTTP; su relación con el fallo no está demostrada y no se clasifica como causa.

MyCompany define el numerador predeterminado `PDP` en `BillInitial.lsf`; no se reemplaza ni se rellena manualmente. `Purchase.createBill` usa `NEWSESSION` y `SHOW bill OBJECTS ... DOCKED`; la prueba debe aplicar esa sesión desde el control de pie nativo. El ajuste siguiente agrega resolución por texto exacto visible `Guardar`, con comprobación de unicidad y diagnóstico de ancestros DOM, sin usar coordenadas ni índices fijos. No se modifica la factura, la numeración ni los ledgers por API.

### 13.1 Diseño previo de iteraciones — Supplier Bill delivered

Esta matriz fija los resultados que deben comprobarse antes de ampliar el test. Distingue las fases ya observadas de las pendientes; no convierte el diseño en evidencia runtime.

| ID | Estado inicial y datos | Acción / mecanismo | Resultado esperado e invariantes | Estado/evidencia |
|---|---|---|---|---|
| SB-01 Preparar recepción parcial | Pedido confirmado, política `delivered`, 3 unidades a $1.000; stock inicial 10; recepción original y reserva de remanente diferenciadas | Fixture de CI invoca acciones nativas de Inventory mediante endpoints exclusivos de prueba; no crea Bill | Receipt original Done=2 y activa; Receipt de reemplazo Ready=1 y distinta; `toBillShipped=2`; pendiente de orden=1; stock=12 | **Comprobado** por #625/#633/#634. En #634: `ZKP/000004`, `PIC/000001`, `PIC/000008` |
| SB-02 Crear y aplicar Bill | SB-01 aprobado; orden y ReceiptLine conservan identidad | UI autenticada: abrir orden → `Purchase.createBill` → aplicar el formulario `SHOW ... DOCKED` con Guardar nativo | Una Bill Ready; número emitido por numerador `PDP`; vendorReference esperado; pertenencia a la orden; BillLine qty=2, price=$1.000, mismo OrderLine y `billLine(ReceiptLine)` correcto | **Comprobado en #645.** La acción nativa creó y guardó una Bill `PDP/000001`; lectura independiente: exactamente una Bill por pedido y referencia, qty=2, price=$1.000, OrderLine coincidente y ReceiptLine vinculada. |
| SB-03 Leer Bill activa y conciliar costo | SB-02 guardado; no cancelar todavía | Endpoint CI de sólo lectura que exporta datos persistidos; no crea ni modifica documentos | `executed=true`, exactamente una Bill ligada al pedido y una coincidencia por referencia; número/numerador y relaciones de línea válidos. Capturar costo según `BillReceiptCost`: precio Bill × cantidad Done × rate1 / coeficiente SKU + extraCost | **Parcial en #645.** Se leyó `billCostAfterInvoice=2000` y qty=2. Orden y BillLine tenían ambos precio $1.000; el monto confirma la lectura de costo, pero no discrimina qué productor prevalece. |
| SB-04 Cancelar Bill y medir disponibilidad | Bill activa de SB-03; Receipt Done original sin cambios | UI autenticada: acción nativa `PROPERTY(cancel(b))`; luego lectura CI independiente y repetida | Bill cancelada/inactiva; Receipt permanece activa/Done; stock no cambia; observar vínculo `billLine(ReceiptLine)`, `toBillShipped`, `billed(OrderLine)`, `toBill(Order)` y costo | **Cancelación confirmada en #654 y reconfirmada en #669.** La lectura nativa posterior observó `canceled(Bill)=true`, Receipt activa/Done y stock 12 sin cambio. El vínculo a ReceiptLine permaneció y `toBillShipped=0`; la reemisión queda bloqueada. Falta persistencia tras reinicio y cierre del ciclo. |
| SB-05 Persistencia tras reinicio | SB-04 ya completado y sus identidades/capturas persistidas | Reiniciar servidor manteniendo PostgreSQL; ejecutar sólo endpoints de lectura | Mismos números, estados, vínculos, cantidades, costo y stock; ninguna creación/cancelación repetida | **Pendiente.** El smoke no alcanzó la fase de persistencia de Bill; #645 se detuvo en la lectura posterior a Cancelar. |
| SB-06 Reemisión real | Bill cancelada con Receipt Done original y relación histórica conservada | Volver a la orden y usar UI/acción nativa disponible; no insertar BillLine ni limpiar enlaces por SQL/API | La ReceiptLine cancelada vuelve a ser facturable con nueva identidad documental, sin duplicar cantidad, costo o stock; la factura cancelada sigue auditable | **Bloqueo reproducido en #654 y reconfirmado como diagnóstico esperado en #669.** Aunque `billed(OrderLine)=0`, la fuente mantiene `billLine(ReceiptLine)`; `toBillShipped=0` y `toBill(Order)` no ofrece reemisión. Todavía no se creó una factura sustituta ni se modificó el vínculo. Requiere diseño y prueba aislada. |
| SB-07 Costo con productores distinguibles | Fixture independiente: OrderLine $1.000; después de crear Bill con `Purchase.createBill`, cambiar BillLine a $1.250 mediante el formulario nativo antes de Guardar; fijar `rate1=1`, coeficiente SKU=1 y `extraCost=0` | Edición de precio exclusivamente en UI; lectura independiente de costo de la ReceiptLine | Determinar si el costo resulta $2.500 (precio Bill) o $2.000 (precio Order), o documentar otra regla efectivamente medida; repetir después de cancelar Bill | **Diseño estático habilitado; runtime pendiente.** `BillReady` no marca el estado Ready como readonly; `Bill.price` en el formulario depende de `readonly(b)`. Confirmar que el campo esté habilitado para el usuario/runtime y medirlo antes de aceptar |

**Reglas de aceptación de esta matriz:**
- Un formulario abierto, un dispatch HTTP 200, un control de acción que desaparece o un build correcto no completan por sí solos las comprobaciones de estado persistido. #645 sí completa SB-02 por lectura independiente; SB-03 queda parcial por falta de precio diferencial.
- La factura se crea y cancela desde UI porque esas acciones usan `NEWSESSION`, `SHOW` y estado interactivo. Las APIs de fixture preparan datos o leen resultados; no reemplazan esas acciones.
- No limpiar `billLine(ReceiptLine)`, modificar el precio de una Bill Ready ni escribir documentos/ledgers directamente hasta demostrar el comportamiento y definir la regla de negocio.
- La reemisión y la precedencia de costo son pruebas separadas; el precio idéntico del caso base no puede presentarse como evidencia de precedencia.
- La acción de Bill usa `NEWSESSION`; tras el clic, se debe volver a leer `canceled(Bill)` y `active(Bill)` de manera independiente. La desaparición del botón no es una prueba suficiente de cancelación.

### REP-071 — Fallo de localización del control Guardar en run #634

La captura `rubrova-native-login-failure.png` de #634 muestra el formulario Bill nativo y el control inferior `Guardar`. Sin embargo, el test inspeccionaba sólo roles `button` e inputs submit; el control genérico GWT no quedó localizado como visible por esas rutas. Se incorpora una tercera resolución por texto exacto visible, con unicidad, verificación enabled y diagnóstico de los cinco ancestros DOM. El clic espera un dispatch real y luego exige que la acción nativa `cancel(b)` siga disponible. Si la resolución sigue fallando, el test conserva diagnóstico suficiente para ajustar el selector sin recurrir a coordenadas ni posiciones DOM.


### REP-072 — Lectura de factura después de Guardar: identidad documental y numerador

El [workflow #636](https://github.com/JavierGrecco/Rubrova/actions/runs/46191574213), SHA `e4306f162104302808bbb743e8c3ad5f11a96e5f`, superó la prevalidación, la validación Windows, la compilación/empaquetado y el inicio del runtime macOS ARM64. El servidor y la UI iniciaron; el login y las pruebas previas de recepción pasaron. La acción nativa `Crear factura` abrió Bill; Playwright localizó `Guardar` por texto exacto, obtuvo dispatch HTTP 200 y registró el mensaje de guardado.

La sonda posterior `rubrovaPrepareSupplierBillDeliveredCancellationApi` respondió HTTP 200, pero su cuerpo contenía sólo `receiptNumber` y `receiptQuantity`. No devolvió `executed=true`, número de Bill, referencia ni relaciones. En consecuencia, no se llegó a cancelar la factura, medir el costo con Bill activa, probar reemisión ni comprobar persistencia tras reinicio. La captura de UI posterior al guardado muestra el campo Número vacío. Esto es una señal que debe verificarse en la lectura persistida, no prueba suficiente de fallo del numerador.

La revisión de fuente fijada confirma que `PurchaseOrderBill.createBill` crea Bill en `NEWSESSION`, copia proveedor/referencia/moneda/condiciones y genera las líneas ligadas a OrderLine; `@defineDocLineRelation(order, bill, ...)` proporciona la relación nativa `Purchase.in(Order, Bill)`. La selección anterior de la fixture dependía sólo de `vendorReference`. El diagnóstico se ajusta para seleccionar por `Purchase.in`, contar por separado Bills activas ligadas al pedido y coincidencias activas por referencia, y exponer tipo/numerador/número. La UI exige exactamente una coincidencia por ambos criterios. Se conserva la creación y el guardado desde la pantalla nativa; no se escribe número/precio ni se altera MyCompany. El primer preflight #637 detectó una aserción estática que buscaba la función auxiliar de conteo en el bloque del endpoint, cuando está declarada a nivel del fixture; se corrigió el alcance de esa regresión antes de repetir build/runtime.

La fuente de numeración declara la serie `PDP` en `BillInitial` y genera `number(Bill)` cuando cambia el tipo y hay un numerador asociado. La prueba ahora expone `BillType` y su numerador para diagnosticar un posible valor faltante. `BillReceiptCost` sigue siendo la autoridad de costo; la fórmula estática está documentada, pero el monto no fue medido en este run.

**Siguiente aceptación:** repetir CI y exigir una Bill única identificada por vínculo, referencia coincidente, número nativo no vacío y líneas enlazadas a OrderLine/ReceiptLine; luego pulsar Cancelar desde UI y leer estado, enlaces, stock y costo. Sólo después diseñar reemisión y persistencia; no limpiar `billLine(ReceiptLine)` ni avanzar a pagos mientras no se resuelva SB-04.

### REP-077 — Run #645: creación Bill confirmada y cancelación aún no conciliada

El [run #645](https://github.com/JavierGrecco/Rubrova/actions/runs/46197696231), SHA `839dde0adccbc7923f2ee47a250b8def114b1180`, pasó prevalidación, validación Windows, compilación/empaquetado completos e inicio del runtime macOS ARM64; cargó 723 módulos y autenticó la UI. Los escenarios de recepción previos a Bill también pasaron.

La acción nativa `Purchase.createBill` abrió el formulario, Playwright pulsó Guardar y el endpoint independiente encontró exactamente una factura por relación Order-Bill y por referencia. La factura se identificó como `PDP/000001`, tipo Bill/numerador Bill, referencia `rubrova-ci-bill-delivered`, con BillLine qty=2 y price=$1.000, misma OrderLine, vínculo a ReceiptLine y costo observado de $2.000. **SB-02 queda comprobado.** El costo se registró, pero como el precio de pedido y factura era el mismo no determina la precedencia de productores (**SB-03 parcial**).

Después Playwright pulsó la acción nativa `Cancelar factura`; el control `PROPERTY(cancel(b))` dejó de estar visible. Sin embargo, la lectura inmediatamente posterior devolvió únicamente número/cantidad de pedido y Receipt, sin `executed`, número de Bill ni estado cancelado. El smoke terminó en failure por esta falta de evidencia. No se afirma que la cancelación haya persistido ni que el comportamiento de costo, enlace o reemisión sea correcto.

La fuente upstream `BillCanceled.lsf` implementa la cancelación dentro de `NEWSESSION`. El siguiente ajuste, sólo en la fixture CI, hace que la sonda exporte siempre el estado nativo observado (`active(Bill)`, `canceled(Bill)`, identidad, relación con pedido/ReceiptLine, costo y cantidades) aunque todavía no pueda consolidar el snapshot posterior. El inspector consultará esa sonda repetidamente hasta 25 segundos. Esto permite diferenciar acción no aplicada, lectura prematura, factura ausente, vínculo perdido o captura no consolidada, sin escribir directamente en documentos ni ledgers. No modifica la lógica upstream.

**Siguiente aceptación:** repetir el smoke; exigir `canceled(Bill)=true` y `active(Bill)=false` observados por lectura independiente, Receipt Done/activa, stock sin cambio, y capturar vínculo/costo/cantidades. Después probar persistencia tras reinicio, reemisión en un escenario separado y costo diferencial ($1.000 orden vs $1.250 factura) sólo desde el formulario nativo si el campo es editable.


### 13.3 Run #648 — el estado diagnóstico de cancelación no sobrevivió entre peticiones

El [run #648](https://github.com/JavierGrecco/Rubrova/actions/runs/46200723855), SHA f76338e7bb8c639625f489e45e33f7f924e7421f, pasó prevalidación, validación sintáctica Windows, compilación y empaquetado completos. El runtime nativo macOS ARM64 inició, cargó 723 módulos y autenticó la UI.

La recepción de prueba se preparó y quedó Done/activa: PO ZKP/000004, Receipt PIC/000001, cantidad 2, stock 10→12 y una recepción Ready distinta para la unidad pendiente. La UI creó la Bill PDP/000001; la lectura anterior a cancelación confirmó una coincidencia por orden y por referencia, qty=2, price=$1.000, vínculo a OrderLine/ReceiptLine y costo $2.000. La UI ejecutó Cancelar factura y el control desapareció.

La lectura independiente posterior devolvió HTTP 200 en 26 consultas, pero el JSON omitió los campos Bill-specific y las banderas cancellationPreparedObserved/cancellationCaptureRunObserved (NULL); sólo conservó datos derivados de orden y recepción: billableDeliveredObserved=0, billedOrderQuantityObserved=0, Receipt activa/Done, stock 12 sin cambio y costo 2.000. El smoke falló porque no pudo confirmar canceled(Bill)=true. Esto **no permite aceptar la cancelación**, pero tampoco demuestra que el clic nativo no haya cambiado el estado.

**Causa probable encontrada en la fixture:** rubrovaPrepareSupplierBillDeliveredCancellationApi asigna rubrovaCIBillLifecycleOriginal, OriginalLine y CancellationPrepared, y luego exporta esos valores, pero terminaba sin APPLY. El endpoint posterior se ejecuta como una petición independiente. Los valores diagnósticos podían estar disponibles durante la primera petición sin quedar confirmados para la siguiente. Se agrega APPLY seguido de comprobación de canceled() antes de exportar y una regresión estática. Este cambio sólo confirma referencias/estado de la fixture; no asigna, cancela ni modifica Bill, BillLine, Receipt, deuda, stock ni ledgers.

**Siguiente resultado requerido:** repetir el smoke y confirmar que la lectura post-cancel recupera Bill, número, referencia y estados. Sólo entonces evaluar por separado vínculo de ReceiptLine, disponibilidad de reemisión, costo después de cancelar y persistencia tras reinicio. La asimetría de fuente de los apartados 3.2 y 5 sigue siendo una hipótesis pendiente de runtime.

### 13.2 Diferenciar el productor del costo sin escribir la factura por API

La revisión estática del MyCompany 6.2 fijado identifica una vía nativa que no exige alterar datos directamente:

- `utils/Doc.lsf` define `readonly(doc)` como una condición derivada de `readonly(status(doc))` o `dataReadonly(doc)`.
- `invoicing/bills/BillReady.lsf` agrega el estado Ready (A pagar), pero no asigna `readonly(BillStatus.ready)`.
- `invoicing/bills/Bill.lsf` expone `price(BillLine)` en el formulario `bill` con `READONLYIF readonly(b)`; por fuente, Ready no lo bloquea automáticamente.
- Los productores candidatos son distintos: `PurchaseOrderReceiptCost` usa `price(OrderLine) × done / skuCoeff`; `BillReceiptCost` usa `price(BillLine) × done × rate1 / skuCoeff + extraCost`.
- `ReceiptCost.lsf` declara `cost(ReceiptLine)` como `ABSTRACT CASE`. En lsFusion 6.x, `CASE` usa por defecto `OVERRIDE FIRST`: si varias implementaciones coinciden, la última agregada se inserta al principio y tiene prioridad ([documentación oficial v6](https://docs.lsfusion.org/v6/ABSTRACT_operator/)). La composición `MyCompany.lsf` requiere `Purchase` antes de `BillReceiptCost` y marca expresamente `BillReceiptCost` como módulo que debe inicializarse después de Purchase. La fuente hace esperar que el productor de Bill prevalezca cuando ambas condiciones coinciden, pero debe confirmarse en runtime.
- La condición de `BillReceiptCost` es `billLine(l) AND NOT isCreditNote(bill(billLine(l))) AND NOT dataCost(l)`; no filtra explícitamente por `active(Bill)` ni por `NOT canceled(Bill)`. Si cancelar Bill conserva `billLine(ReceiptLine)`, ese productor podría seguir aportando costo de la factura cancelada. No clasificarlo como defecto sin medir el costo antes/después, el vínculo persistente y la regla operativa esperada.

Esto permite preparar una fixture separada con pedido a $1.000 y cambiar el precio de BillLine a $1.250 **desde el formulario nativo**, antes de aplicar Guardar. Con 2 unidades, cotización 1, coeficiente 1 y costo adicional 0, el costo basado en Bill es $2.500 y el basado en Order es $2.000. La lectura debe consultar `cost(ReceiptLine)` y `costAmount(Receipt)`/`ReceiptCostLedger` sin escribirlos. Después de cancelar Bill, capturar de nuevo costo, vínculo `billLine`, `toBillShipped` y posibilidad de reemisión; la fuente sugiere que el costo Bill puede continuar si el vínculo sigue presente.

**Límite importante:** la fuente habilita esta ruta, pero todavía no demuestra que el widget esté habilitado en el usuario, composición y runtime de Rubrova. La prueba debe inspeccionar el control visible y editable en UI, modificarlo sólo allí y luego guardar; si no está disponible, debe abortar sin sustituir el precio por API. Este caso se mantiene separado de SB-02/SB-04 para no alterar la fixture de aceptación de cancelación y reemisión.

**Fuentes fijadas:** `Doc.lsf` SHA `dbaca2bcca0ebe7ddecf018b817cefb533f99bea`; `Bill.lsf` SHA `7d32b338359c27a10cd65132063419c51e0dc2da`; `BillReady.lsf` SHA `d108be3f3bc8e095f5a20a4e92e4d5ad5c519460`; `MyCompany.lsf` SHA `b1b518bccdd0b7828b48d38a651d15c5370454ba`; `ReceiptCost.lsf` SHA `a529318beaecf70de32fa04ae66db7d931c9d542`; `PurchaseOrderReceiptCost.lsf` SHA `3293da26718d84a5666542d60d38845e7ececc5b`; `BillReceiptCost.lsf` SHA `256b6e2f0bee3463dab986328180d837382b0892`.


## 13.3 Práctica de industria, controles y política de costo recomendada

La revisión de ERP empresariales, documentación contable, auditoría pública, investigaciones y foros converge en una regla: **pedido, recepción física, factura, deuda, pago y valuación son hechos relacionados, pero separados**. La coincidencia no se fuerza cambiando uno de esos documentos para que los importes cierren.

### Conciliación de tres vías y excepciones

Microsoft Dynamics 365 documenta la conciliación de dos vías (precio de factura contra orden) y de tres vías (además, cantidad de factura contra recepciones seleccionadas). También separa la comparación de precio unitario de la comparación de totales, incluyendo cargos y descuentos. Sus tolerancias pueden definirse para la entidad legal, proveedor/grupo, artículo/grupo y combinaciones específicas. Véanse [Invoice matching overview](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-payable/accounts-payable-invoice-matching), [Three-way matching policies](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-payable/three-way-matching-policies) y [Set up matching validation](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-payable/tasks/set-up-accounts-payable-invoice-matching-validation).

Para Rubrova la conciliación debe ser por línea y separar, como mínimo:
- artículo/variante, unidad y conversión de SKU;
- cantidad facturada frente a cantidad recibida, activa y elegible;
- precio unitario neto y total de línea frente a la orden;
- descuento, flete, seguro, manipulación, impuestos recuperables/no recuperables y otros cargos;
- moneda y tipo de cambio por fecha;
- tolerancia aplicada, resultado y autorizador.

Una diferencia dentro de tolerancia puede pasar según política. Una diferencia por encima de tolerancia debe quedar en espera, mostrar su causa y requerir aprobación o documento correctivo; no debe modificar silenciosamente la orden ni la recepción. La tolerancia debe poder configurarse y versionarse por entidad, proveedor, categoría/artículo y combinación pertinente, con límite monetario además del porcentaje.

### Valuación cuando factura y orden tienen precios diferentes

No existe una única respuesta válida para todas las empresas: la política de valuación elegida y la norma contable aplicable determinan el tratamiento. La industria documenta al menos tres comportamientos:

1. **Costo provisional de recepción y diferencia pendiente.** La recepción entra al costo de la orden/estimado; un saldo transitorio GR/IR o Stock Received But Not Billed mantiene el monto no conciliado hasta la factura o su ajuste. ERPNext documenta que, si no se activa la revaluación por tasa de factura, el inventario conserva la tasa de recepción y la diferencia queda en SRBNB.
2. **Costo real de adquisición actualizado por factura.** La factura ajusta la valuación de la recepción y se reprocesan los movimientos posteriores: el stock que queda se revaloriza y el costo de lo ya vendido/consumido se corrige en COGS o gasto. ERPNext lo demuestra con 10 unidades recibidas a 100, 6 vendidas y una factura posterior a 80: al revalorizar, el inventario restante pasa de 400 a 320 y el COGS histórico de 600 a 480. El reproceso debe terminar correctamente antes de aceptar el costo.
3. **Costo estándar.** El inventario se mantiene al valor estándar definido; la diferencia entre precio de factura y estándar se registra en una cuenta de variación de precio (PPV), no cambiando el costo unitario estándar.

Los costos de flete, seguro, importación, manipulación y demás desembolsos directamente atribuibles se asignan mediante un mecanismo de costo puesto/landed cost, con base explícita (cantidad, valor, peso, volumen u otra política), sin mezclarlos indiscriminadamente con el precio unitario de factura. Fuentes: [ERPNext — rate variance and reposting](https://docs.frappe.io/erpnext/why-does-a-purchase-receipt-or-invoice-post-cogs-or-rate-variance-entries), [ERPNext — landed cost voucher](https://docs.frappe.io/erpnext/user/manual/en/landed-cost-voucher), [SAP — posting order price quantity variances](https://help.sap.com/docs/sap_erp/98eed63ea3a544af84eb972dc68b0e84/6f70b6531de6b64ce10000000a174cb4.html).

### Referencia contable argentina

La RT 54 (NUA), según el texto adoptado por el Consejo Profesional de Ciencias Económicas de CABA con vigencia informada para ejercicios iniciados desde el 1/1/2025, establece en el párrafo 103 que el costo de adquisición incluye precio neto de descuentos, aranceles e impuestos no recuperables, y costos directos para llevar el activo a la ubicación/destino previsto. Los párrafos 291–292 contemplan para bienes de cambio adquiridos costo de adquisición, costo de reposición o costo de última compra, con consistencia para cada clase salvo razones justificadas. Los párrafos 301–304 conectan la política del costo de bienes vendidos con la base usada para medir inventarios. La aplicación concreta depende del marco y jurisdicción de cada entidad y debe validarse con su profesional contable. Fuente: [RT 54 — NUA, texto adoptado por CPCECABA](https://www.consejo.org.ar/storage/attachments/RT54%20FACPCE.pdf-c1tTKvkePC.pdf). Como referencia internacional complementaria, IAS 2 incluye precio de compra, aranceles, impuestos no recuperables y costos directamente atribuibles; para bienes intercambiables contempla FIFO o promedio ponderado: [IAS 2](https://www.ifrs.org/content/dam/ifrs/publications/pdf-standards/english/2021/issued/part-a/ias-2-inventories.pdf).

**Decisión recomendada para Rubrova:** no imponer “la factura siempre reemplaza el precio de orden” como regla universal. Modelar la política por entidad legal y clase de inventario; guardar costo provisional, costo conciliado, origen del costo, moneda/tipo de cambio, cargos directos y versión de política. Mantener snapshots de documentos y registrar ajustes de valuación como movimientos trazables. La decisión inicial más simple para el piloto debe ser acordada con el contador del negocio; el sistema debe poder representar después tanto costo real/FIFO o promedio como costo estándar y costo de reposición cuando la política contable lo requiera.

### Cancelación, corrección y reemisión

La práctica de ERP líderes es revertir el efecto financiero y la conciliación de la factura, no borrar historia ni alterar por defecto la recepción física:
- Oracle Fusion indica que cancelar una factura pone en cero importes y cuotas, revierte distribuciones contables y revierte matches con calendarios/distribuciones de compra. También restringe la cancelación según pagos, bloqueos, prepagos y cierre de órdenes. La guía está en [Oracle Fusion Payables — cancel invoice](https://docs.oracle.com/en/cloud/saas/financials/24b/fappp/using-payables-invoice-to-pay.pdf).
- Microsoft Dynamics 365 indica que, si una factura ya fue contabilizada y vinculada erróneamente, primero debe revertirse o emitirse una nota de crédito; recién después se corrige la recepción. Para una diferencia parcial propone nota de crédito por la diferencia, y para devolución física una orden de devolución: [Microsoft — Can't reduce a product receipt quantity below the invoiced quantity](https://github.com/MicrosoftDocs/SupportArticles-docs/blob/main/support/dynamics-365/supply-chain/procurement/cant-correct-product-receipt-quantity-below-invoiced.md).
- SAP con verificación de factura basada en recepción requiere cancelar la factura o mantener la referencia documental al registrar una nueva recepción/devolución; permite configurar si una recepción puede revertirse con factura ya contabilizada: [SAP — Return delivery in GR-based invoice verification](https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE/91b21005dded4984bcccf4a69ae1300c/eb63bd534f22b44ce10000000a174cb4.html).

Por tanto, si sólo estaba mal el precio o el documento del proveedor, Rubrova debe cancelar/revertir o corregir mediante nota de crédito y nueva factura, liberando el match financiero anterior sin tocar el stock recibido. Si la mercadería realmente se devuelve o la recepción se registró mal, se crea además una devolución/reversión física independiente, con su propio movimiento de inventario. El documento cancelado permanece auditable y la nueva factura debe tener nueva identidad/numeración, referencia a la corrección anterior y una única asignación activa de cantidades. Nunca se debe duplicar el cobro/pago ni facturar dos veces la misma cantidad recibida.

**Riesgo específico del MyCompany 6.2 que debe conservarse abierto:** la fuente PurchaseOrderBillReceipt descarta una ReceiptLine si billLine(ReceiptLine) ya tiene cualquier BillLine, sin comprobar si esa Bill sigue activa; PurchaseOrderBill.billed, por su parte, sí excluye Bills canceladas. La relación parece quedar como referencia histórica cuando se cancela. Esto podría impedir la reemisión delivered aunque el pedido vuelva a mostrar cantidad facturable. La solución no es borrar el vínculo histórico: primero probar el ciclo; si se confirma, implementar una liberación/estado de match cancelado estrecha y trazable o una corrección compatible con el modelo nativo.

### Control interno y gestión de excepciones

La investigación de la Independent Commission Against Corruption de New South Wales recomienda la conciliación de tres vías, independencia entre quien solicita/crea la orden, quien certifica recepción y quien procesa pago, y pruebas de estrés del circuito de rechazo y reenvío de facturas. Advierte que una factura rechazada debe regresar por el flujo correcto y volver a pasar por cuentas por pagar, no saltarse controles al reenviarse: [Safeguarding Public Money (2014)](https://www.icac.nsw.gov.au/ArticleDocuments/232/Safeguarding%20public%20money%2C%20The%20importance%20of%20controlling%20invoice%20payments.pdf.aspx).

### Investigación y uso de IA

- Westerski et al., *Explainable anomaly detection for procurement fraud identification — lessons from practical deployments* (2021), estudió cuatro años y aproximadamente 216.000 transacciones de una organización pública de Singapur, formalizó 48 indicadores y reportó 67,1% de precisión@20 para el conjunto completo de indicadores PACE 2.0. Los autores describen puntuaciones explicables para que un auditor investigue; no es una aprobación automática de compras o facturas. [Preprint del artículo](https://www.adamwesterski.com/files/publications/itor2021/explainable_procurement_itor2021_preprint.pdf).
- *Automated invoice processing: Machine learning-based information extraction for long tail suppliers* (2023) observa que los proveedores frecuentes dominan los datos de entrenamiento y que ese sesgo cambia el rendimiento entre modelos. Para Rubrova implica evaluar OCR/extracción también con proveedores nuevos, diseños poco frecuentes, escaneos y documentos argentinos, y dejar valores extraídos como propuestas revisables: [Intelligent Systems with Applications, 20 (2023), 200285](https://www.sciencedirect.com/science/article/pii/S2667305323001102).
- En el [foro de Frappe sobre diferencias de precio](https://discuss.frappe.io/t/price-difference-account/160116), usuarios aconsejan landed cost o la opción de recalcular con la tasa de factura; uno advierte que en ERPNext v15 el reproceso podía ejecutarse en cola y no se debe generalizar a v16 sin probar. En el [caso de discrepancia por moneda y cantidad recibida](https://discuss.frappe.io/t/incorrect-stock-valuation-due-to-mismatch-in-purchase-invoice-and-purchase-receipt/162727), la comunidad propone nota de débito/crédito por la cantidad no recibida. Son experiencias útiles para detectar casos límite, no autoridad normativa.

**Aplicación a Rubrova:** IA puede extraer proveedor, número, fecha, moneda, líneas, unidades, cantidades, precios, descuentos y cargos; sugerir coincidencias contra pedido/recepción y destacar anomalías explicables (precio fuera de tolerancia, factura duplicada, recepción faltante, proveedor inusual, cambio de cuenta o UOM incongruente). Un responsable confirma, aprueba o devuelve. IA nunca confirma la Bill, modifica la recepción, calcula un ajuste definitivo de inventario ni registra pagos por su cuenta.

### Pruebas de aceptación derivadas de la industria

1. **Match normal:** PO, dos recepciones parciales y factura parcial; comprobar cantidades acumuladas, vínculos por línea, moneda y saldo abierto.
2. **Diferencia tolerable/no tolerable:** precio y cargos por separado; dentro de tolerancia pasa según política; fuera queda en hold con razón y autorización auditada.
3. **Variación de precio discriminante:** PO $1.000, factura $1.250, dos unidades, tipo de cambio 1 y costo adicional 0. Registrar el costo calculado por cada productor y compararlo con el resultado de ReceiptCost; nunca usar el caso de precios iguales como prueba de precedencia.
4. **Unidades ya vendidas:** repetir con una unidad todavía en stock y otra consumida/vendida; verificar inventario restante, COGS/variación y reproceso/persistencia.
5. **Cancelación sin devolución física:** cancelar/revertir la factura, conservar Receipt Done/activa y stock; el match de factura debe liberarse y la reemisión sólo debe consumir una vez las mismas cantidades recibidas.
6. **Corrección parcial y devolución física:** nota de crédito por precio/cantidad facturada incorrecta; si hubo devolución real, registrar aparte la salida física y comprobar GR/IR o cuenta transitoria.
7. **Reinicio y duplicados:** reiniciar servidor, reconsultar vínculos/ledgers, reintentar requests con igual idempotency key y comprobar que no aparecen dos Bills, dos pagos ni dos efectos de stock.



## 14. Lecturas relacionadas

- [ReceiptLifecycle](ReceiptLifecycle.md), [PurchaseOrder](PurchaseOrder.md), [Bill](Bill.md).
- [Mapa de compras y reposición](../MYCOMPANY_6_2_PURCHASE_REPLENISHMENT_MAP.md).
- [Mapa de facturación, deuda, pagos y cuentas](../MYCOMPANY_6_2_INVOICING_LEDGER_MAP.md).
- [Inventory ledgers](../MYCOMPANY_6_2_INVENTORY_LEDGER_MAP.md).
- [MyCompany root composition](../../../vendor/mycompany/src/main/lsfusion/MyCompany.lsf).
- [lsFusion ABSTRACT CASE 6.x](https://docs.lsfusion.org/v6/ABSTRACT_operator/).

**Definición de terminado:** quien modifique una factura o pago puede identificar el módulo dueño, el vínculo documental con pedido/recepción, la deuda imputada, el movimiento de cuenta, la regla de costo/currency que se aplica y la prueba que debe volver a pasar.


### REP-078 — Run #654: cancelación confirmada y bloqueo de reemisión reproducido

El [run #654](https://github.com/JavierGrecco/Rubrova/actions/runs/46224941275), SHA `79cf8547a1a6f9aa726a11db92f16dcd570c44a1`, pasó prevalidación, Windows, compilación principal, reempaquetado secundario, verificación de archivos y publicación de artefactos. Se publicaron `server.jar`, `logics.jar` y `client.war`. El servidor nativo macOS ARM64 terminó de iniciar, cargó 723 módulos y autenticó la UI.

Playwright creó y guardó la Bill `PDP/000001` desde la acción/pantalla nativa. La lectura independiente previa a cancelar confirmó una sola Bill por Order y por referencia, BillLine qty=2 / price=$1.000, relación con OrderLine y ReceiptLine y costo observado $2.000.

La UI ejecutó `Cancelar factura`; la lectura independiente posterior confirmó `canceled(Bill)=true`, número `PDP/000001`, referencia y pertenencia al pedido. También observó Receipt activa/Done, stock 12 sin cambio (10→12 por la recepción física), vínculo BillLine↔ReceiptLine conservado, `billed(OrderLine)=0` y `toBillShipped(Order)=0`. El costo de recepción continuó en $2.000. El monto no discrimina productor de costo porque pedido y factura tenían ambos precio $1.000.

**El job macOS terminó en failure por una aserción del inspector, no por la cancelación:** el endpoint de cancelación exportaba `Purchase.in(Order, Bill)` como entero `1`, mientras el test exigía el booleano `true`. La sonda pre-cancelación ya normalizaba esa relación con `> 0`. Además, `active(Bill)` falso se serializa como NULL/ausencia en lsFusion; el estado cancelado verdadero se lee por separado. Se normalizan ambas expectativas y se agregan regresiones para que la prueba no confunda tipo de dato con estado documental.

**Hallazgo funcional confirmado:** aunque la factura cancelada deja de sumar en `billed(OrderLine)`, el vínculo `billLine(ReceiptLine)` sigue presente. `PurchaseOrderBillReceipt.toBillShipped` filtra `NOT billLine(ReceiptLine)` sin comprobar si la Bill relacionada está cancelada. Por eso la recepción física de 2 unidades no vuelve a estar disponible para facturación delivered. No borrar la relación para hacer pasar la prueba: se necesita modelar un match histórico cancelado y una nueva asignación activa, o una solución equivalente trazable y compatible con el modelo nativo.

**Siguiente trabajo:** (1) corregir sólo el contrato de la sonda y repetir el smoke para verificar toda la secuencia de cancelación; (2) diseñar la reemisión sin perder la referencia histórica, inspeccionando la macro `defineDocLineRelation`, los consumidores de `billLine(ReceiptLine)` y las acciones `fill/createBill`; (3) probar una factura sustituta en fixture separada; (4) medir costo diferencial desde UI; (5) verificar todo tras reinicio. La ejecución #654 no acepta reemisión, costo diferencial ni persistencia tras reinicio.


### REP-079 — Run #669: cancelación revalidada y bloqueo delivered confirmado

El [run #669](https://github.com/JavierGrecco/Rubrova/actions/runs/46301121593), SHA `bf0ba29cd33f22a485ef422b8922651eb85f9582`, completó prevalidación, validación Windows, compilación/empaquetado y smoke nativo macOS ARM64. La revalidación corrigió la expectativa del inspector para relaciones que lsFusion devuelve como conteos numéricos y separó el stock previo a recepción (10) del stock persistido tras recibir dos unidades (12).

El smoke volvió a ejecutar el flujo nativo de factura y confirmó cancelación mediante lectura independiente. Receipt sigue activa/Done; cancelar Bill no revirtió el movimiento físico. El vínculo singular ReceiptLine→BillLine continúa apuntando a la línea de la factura cancelada; `billed(OrderLine)` deja de contarla, pero `toBillShipped(Order)` continúa en cero. El marcador `UI_SUPPLIER_BILL_DELIVERED_REISSUE_BLOCKED=true` es resultado diagnóstico esperado, no aceptación de reemisión.

La fuente fijada fue contrastada nuevamente. `defineDocLineRelation` genera una referencia persistente singular indexada; `PurchaseOrderBillReceipt.toBillShipped` exige `NOT billLine(ReceiptLine)`; `BillCanceled.cancel` sólo marca cancelación en NEWSESSION. Los consumidores afectados son `BillReceipt.done(BillLine)`, `BillReceiptCost.cost(ReceiptLine)` y `BillReceiptCostService.extraCost(ReceiptLine)`. No alcanza con relajar el filtro ni reasignar el puntero sin preservar el match anterior.

Se agrega la ficha individual [PurchaseOrderBillReceipt](PurchaseOrderBillReceipt.md), con ruta exacta, dependencias, consumidores, contrato, y matriz RI-01…RI-11. **SB-04 queda confirmado**; **SB-05 (persistencia de ambas facturas y la historia tras reinicio) sigue pendiente**; **SB-06 (crear Bill2 nativa) sigue bloqueado y no se implementó**; **SB-07 (costo diferencial) permanece pendiente**. La extensión candidata amplía `toBill(Order)` y `fill(Bill,Order)` en un módulo Rubrova aislado, con historia tipada append-only. Antes de escribir la lógica se deben probar orden de ABSTRACT LIST, CHANGED/PREV/DROPPED, atomicidad/rollback, recepción inmediata, consumidores de costo y concurrencia.

Linux nativo y Docker/Linux permanecieron omitidos/no bloqueantes. Tampoco se probó offline, bloqueo de egreso, hardware, fiscalidad argentina ni operación comercial real.


### REP-080 — Aclaración de hook y configuración AutoReceipt posterior a #669

La documentación de lsFusion 6.x confirma que `ABSTRACT LIST` ejecuta sus implementaciones en secuencia y agrega nuevas implementaciones al final por defecto. Para `fill(Bill,Order)`, una extensión adicional se ejecutará después del llenado ordered/delivered nativo. La prueba pendiente es el límite transaccional del formulario docked y su cancelación, no el orden abstracto.

El run #669 observó costo de recepción ARS 2.000 después de cancelar Bill1 porque `billLine(ReceiptLine)` aún apunta a la BillLine cancelada. No hay evidencia de recalculo con un sustituto de precio distinto.

**Precondición nueva:** verificar `autoCreateReceipt(type(Bill))` del BillType que usa Purchase delivered. `BillReceipt.lsf` crea automáticamente una Receipt inmediata/Done desde Bill Ready si la opción está activa; eso puede duplicar la recepción física. La fixture de CI la desactiva a NULL. La integración no debe cambiar el flag global en caliente; si está activo, tratar el tipo como incompatible hasta diseñar y probar un tipo de factura separado.


### REP-081 — CostLedger y costo tras cambio de BillLine

La lectura de `ReceiptCost.lsf` muestra `ReceiptCostLedger` como AGGR de ReceiptLines Done con Receipt activa; su `calcAmount` consume `cost(ReceiptLine)`. `InCostLedger.amount` es MATERIALIZED. La fórmula de `BillReceiptCost.cost` utiliza el BillLine vigente y el servicio adicional utiliza el mismo puntero. Esto no demuestra todavía que el importe materializado del ledger se actualice automáticamente al reasignar ReceiptLine→BillLine.

RI-08 debe consultar tanto `cost(ReceiptLine)` como el registro `ReceiptCostLedger` y sus agregados por ubicación/producto con precios PO $1.000 / Bill1 $1.000 / Bill2 $1.250. No escribir el importe materializado ni compensar el ledger manualmente; primero determinar el efecto nativo y la política de valuación correcta.


### REP-082 — Guardas de costo manual y distribución de servicios

El test de reemisión debe comprobar que `dataCost(ReceiptLine)` es NULL antes de comparar PO/Bill1/Bill2: `ReceiptCost.cost` prioriza el dato manual y `BillReceiptCost.cost` sólo se aplica cuando ese override no existe. Las líneas de servicio se deben cubrir aparte porque `BillReceiptCostService.extraCost` usa `costAllocated(billLine(ReceiptLine))`. No borrar datos manuales ni recalcular ledgers para forzar el resultado.


### REP-083 — Historial tipado, eventos y origen de ReceiptLine

La issue #20 identifica dos capas para la trazabilidad: reutilizar `defineDocHistoryLineProperty` para mostrar el cambio del puntero en el historial visual de Receipt, y añadir una entidad Rubrova con referencias tipadas a ReceiptLine, BillLine anterior/nueva, fecha, usuario y operación. El macro genérico `defineHistoryProperty` omite registros cuando `disableHistory()` está activo; por eso sólo es la vista legible, no la fuente autoritativa.

`PREV/CHANGED` se compara con el estado inicial de la sesión; Bill1→Bill2 debe ser una única transición en la sesión que confirma Bill2. Los eventos deben proteger ReceiptLine eliminadas con `IS ReceiptLine` y considerar `DROPPED`. Se prueban el descarte del formulario antes de guardar, `disableHistory=false/true` y la persistencia tipada. La reasignación y la fila de historia deben compartir transacción.

Se precisa el riesgo de AutoReceipt: al habilitarlo, BillReceipt genera una Receipt inmediata/Done; al cancelar Bill, su evento también puede cancelar la Receipt relacionada si cumple `in(Bill,Receipt)` y `countBill(Receipt)=1`. La extensión debe excluir `immediate(receipt(rl))`; tener OrderLine no distingue una Receipt normal de una creada desde Bill porque BillReceipt copia la OrderLine a la última.


### REP-084 — Run #670: cancelación Supplier Bill revalidada en main

El [run #670](https://github.com/JavierGrecco/Rubrova/actions/runs/46304407048) validó sobre main SHA `5ac7d9941e0ff240d6b6a3d65f1cd11002a5a4b7` el flujo de factura mediante UI nativa. La preparación confirmó orden `ZKP/000004`, Receipt `PIC/000004` activa/Done de 2 unidades y stock 10→12. Se creó Bill `PDP/000001`, qty=2 y precio ARS 1.000, ligada a OrderLine y ReceiptLine. Tras pulsar la acción nativa de cancelar, una lectura independiente confirmó `canceled(Bill)=true`, Receipt activa/Done y stock aún en 12.

La relación singular `billLine(ReceiptLine)` siguió asignada a la BillLine cancelada. La cantidad `billed(OrderLine)` quedó en cero, pero `toBillShipped(Order)` siguió en cero porque excluye ReceiptLines que todavía tienen `billLine`. El marcador `UI_SUPPLIER_BILL_DELIVERED_REISSUE_BLOCKED=true` sigue siendo el resultado esperado de diagnóstico. **#670 no implementa ni acepta Bill2.**

El costo observado fue ARS 2.000 antes y después de cancelar; tanto OrderLine como BillLine valían ARS 1.000. Ese escenario no distingue si domina el productor de costo por pedido o el de Bill. No se cambió costo ni ledger.

El mismo workflow aceptó preflight, Windows, build/packaging, UI POS, smoke nativo macOS ARM64, apagado ordenado y persistencia general del entorno después de reiniciar. No contiene una prueba específica de Bill1/Bill2 más historial tras restart. Linux nativo y Docker/Linux fueron omitidos. Offline no se probó y el egreso no estuvo bloqueado.


### REP-085 — Ciclo de sesión de createBill y aceptación del formulario

La lectura de `PurchaseOrderBill.lsf` demuestra que la acción nativa aplica la sesión de la orden y luego ejecuta la creación dentro de `NEWSESSION`. En ese contexto crea Bill/OrderLines, ejecuta `fill(Bill,Order)`, `executeLocalEvents()` y abre el formulario `SHOW bill OBJECTS b = nb DOCKED`. La reemisión debe permanecer en la implementación Rubrova de `fill(Bill,Order)`; no copiar `createBill` ni abrir HTTP interno.

La documentación oficial v6 describe `SHOW` como síncrono por defecto (`WAIT`), y la opción `DOCKED` como presentación acoplada. El formulario puede ser propietario de la NEWSESSION y sus controles Save/Cancel aplican o descartan esa sesión. Esta es la base técnica para hacer atómica la Bill2, el puntero ReceiptLine→BillLine y el match tipado, pero no sustituye la prueba runtime exacta.

Se agrega RI-13: guardar, cancelar, cerrar sin guardar, verificar eventos y dos sesiones concurrentes. RI-13b es gate crítico: descartar Bill2 debe dejar inexistentes la factura sustituta, reasignación y fila histórica.


### REP-086 — Aislamiento transaccional del Guardar y concurrencia de reemisión

La documentación v6 establece que APPLY usa por defecto el nivel de aislamiento configurado en la base; SERIALIZABLE debe solicitarse explícitamente. El createBill upstream tiene un APPLY inicial para la orden y después crea Bill2 en NEWSESSION, pero el Guardar del formulario DOCKED no tiene un APPLY SERIALIZABLE visible en esa acción. No asumir que la relación singular o NEWSESSION impiden dos Bill2 concurrentes.

El precedente de Rubrova es APPLY SERIALIZABLE en reintegros acumulados POS, probado con dos peticiones concurrentes. La lectura de la documentación oficial v6 precisa que `APPLY BEFORE` ocurre antes de iniciar la transacción y no cambia el aislamiento del Guardar estándar; `APPLY` del formulario ocurre dentro de la transacción ya iniciada y `APPLY AFTER` después de un commit exitoso. Por lo tanto, no se adopta `APPLY BEFORE` como interruptor de aislamiento.

El snapshot 6.2 confirma que el Guardar nativo del formulario Bill usa context.apply() sin declarar explícitamente aislamiento serializable. Este dato es relevante para una futura reemisión concurrente, pero no bloquea la primera versión de retail interno. El experimento de reemplazar System.formApply mediante una fixture CI no cargó: el parser rechazó la referencia calificada System.formApply(). Se retiró del camino de CI y no se trasladará a producción.

La reemisión se aplaza junto con el issue #20 hasta que exista una necesidad comercial concreta de facturación de proveedores/costo diferencial. La prioridad presente es registrar compras y recepciones internas, costo de mercadería, caja y gastos sin depender de ese flujo.

El snapshot vendorizado de lsFusion 6.2 confirma el mecanismo: `DataSession.transactApply` revierte y vuelve a invocarse cuando una `SQLHandledException` autoriza `repeatApply`. `SQLConflictException` cubre `UPDATE_CONFLICT`/`DEAD_LOCK` y hereda el comportamiento repetible; `SQLTimeoutException` repite `TIMEOUT`/`TRANSACTTIMEOUT` pero no `CANCEL`; `SQLRetryException` aplica el límite `TooMuchRetryAttempts`. En transacción timeout el servidor puede limitar los intentos automáticos o solicitar confirmación al usuario. Por ello no es correcto describirlo como retry ilimitado ni como retry silencioso para todo error.

Bill2, la reasignación y el match tipado deben ser sólo cambios transaccionales repetibles; no deben provocar HTTP, correo, impresión ni otros efectos externos dentro del APPLY. Véanse las referencias a `DataSession.java` y las excepciones específicas en §18 de [PurchaseOrderBillReceipt](PurchaseOrderBillReceipt.md). RI-14a…e sigue siendo gate crítico.

### REP-081 — Factura nativa en UI dentro del smoke Linux #50782639107, 21 de diciembre de 2026

La corrida [#50782639107](https://github.com/JavierGrecco/Rubrova/actions/runs/50782639107) confirmó que Playwright puede navegar a Órdenes de compra, abrir el pedido de fixture por referencia, ejecutar la acción nativa `createBill(o)` / «Crear factura», abrir el formulario Bill y guardar desde el control nativo. La lectura independiente posterior comprobó que la Bill persistió, quedó vinculada al pedido/ReceiptLine, conservó cantidades y costo, y la ruta de cancelación fue ejecutada con consulta posterior.

**Frontera que aún no cubre esta prueba:** la preparación del pedido/recepción delivered se hizo con `rubrovaPrepareSupplierBillDeliveredReceiptApi`; la UI no creó el pedido ni recibió la mercadería en ese recorrido. Tampoco se resolvió el bloqueo de reemisión delivered tras cancelar: el vínculo singular ReceiptLine→BillLine sigue siendo histórico y no debe borrarse para forzar una Bill sustituta. No declarar aceptado el ciclo completo de proveedor/pedido/recepción/factura/pago hasta que el pedido y la recepción puedan hacerse desde formularios y la reemisión esté resuelta con historia append-only y conciliación de costos.
