# Crédito/fiado, consignación y ventas mayoristas

**Revisión:** 8 de diciembre de 2026  
**Ámbito:** Rubrova Retail y canales comerciales  
**Estado general:** investigación upstream completada para el diseño funcional; las tres capacidades requieren integración propia y aceptación runtime antes de anunciarse como disponibles.

Esta ficha define tres operaciones que no deben confundirse:

- **Fiado:** Rubrova entrega una venta a un cliente identificado y el cobro queda pendiente o parcial.
- **Consignación:** Rubrova entrega mercadería a un negocio receptor, pero conserva la propiedad y el inventario hasta que el receptor rinde lo que vendió.
- **Mayorista:** Rubrova vende a otro comercio con condiciones comerciales, precios, cantidades, entregas y cobros B2B.

## 1. Investigación de MyCompany 6.2: capacidades reutilizables y brechas

### Fiado y cuenta corriente

MyCompany sí aporta una base de deuda comercial:

| Módulo | Evidencia en fuente | Reutilización |
|---|---|---|
| `InvoiceDebt` | Extiende `Invoice` como `OutgoingDebt`, calcula importe, pagado y saldo; permite aplicar cobros y marca la factura pagada al cubrir el importe | La venta sigue siendo el documento original de la deuda |
| `Debt` | Modelo común `IncomingDebt`/`OutgoingDebt`, importe, saldo, vencimiento, empresa y socio; relación `paid` | Reutilizar para cuenta corriente; no duplicar el saldo |
| `DebtPartner` | Saldo por socio, saldo vencido, moneda y consulta de documentos | Ficha de cuenta corriente y seguimiento por cliente |
| `IncomingPayment` + `IncomingPaymentDebt` | Recibo de cobro, fecha, cuenta, caja/banco, referencia y aplicación a deudas abiertas | Registrar cada pago parcial y su imputación |
| `PaymentTerms` + `PaymentTermsSales` | Condiciones de pago en días asociadas al cliente y fecha de vencimiento | Plazo, vencimiento y alertas |
| `SessionPayment` | Distribuye pagos por medio en el turno; permite consultar importes por caja y turno | Conciliación de cobros en caja |
| `PosDashboardPayment` | En el POS estándar, bloquea confirmar cuando el total cargado no cubre la venta (`change(i) < 0`) | Debe crearse un camino de crédito autorizado; no basta habilitar un botón o medio de pago |

**Conclusión:** existen las piezas de deuda, cobro, saldo y vencimiento, pero el flujo POS estándar exige cubrir el total antes de confirmar. No hay una autorización de fiado por encargado, límite operativo por cliente y ruta de pago parcial dentro del POS configuradas como política Rubrova.

### Precio del fiado al pagar: política Rubrova

El requisito comercial es que el saldo de mercadería fiada se calcule con el precio vigente al momento del pago. Esta regla debe ser visible y nunca reescribir el precio histórico de la venta.

La implementación usará una **política de actualización de saldo** seleccionable por negocio/cliente, con el comportamiento acordado por defecto:

1. La venta original conserva artículos, cantidades, unidad, fecha y precio de origen inmutables.
2. Antes de cada pago, Rubrova consulta el precio vigente que corresponde a ese cliente (lista/tipo de precio y fecha del pago).
3. Calcula la actualización del saldo pendiente y la muestra separada: saldo anterior, valor actualizado, diferencia por actualización, importe que se paga y saldo posterior.
4. El cliente recibe un detalle de los artículos pendientes y el precio aplicado a la fecha del pago. Se guarda una copia de los precios, cantidades y regla usados en esa liquidación.
5. El historial conserva cada actualización y cada pago. No se edita la factura original ni se oculta una diferencia dentro de un cobro.
6. El negocio puede pactar por cliente una regla de precio fijo de origen o precio vigente al pago. El sistema nunca cambia una deuda ya acordada sin dejar visible la regla y la diferencia.

**Decisión técnica pendiente antes del LSF:** determinar si la actualización se representa como un débito/crédito complementario dentro de `Debt` o como una liquidación propia de unidades pendientes integrada con `IncomingPayment`. No se debe revalorizar directamente `sourceAmount(Invoice)` ni alterar una factura histórica: los pagos anteriores, conciliaciones y reportes quedarían ambiguos. Se exige una prueba de varios pagos parciales, cambios al alza/baja de precio, descuentos, devoluciones y redondeo antes de cerrar el contrato de datos.

### Consignación

La revisión no encontró un módulo completo de consignación en MyCompany 6.2. Sí existen elementos reutilizables:

- `Inventory.Location`: depósitos con empresa propietaria, jerarquía, dirección y saldo del ledger.
- `ShipmentType`/`ShipmentInitial`: tipo de movimiento; el tipo `Transfer` se configura como traslado interno entre ubicaciones.
- `Shipment`/`ShipmentInv`: documento y ledger de inventario que registran origen, destino, socio, producto y cantidad.
- `ShipmentDone`: finalización del movimiento y fecha de ejecución.
- `ShipmentAcceptance`: confirmación de recepción en destino cuando quien recibe tiene acceso a esa ubicación.
- `SalesOrder`, `InvoiceShipment` y `SalesOrderInvoiceShipment`: documentos para registrar y facturar lo efectivamente vendido.

**Conclusión:** podemos conservar la mercadería consignada como stock propio moviéndola a una ubicación externa asignada al negocio receptor. La base no proporciona por sí sola contrato de consignación, rendición periódica de ventas, comisión, pagos netos, retorno de sobrantes ni conciliación de faltantes. Eso debe desarrollarse en Rubrova.

### Ventas mayoristas

MyCompany ya trae un circuito B2B mucho más completo:

| Módulo | Capacidad nativa | Uso en Rubrova |
|---|---|---|
| `SalesOrder` / `SalesOrderConfirmed` | Pedido con cliente, empresa, depósito, moneda, condiciones, representante, dirección, líneas y total | Cotización/pedido mayorista |
| `SalesOrderDebt` + `DebtPartner` | Consulta de deuda y vencimiento del cliente | Seguimiento de la cuenta corriente B2B |
| `SalesPriceType` + `SalesPriceTypeInitial` | Tipos Wholesale, Retail y Promotional; el socio puede tener un tipo de precio | Diferenciar cliente minorista y mayorista |
| `SalesPricelist` + `SalesPricelistValue` | Listas por artículo/tipo de precio, moneda, vigencia y precios versionados por fecha | Tarifarios mayoristas por segmento/cliente |
| `SalesPricelistType` | Tipos de lista y cálculo de margen/markup | Administración de listas sin tabla paralela |
| `PaymentTermsSales` | Plazos asociados al cliente | Condiciones de pago mayoristas |
| `SalesOrderShipment` + `ShipmentInv` | Reserva, picking/expedición y entrega parcial | Preparación y despacho de pedidos |
| `SalesOrderInvoice` + `SalesOrderInvoiceShipment` | Facturación por cantidad pedida o entregada | Facturar según la política acordada |
| `SalesOrderPack` / `ItemSalesPack` | Paquetes, unidades y búsqueda por código | Bultos, cajas y unidades de venta |

**Conclusión:** la venta mayorista es principalmente configuración e integración de la base nativa, más una experiencia Rubrova y reglas que falten. No se debe construir un segundo catálogo de precios o pedidos.

## 1.1 Fidelización mayorista y puntos por cobros aplicados

Las listas Wholesale, el PriceType del cliente, los descuentos por volumen y las condiciones de pago son reglas de precio/crédito; no son puntos ni cashback. La fidelización B2B debe vincularse al mismo Partner/empresa y a un programa Wholesale separado del programa minorista.

La acumulación mayorista se reconoce proporcionalmente cuando los cobros entrantes se aplican a la deuda de la factura. Una orden, remito, factura fiada o deuda vencida aún no cobrada no otorga puntos. Los pagos parciales generan acumulación por el tramo elegible efectivamente cobrado, con clave idempotente asociada al documento de cobro/aplicación. Una devolución o nota de crédito revierte la fracción correspondiente al importe efectivamente devuelto, sin alterar el precio histórico acordado ni modificar las listas.

El nivel mayorista puede habilitar beneficios futuros (puntos extra, premio logístico o condición promocional no contractual), pero nunca reescribe automáticamente un precio de contrato, el crédito aprobado o un descuento ya congelado en un pedido/factura.

La política mayorista es una estrategia separada y configurable del local/empresa: reglas, topes, presupuesto, segmentos y medición no se copian del programa minorista. Se mantiene Disabled por defecto y el nivel/beneficio mayorista no cambia un precio de contrato ni el límite de crédito. El dueño define guardrails; el gerente del local sólo modifica su ámbito.

**Estado:** diseño, no función disponible. Ver [Fidelización, puntos y cashback](RETAIL_LOYALTY_AND_CASHBACK.md) para ledger, reglas, escenarios y fases de implementación.

## 2. Diseño funcional Rubrova: Fiado

### Flujo de venta

1. El operador identifica al cliente; no se permite fiado contra el cliente genérico `unknown`.
2. El POS muestra saldo actual, deuda vencida, límite, disponible y últimos movimientos.
3. El operador solicita dejar toda o parte de la venta pendiente.
4. Rubrova valida que el cliente esté habilitado, que el límite no se exceda, que no exista una suspensión por mora y que el plazo esté dentro de la política.
5. Un usuario con rol `Encargado`, `Gerente` o `Administrador` autoriza la operación. La autorización registra solicitante, aprobador, cliente, venta, importe, plazo, sucursal, caja y turno. El mismo usuario no se autoaprueba cuando se requiere excepción.
6. La venta y su salida de inventario se confirman una sola vez. El pago parcial, si existe, se registra como cobro real; el resto queda pendiente.
7. Se emite ticket comercial interno con total, pagado, saldo pendiente, regla de actualización de precio y referencia de cuenta.

### Seguimiento y pago

La cuenta del cliente muestra:

- saldo actual y vencido;
- límite y disponible;
- documentos por fecha, sucursal, caja, vendedor y estado;
- artículos, cantidades, precios de origen y precios vigentes;
- vencimientos, promesas de pago, notas y contactos;
- pagos parciales, medios, cuentas, recibos, usuario que los registró e imputación a ventas;
- actualizaciones de precio, regla aplicada, diferencia y saldo antes/después;
- devoluciones y notas de crédito que reducen el saldo;
- antigüedad de deuda (no vencido, 1–7, 8–15, 16–30, 31–60, más de 60 días; los rangos serán configurables).

Los pagos se registran con el documento nativo de `IncomingPayment` y se imputan a las deudas correspondientes. Por defecto se sugiere FIFO (vencida más antigua primero), pero un usuario autorizado puede elegir documentos. No se permite un pago sin recibo ni una imputación superior al saldo vigente.

### Permisos y límites

- Cajero/vendedor: solicita el fiado y consulta sólo la información habilitada.
- Encargado/gerente/administrador: autoriza, puede ajustar límites dentro de su alcance y registra excepciones justificadas.
- Administración/propietario: define límites máximos, morosidad, plazos, políticas de precio y permisos.
- La validación ocurre en servidor dentro de la transacción. Ocultar el botón no es un control suficiente.
- La aprobación y el evento de auditoría se consumen una sola vez y quedan vinculados a la venta exacta.
- Deben existir límites por cliente, por sucursal y opcionalmente por grupo económico; alertas por mora y concentración de crédito.

## 3. Diseño funcional Rubrova: Consignación

### Alta y salida

1. Alta del comercio receptor como socio, con contrato, contacto, período de rendición y comisión.
2. Creación/selección de ubicación externa `Consignación — [socio/local]`, bajo la misma empresa propietaria. El stock que sale sigue siendo stock del consignador.
3. Documento de transferencia desde el depósito propio a la ubicación externa. El receptor acepta cantidad y estado de los productos.
4. No se reconoce una venta ni una cuenta por cobrar por la mera entrega en consignación.

### Rendición y liquidación

El socio presenta una rendición para un período. Cada renglón incluye artículo, lote/unidad, cantidad inicial, ventas del período, devoluciones, faltantes, existencia declarada y precio/condiciones.

Rubrova:
- valida que vendido + devuelto + existencia declarada + diferencia conciliada no supere lo entregado y el saldo anterior;
- compara stock teórico de la ubicación externa con la declaración;
- genera una venta/orden y factura sólo por las cantidades vendidas que se aceptan;
- conserva precio mayorista/consignación y calcula comisión por porcentaje o importe configurado;
- presenta bruto vendido, comisión, gastos autorizados, neto a remitir y pagos recibidos;
- utiliza el ledger de inventario para reducir el stock consignado vendido;
- registra cobros y deuda del socio con los mecanismos nativos;
- traslada físicamente los sobrantes de regreso a un depósito propio mediante `Shipment`;
- envía faltantes, roturas o vencimientos a un circuito de investigación/merma con aprobación. Nunca desaparecen del stock por cerrar la rendición.

La rendición tiene estados: borrador, presentada, en revisión, aceptada parcialmente, aceptada, liquidada y cancelada/compensada. Una rendición aceptada no se edita: se registra una corrección o rendición complementaria.

### Contrato y conciliación

Por socio y ubicación se guardan: inicio/fin, productos autorizados, precio al consignar o precio de lista, comisión, frecuencia de rendición, plazo de pago, responsable, condiciones de conservación, política de devolución y quién asume pérdidas. Las conciliaciones se realizan por producto/lote y período.

## 4. Diseño funcional Rubrova: Mayorista

El mayorista será un canal de venta del mismo catálogo y stock, no otro programa.

- Perfil comercial del socio: minorista, mayorista, distribuidor, revendedor o cliente institucional.
- Tipo de precio y lista vigente asignados por socio; posibilidad de listas por segmento, cliente y vigencia.
- Precio por unidad de medida y embalaje; cajas/bultos, múltiplos y fracciones permitidas por artículo.
- Mínimo por pedido, mínimo por artículo y condiciones por volumen; se reutilizan listas y descuentos nativos siempre que cubran la regla.
- Condiciones de pago, crédito disponible y deuda vencida visibles antes de confirmar.
- Pedido de venta, confirmación, reserva, preparación, entrega parcial/total y facturación por cantidades ordenadas o entregadas según el tipo de pedido.
- Precio, descuento, moneda y condición aplicados quedan congelados en el pedido confirmado; cambios de listas posteriores afectan pedidos nuevos, no reescriben documentos confirmados.
- Reportes: ventas por canal/cliente/artículo, unidades por bulto, margen con costo conciliado, frecuencia, mora, devoluciones y cumplimiento de entrega.

### Minorista vs. mayorista

El POS minorista continúa siendo rápido: venta directa, escaneo, medios de pago, ticket y turno. El mayorista prioriza cotización/pedido, lista de precios, cantidades, embalajes, reserva, expedición, deuda y cuenta corriente. Ambos canales consumen el mismo catálogo, inventario y ledgers.

## 5. Matriz de escenarios de aceptación

### Fiado

| ID | Escenario | Resultado esperado |
|---|---|---|
| FI-01 | Cajero intenta fiado sin autorización | El servidor rechaza el intento; no queda venta con saldo pendiente |
| FI-02 | Encargado autoriza fiado para cliente válido | Registra aprobador/solicitante, condiciones y venta |
| FI-03 | Cajero intenta autoaprobar una excepción | Rechazo y evento DENIED |
| FI-04 | Cliente excede límite o tiene mora bloqueante | Rechazo; sólo excepción autorizada dentro de política |
| FI-05 | Pago parcial en dos medios | Recibo por medio, imputación y saldo exacto |
| FI-06 | Segundo pago a cuenta vencida | Se aplican regla FIFO o documentos elegidos y se actualiza antigüedad |
| FI-07 | Cambio de precio antes del pago | Muestra valor anterior, valor vigente, diferencia y regla; no reescribe la venta |
| FI-08 | Cambio de precio baja respecto del valor anterior | El saldo no se vuelve negativo silenciosamente; queda ajuste/crédito trazable |
| FI-09 | Devolución de productos fiados | Nota de crédito/recepción y reducción consistente de saldo |
| FI-10 | Reintento del mismo pago | Idempotencia: no duplica recibo ni imputación |
| FI-11 | Dos cajas intentan consumir el último crédito disponible | La validación transaccional evita exceder el límite |
| FI-12 | Consulta de deuda desde otra sucursal | Se respeta el alcance de permisos y queda registro de acceso sensible |

### Consignación

| ID | Escenario | Resultado esperado |
|---|---|---|
| CO-01 | Envío inicial a comercio | El stock cambia de ubicación, no se registra venta ni ingreso |
| CO-02 | Receptor acepta menos cantidad | Diferencia queda pendiente de investigación, no se descarta |
| CO-03 | Rendición vende parte del stock | Se factura sólo lo vendido y se descuenta del stock consignado |
| CO-04 | Rendición incluye comisión | Bruto, comisión y neto quedan separados y conciliables |
| CO-05 | Socio paga parcialmente | Recibo y deuda remanente correctos |
| CO-06 | Devuelve unidades sin vender | Transferencia de regreso y saldo de consignación actualizado |
| CO-07 | Declara rotura/vencimiento/faltante | Revisión, motivo, aprobación y registro de merma/ajuste |
| CO-08 | Repite envío/rendición | Idempotencia; no duplica stock, factura ni cobro |
| CO-09 | Dos períodos se solapan | Se bloquea el doble conteo de unidades |
| CO-10 | Reinicio y restore | Stock, rendiciones, comisiones, deuda y auditoría permanecen consistentes |

### Mayorista

| ID | Escenario | Resultado esperado |
|---|---|---|
| MA-01 | Cliente mayorista con lista vigente | El pedido toma el PriceType/lista del cliente |
| MA-02 | Lista cambia después de confirmar pedido | El pedido confirmado conserva precio y condiciones originales |
| MA-03 | Compra por caja/bulto | Conversión de unidades y múltiplos correctos |
| MA-04 | No alcanza el mínimo de pedido | Bloqueo o advertencia según política |
| MA-05 | Descuento por volumen | Se calcula una sola vez y queda visible por línea |
| MA-06 | Entrega parcial | Reserva, remanente y cantidades entregadas conciliadas |
| MA-07 | Facturar por entregado | La factura incluye sólo cantidades efectivamente entregadas |
| MA-08 | Cliente tiene deuda vencida | Se aplica política de bloqueo/permiso antes de confirmar |
| MA-09 | Pago parcial mayorista | Deuda, vencimiento, recibo y saldo correctos |
| MA-10 | Devolución B2B | Nota de crédito, stock y saldo vinculados al pedido/factura |
| MA-11 | Pedido minorista y mayorista del mismo artículo | Un solo catálogo/stock; precio correcto según canal/cliente |
| MA-12 | Cambio de lista de precio | Sólo afecta operaciones nuevas a partir de su vigencia |

## 6. Orden de implementación

1. **Fiado POS y cuenta corriente:** aprovechar deuda y pagos nativos; definir la política de actualización de precio y su documento de ajuste; luego autorización server-side, límites, recibos, reportes y pruebas.
2. **Mayorista:** activar pedidos/precios/plazos nativos, configurar perfiles, listas, embalajes y mínimos; validar entrega parcial, facturación y deuda end-to-end.
3. **Consignación:** implementar contrato, ubicaciones externas, transferencias con aceptación, rendiciones, comisiones, liquidaciones, devoluciones y conciliación de faltantes.
4. **Informes unificados:** fiado/mora, mayorista y consignación deben alimentar reportes de margen y stock usando los ledgers existentes, sin duplicar saldo.

**No se debe lanzar el fiado ni la consignación con sólo pantallas y campos.** Requieren transacciones, reglas de permisos, idempotencia, conciliación de ledgers, restauración y escenarios negativos aceptados en runtime.
