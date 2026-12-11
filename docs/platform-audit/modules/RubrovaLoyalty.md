# Pasaporte de diseño previo — RubrovaLoyalty

> **Estado:** diseño previo, todavía no existe un archivo fuente con `MODULE RubrovaLoyalty`. Este documento no afirma que la extensión esté compilada, cargada ni disponible en la interfaz. Se crea antes de la implementación para respetar la puerta de integración del proyecto.

**Revisión:** 11 de diciembre de 2026  
**MyCompany fijado:** 6.2 · `d21ca6978717b98b6300d90267f9767db7414008`  
**Diseño funcional:** [Fidelización, puntos y cashback](../../RETAIL_LOYALTY_AND_CASHBACK.md)

## 0. Resumen de integración — lectura de 2 minutos

| Pregunta | Respuesta |
|---|---|
| Módulo(s) exacto(s) | Propuesto: `RubrovaLoyalty` (aún no declarado en LSF). Consumidores nativos a seguir: `Partner`, `DiscountCard`, `DiscountCardPartner`, `DiscountCardInvoice`, `PosDashboardDiscountCard`, `Invoice`, `InvoiceReady`, `InvoiceDebt`, `IncomingPayment`, `IncomingPaymentDebt`, `CreditNote`, `SalesOrderInvoice`, `SalesPricelist`, `SalesPriceType`. |
| Fuente fijada | MyCompany 6.2, commit indicado arriba; fuentes bajo `vendor/mycompany/src/main/lsfusion`. |
| Dominio y responsable | Promociones/Fidelización; la identidad de cliente sigue siendo `Partner`; ventas, pagos, precios e impuestos permanecen bajo MyCompany. |
| Estado de composición | No implementado ni incorporado a `RubrovaCustom`. |
| Nivel de evidencia | Fuentes DiscountCard/Partner/Invoice y mapas de dominio revisados; no existe aceptación runtime de puntos. |
| Caso de uso | Primera fase: aplicar descuentos comerciales propios, determinísticos y financiados por el local, incluso en tickets anónimos; fases separadas: puntos y beneficios asociados a cliente identificado. |
| Punto de entrada de escritura | Pendiente de elegir tras inspeccionar los eventos/transacciones reales de `Invoice`, `IncomingPayment` y `IncomingPaymentDebt`. |
| Punto de lectura | Pendiente: saldo, movimientos, nivel, vigencias y recompensas en ficha Partner y POS, con permisos. |
| Datos que posee | Programa, adhesión, nivel, libro de puntos y cumplimiento de premios. El precio, factura, deuda, pago y caja no pertenecen a este módulo. |
| Dependencias críticas | Partner/DiscountCard, Invoice/CreditNote, cobros aplicados a Debt, descuentos y roles/auditoría Rubrova. |
| Efectos transversales | Precio/descuento/impuestos, deuda y pagos, devoluciones, auditoría, seguridad, concurrencia y reportes; no crea movimientos físicos de efectivo. |
| Riesgo de integración | Duplicación de earn/canje, otorgar puntos por deuda impaga, reversiones parciales, uso simultáneo del saldo, alteración del precio histórico o doble contabilidad del cashback. |
| Decisión reuse-first | Reutilizar tarjetas, Partner, documentos, pagos y descuentos nativos; implementar ledger de puntos propio. OfferKit sólo como referencia, no como autoridad transaccional. |
| Prueba que desbloquea | Ciclo Retail y Wholesale, pagos parciales, canje, devolución, deduplicación, concurrencia, persistencia tras reinicio y conciliación de ledger. |

### Ruta inmediata para quien implemente

1. Ejecutar el CLI exacto para cada módulo upstream y leer `REQUIRE`, consumidores, composición y pasaportes.
2. Leer esta ficha, el dossier [RETAIL_LOYALTY_AND_CASHBACK.md](../../RETAIL_LOYALTY_AND_CASHBACK.md), el mapa Retail/POS, precios, facturación y datos maestros.
3. Seguir una factura desde creación hasta `ready`, deuda, pagos realmente aplicados, devolución y reporte; no escoger un evento de acumulación sólo por su nombre.
4. Completar y revisar la matriz 11.0 antes de escribir LSF, fixtures o automatización.
5. Mantener la implementación en una única rama/PR cuando quede libre la rama temporal actual del repositorio. No agregar este alcance al PR #23 de arqueo de caja.

## 0.1 Prioridad de negocio: descuento comercial propio

El primer alcance funcional no requiere puntos ni un fondo de terceros: el local ofrece el descuento y asume su costo en la propia operación. No se cobra ningún adicional por ticket, no se retiene dinero de compradores y no hay aportes previos de otros clientes. El motor registra el descuento como efecto comercial de la factura nativa, con su snapshot de regla y control de margen; el presupuesto es un límite interno de gasto promocional, no una cuenta de fondos prepagados.

La regla debe admitir tickets anónimos cuando no necesita identidad, ser determinística y garantizar el beneficio a todas las operaciones que cumplen las condiciones publicadas. Partner/DiscountCard sólo son necesarios para segmentación basada en identidad, frecuencia o historial. Puntos, cashback monetario y PayItForward son módulos/interruptores distintos.

La lógica de cálculo, permisos, versiones, topes, prevención de doble aplicación, trazabilidad y métricas se implementará como desarrollo propio de Rubrova en LSF, reutilizando documentos y descuentos nativos. **Estado actual: especificación; aún no existe el módulo, la fuente LSF ni aceptación runtime.**

## 1. Identidad, versión y composición

- **Nombre propuesto:** `RubrovaLoyalty`. Se confirmará cuando exista la declaración real `MODULE`.
- **Namespace propuesto:** `Retail` para integrarse con Partner/POS; confirmar luego de decidir separación de dominios.
- **Fuente propia:** pendiente de crear en `extensions/lsfusion/RubrovaLoyalty.lsf`.
- **Módulo raíz:** `RubrovaCustom`; no modificar su composición hasta superar CLI, pruebas y revisión del contrato.
- **MyCompany 6.2:** fuente fijada por `platform/mycompany-6.2.lock.json`.
- **Mecanismo provisional:** extensión LSF nativa, no servicio HTTP entre módulos de la misma instancia.
- **REQUIRE candidatos, no aprobados:** MyCompany, RubrovaAuditTrail y RubrovaRetailRoles. El CLI determinará dependencias reales y referencias disponibles antes de implementar.

### Fuentes upstream ya identificadas

| `MODULE` | Ruta verificada | Rol en el circuito |
|---|---|---|
| DiscountCard | `vendor/mycompany/src/main/lsfusion/retail/discountCards/DiscountCard.lsf` | Tarjeta con titular Partner, emisión y bloqueo; no saldo de beneficios |
| DiscountCardPartner | `vendor/mycompany/src/main/lsfusion/retail/discountCards/DiscountCardPartner.lsf` | Alta y consulta de tarjetas desde Partner |
| DiscountCardInvoice | `vendor/mycompany/src/main/lsfusion/retail/discountCards/DiscountCardInvoice.lsf` | Vínculo tarjeta↔factura y validación de titular/bloqueo |
| PosDashboardDiscountCard | `vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/PosDashboardDiscountCard.lsf` | Lectura de barcode en POS y selección de tarjeta |
| Partner | `vendor/mycompany/src/main/lsfusion/masterdata/partners/Partner.lsf` | Identidad maestra del cliente |
| Invoice | `vendor/mycompany/src/main/lsfusion/invoicing/invoices/Invoice.lsf` | Documento de venta y sus líneas |
| InvoiceReady / InvoiceDebt | Fuentes del dominio Invoicing | Estado de factura y deuda comercial |
| IncomingPayment / IncomingPaymentDebt | Fuentes del dominio Invoicing | Cobros y su aplicación a deuda |
| CreditNote | `vendor/mycompany/src/main/lsfusion/invoicing/invoices/creditnotes/CreditNote.lsf` | Reversión/devolución vinculada a líneas originales |
| SalesOrderInvoice | `vendor/mycompany/src/main/lsfusion/sales/invoicing/invoices/orders/SalesOrderInvoice.lsf` | Facturación desde pedido mayorista |
| SalesPriceType | `vendor/mycompany/src/main/lsfusion/sales/pricelists/pricetypes/SalesPriceType.lsf` | Tipo de precio asignado a Partner; no es nivel de fidelidad |

**Estado del CLI:** la inspección de fuente confirma rutas concretas para DiscountCard y sus tres consumidores, pero el CLI/preflight todavía no los enumera explícitamente. Debe añadirse esa cobertura al trabajo de integración cuando la rama temporal actual quede libre. No declarar esta ruta validada hasta ejecutar `node scripts/platform/module-integration-route.mjs --module NombreExacto` para todos los nombres anteriores y revisar sus resultados.

## 2. Responsabilidad y límites

**Qué posee RubrovaLoyalty:** definición versionada de programas, adhesión del Partner, niveles, reglas de puntos, ledger append-only de puntos, catálogo de premios y estado de cumplimiento.

**Qué no posee:**
- clientes/identidad: MyCompany `Partner`;
- factura, líneas, precio, impuestos y nota de crédito: MyCompany `Invoice` / `CreditNote`;
- deuda y cobros aplicados: MyCompany `Debt`, `IncomingPayment` y relaciones;
- listas y precios contractuales: `SalesPriceType` / `SalesPricelist`;
- efectivo/medio de pago: Payments/Retail;
- emisión fiscal argentina: adaptador fiscal separado.

| Dato | Autoridad | RubrovaLoyalty |
|---|---|---|
| Identidad de cliente | Partner | Referencia Partner, nunca duplica |
| Tarjeta de identificación | DiscountCard | Lee titular/código; no escribe su saldo |
| Venta y factura | Invoice | Lee documento y base elegible |
| Cobro aplicado | IncomingPayment/Debt | Lee aplicación confirmada; no crea un pago |
| Precio/descuento comercial | Sales/Invoice | Solicita/aplica descuento nativo durante canje según contrato |
| Puntos | RubrovaLoyaltyLedger | Único propietario del saldo de puntos |
| Crédito monetario futuro | Futuro StoreCreditLedger separado | No se mezcla con puntos ni caja |
| Auditoría | RubrovaAuditTrail | Publica actor, motivo y correlación con documento |

Una tarjeta escaneada localiza al Partner; no prueba consentimiento ni adhesión. La venta anónima continúa permitida.

## 3. Casos de uso y secuencia operativa

| Caso | Actor | Precondición | Entrada / acción | Resultado | Excepciones |
|---|---|---|---|---|---|
| Adhesión | Cliente/administración autorizada | Partner válido y programa activo | Vincular Partner a programa | LoyaltyMember activo, sin puntos iniciales | Partner archivado, duplicado o sin consentimiento |
| Identificación Retail | Cajero | Tarjeta válida o cliente confirmado | Escanear tarjeta | Factura vinculada al Partner/miembro | Tarjeta bloqueada, titular distinto o programa inactivo |
| Earn Retail | Sistema | Factura POS confirmada y pago aplicado | Procesar el cobro/atribución elegible | Earn proporcional al importe neto cobrado | Anulación, pago duplicado, artículo excluido |
| Earn Wholesale | Sistema | Factura desde SalesOrder y cobro aplicado a Debt | Procesar cada aplicación de IncomingPayment | Earn por tramo cobrado | Factura impaga, pago rechazado o parcialmente revertido |
| Canje | Cajero/comercial | Miembro activo, saldo suficiente, regla vigente | Seleccionar premio/puntos | Descuento nativo y movimiento Redeem atómico | Saldo concurrentemente consumido, tope o elegibilidad |
| Devolución | Sistema | CreditNote vinculada a venta premiada | Calcular fracción devuelta | Reversal del earn y recuperación del canje cuando proceda | Puntos ya gastados / saldo negativo |
| Ajuste | Gerencia/propietario | Motivo y autorización | Ajuste firmado | Entrada compensatoria y auditoría | Usuario sin permiso |
| Expiración | Scheduler/acción batch | Lotes vencidos según política | Procesar lotes por clave estable | Asiento Expiry por lote | Reejecución, lote ya agotado o vencido |

## 4. Modelo de datos y relaciones

### 4.1 Entidades propuestas

| Entidad | Identidad | Cardinalidad/ciclo |
|---|---|---|
| RubrovaLoyaltyProgram | Código estable + versión de reglas | Muchos programas; alcance explícito Retail/Wholesale |
| RubrovaLoyaltyMember | Partner + Program, único por combinación | Adhesión, pausa y baja; no borra movimientos |
| RubrovaLoyaltyTier | Programa + nivel | Umbrales y beneficios versionados |
| RubrovaLoyaltyLedgerEntry | ID técnico + idempotency key de origen | Append-only; puntos Earn/Redeem/Reversal/Expiry/Adjustment |
| RubrovaLoyaltyReward | Programa + código de premio | Catálogo versionado |
| RubrovaLoyaltyFulfillment | ID de solicitud, Member y documento origen | Pendiente, aplicado, entregado, cancelado/revertido |

El nombre de las clases, propiedades y restricciones se fijará después de inspeccionar convenciones LSF, índices y macros nativos. Esta tabla es modelo conceptual, no código ya declarado.

### 4.2 Propiedades críticas

| Propiedad propuesta | Semántica |
|---|---|
| pointsDelta | Entero con signo; nunca se sobrescribe |
| balanceAfter | Saldo posterior al asiento, consistente con el ledger dentro de la transacción |
| sourceType/sourceId | Factura, aplicación de pago, nota de crédito, premio o ajuste |
| sourceEventKey | Clave única del evento económico para evitar doble earn/reversal |
| ruleVersion | Regla de acumulación/canje congelada |
| eligibleBase | Importe neto elegible, precisión y moneda declaradas |
| expiresAt | Vencimiento del lote Earn individual; NULL significa sin vencimiento sólo si programa lo permite |
| businessScope/programScope | Canal, empresa/programa y condiciones que se aplicaron |

El saldo se deriva del ledger. Un snapshot/cache, si se introduce, será derivado y conciliable, nunca autoridad distinta.

## 5. Formularios, navegación y experiencia de uso

Diseño inicial:
- Ficha Partner: sección de adhesión, programas activos, saldo y movimientos recientes.
- POS: tarjeta existente identifica al cliente; panel muestra puntos disponibles y canje permitido, sin ocultar precio ni total.
- Mayorista: resumen del saldo y nivel en ficha/pedido/factura para usuarios comerciales autorizados.
- Administración: programas, reglas versionadas, niveles, premios, expiraciones y auditoría.
- Reportes: puntos emitidos, usados, revertidos, vencidos, saldo pendiente, costo de premios y margen incremental.

Los nombres exactos de formulario/acción y los permisos UI quedan pendientes de CLI y diseño de escenarios. El permiso real se aplicará en servidor, no sólo ocultando botones.

## 6. Contratos de integración y comunicación

### 6.0 Mecanismo por operación

| Operación | Mecanismo provisional | Evidencia/condición |
|---|---|---|
| Identificar tarjeta/Partner | Acción/propiedad nativa POS | DiscountCard/PosDashboardDiscountCard |
| Leer saldo | Propiedad/consulta LSF de sólo lectura | Ledger del mismo runtime |
| Registrar earn/reversal | Hook/acción dentro de transacción nativa de venta/cobro/nota | Debe descubrirse el evento exacto en los módulos upstream |
| Aplicar canje | Diálogo/acción UI nativa + transacción de factura | Descuento y Redeem deben confirmar o revertirse juntos |
| Expiración | Acción batch/scheduler nativo | Clave por lote, reejecutable y auditable |
| Integración de canales externos | API sólo si se demuestra endpoint y auth apropiados | No exponer escritura sin contrato, permisos e idempotencia |

No introducir HTTP entre módulos de la misma instancia. No escribir directamente en tablas físicas del ledger de facturas/pagos/precios.

### 6.1 Límites del servicio externo OfferKit

OfferKit permanece como referencia. Su propia documentación señala que el consumidor calcula puntos, eventId no deduplica earning, la elegibilidad/entrega de premios depende del integrador y reward redemption carece de idempotency key en el body. No usar OfferKit como fuente de saldo mientras esa integración no pueda garantizar idempotencia, reversión y conciliación con MyCompany.

## 7. Estados, transacciones y efectos

### 7.1 Estados propuestos

- Programa: Draft → Active → Paused → Ended.
- Miembro: Pending → Active → Suspended → Withdrawn.
- Cumplimiento de premio: Requested → Reserved → Applied/Delivered → Reversed/Cancelled.
- Asiento ledger: no se edita ni se elimina; el efecto posterior se expresa con otro asiento compensatorio.

### 7.2 Frontera transaccional

- Earn, pago aplicado y fuente de evento se deben confirmar una sola vez, en la misma instancia/operación nativa o mediante un outbox si una frontera inevitable obliga a asíncrono.
- Canje: validar saldo y registrar Redeem junto con el descuento nativo dentro de una transacción serializable; ante cancelación de la factura, no consumir puntos.
- Reversión: calcular proporción desde base elegible original y movimientos aún no revertidos.
- Concurrencia: el saldo disponible se comprueba y consume atómicamente; dos cajas no pueden canjear el mismo saldo.
- Reintentos: clave idempotente única por origen/caso; misma clave y mismo resultado, misma clave con datos distintos debe rechazarse.
- Puntos insuficientes, moneda/base inválida, programa inactivo o miembro no habilitado deben rechazar sin efectos parciales.

### 7.3 Efectos en ledgers

| Efecto | Autoridad | Momento |
|---|---|---|
| Precio, descuento e impuesto | Invoice/Sales | Canje antes de confirmar/pagar según mecanismo nativo |
| Deuda y pago | Debt/IncomingPayment | Sin movimientos inventados por puntos |
| Caja | Retail/Payment | Puntos no son efectivo ni método de pago |
| Stock y costo | Inventory/CostLedger | Sin efecto por puntos; sólo cambia si un premio entrega artículo como venta/egreso nativo correctamente documentado |
| Puntos | RubrovaLoyaltyLedger | Earn/Redeem/Reversal/Expiry en transacciones controladas |
| Cashback monetario | Futuro StoreCreditLedger | Pasivo/crédito de tienda separado; requiere conciliación contable y tratamiento fiscal |

## 8. Seguridad, permisos y auditoría

- Adhesión: cliente/usuario autorizado; verificar Partner, estado y consentimiento.
- Earn/reversal: generado por servidor a partir de documento/cobro válidos; no aceptar delta arbitrario desde navegador.
- Canje: servidor verifica saldo, programa, vigencia, alcance y total elegible.
- Ajustes manuales: rol autorizado, motivo obligatorio, límites, doble aprobación cuando la política lo requiera.
- Consulta de saldo: operador sólo dentro del contexto comercial permitido; datos financieros/CRM restringidos por rol.
- Auditoría: actor, fecha, comercio/local/caja/turno, programa, origen, motivo, importe base, delta, ruleVersion, resultado y correlación.
- La separación empresa/sucursal/caja/turno deberá respetar el diseño de alcance en SECURITY_AND_AUDIT; los roles globales no son suficiente autorización.

Pruebas negativas incluirán: usuario sin rol, otro negocio/sucursal, empleado bloqueado, Partner no adherido, tarjeta ajena/bloqueada, programa vencido, saldo insuficiente, reintento duplicado y canje concurrente.

## 9. Configuración y prerrequisitos de runtime

- Programa Retail y programa Wholesale iniciales, reglas versionadas y moneda.
- Tipo de precio/lista mayorista sin modificar acuerdos existentes.
- Partner cliente real; tarjeta existente como alias/identificador opcional.
- Empresas, sucursales, cajas y usuarios dentro del alcance autorizado.
- Scheduler para expiración sólo si se decide vencimiento.
- Backup/restore del nuevo ledger y conciliación de saldo derivado.
- Localización es_AR para formularios, recibos e informes.
- Offline: no habilitar canje offline multi-caja sin reserva/sincronización de saldo exclusiva; no se puede garantizar saldo con dos nodos desconectados.

## 10. Excepciones y límites conocidos

| Situación | Comportamiento/decisión |
|---|---|
| Venta anónima | Válida; no genera puntos |
| Factura impaga/fiado | No genera puntos por importe aún no cobrado |
| Pago parcial | Earn proporcional al importe neto elegible aplicado |
| Devolución parcial | Reversal exacto sobre el Earn original |
| Puntos ya canjeados al devolver compra | Reversal puede dejar saldo negativo; se bloquean nuevos canjes hasta recomposición o ajuste autorizado |
| Doble webhook/reintento | No duplicar por clave única de origen |
| Dos cajas simultáneas | Un solo canje puede consumir cada unidad disponible |
| Cambio de regla | No reinterpreta historial; ruleVersion se congela |
| Expiración | Asiento por lote; no borra earn ni historia |
| Cash refund solicitado | Usar CreditNote y egreso real; puntos/cashback no sustituyen reembolso |
| Cashback monetario | Fuera de fase 1; requiere cuenta/pasivo, saldo en moneda y tratamiento contable/fiscal |
| Partner fusionado/duplicado | Pendiente de contrato para preservar IDs y movimientos históricos; no mover ledger automáticamente |

## 11. Matriz de pruebas y evidencia

### 11.0 Diseño previo a implementar

| ID | Estado y datos | Actor/acción | Mecanismo | Resultado esperado |
|---|---|---|---|---|
| RL-01 | Retail anónimo; venta válida | Cajero finaliza venta | UI POS nativa | Venta válida, 0 puntos |
| RL-02 | Retail; ARS 25.000 netos elegibles efectivamente cobrados; regla de prueba 1 punto/ARS100 | Cajero cobra | Invoice + cobro nativo | Earn +250 una sola vez |
| RL-03 | Retail; pago mixto efectivo/tarjeta/QR de mismo Partner | Cajero identifica con tarjeta | Barcode + factura nativa | Mismo Partner vinculado, sin inferir pagador |
| RL-04 | Saldo 250 puntos; canje 100 = ARS100 descuento de prueba | Cajero solicita canje | UI dialog + acción nativa | Descuento ARS100 y Redeem −100 atómicos; caja/payment sin movimiento |
| RL-05 | Nota de crédito por 20% de RL-02 | Operador autorizado crea devolución | CreditNote nativa | Reversal −50 ligado al Earn |
| RL-06 | Wholesale; ARS1.000.000 neto elegible, cobro aplicado 50% + 50% | Administración registra cobros | IncomingPaymentDebt nativo | +5.000 por cada tramo, sin duplicate |
| RL-07 | Factura mayorista impaga/fiada | Operador confirma deuda | InvoiceDebt | 0 puntos hasta cobro aplicado |
| RL-08 | Mismo Partner en Retail/Wholesale | Dos operaciones | Programas separados | Dos saldos aislados |
| RL-09 | Reenvío del mismo evento de cobro | Sistema reintenta | Idempotent native action | Un único Earn |
| RL-10 | Saldo concurrente canjeado en dos cajas | Dos usuarios | Dos sesiones reales | Como máximo un canje exitoso |
| RL-11 | Earn parcialmente devuelto y puntos previamente gastados | Nota de crédito | Reversal | Saldo puede negativo, nunca doble compensación |
| RL-12 | Lote de puntos vencido | Scheduler/reproceso | Acción batch nativa | Expiry único, saldo reconstruible |
| RL-13 | Ajuste sin rol/motivo | Usuario restringido | Acción servidor | Denegado, ningún delta, auditoría |
| RL-14 | Reinicio y restore | Operador consulta historial | Runtime/API de sólo lectura | Ledger, saldo y vínculos intactos |

Supuesto de test, no configuración comercial inicial: 1 punto por ARS100 de importe neto elegible y 1 punto = ARS1 de descuento máximo. Los límites definitivos, redondeo, topes, exclusiones y vigencias deben ser aprobados por producto/negocio antes de producción.

### 11.1 Evidencia observada frente a esperada

**Estado actual:** no ejecutado; aún no hay fuente LSF, fixture ni API de loyalty. Las filas anteriores son aceptación futura, no resultados.

## 12. Decisión reuse-first y plan

| Alternativa | Evaluación | Decisión |
|---|---|---|
| Nativo configurable MyCompany | Tarjeta identifica al Partner; DiscountCard no maneja saldo ni ledger | Reutilizar identificación |
| Extensión nativa MyCompany/lsFusion | Permite operar con Partner, Invoice, Debt, Payment, CreditNote en misma instancia | Implementar ledger y programa propios |
| Adaptador OfferKit | MIT y funciones atractivas, pero falta idempotencia/autoridad/compensación para el checkout | No adoptarlo como fuente de saldo en fase inicial |
| ERPNext loyalty | Referencia funcional integrada en su propio ERP | Aprendizaje, no dependencia |
| Módulo Rubrova nuevo | Brecha demostrada: no hay puntos/cashback en el runtime | `RubrovaLoyalty` propuesto |
| Cashback monetario | Requiere ledger/cuenta en moneda y política contable/fiscal | Segunda fase separada |

**Brecha demostrada:** las fuentes de MyCompany DiscountCard sólo identifican al titular y asocian la tarjeta a factura; no poseen puntos, wallet, tier ni redención.

**Cambios permitidos:** clase de programa, miembro y ledger propios; formularios/acciones nativos; consumidores explícitos de cobros, devoluciones y canje; auditoría.

**Cambios prohibidos:** duplicar Partner/Invoice/Payment/Debt/PriceList; usar tarjeta como saldo monetario; crear IncomingPayment ficticio para puntos; otorgar puntos a facturas impagas; editar ledger histórico; consumir puntos fuera de transacción; inferir identidad del pagador.

**Rollback:** antes de habilitar programas reales, desactivar programa/canje sin borrar historial; asientos compensatorios para errores; migraciones con backup/restore probado.

**Bloqueos de aceptación:** CLI exacto, contrato de eventos nativos, permisos por ámbito, cálculo de impuestos/descuento, idempotencia, reversión, concurrencia, vencimientos y restore.

## 14. Gobierno por dueño/gerente, experimentos locales y premios anónimos

### 14.1 Estado por defecto y ámbito de activación

- Instalación nueva: todos los programas y capacidades Disabled/Draft; no enrolar clientes, emitir puntos o entregar beneficios automáticamente.
- Los toggles separados (Earn, Redeem, Rewards/Coupons, Campaigns, Experiments, Store Credit y PayItForward) se verifican en servidor.
- El dueño puede administrar todos los ámbitos y guardrails. El gerente sólo los locales asignados y dentro del máximo de presupuesto, margen, beneficio y canal fijado por el dueño.
- Ámbito explícito: empresa/cadena, grupo de locales o local individual. El saldo compartido/aislado entre locales se decide explícitamente. Retail y Wholesale nunca comparten un mismo balance por accidente.
- Desactivar detiene emisiones y nuevas campañas; no borra ni confisca puntos, cupones o obligaciones emitidas. Los derechos ya otorgados se cumplen según su versión original y política de cierre.
- Estrategias publicadas son inmutables; toda modificación crea una nueva versión Draft. Earn/Redeem/Reward guarda la versión exacta aplicada.

### 14.2 Plantillas y límites de estrategias

El catálogo local presenta tres plantillas editables: Básica/Conservadora, Intermedia/Equilibrada y Agresiva/Crecimiento. Además, el local puede guardar hasta tres estrategias custom. Son perfiles de configuración, no tiers del cliente. Cada uno define acumulación, elegibilidad, exclusiones, canje, expiración, presupuesto, límites por ticket/cliente/período, categorías, margen mínimo y reglas de combinación.

No se asignan ratios/ARS ni topes universales al instalar. Cada programa se previsualiza/simula con datos históricos y presupuesto antes de publicar. Como máximo una política comercial principal se ejecuta por local/canal, salvo experimento expresamente aprobado; no sumar promociones por accidente.

### 14.3 Experimentos y resultados

Experimentos requieren hipótesis, control, una o más variantes, población/ámbito, período, presupuesto individual, criterio de éxito, baseline y fecha de cierre. Primera modalidad recomendada: switchback por ventanas temporales comparables dentro del mismo local. Alternativa: cohortes determinísticas predefinidas (nuevos/recurrentes, grupos de compra o nivel). La asignación y versión quedan congeladas; las variantes no se superponen.

Métricas obligatorias: ventas netas, unidades, ticket medio, margen de contribución, costo promocional, margen incremental después del costo, clientes/tickets identificados, frecuencia/retención por cohortes, Earn/Redeem/Expiry/Reversal, premios emitidos/redimidos/vencidos y pasivo promocional pendiente. Mostrar muestra, denominador y limitaciones; si la muestra es pequeña, no declarar ganador estadístico.

No usar una ruleta o selección aleatoria de ganadores para el A/B de compradores argentinos. La asignación aleatoria de un premio también puede ser una promoción de azar vinculada a compra. Cualquier otro tipo de randomización de variante requiere evaluación legal; el modo predeterminado será por tiempo/cohorte predefinida.

### 14.4 Fondo comunitario de productos pendientes

El flujo independiente PayItForwardPool admite contribución voluntaria de un SKU o importe a un catálogo limitado, ligado a un local. La contribución se vincula a factura/actor/fecha/producto/importe; no genera una venta adicional al momento del retiro. Un tercero puede solicitar y retirar una unidad disponible sin registrarse y sin compra adicional. Cada retiro genera un PayItForwardClaim de uso único, un movimiento nativo de inventario y la liquidación de la obligación/prepago correspondiente. El aporte y el retiro jamás deben fabricar IncomingPayment/CashMovement ni duplicar Invoicing revenue.

Estados mínimos: Funded → Available → Reserved → Redeemed, con Expired/Refunded/Cancelled según reglas. Definir sustitución, vencimiento, devolución previa a reclamo, tratamiento cuando ya fue retirado, tope por local/día, permisos del cajero y auditoría. No publicar hasta aprobar con contador el método de prepago/aporte, el documento fiscal, la cuenta de contrapartida y el reconocimiento de costo/IVA.

### 14.5 Azar, ruletas y gate argentino

Open Loyalty Fortune Wheels demuestra una implementación técnica real de premios aleatorios; el flujo es miembro + spin entry + draw, no un comprador anónimo sin perfil. Talon.One soporta sesiones anónimas y pools de giveaway, pero sus operaciones de loyalty requieren profile. En Rubrova, las ruletas/sorteos se mantienen ocultos y bloqueados por defecto.

**Precisión normativa:** el artículo 14 del DNU 274/2019 no prohíbe cualquier descuento ni toda promoción ligada a una compra. El inciso a) trata premios/regalos relacionados directa o indirectamente con una compra cuando interviene el azar; el inciso b) trata concursos/certámenes/sorteos cuya participación se condiciona a comprar. Un descuento de importe/porcentaje cierto, aplicado automáticamente por una regla publicada a todas las operaciones elegibles, sin sorteo ni selección aleatoria, no es por sí mismo uno de esos supuestos. El Decreto 961/2017 se refiere a concursos, sorteos y mecanismos similares de adjudicación de premios en su ámbito, no a cada reducción de precio garantizada. La jurisdicción y las condiciones publicitarias concretas pueden requerir revisión legal; no afirmar aprobación normativa sólo por permitir una configuración.

No implementar ruleta post-compra, ticket ganador, importe sorpresa sorteado ni elección aleatoria de compradores en el estándar argentino. Un experimento A/B mide campañas con cohortes persistentes o ventanas temporales predefinidas, no distribuye premios por azar.

### 14.6 Nuevos criterios de aceptación de diseño

| ID | Caso | Resultado esperado |
|---|---|---|
| RL-15 | Instalación limpia | Todo OFF/Draft; ninguna venta anónima o registrada genera puntos/cupones automáticamente |
| RL-16 | Gerente del local A intenta modificar local B | Rechazo servidor; dueño puede configurar A/B |
| RL-17 | Estrategia publicada se modifica | Se crea versión nueva; la versión aplicada a ventas previas permanece intacta |
| RL-18 | Dueño pausa el earn | Cero nuevas emisiones; saldo e historial previo conservados, canje/cierre según política publicada |
| RL-19 | Presupuesto/cap diario/margen mínimo alcanzado | Se bloquea nueva emisión, registra razón y alerta; no hay sobreconsumo |
| RL-20 | Prueba switchback A/control/B | Cada ticket queda asignado a una versión/ventana; se comparan margen neto y retención |
| RL-21 | Seis estrategias disponibles | 3 presets editables + hasta 3 custom por local; sólo se ejecuta la estrategia publicada del alcance |
| RL-22 | Producto Pendiente: una unidad financiada y un retiro anónimo | Una sola entrega, sin cliente ficticio, sin compra adicional y con stock/obligación conciliados |
| RL-23 | Dos cajeros reclaman simultáneamente el último producto pendiente | Un solo claim exitoso y una sola salida de stock |
| RL-24 | Anulación del aporte antes de su retiro | Se revierte la contribución y su saldo; no queda producto reclamable |
| RL-25 | Aporte ya retirado intenta devolución | Se aplica política explícita de compensación; no borrar claim ni inventar ingreso |
| RL-26 | Promoción aleatoria asociada a compra en locale AR | La regla no se puede publicar; necesita gate legal específico y ruta de participación gratuita si corresponde |
| RL-27 | Campaña determinística anónima | Beneficio garantizado a todo ticket elegible o cupón único en ticket, sin perfil ni selección aleatoria |
| RL-28 | Descuento financiado por el local | Reduce el precio de la operación; no agrega cargo, retención ni aporte al ticket, y no consulta compras de terceros |
| RL-29 | Descuento activo con consumidor final anónimo | Aplica la regla determinística sin crear Partner/tarjeta/miembro ficticio |
| RL-30 | Presupuesto promocional agotado | Bloquea nuevas aplicaciones/emisiones según política; el presupuesto es límite interno del comercio, no un fondo de dinero aportado por clientes |
| RL-31 | Mismo ticket/regla reintentados o revertidos | Aplicación idempotente y reversión vinculada al documento/version original; sin descuento duplicado |
| RL-32 | Promoción comercial garantizada sin azar | Permitida en el diseño estándar; mismo resultado para cada operación con iguales condiciones, con términos claros y controles de margen |

## 13. Relaciones y rutas de lectura

- [Fidelización, puntos y cashback](../../RETAIL_LOYALTY_AND_CASHBACK.md)
- [MyCompany 6.2 Retail/POS/Sesiones](../MYCOMPANY_6_2_RETAIL_POS_SESSIONS_MAP.md)
- [MyCompany 6.2 Ventas, precios y ledger](../MYCOMPANY_6_2_SALES_PRICING_LEDGER_MAP.md)
- [MyCompany 6.2 Facturación, deuda y pagos](../MYCOMPANY_6_2_INVOICING_LEDGER_MAP.md)
- [MyCompany 6.2 Datos maestros](../MYCOMPANY_6_2_MASTERDATA_RELATIONSHIPS_MAP.md)
- [Seguridad y auditoría](../../SECURITY_AND_AUDIT.md)
- [Cliente 360 e inteligencia](../../CUSTOMER_360_AND_INTELLIGENCE.md)
- [Crédito, consignación y mayorista](../../RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md)
- [Manual técnico](../../ENGINEERING_MASTER.md)

**Definición de terminado:** esta ficha está completa como diseño previo y mantiene explícitos los pendientes. No es guía de implementación lista hasta que se resuelvan los módulos exactos, consumidores, transacciones y mecanismos del CLI y se implementen las pruebas. El módulo no está disponible en runtime.
