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

**Estado actual:** las responsabilidades y relaciones de 37 módulos MyCompany están documentadas. La recepción parcial previa a la factura está comprobada en runtime: pedido de 3 unidades a $1.000, Receipt original Done=2, reserva reemplazante Ready=1, `toBillShipped=2` y stock 10→12. En el run #645 se comprobó además la creación nativa de Bill, numeración `PDP/000001`, relación con pedido/ReceiptLine y costo observado de $2.000. La cancelación fue ejecutada desde UI, pero el endpoint posterior todavía no confirmó el estado persistido; por tanto **el ciclo completo de Bill sigue sin aceptación**.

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
| SB-04 Cancelar Bill y medir disponibilidad | Bill activa de SB-03; Receipt Done original sin cambios | UI autenticada: acción nativa `PROPERTY(cancel(b))`; luego lectura CI independiente y repetida | Bill cancelada e inactiva; Receipt permanece activa/Done; stock no cambia; observar vínculo `billLine(ReceiptLine)`, `toBillShipped`, `billed(OrderLine)), `toBill(Order)` y costo | **No aceptado en #645.** Playwright pulsó Cancelar factura y el control desapareció, pero la sonda posterior devolvió sólo datos de PO/Receipt y no informó el estado de Bill. No se presume que el clic pruebe la cancelación. |
| SB-05 Persistencia tras reinicio | SB-04 ya completado y sus identidades/capturas persistidas | Reiniciar servidor manteniendo PostgreSQL; ejecutar sólo endpoints de lectura | Mismos números, estados, vínculos, cantidades, costo y stock; ninguna creación/cancelación repetida | **Pendiente.** El smoke no alcanzó la fase de persistencia de Bill; #645 se detuvo en la lectura posterior a Cancelar. |
| SB-06 Reemisión real | Resultado de SB-04 conocido y regla operativa de cancelación definida | Volver a la orden y usar UI/acción nativa disponible; no insertar BillLine ni limpiar enlaces por SQL/API | Determinar si la ReceiptLine cancelada vuelve a ser facturable y si puede crearse una Bill sustituta sin duplicar cantidad, costo o stock | **No diseñada para ejecutar aún.** Primero medir SB-04 y revisar la regla funcional |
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

## 14. Lecturas relacionadas

- [ReceiptLifecycle](ReceiptLifecycle.md), [PurchaseOrder](PurchaseOrder.md), [Bill](Bill.md).
- [Mapa de compras y reposición](../MYCOMPANY_6_2_PURCHASE_REPLENISHMENT_MAP.md).
- [Mapa de facturación, deuda, pagos y cuentas](../MYCOMPANY_6_2_INVOICING_LEDGER_MAP.md).
- [Inventory ledgers](../MYCOMPANY_6_2_INVENTORY_LEDGER_MAP.md).
- [MyCompany root composition](../../../vendor/mycompany/src/main/lsfusion/MyCompany.lsf).
- [lsFusion ABSTRACT CASE 6.x](https://docs.lsfusion.org/v6/ABSTRACT_operator/).

**Definición de terminado:** quien modifique una factura o pago puede identificar el módulo dueño, el vínculo documental con pedido/recepción, la deuda imputada, el movimiento de cuenta, la regla de costo/currency que se aplica y la prueba que debe volver a pasar.
