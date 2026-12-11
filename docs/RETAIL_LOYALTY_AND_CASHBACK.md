# Promociones comerciales, fidelización, puntos y cashback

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

## 1.1 Primera entrega prioritaria: descuentos comerciales financiados por el local

La primera necesidad confirmada no es cobrar un aporte ni acumular un fondo entre compradores: es que **el comercio pueda ofrecer descuentos como gasto/decisión promocional propio**, para fidelizar, atraer o recuperar clientes.

Reglas obligatorias del diseño:

- El local asume el descuento con su margen o presupuesto comercial. No se agrega una comisión o cargo a cada ticket, no se retiene una parte de la compra para formar un pozo, no se necesita una contribución previa de otro cliente y no se usan fondos de compradores anteriores.
- El importe se aplica como descuento comercial de la propia operación mediante el mecanismo nativo de ventas/precios. El presupuesto promocional es un límite interno de control de gasto, no dinero cobrado ni una cuenta de fondos ajenos.
- Debe poder aplicarse a una venta anónima cuando la condición no requiere historial/identidad. La tarjeta DiscountCard y Partner siguen siendo opcionales para campañas que dependan de frecuencia, segmento o historial.
- La elegibilidad y el importe se calculan con condiciones explícitas: porcentaje o importe fijo, categorías/SKU, combinación de productos, mínimos, día/franja, vigencia, canal, sucursal, máximo por ticket y límites acumulados. Una misma regla produce el mismo resultado para todas las operaciones que cumplen las mismas condiciones.
- El modo «sorpresa» puede ser una promoción garantizada de vigencia o elegibilidad comunicada de forma clara, pero no una extracción aleatoria de quién recibe el descuento ni de cuánto recibe.
- Se registran la regla y su versión, el ticket, líneas afectadas, base, importe descontado, local, canal, operador, autorización cuando corresponda y motivo. Una nota de crédito/anulación debe revertir el efecto conforme al documento original, sin reescribir la regla histórica.
- Las variantes se comparan con ventanas temporales o cohortes predefinidas y estables; no se sortea qué comprador recibe el premio. Se mide margen de contribución incremental neto del costo promocional, recompra, ticket medio y redención, mostrando tamaño de muestra e incertidumbre.

Esto se implementará como lógica propia de Rubrova, en el mismo entorno transaccional del ERP/POS. MyCompany aporta descuentos, listas de precios y documentos de venta que deben reutilizarse; no aporta por sí solo el motor configurable/experimental descrito. No se adoptará un SaaS externo como autoridad de reglas, saldos o aplicación de descuentos.

**Separación de alcance:** los descuentos comerciales son la primera fase; puntos, niveles y recompensas con saldo, cashback/crédito de tienda y «Producto Pendiente» comunitario son mecanismos independientes, cada uno con su propio interruptor y tratamiento contable. Ninguno de ellos es necesario para conceder un descuento directo del comercio.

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

## 8. Configuración: activación explícita y control por local

### 8.1 Nada se activa automáticamente

**Estado inicial obligatorio de cada instalación:** todos los programas, reglas, puntos, premios, campañas, cashback y fondos comunitarios quedan `Disabled/Draft`. La instalación de Rubrova no crea miembros, no acredita puntos, no imprime cupones y no entrega premios por sí sola. Las plantillas sirven para evaluar y simular, no para operar.

El dueño puede habilitar o pausar cada capacidad para toda la empresa. Un gerente puede hacerlo únicamente en los locales que tenga asignados y dentro de los límites superiores fijados por el dueño. El permiso de configuración no equivale a permiso de ajuste manual de puntos o dinero; esos actos necesitan permisos propios, motivo y auditoría.

Se requieren interruptores separados, para que el negocio pueda usar una función sin habilitar todo el conjunto:

| Interruptor | Efecto al activarlo | Estado inicial |
|---|---|---|
| Descuentos promocionales del local | Aplica descuentos propios, determinísticos y con límites a operaciones elegibles, también anónimas cuando corresponda | OFF |
| Programa de puntos | Permite nuevas adhesiones/acumulaciones conforme la regla publicada | OFF |
| Canje de puntos | Habilita aplicar puntos a un descuento permitido | OFF |
| Recompensas/cupones | Permite emitir y cumplir premios configurados | OFF |
| Campañas promocionales | Habilita reglas comerciales temporales | OFF |
| Experimentación | Habilita variantes y grupos de control con presupuesto | OFF |
| Cashback/crédito de tienda | Habilita una obligación monetaria futura separada | OFF |
| Fondo de producto pendiente | Habilita aportes y retiros gratuitos de terceros | OFF |
| Sorteos/ruletas/azar | No se habilita en la configuración argentina estándar; requiere habilitación legal específica | BLOQUEADO |

La pantalla debe mostrar claramente `Desactivado`, `Borrador`, `Programado`, `Activo`, `Pausado` o `Finalizado`, quién cambió el estado, el local/alcance, la versión, la fecha y el motivo. No alcanza con esconder un botón en la UI: el servidor debe rechazar las operaciones con estado no activo.

**Al desactivar:** detener nuevas emisiones, acumulaciones o entradas a campañas desde ese instante. No borrar el historial, los puntos, los cupones ni los derechos que ya se emitieron. La política predeterminada será honrar puntos y beneficios previamente otorgados hasta su vencimiento/condición original; si el dueño quiere cerrar un programa con saldo pendiente, debe elegir y publicar un plan de cierre y resolver las obligaciones existentes. Nunca cambiar reglas históricas ni borrar balances para simular un cierre.

### 8.2 Alcance y aislamiento

Cada programa declara su alcance comercial antes de activarse:

- Empresa/cadena completa.
- Grupo explícito de sucursales.
- Una sucursal individual.

Retail y Wholesale se mantienen como programas separados. Una misma persona o empresa puede participar en ambos si se adhiere expresamente. Para varias sucursales el dueño decide si comparten saldo o si cada local administra un saldo independiente; la selección es explícita, no se infiere de que compartan razón social. Una campaña no se ejecuta en cajas fuera de su ámbito.

Cada local puede tener su propio presupuesto, política y estrategia; no debe consumir presupuesto de otro local ni cambiar sus tarifas mayoristas. El gerente sólo administra su ámbito; el dueño establece topes máximos, restricciones de margen y permisos.

### 8.3 Tres perfiles de partida y hasta tres estrategias propias

Cada programa local dispondrá de tres plantillas de referencia —editables, no planes rígidos ni valores comerciales preseleccionados— y hasta tres estrategias adicionales creadas por el dueño/gerente para probar hipótesis locales:

| Plantilla | Orientación | Configuración de ejemplo que se podrá editar |
|---|---|---|
| Básica / conservadora | Control de costo y margen; recompensa pequeña y fácil de explicar | Acumulación simple, canje bajo, pocas exclusiones/beneficios, límites estrictos |
| Intermedia / equilibrada | Recompra y frecuencia con gasto controlado | Multiplicadores por categoría/horario, umbral de canje y nivel de cliente, límites intermedios |
| Agresiva / crecimiento | Adquisición/reactivación y aumento temporal de frecuencia o ticket | Bonificación de bienvenida o campaña de tiempo limitado, mayor incentivo potencial y presupuesto/stop-loss más estricto |

Las tres plantillas son puntos de partida. El sistema no debe asignar porcentajes, tasas ARS o vencimientos universales por defecto. Cada dueño decide los valores, el margen mínimo y el presupuesto con datos propios. Los perfiles no son tres niveles del cliente: son tres **configuraciones del programa**. Los niveles Silver/Gold/etc. son otra dimensión y se calculan por reglas del programa.

Cada local podrá crear hasta tres estrategias custom, por ejemplo:
- `Estrategia A — Más visitas`: mide visitas y días entre compras.
- `Estrategia B — Mayor cesta`: mide ticket, unidades y margen de contribución.
- `Estrategia C — Reactivación`: apunta a segmentos inactivos o en riesgo.

Las estrategias custom se pueden duplicar, comparar, editar en borrador, programar, activar o archivar. El límite es por programa/alcance para mantener una consola legible; se podrá aumentar desde configuración avanzada si un negocio grande realmente lo necesita.

### 8.4 Parámetros que debe poder configurar el responsable

Cada versión de estrategia expone, según el tipo de premio:

- Base de cálculo: neto elegible, productos/categorías elegibles, exclusiones, impuestos/flete y tratamiento de descuentos previos.
- Acumulación: ratio, puntos fijos, multiplicador por nivel/categoría/día/canal, máximo por ticket y máximo por período.
- Canje: valor conversión, mínimo de saldo, mínimo de compra, porcentaje máximo del ticket, tope monetario, premio permitido y si se combina con otra promoción.
- Vigencia: inicio/fin, vencimiento de cada lote, cooldown y horario local.
- Elegibilidad: Partner, nivel, grupo, sucursal, canal, antigüedad, período de inactividad y condiciones B2B.
- Presupuesto: tope monetario total, por local, campaña, día/semana/mes, cliente/miembro, identificador de cupón y sesión.
- Rentabilidad: margen mínimo por línea/ticket, categorías excluidas, máximo de costo de premio respecto del margen y límite de exposición pendiente.
- Operación: stock reservado del premio, cantidad máxima, sustitución permitida, aprobación requerida y política ante devolución/cancelación.

Los topes actúan como *hard limits* del servidor. Cuando se alcanza el primero de los topes aplicables, no se emite el beneficio y se registra la razón. No confiar únicamente en porcentajes probabilísticos ni en validaciones del navegador.

### 8.5 Versionado y permisos de publicación

Una estrategia publicada es inmutable. La edición crea una versión nueva en Draft; se previsualiza con datos históricos/sintéticos, se valida contra los topes, se aprueba y recién entonces se publica. Cada Earn/Redeem/Reward guarda el ID y versión exacta de política utilizada.

- Dueño: crea programas, define guardrails globales, asigna locales, activa/desactiva y aprueba campañas de alto riesgo.
- Gerente: crea/edita/publica dentro de sus locales si el dueño le otorgó ese permiso; no puede exceder los topes globales ni cambiar el ámbito de otras sucursales.
- Cajero: aplica sólo el beneficio que el servidor habilita; no modifica reglas, odds, presupuestos ni saldos.
- Auditor/contador: consulta movimientos, costos, conciliaciones y cambios de configuración en modo lectura según el alcance.

Cambiar una estrategia no reinterpreta facturas ni reescribe puntos existentes. Pausar o terminar un programa conserva la historia y los derechos emitidos.

## 9. Experimentos, comparación y medición local

### 9.1 No confundir plantillas con experimentos

Una biblioteca de seis estrategias no permite concluir cuál funciona mejor. Para medir hay que guardar hipótesis, control, variante, población/sucursal, período, presupuesto, criterio de éxito y resultados. La consola no debe declarar ganadora a una variante sólo porque otorgó o canjeó más premios.

### 9.2 Diseño de experimento recomendado

Primera opción para un comercio pequeño: **prueba temporal controlada (switchback)** en el mismo local. Definir de antemano ventanas comparables (por ejemplo, semanas completas o días/horarios equivalentes), una política base/control y una variante activa por ventana. Evitar cambiar estrategia a mitad de un ticket o en el medio de una ventana. Registrar estacionalidad, feriados, cambio de precios, faltantes y eventos externos.

Segunda opción: **cohortes determinísticas predefinidas**, cuando hay suficientes miembros identificados: clientes mayoristas/minoristas, nuevos/recurrentes, nivel, rango de compra o segmento de inactividad. Las cohortes y reglas de asignación quedan congeladas al inicio. No asignar premios por azar a compradores individuales como experimento en Argentina; la distribución aleatoria de beneficios ligada a compras necesita revisión legal previa.

Un test podrá comparar una variante con un control sin beneficio, o dos estrategias, siempre con presupuesto separado y parámetros de elegibilidad claramente comunicados. Evitar que un cliente reciba dos variantes superpuestas. Para cada local/canal, sólo una política comercial principal estará activa a la vez salvo un experimento expresamente configurado y validado.

### 9.3 Datos e indicadores que debe registrar Rubrova

Guardar por variante, control, local, canal, producto/categoría y ventana:

- Tickets elegibles, ventas netas, unidades, ticket medio y margen de contribución.
- Clientes identificados vs. tickets anónimos; clientes nuevos/recurrentes cuando se puedan determinar sin inventar identidad.
- Frecuencia, días entre compras, recompra y retención por cohortes (por ejemplo, ventanas 30/60/90 días configurables).
- Puntos emitidos, canjeados, vencidos, revertidos y saldo pendiente.
- Premios emitidos, redimidos, no retirados, vencidos, stock consumido y costo real.
- Descuentos/cashback concedidos, importe financiado, saldo pasivo, costo promocional y margen posterior al beneficio.
- Tasa de canje, costo por cliente incremental, ticket incremental y **margen incremental neto** frente al control.

El KPI principal será `margen incremental neto de coste promocional`, no facturación bruta ni cantidad de puntos. El informe debe mostrar base/denominador, período, muestra, incertidumbre y advertencias. Cuando la muestra sea pequeña, el resultado se presenta como indicio, no como conclusión estadística.

### 9.4 Presupuestos y control de pérdidas

Cada variante dispone de presupuesto propio y límites por local. Se debe calcular exposición potencial (beneficios ya emitidos y aún no usados), no sólo premios ya redimidos. Al alcanzar el presupuesto, margen mínimo, stock o tope de emisión, la variante se pausa automáticamente y deja alerta/auditoría. El dueño puede cancelar una prueba sin borrar la evidencia obtenida.

La referencia de Talon.One confirma la utilidad de presupuestos por campaña, tienda, sesión, perfil e identificador; sus límites se aplican cuando se configuran y no son retroactivos. La documentación de Voucherify también describe campañas limitadas por presupuesto/cantidad de redenciones, segmentación por local y pruebas de ofertas comparables. Rubrova debe adoptar estos controles nativamente y, a diferencia de una demo de marketing, hacerlos parte del contrato transaccional.

## 10. Premios sorpresa, ventas anónimas y fondo comunitario

### 10.1 Qué existe y qué no cubre cada alternativa

| Proyecto/mecanismo | Qué hace | ¿Sirve sin cliente registrado? |
|---|---|---|
| Open Loyalty Fortune Wheels | Rueda aleatoria, probabilidades configurables, puntos/cupones/sin premio, stock y límites; se puede activar por campaña o hito | No como flujo nativo de rueda anónima: la emisión/compra del giro y la consulta de giros se realizan con `customerId`/miembro |
| Talon.One Giveaways | Pools de códigos externos que una regla entrega a un destinatario; presupuestos por campaña/tienda/sesión/perfil/identificador y métricas | Sus sesiones pueden ser anónimas, pero las funciones de loyalty/profile exigen perfil. No asumir que todos los efectos de giveaway son válidos en una sesión anónima sin probar el endpoint/efecto concreto |
| Odoo POS | Promociones automáticas, cupones y Buy X Get Y; imprime cupones next-order en ticket | Algunas promociones/códigos funcionan sobre el ticket, pero los puntos de tarjetas loyalty requieren seleccionar un cliente |
| Suspended Coffees / café sospeso | Una persona paga un café/producto adicional, que queda disponible para otra persona que lo necesite; no exige crear una cuenta de fidelidad ni elegir ganadores | Sí: retiro por disponibilidad/solicitud, no por perfil de miembro |

Open Loyalty documenta explícitamente que su rueda hace una extracción con probabilidades independientes; un resultado anterior no modifica las probabilidades futuras. Si el stock o el límite global/por miembro se agota, la plataforma bloquea ese premio y entrega resultado sin premio/alternativo. La animación nunca decide el resultado: el servidor genera una entrada única, sortea una vez y la aplicación presenta el resultado devuelto. Esto es una referencia técnica valiosa, no una habilitación legal para Rubrova en Argentina.

Talon.One confirma que las sesiones de checkout pueden ser anónimas, y tiene presupuestos por identificador único; sus puntos y la adhesión de loyalty requieren perfil. Por tanto, un cupón de un solo uso emitido en una sesión anónima es técnicamente plausible, pero debe probarse contra una regla concreta y nunca convertir una ruleta condicionada a compra en una función disponible por defecto.

### 10.2 La alternativa más cercana y compatible con el objetivo: producto pendiente

Implementar en una fase independiente el mecanismo **Rubrova Producto Pendiente / Compra para otra persona**, inspirado en *caffè sospeso* y *Suspended Coffees*:

1. En caja, el cliente donante puede pagar voluntariamente una unidad adicional de un SKU elegible o aportar un importe para un catálogo cerrado de productos.
2. Rubrova registra el aporte, local, producto/valor, transacción origen, fecha, vencimiento y estado; no crea una segunda venta cuando otra persona lo retira.
3. El POS muestra la disponibilidad del fondo por producto/local, sin nombres ni datos de quien aportó o retiró.
4. Cualquier persona puede solicitar un producto disponible y recibirlo **sin compra adicional, sin registrarse y sin participar de un sorteo**. El cajero registra la entrega mediante una acción específica y el fondo consume una contribución elegible.
5. La existencia física se descuenta por el movimiento nativo de inventario; la obligación/prepago del aporte se cancela contra la entrega usando una cuenta/registro contable definido con el contador. No se crea efectivo ficticio, un IncomingPayment nuevo ni una segunda venta gravada que duplique la operación.
6. Si el local acepta sustituciones, se fija antes la equivalencia máxima de precio y quién puede autorizar diferencias. Los aportes y retiros se limitan a su local salvo transferencia formal entre locales.
7. El aporte no reclamado vence según política publicada; el dueño define antes de activar si se extiende, se transfiere a otro producto comunitario o se devuelve si el modelo permite identificar al donante. Nunca se reasigna silenciosamente.

**Importante para el diseño contable/fiscal:** el aporte puede ser una unidad prepagada, un cupón/voucher de producto o una contribución al fondo; no son equivalentes. La fuente, documentación fiscal, reconocimiento de ingreso/pasivo, IVA y costo de inventario deben resolverse con un contador antes de habilitarlo. El pasaporte debe probar la emisión, devolución previa a la entrega, entrega gratuita, consumo del fondo, faltante y conciliación. El producto pendiente es una obligación de entrega, no un saldo de puntos ni cashback.

Esta mecánica reproduce la parte valiosa de tu propuesta —un cliente deja pagado algo para que otra persona lo reciba después— sin depender de identidad ni azar. Puede mostrarse en cartelera como “hay X productos pendientes disponibles”, pero el beneficiario no debe tener que comprar otro producto para retirarlo.

### 10.3 Beneficios sorpresa para personas anónimas sin sorteo

Además del fondo comunitario, Rubrova puede ofrecer ventajas predefinidas y garantizadas a cualquiera que cumpla reglas comerciales transparentes: muestra gratis para todos los tickets elegibles, un producto bonificado al alcanzar cantidad mínima, una franja horaria con precio promocional, cupón idéntico impreso en los tickets elegibles o beneficio por compra combinada. Esas reglas se aplican a todos los que cumplen la condición, sin escoger un ganador al azar. Se registran como promoción/descuento comercial nativo, con límites y margen.

No implementar “cada tanto elegimos un ticket”, “el siguiente comprador gana al azar” ni “la ruleta se habilita al pagar” como campaña estándar: además del riesgo legal descrito abajo, no son necesarias para generar sorpresa o recurrencia.

## 11. Consideraciones legales argentinas: descuento cierto frente a azar

La distinción normativa que guía esta función es importante: **el artículo 14 del DNU 274/2019 no prohíbe en general los descuentos comerciales, las bonificaciones ciertas ni toda promoción vinculada a una compra**. Su inciso a) prohíbe ofrecer o entregar premios/regalos en razón directa o indirecta de una compra cuando están sujetos a intervención del azar; el inciso b) prohíbe concursos, certámenes o sorteos cuya participación esté condicionada total o parcialmente a adquirir un producto o contratar un servicio. El elemento decisivo de esos supuestos es el premio/regalo sujeto a azar o la mecánica de concurso/sorteo condicionada a compra, no la mera existencia de una rebaja de precio. Fuente primaria: [DNU 274/2019, artículo 14](https://www.argentina.gob.ar/normativa/nacional/decreto-274-2019-322236/texto).

**Por lo tanto, el descuento que diseñamos —cierto, calculado por una regla publicada y aplicado a todas las operaciones que cumplen las mismas condiciones, sin selección aleatoria— no es por sí mismo el sorteo o premio sujeto al azar que describe el artículo 14.** Que el comercio lo financie con su margen o presupuesto propio, sin recargo en el ticket, sin retener una parte de la compra y sin fondo aportado por clientes anteriores, refuerza que se trata de una reducción del precio asumida por el vendedor. No es necesario vincular ese descuento a un pozo ni a una contribución de terceros.

El Decreto 961/2017 establece requisitos informativos y de participación gratuita para concursos, certámenes, sorteos y mecanismos similares de adjudicación de premios dentro de su ámbito; no lo tratamos como si regulase automáticamente un descuento garantizado sin sorteo ni adjudicación aleatoria. Si una campaña incorpora ruleta, selección de ganadores, premio variable por azar, concurso o mecanismo equivalente, debe revisarse su encuadre y la aplicación del decreto y de las normas locales antes de publicarla. Fuente primaria: [Decreto 961/2017](https://www.argentina.gob.ar/normativa/nacional/decreto-961-2017-291621/texto).

Diseño de Rubrova:
- **Descuentos determinísticos del comercio:** podrán configurarse como campañas comerciales normales, con reglas, límites, precio/base, vigencia y condiciones visibles. No requieren aportes de clientes ni un fondo de compras anteriores.
- **Promociones de azar vinculadas a compras:** ruletas, tickets ganadores, elección aleatoria del siguiente comprador o descuento asignado por sorteo quedan ocultos y bloqueados en la configuración argentina estándar.
- **Experimentos de desempeño:** usar ventanas temporales o cohortes predefinidas y persistentes. No convertir la medición A/B en un sorteo de premios.
- **Promociones aleatorias independientes de toda compra:** no forman parte del producto estándar; cualquier habilitación exige revisión legal, bases, canal gratuito real de participación y registro de evidencia cuando corresponda.
- **Transparencia comercial:** publicar las condiciones reales, vigencia, productos/locales/canales, topes, compatibilidad y precio de referencia aplicable; revisar también normativa de defensa del consumidor, publicidad, exhibición de precios, impuestos y jurisdicción provincial/municipal.

Esta es una interpretación funcional para orientar el diseño del producto, no un dictamen jurídico ni garantía de cumplimiento. Antes de lanzar campañas fuera de descuentos garantizados, revisar el caso concreto con asesoría legal y contable.

## 12. Orden de implementación revisado

1. **Gobierno y configuración, sin activar beneficios:** estados OFF/Draft, permisos dueño/gerente por sucursal, ámbitos y guardrails; catálogo de plantillas Básica/Intermedia/Agresiva y tres estrategias locales custom.
2. **Motor propio de descuentos y medición (primera fase):** promociones determinísticas financiadas por el local, elegibilidad anónima cuando sea posible, versionado inmutable, presupuesto de marketing como tope interno, límites de margen, previsualización/simulación, cohortes/ventanas controladas, comparación contra control y dashboard de margen incremental.
3. **Ledger y puntos registrados:** adhesión explícita, Partner/tarjeta, acumulación Retail pagada y Wholesale por cobros aplicados, historial y reversión.
4. **Canje y catálogo de premios no aleatorios:** descuentos y artículos mediante documentos nativos, cumplimiento, stock y concurrencia.
5. **Producto pendiente comunitario:** contribuciones prepagadas, pool por local, retiros anónimos sin compra, inventory/accounting reconciliation y límites contra abuso.
6. **Cashback monetario:** ledger de crédito de tienda en moneda y obligación contable separado de puntos y pagos.
7. **Sorteos/ruletas:** sólo como módulo opcional independiente, después de dictamen legal y bases sin obligación de compra cuando corresponda; nunca como feature estándar del retail argentino.

**Condición de activación de cualquier estrategia:** simulación con el histórico del local, presupuesto y pérdida máxima, términos visibles, aprobador, fecha y versión; pruebas de reversión y conciliación; y experimento piloto con control. La plantilla agresiva no puede publicarse por encima del margen o presupuesto máximo fijado por el dueño.

## 13. Fuentes primarias

- MyCompany 6.2 fijado en platform/mycompany-6.2.lock.json y las fuentes LSF citadas en §2.
- Open Loyalty Fortune Wheels: https://help.openloyalty.io/gamification/fortune-wheels · https://help.openloyalty.io/gamification/fortune-wheels/creating-fortune-wheels · https://help.openloyalty.io/gamification/fortune-wheels/how-probability-works · https://help.openloyalty.io/gamification/fortune-wheels/implementation-checklist · https://help.openloyalty.io/implementation-guide/module-checklists/fortune-wheels-and-lotteries
- Talon.One: https://docs.talon.one/docs/product/campaigns/settings/manage-campaign-budgets · https://docs.talon.one/docs/product/campaigns/overview · https://docs.talon.one/docs/product/applications/manage-campaign-evaluation · https://docs.talon.one/docs/product/campaigns/analytics/overview
- Voucherify: https://www.voucherify.io/incentive-governance · https://www.voucherify.io/incentive-experimentation · https://www.voucherify.io/promotion-monitoring
- Odoo 19: https://www.odoo.com/documentation/19.0/applications/sales/sales/products_prices/loyalty_discount.html
- ERPNext: https://docs.frappe.io/erpnext/loyalty-program
- Suspended Coffees: https://suspendedcoffees.com/how-it-works/ · https://suspendedcoffees.com/about/
- Argentina, DNU 274/2019, art. 14: https://www.argentina.gob.ar/normativa/nacional/decreto-274-2019-322236/texto
- Argentina, Decreto 961/2017: https://www.argentina.gob.ar/normativa/nacional/decreto-961-2017-291621/texto
- OfferKit: https://github.com/offerkit/offerkit y https://offerkit.dev/docs/solutions/loyalty/
- Identidad del cliente: docs/CUSTOMER_360_AND_INTELLIGENCE.md.
- Precios y venta mayorista: docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md y docs/platform-audit/MYCOMPANY_6_2_SALES_PRICING_LEDGER_MAP.md.
