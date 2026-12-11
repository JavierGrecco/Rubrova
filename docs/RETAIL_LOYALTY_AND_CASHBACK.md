# Fidelización, puntos, cashback y recompensas

**Revisión:** 11 de diciembre de 2026  
**Estado:** investigación de capacidades completada; diseño funcional propuesto; implementación LSF pendiente.  
**Ámbito:** Retail/POS, ventas mayoristas, clientes compartidos entre canales.

## 1. Conclusión ejecutiva

Rubrova todavía no cuenta con un programa operativo de puntos, cashback, saldo de recompensas ni niveles de cliente. La capacidad que hoy está incorporada desde MyCompany 6.2 es la **tarjeta de descuento como identificador del cliente**. No mantiene saldo, no calcula puntos, no emite crédito para compras futuras y no liquida premios.

La capacidad objetivo que figura en el mapa de producto no debe confundirse con una función disponible. La investigación de proyectos y fuentes queda así:

| Proyecto / módulo | Qué aporta | Estado en Rubrova |
|---|---|---|
| MyCompany 6.2 — DiscountCard | Identificador escaneable que asocia el ticket con un Partner; emisión, titular, fecha de alta y bloqueo | Integrado por el módulo Retail; no es un programa de recompensas |
| MyCompany 6.2 — descuentos y listas de precios | Descuentos comerciales independientes y precios por tipo/lista, incluido Wholesale | Integrado; no administra puntos ni saldos de premios |
| OfferKit | Motor externo MIT para cupones, gift cards, puntos, niveles, referidos y segmentos | Sólo evaluado como candidato; no está en RubrovaCustom |
| ERPNext — Loyalty Program | Programa de puntos ligado a facturas, niveles, reglas de conversión, vencimiento y asientos/cuentas de beneficio | Sólo referencia comparativa; ERPNext no está incorporado al runtime de Rubrova |

**Decisión recomendada:** desarrollar un módulo nativo Rubrova, reutilizando Partner, Invoice, CreditNote, SalesOrder, los descuentos, las listas de precios y la identificación POS existentes. El saldo de puntos y su libro de movimientos deben vivir dentro de la misma transacción que la operación comercial. OfferKit se conserva como referencia y posible adaptador futuro, no como autoridad del saldo.

## 2. Auditoría de lo que ya existe

### 2.1 MyCompany 6.2: tarjetas de descuento

La versión fijada en Rubrova es MyCompany 6.2, source commit **d21ca6978717b98b6300d90267f9767db7414008**. La fuente real revisada contiene:

- **DiscountCard:** ID, titular Partner, fecha de emisión y fecha de bloqueo.
- **DiscountCardPartner:** permite emitir la tarjeta desde la ficha del socio.
- **DiscountCardInvoice:** vincula la tarjeta con la factura, exige que el cliente coincida con su titular y valida el bloqueo según la fecha del documento.
- **PosDashboardDiscountCard:** reconoce el código escaneado en el POS y asigna la tarjeta al ticket; el titular pasa a ser el cliente de la operación.
- **Retail:** requiere estos componentes, por lo que la identificación por tarjeta ya pertenece al circuito estándar incorporado.

La tarjeta no contiene porcentaje propio, saldo, puntos ni valor monetario. El descuento que pudiera recibir el cliente procede de las reglas comerciales configuradas por separado. Esto coincide con la documentación de MyCompany sobre Discount Cards: la tarjeta identifica al cliente y el beneficio depende de las reglas de descuento aplicables.

Fuentes de código fijadas:
- vendor/mycompany/src/main/lsfusion/retail/discountCards/DiscountCard.lsf
- vendor/mycompany/src/main/lsfusion/retail/discountCards/DiscountCardPartner.lsf
- vendor/mycompany/src/main/lsfusion/retail/discountCards/DiscountCardInvoice.lsf
- vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/PosDashboardDiscountCard.lsf
- vendor/mycompany/src/main/lsfusion/retail/Retail.lsf

### 2.2 Precios y descuentos mayoristas

MyCompany permite asignar un PriceType al Partner. El tipo de precio define moneda y tratamiento de impuestos; SalesPricelist y sus valores resuelven precios por artículo y vigencia. El diseño mayorista de Rubrova ya distingue listas Wholesale, Retail y Promotional.

El motor de descuentos de venta es otro mecanismo: aplica reglas a líneas/documentos según período, artículos, categorías, tipos de precio y ubicación. La existencia de ese motor no implica un programa de puntos. Tampoco conviene usar un cambio automático de lista mayorista como sustituto de un premio: el precio contractual y el beneficio por fidelidad deben quedar identificados y auditables por separado.

Fuente revisada:
- vendor/mycompany/src/main/lsfusion/sales/pricelists/pricetypes/SalesPriceType.lsf
- docs/platform-audit/MYCOMPANY_6_2_SALES_PRICING_LEDGER_MAP.md
- docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md

### 2.3 Composición ejecutable

RubrovaCustom requiere MyCompany y las extensiones propias actuales —localización POS, resiliencia, terminales, exportación de reposición, devoluciones, límites de reintegro, auditoría, ticket y roles—. No existe hoy un módulo Rubrova de fidelización en esa composición. OfferKit y ERPNext no son dependencias desplegadas ni mantienen datos de clientes o puntos de Rubrova.

## 3. Comparación de proyectos y mecanismos

### 3.1 OfferKit

OfferKit es un proyecto open source MIT, autoalojable, con dashboard y API/SDK/CLI. Su release publicado v0.2.1 es de octubre de 2026; el repositorio sigue recibiendo cambios en main. La funcionalidad anunciada comprende cupones, gift cards con ledger, loyalty con niveles y puntos, referidos y segmentos.

La inspección de la documentación y el código deja límites importantes para este caso:

1. La aplicación cliente calcula los puntos y envía basePoints. Las earning rules guardan una fórmula descriptiva, pero OfferKit no evalúa esa fórmula ni observa las facturas de Rubrova.
2. La aplicación cliente decide cuándo otorgar puntos y qué beneficio entregar. OfferKit devuelve el payload del premio, pero no aplica el descuento de MyCompany ni crea por sí solo el documento comercial.
3. eventId se guarda como referencia de auditoría, pero no deduplica un earn repetido. La integración debe impedir duplicados desde su propia base.
4. La redención no tiene una clave de idempotencia en el cuerpo. Repetir una petición puede descontar puntos otra vez; el sistema consumidor debe persistir la solicitud y reconciliar los resultados.
5. El vencimiento se define en cada alta mediante expiresAt. pointsExpiryDays por sí solo no ejecuta la caducidad; el procesamiento es periódico y puede acumular demora.
6. Es un servicio independiente: requiere Node.js y base PostgreSQL; Redis/BullMQ es opcional con fallback a PostgreSQL. Aunque no cobra licencia ni SaaS al autoalojarlo, sí agrega operación, actualizaciones, backup, monitoreo, seguridad y coordinación entre dos bases/transacciones.

Conclusión: es útil como referencia y como candidato para una futura capa de promociones desacoplada. No es conveniente convertirlo ahora en el libro autoritativo de puntos de Rubrova, porque el cálculo, la deduplicación, las reversiones y la entrega del premio seguirían dependiendo del ERP. Eso introduce una operación distribuida justo en el circuito de ventas y cobros que queremos mantener atómico.

Fuentes: https://github.com/offerkit/offerkit · https://offerkit.dev/docs/solutions/loyalty/ · https://offerkit.dev/docs/reference/retries-and-recovery/

### 3.2 ERPNext

ERPNext sí ofrece un Loyalty Program más integrado con su propio ciclo de Sales Invoice:

- elegibilidad por Customer, grupo y territorio;
- programa de un nivel o varios niveles, con umbrales por gasto acumulado;
- collection factor para ganar puntos y conversion factor para valorar su redención;
- vencimiento, cuenta de gasto y centro de costo;
- Loyalty Point Entry asociado a la factura;
- redención en facturas futuras y consulta del saldo del cliente.

Es una buena referencia para las políticas de elegibilidad, tiers y trazabilidad. No es una dependencia de Rubrova, y no se debe incorporar ERPNext completo sólo para obtener ese módulo. Sus reglas también deben compararse con las condiciones comerciales y fiscales argentinas antes de copiar comportamientos.

Fuente: https://docs.frappe.io/erpnext/loyalty-program

## 4. Decisión de arquitectura para Rubrova

### 4.1 Una cuenta de fidelización vinculada al Partner existente

La identidad comercial debe seguir siendo la entidad Partner de MyCompany. No crear un cliente duplicado, una tabla paralela de contactos ni un segundo identificador fiscal.

- Un mismo Partner puede comprar en Retail y Wholesale.
- La afiliación es voluntaria y explícita. Una venta anónima sigue siendo anónima y no crea un miembro ficticio.
- Una o varias DiscountCard pueden identificar al mismo Partner. La tarjeta existente sirve para localizarlo en POS; la tarjeta no guarda el saldo de puntos.
- El mismo Partner puede estar afiliado a un programa Retail y a otro Wholesale, con saldos separados. No se mezclan beneficios ni márgenes automáticamente.

### 4.2 Módulo propio propuesto

Nombre de trabajo: **RubrovaLoyalty**.

Entidades funcionales previstas:

| Entidad | Responsabilidad |
|---|---|
| LoyaltyProgram | Nombre, alcance Retail/Wholesale, moneda de referencia, vigencia, reglas de acumulación, conversión, vencimiento y estado |
| LoyaltyMember | Un vínculo Partner–Program, fecha de adhesión, estado, preferencias y datos de elegibilidad |
| LoyaltyTier | Umbral, nombre y multiplicador/beneficios del nivel |
| LoyaltyLedgerEntry | Libro inmutable de puntos: Earn, Redeem, Reversal, Expiry, Adjustment o Referral |
| LoyaltyReward | Beneficio comprable con puntos: descuento, artículo, servicio u otro premio autorizado |
| LoyaltyRewardFulfillment | Solicitud, aplicación, uso, expiración o reversión del beneficio |

El libro debe registrar Partner, programa, fecha, delta de puntos, saldo resultante, motivo, actor, origen, identificador del documento, versión de regla, vencimiento y clave idempotente. La corrección se realiza con una entrada compensatoria; no se editan ni eliminan movimientos confirmados.

El saldo visible se obtiene del ledger. Si más adelante se materializa para acelerar consultas, el saldo materializado debe actualizarse junto con el asiento dentro de la misma transacción y contar con una conciliación que lo reconstruya desde el libro.

### 4.3 Retail y Wholesale: misma base, políticas distintas

Los dos canales comparten identidad y estructura de datos, pero no las tasas ni necesariamente los beneficios.

**Retail**
- Identificación por la tarjeta existente, cuenta de cliente u otro vínculo confirmado.
- Acumulación cuando la venta POS queda confirmada y el pago correspondiente está registrado.
- El cálculo utiliza el importe neto elegible de mercadería, después de descuentos, excluyendo impuestos, flete, propinas, gift cards y conceptos no elegibles.
- Se puede mostrar el saldo, el beneficio y el nivel del cliente antes de cerrar el cobro.

**Wholesale**
- La afiliación se vincula al Partner/empresa comprador y puede tener sus propios niveles y condiciones.
- La acumulación se calcula sobre el importe neto elegible efectivamente cobrado y aplicado a la deuda. Un pedido confirmado o una factura fiada sin cobrar todavía no genera puntos.
- Para pagos parciales se acredita de forma proporcional a la parte elegible efectivamente cobrada, sin repetir el importe ya premiado en una cobranza posterior.
- Las listas de precio, contratos y descuentos negociados conservan su autoridad. El nivel de fidelidad no reescribe automáticamente un tarifario firmado ni habilita una excepción de crédito.

### 4.4 Cashback no es lo mismo que puntos ni que devolución

Se separan tres conceptos:

1. **Puntos:** unidad no monetaria que se acumula y canjea por un beneficio futuro.
2. **Cashback/crédito de tienda:** importe monetario que Rubrova reconoce a favor del cliente para una compra futura. No es dinero físico en caja ni un reembolso bancario.
3. **Devolución/reintegro:** reversión de una operación original mediante nota de crédito y, cuando corresponda, un egreso real por el medio de pago.

La primera entrega debe implementar puntos y premios. El cashback monetario queda como segunda fase, con un ledger separado en moneda, cuenta de pasivo, reglas de emisión/consumo/reversión y tratamiento contable e impositivo revisado. No se registra como IncomingPayment ficticio ni como efectivo disponible. No se permite retirarlo como dinero sin un flujo de reembolso real y autorizado.

## 5. Reglas de negocio obligatorias

### Acumulación

- Los puntos se otorgan sobre ventas elegibles confirmadas; nunca sobre Draft, pedidos no facturados o ventas anuladas.
- Para Wholesale, el evento de acumulación es la aplicación del cobro a la deuda. El pago parcial acredita sólo la proporción que corresponde.
- Una venta anónima no acumula. Una tarjeta escaneada identifica al titular, pero no reemplaza la política de adhesión.
- La base elegible excluye IVA/impuestos, flete, propinas, gastos, gift cards/prepago, artículos excluidos y el importe cubierto con puntos/crédito, para no generar beneficios sobre el propio beneficio.
- La regla usada se congela en el movimiento; una modificación de programa no recalcula compras históricas.
- La unidad de punto es entera. El redondeo se define por programa y se aplica siempre igual.

### Canje y premios

- El canje se realiza en servidor sobre el documento actual y se confirma en la misma transacción que el descuento y el ledger.
- Los puntos no son un medio de pago ni un movimiento de caja. El beneficio se refleja en el precio/documento comercial mediante el mecanismo nativo correcto de descuento, con su efecto impositivo.
- Cada documento admite un canje según la regla del programa; se limita el porcentaje del total elegible y no se permiten beneficios acumulados por encima del tope.
- Se comprueba el saldo dentro de la transacción. Dos cajas no pueden consumir los mismos puntos por concurrencia.
- Si un premio requiere entregar un artículo, cupón o servicio, la entrega debe tener un registro de cumplimiento. No descontar puntos de forma irreversible y dejar el premio sin entregar.

### Devoluciones, cancelaciones y vencimientos

- Cancelación antes de confirmar la venta: no se generan puntos.
- Nota de crédito/devolución: genera un asiento de reversión proporcional, vinculado al earn original y a la cantidad/importe devuelto.
- Reintentos, webhooks duplicados o dos procesos concurrentes no pueden otorgar ni canjear dos veces el mismo evento.
- Si el cliente ya gastó puntos y luego devuelve una compra que los originó, el ledger conserva la reversión. El saldo puede quedar negativo y el canje se bloquea hasta recuperarlo con nuevas acumulaciones o una regularización autorizada.
- El vencimiento se registra como un asiento de Expiry por lote de acumulación; no se borra el earn original ni se elimina historia.
- No se permite transferencia de puntos entre clientes por defecto. Los ajustes manuales requieren rol autorizado, motivo, auditoría y límites.

## 6. Escenarios de aceptación

Los importes siguientes son ejemplos para probar el mecanismo, no tarifas comerciales predeterminadas. Supuesto ilustrativo: 1 punto por cada ARS 100 netos elegibles; 1 punto canjeado equivale a ARS 1 de descuento.

| ID | Caso | Resultado esperado |
|---|---|---|
| LOY-01 | Venta minorista anónima | Sin miembro ni puntos; el ticket sigue siendo válido |
| LOY-02 | Retail: ARS 25.000 elegibles pagados | 250 puntos acreditados una sola vez |
| LOY-03 | Retail: tarjeta, efectivo y QR del mismo Partner | Los tres tickets se asocian al mismo miembro confirmado |
| LOY-04 | Canje de 100 puntos | Descuento ARS 100 en el documento, asiento Redeem −100 y caja/pagos sin movimientos ficticios |
| LOY-05 | Devolución del 20% de la compra LOY-02 | Reversión de 50 puntos, ligada a la factura y nota de crédito |
| LOY-06 | Wholesale: ARS 1.000.000 netos elegibles, pagados 50% + 50% | 5.000 puntos por cada tramo cobrado; el pago repetido no vuelve a acreditarse |
| LOY-07 | Mismo Partner en programas Retail y Wholesale | Dos balances aislados y canjes en el programa correcto |
| LOY-08 | Factura mayorista todavía impaga/fiada | Cero puntos hasta que el cobro se aplique a la deuda |
| LOY-09 | Anulación, devolución y reintento duplicado | Reversión exacta, sin doble asiento ni alteración de la venta original |
| LOY-10 | Dos cajas canjean simultáneamente el mismo saldo | Como máximo un canje puede consumir los puntos disponibles |
| LOY-11 | Lote de puntos vencido | Asiento Expiry reproducible; el saldo y el nivel se recalculan según la regla congelada |
| LOY-12 | Ajuste manual por operador sin permiso | Denegado en servidor, sin saldo modificado y con evento de auditoría |

La aceptación también debe comprobar la consulta del historial del cliente, el reporte de puntos emitidos/canjeados/vencidos, el costo de los premios y la exposición pendiente por programa/canal.

## 7. Orden de implementación

1. **Base de fidelización:** ficha de programa, adhesión de Partner, ledger append-only, idempotencia, historial y administración de permisos.
2. **Retail earn:** integración con el ciclo real de factura/cobro POS y la tarjeta escaneable actual.
3. **Wholesale earn:** integración con SalesOrderInvoice, InvoiceDebt e IncomingPaymentDebt; acumulación proporcional a los cobros aplicados.
4. **Canje y catálogo de premios:** aplicación nativa en factura/POS y factura mayorista; control de concurrencia, topes, impuestos y reversión.
5. **Niveles y campañas:** tiers, multiplicadores, promociones de puntos, referidos y tableros.
6. **Cashback monetario:** wallet/ledger de crédito de tienda separado de puntos, con cuentas, documentos y reconciliación contable.

Antes de escribir LSF se debe ejecutar el CLI de integración por nombre exacto y revisar rutas, REQUIRE, consumidores y pasaportes de Partner, DiscountCard, DiscountCardInvoice, PosDashboardDiscountCard, Invoice, InvoiceReady, CreditNote, SalesOrder, SalesOrderInvoice, InvoiceDebt, IncomingPaymentDebt, SalesPricelist y SalesPriceType. También debe comprobarse la composición real de MyCompany y RubrovaCustom; un módulo existente en el vendor no equivale a que esté cargado en la aplicación.

**Criterio de salida:** no anunciar fidelización disponible hasta que el smoke nativo pruebe acumulación, canje, anulación, devolución, pago parcial mayorista, expiración, permisos, concurrencia, persistencia tras reinicio y conciliación del ledger.

## 8. Fuentes primarias

- MyCompany 6.2 fijado en platform/mycompany-6.2.lock.json y las fuentes LSF citadas en §2.
- OfferKit: https://github.com/offerkit/offerkit y https://offerkit.dev/docs/solutions/loyalty/
- ERPNext: https://docs.frappe.io/erpnext/loyalty-program
- Identidad del cliente: docs/CUSTOMER_360_AND_INTELLIGENCE.md.
- Precios y venta mayorista: docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md y docs/platform-audit/MYCOMPANY_6_2_SALES_PRICING_LEDGER_MAP.md.
