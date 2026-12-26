# Diferenciales propios de Rubrova

**Actualizado:** 19 de diciembre de 2026  
**Etapa del producto:** ingeniería y validación del primer producto Retail. Rubrova todavía no es una versión productiva.

Esta página explica qué aporta Rubrova sobre MyCompany 6.2 / lsFusion 6.2, qué problema de negocio resuelve cada extensión y qué evidencia permite atribuirle un estado. La base original no se presenta como una carencia cuando ya ofrece la capacidad: se explica qué reutilizamos, qué ampliamos y qué falta. El inventario técnico completo de módulos, scripts, algoritmos, pruebas, automatización y roadmap está en [Autoría y catálogo integral de aportes propios](OWNERSHIP_AND_PRODUCT_CATALOG.md).

## Cómo leer los estados

- **Aceptado en runtime:** el escenario definido fue recorrido en una instancia ejecutable y quedó evidencia enlazada. No implica que todos los casos de uso ni todos los sistemas operativos estén aceptados.
- **Implementado con validación parcial:** hay fuente propia y pruebas de contrato o fixtures; falta una aceptación funcional más amplia, una conciliación real o ambas.
- **En implementación:** existe código o un diseño técnico verificable, pero todavía no se demostró el comportamiento completo.
- **Diseño / roadmap:** hay una especificación o decisión de producto, pero todavía no existe implementación ejecutable.
- **Planificado:** es una dirección de producto, no una función disponible.

Una prueba sintética no demuestra el comportamiento de un comercio real. Una interfaz o una API tampoco se consideran terminadas sólo porque compilen.

## Resumen ejecutivo

| Diferencial | Qué aporta Rubrova | Estado |
|---|---|---|
| Gastos operativos desde POS | Egresos asociados al turno, categoría, confirmación de pago y bloqueo del cierre ante borradores | **Aceptado en runtime** — RCE-01 |
| Ticket comercial detallado | Ticket histórico con artículos, importes, descuentos, local, caja, turno, operador y medios de pago; reimpresión Jasper de 80 mm | **Fuente y composición incorporadas; compilación general #1420 aprobada**. Falta probar la pantalla de impresión y una impresora térmica física |
| Fiado/cuenta corriente en POS | Venta identificada con saldo parcial, aprobación, límites, vencimientos, pagos e historial de precio al pagar | **Diseño funcional e investigación upstream**; no habilitado en POS |
| Ventas mayoristas | Pedidos B2B, tarifas por cliente, plazos, embalajes, entrega parcial y facturación | **Base nativa investigada**; falta configuración Rubrova, experiencia y aceptación E2E |
| Consignación comercial | Stock propio en ubicación externa, rendiciones, comisión, venta del sell-through y conciliación | **Brecha upstream identificada**; requiere desarrollo propio |
| Motor propio de promociones y descuentos | Reglas determinísticas por local, aplicación también a tickets anónimos, límites de margen/presupuesto y medición experimental; coste asumido por el comercio sin recargo ni fondo de clientes | **Planificado**; diseño y pasaporte completos, módulo LSF/aceptación runtime pendientes |

| Devoluciones con límites | Evita devolver más unidades de las vendidas o reintegrar por un medio más de lo cobrado por ese mismo medio | **Implementado con validación parcial**; falta aprobación gerencial y aceptación completa del recorrido de devolución/reintegro por UI |
| Exportación de inventario y reposición | API autenticada de sólo lectura que expone existencias, reservas, compromisos y recepciones; separa hechos de políticas de compra | **Validación con fixtures y runtime CI**; conciliación real pendiente |
| Historial transversal Rubrova | Registro propio de actor, roles, equipo, operación, snapshots saneados, motivo y contexto | **Módulo en composición y compilación CI; aceptación funcional incompleta**. Falta instrumentación de productores, permisos por alcance, consulta y restore |
| Control de pérdidas | Aprobaciones separadas, conteos ciegos, reconteos y seguimiento de cortesías/mermas/diferencias | **Diseño y primeras bases**; no es todavía un sistema preventivo completo |
| Conteo de efectivo | Conteo físico por denominación, snapshot, diferencia, revisión independiente, reconfirmación y estado `STALE`, sin alterar el ledger | **Escenarios base aceptados** (#1279/#1399). La rama del PR #23 agrega cantidades completas obligatorias (`NULL` no contado; cero explícito válido) y un bloqueo no interactivo antes del cierre. #1448: prevalidación y Windows success; build en cola y smoke pendiente. Sigue siendo control durante el turno, no arqueo formal de apertura/cierre |
| Herramientas propias de ingeniería | CLI de integración por módulo, auditoría de fuentes, fixtures, runtime nativo y backup PostgreSQL | **Usadas en CI y desarrollo**; no son funciones comerciales desplegadas |
| Roles operativos Rubrova | Roles comerciales separados del administrador técnico, con predicados y controles de alcance para operaciones específicas | **Base en fuente y escenarios específicos probados**; falta matriz general de mínimo privilegio y gobierno integral de membresías/alcances por empresa, sucursal, caja y turno |
| Herramientas propias de ingeniería | CLI de integración por módulo, auditoría de fuentes, fixtures, runtime nativo y backup PostgreSQL | **Usadas en CI y desarrollo**; no son capacidades comerciales ya desplegadas |
| Terminales de pago | Modelo de proveedores, terminales, asignaciones, intenciones, intentos, devoluciones y liquidaciones | **Base de configuración**; no ejecuta cobros reales |
| Resiliencia de integraciones | Registro persistente de incidentes, clasificación de fallos y manejo de timeout/reintentos de lectura | **Base técnica**; no hay conectores de pago/marketplace productivos acreditados |
| Localización argentina | Textos y captions propios para el primer flujo POS en español de Argentina | **Parcial**; todavía no cubre íntegramente los recursos upstream |
| Análisis de gestión y rotisería | Roadmap de informes reconciliados, producción por tanda, consumo, rendimiento y mermas | **Planificado y en investigación** |

## 1. Operación de caja: gastos operativos desde el POS

**Problema que resuelve.** En muchos comercios, los gastos pequeños se registran en papel o se mezclan con retiros, transferencias o movimientos de venta. Después es difícil saber por qué bajó el efectivo de un turno.

**Base original.** MyCompany ya dispone de documentos nativos `OutgoingPayment`, pagos, cuentas, turnos POS y categorías analíticas. Rubrova los reutiliza; no crea una segunda caja ni un ledger paralelo.

**Aporte propio.** `RubrovaRetailCashExpenses` agrega al POS el alta de un gasto como borrador, la clasificación, su relación con el turno y una acción explícita para marcarlo como pagado. Un borrador no reduce el saldo. Un gasto pagado sí genera el egreso en el ledger nativo. El cierre del turno queda bloqueado mientras existan gastos borrador pendientes, evitando que queden operaciones sin resolver.

**Beneficio para el comercio.** El gerente puede consultar gastos por categoría y turno, distinguir el dinero efectivamente pagado de un gasto sólo cargado y conciliar el efectivo sin inventar una operación de venta.

<badge color="success">Aceptado en runtime</badge>

La matriz RCE-01 se aceptó en [workflow #781](https://github.com/JavierGrecco/Rubrova/actions/runs/46796279783), en Linux x86_64 y macOS ARM64. La prueba creó `RCE/000001` por ARS 300 desde la UI, confirmó que el borrador no alteró el saldo, bloqueó el cierre con el borrador pendiente, marcó el gasto como pagado, cerró el turno y comprobó la persistencia después del reinicio y backup/restore. La ficha [RubrovaRetailCashExpenses](platform-audit/modules/RubrovaRetailCashExpenses.md) contiene el contrato y sus escenarios.

**Límites.** No es una factura de proveedor, una obligación a pagar, un retiro del dueño ni una transferencia bancaria. Los gastos ya pagados no se borran ni se cancelan silenciosamente; falta el circuito de compensación auditada para corregirlos. La aceptación RCE-01 no cubre todas las políticas de permisos ni todos los escenarios de concurrencia.

## 2. Ticket comercial detallado para el cliente

**Problema que resuelve.** Un ticket reducido que sólo muestra el total no permite al cliente comprobar cantidades, precios y descuentos ni ayuda al comercio a aclarar consultas posteriores. Si los datos del catálogo cambian, una reimpresión tampoco debe alterar el registro original.

**Base original.** MyCompany ya conserva `Invoice`, `InvoiceLine`, fecha/hora, numeración, líneas, cobros por medio de pago, caja POS y turno. También proporciona la infraestructura de impresión y JasperReports.

**Aporte propio.** `RubrovaCustomerTicket` introduce la sucursal comercial separada del depósito, una foto histórica del encabezado y una copia de cada renglón vendido, con la distribución real de pagos. En una venta con saldo pendiente, diferencia el total de compra, lo pagado al emitir y el saldo financiado; los pagos posteriores tienen recibos independientes y no alteran el ticket original. La plantilla de 80 mm imprime comercio, local y código identificador, dirección/contacto, número de venta, fecha/hora, caja, turno, operador, cliente opcional, artículos/cantidades/unidades/precios/descuentos, código/EAN e impuestos por renglón cuando correspondan, subtotales, impuestos, total, medios, efectivo entregado y vuelto. La reimpresión usa la misma foto; no vuelve a consultar el catálogo ni altera la venta. El subtotal mostrado como "sin impuestos" usa el neto calculado por MyCompany, para que sumado al componente tributario concilie con el total tanto con impuestos incluidos como adicionales.

**Beneficio para el comercio.** El cliente obtiene una constancia clara de lo comprado y pagado; el personal puede responder consultas y reimprimir una copia sin duplicar operaciones. En pagos mixtos, los importes aplicados se muestran por medio y el efectivo entregado se distingue del vuelto.

**Estado.** Las fuentes `RubrovaCustomerTicket.lsf` y `Retail_printRubrovaCustomerTicket.jrxml` ya están en la composición, lock, despliegues nativos y Docker, preview y smoke. Se agregaron tests estáticos y criterios TKT-01…TKT-14, incluido el ticket con saldo pendiente/fiado. **Todavía no hay aceptación de compilación/runtime de esta iteración ni prueba física en impresora térmica.**

**Límites.** Es un ticket comercial interno, no una factura/boleta fiscal, no un comprobante de ARCA y no el voucher de la tarjeta/QR. La primera ruta es la impresora de caja; la impresión desde terminales inteligentes requiere una integración separada. Un fallo de impresión no revierte una venta o pago confirmado.

Ver [Ficha de integración de RubrovaCustomerTicket](platform-audit/modules/RubrovaCustomerTicket.md) y [política de checkout e impresión](CHECKOUT_AND_PAYMENT_TERMINALS.md).

## 3. Devoluciones: control de cantidades e importes por medio de pago

**Problema que resuelve.** Una devolución parcial repetida puede superar la cantidad originalmente vendida. Un reintegro por medio distinto puede terminar devolviendo más dinero del efectivamente cobrado por ese medio.

**Base original.** MyCompany aporta la factura, la nota de crédito, el pago saliente y las imputaciones que vinculan documentos. Rubrova conserva esos documentos y sus efectos de stock/caja.

**Aporte propio.** `RubrovaRetailReturns` calcula la cantidad que ya se devolvió para cada línea original y limita la cantidad restante. `RubrovaRetailRefundLimits` calcula los importes cobrados y reintegrados por cada medio, y limita el reintegro acumulado al cobro original de ese mismo medio.

**Beneficio para el comercio.** Reduce errores y abusos de cantidad e importe, mantiene la devolución vinculada a la venta original y conserva la separación entre nota de crédito, recepción física y egreso de dinero.

**Estado.** Las extensiones y sus invariantes están en fuente y protegidos por pruebas de contrato; hay pruebas de escenarios de devolución parcial/acumulada en la suite del POS. La aprobación de gerente es una brecha separada y obligatoria antes de considerar terminado el control interno.

**Límites.** Los topes matemáticos no identifican por sí solos si una devolución es legítima ni autorizan al operador. Faltan aprobación previa por otra identidad, permisos por sucursal/caja, pruebas negativas completas y conciliación de todos los efectos de devolución en cada escenario.

## 4. Reposición: datos reales separados de las reglas de compra

**Problema que resuelve.** Un plan de reposición puede recomendar compras equivocadas si cuenta dos veces reservas, confunde stock físico con disponible o incorpora recepciones aún no confirmadas.

**Base original.** MyCompany mantiene los ledgers de inventario, reservas, compromisos de salida y recepciones previstas. También incluye rutinas nativas de reposición, con reglas y ventanas propias.

**Aporte propio.** `RubrovaReplenishmentExport` expone acciones `@@api` autenticadas de sólo lectura. Separa inventario físico/disponible, compromisos pendientes, reservas por línea y recepciones. Un adaptador de Rubrova normaliza esa información para el planificador, mientras que las políticas de demanda, lead time, stock de seguridad, MOQ y múltiplos se mantienen en una entrada separada. El planificador rechaza IDs duplicados, reservas huérfanas o datos incompatibles en vez de inventar cantidades.

**Beneficio para el comercio.** Permite explicar de dónde sale cada sugerencia y detectar si el problema es una falta futura, una recepción atrasada o información inconsistente. No transforma automáticamente una predicción en una orden de compra.

**Estado.** Las cuatro acciones de exportación y el puente tienen pruebas con fixtures, incluyendo lectura después de reiniciar el runtime en escenarios de CI. El adaptador y el planificador también tienen suites automatizadas para los casos sintéticos.

**Límites.** Falta ejecutar y conciliar el exportador contra una base comercial real de MyCompany, validar políticas por producto/ubicación/proveedor y comparar las sugerencias con la rutina nativa. No genera, edita ni confirma órdenes de compra. La historia de demanda y los pronósticos actuales siguen siendo sintéticos o externos al ledger operativo.

Ver [Stock proyectado y planificación de reposición](PROJECTED_STOCK_AND_REPLENISHMENT.md).

## 5. Historial transversal y transparencia operativa

**Problema que resuelve.** El historial original es selectivo: cada módulo debe declarar qué propiedades registrar. Los macros documentales también tienen límites con los borradores. Además, el interruptor `disableHistory` permite omitir parte del registro nativo.

**Base original.** MyCompany/lsFusion aporta `ObjectUtils` y `Doc` para registrar determinadas modificaciones y cambios de estado. Rubrova aprovecha esa información, pero no la considera suficiente como única prueba de una operación comercial sensible.

**Aporte propio.** Se incorpora `RubrovaAuditTrail`, un modelo propio de eventos con actor, roles capturados al momento, equipo, fecha, módulo, acción, entidad, snapshots saneados, motivo, referencia de autorización y contexto de negocio/sucursal/caja/turno. El evento está diseñado para agregarse en la misma sesión del cambio de negocio. También se elimina el interruptor heredado de la interfaz de opciones y el historial propio no depende de él.

**Beneficio para el comercio.** La meta es poder reconstruir una venta, un gasto, un ajuste o una devolución: qué ocurrió, quién intervino, qué cambió, qué motivo se registró y quién autorizó la excepción.

**Estado.** El módulo está incorporado al punto de entrada, al lock reproducible, los scripts de instalación, el preview y el smoke. Las pruebas estáticas del contrato y las rutas de integración pasan. La compilación de plataforma de la iteración #1179 pasó, pero el smoke nativo no terminó aceptando el recorrido de conteo de caja. El PR #23 tiene cambios adicionales en una rama aparte. El módulo de auditoría no está aceptado end-to-end hasta instrumentar productores, permisos por alcance y consultas/restore.

**Límites.** Todavía no se han instrumentado todos los productores de eventos. La restricción de la aplicación no protege frente a un administrador con acceso directo a PostgreSQL. Faltan roles de consulta por alcance, Timeline global, búsqueda/exportación, retención, anclaje de integridad y pruebas de volumen/restore. No es todavía una auditoría universal e inmutable.

Ver [Seguridad, permisos, auditoría y prevención de pérdidas](SECURITY_AND_AUDIT.md) y [Postura de seguridad](SECURITY_POSTURE.md).

## 6. Prevención de pérdidas y arqueo de mercadería

**Problema que resuelve.** El faltante de stock, las salidas sin venta, las anulaciones repetidas y las cortesías pueden quedar ocultos si sólo se mira el total de ventas o el saldo final.

**Base original.** MyCompany ya tiene usuarios/roles configurables, ajustes de inventario, ledgers y el documento `Scrap` para egresos no comerciales. Rubrova busca reutilizarlos, no crear otro saldo de stock.

**Aporte propio en desarrollo.**
- Solicitud y autorización por gerente/propietario para anulaciones confirmadas, devoluciones, cortesías manuales y ajustes de inventario.
- Separación de funciones: quien solicita no puede aprobar su propia excepción.
- Conteo ciego con corte temporal, reconteo independiente ante diferencias materiales y ajuste sólo después de aprobación.
- Clasificación de cortesías, consumo del personal, muestras, donaciones, roturas, vencimientos y desperdicio mediante tipos de salida diferenciados.
- Alertas explicables para revisar diferencias recurrentes por producto, ubicación, turno, usuario, costo y volumen de operaciones.

**Beneficio previsto.** Hacer visibles las pérdidas y su costo, reducir oportunidades de manipulación y permitir que la administración investigue patrones con evidencia en vez de depender de sospechas.

**Estado.** La investigación de los módulos, los puntos de commit y los criterios de aceptación está documentada. El catálogo de rutas CLI incluye seguridad, devoluciones, ajustes y Scrap. Las aprobaciones, el inventario ciego, los reconteos y las alertas todavía no están aceptados en runtime.

**Límites.** Ningún software puede garantizar que no exista robo. Una alerta es una señal para revisión humana, no una acusación ni una sanción automática. La pantalla de conteo de efectivo por denominación es distinta del arqueo físico de mercadería.

Ver [Seguridad y prevención de pérdidas](SECURITY_AND_AUDIT.md) y el [mapa de inventario y ledgers](platform-audit/MYCOMPANY_6_2_INVENTORY_LEDGER_MAP.md).

**Catálogo completo:** [módulos LSF, scripts, algoritmos, pruebas, fixtures, automatización, parches y roadmap propio](OWNERSHIP_AND_PRODUCT_CATALOG.md).

## 7. Caja: conteo físico de efectivo por denominación

**Problema que resuelve.** El saldo teórico de la caja no siempre coincide con el efectivo físico contado por una persona.

**Base original.** MyCompany aporta cuentas, pagos, saldo de efectivo y sesiones POS.

**Aporte propio.** `RubrovaRetailCashReconciliation` registra una foto versionada de denominaciones y cantidades, compara el total contado con el saldo esperado, exige motivo ante diferencias y vuelve a verificar el saldo antes de confirmar. La revisión se realiza con una acción del servidor que conserva usuario y hora; la columna de estado no se edita directamente. Todas las denominaciones deben tener una cantidad explícita: `NULL` es pendiente y `0` es una cantidad válida. La rama PR #23 suma un guard `beforeClose(Session)` que exige un conteo completo y vigente antes de cerrar, sin crear pagos ni ajustes.

**Beneficio previsto.** Permitir un control de efectivo repetible sin falsear los movimientos de dinero.

**Estado.** El conteo base tiene evidencia runtime con fixtures. El nuevo guard de cierre y la validación de cantidades completas están en la rama del PR #23; prevalidación y Windows #1442 pasaron, pero falta build y smoke nativo sobre ese HEAD.

**Límites.** Es un conteo durante el turno, no el arqueo formal de apertura/cierre. El guard exige que un gerente/propietario revise y confirme antes del cierre; también valida empresa, moneda, POS, cuenta y saldo vigente. No realiza el cierre, no modifica la caja y no sustituye el arqueo de mercadería.

Ver [Ficha de arqueo de efectivo](platform-audit/modules/RubrovaRetailCashReconciliation.md).

## 8. Terminales de pago: preparación sin prometer conectividad inexistente

**Problema que resuelve.** Las integraciones de adquirentes requieren representar proveedor, terminal, sucursal, caja, medio de pago, intento, devolución y liquidación sin mezclar esa configuración con la venta interna.

**Base original.** MyCompany dispone de medios, pagos, cuentas y documentos de deuda. Los proveedores externos aportan APIs y protocolos que requieren adaptación individual.

**Aporte propio.** `RubrovaPaymentTerminals` modela cuentas de proveedor, terminales, asignaciones a caja/medio, intenciones, intentos, eventos, devoluciones y líneas de liquidación. `RubrovaIntegrationResilience` aporta un registro de incidencias, timeout máximo y clasificación de respuestas HTTP para sus adaptadores.

**Beneficio previsto.** Preparar un modelo común para incorporar adquirentes sin codificar un proveedor dentro del POS ni perder trazabilidad ante fallos.

**Estado.** Es una base de configuración y resiliencia. No hay cobros reales de adquirentes ejecutados por el módulo de terminales.

**Límites.** No hay proveedor bancario homologado, firmware/hardware de terminal, webhook productivo ni conciliación de liquidaciones con adquirente. El helper HTTP GET no demuestra un flujo POST seguro de pagos ni idempotencia extremo a extremo.

## 9. Localización y experiencia minorista argentina

**Problema que resuelve.** Una instalación técnica no es una experiencia comercial útil si los textos, acciones, reportes y flujos no están presentados en el idioma y contexto del comercio.

**Base original.** MyCompany ofrece ResourceBundle y formularios configurables; mantiene recursos de varios idiomas y módulos regionales.

**Aporte propio.** `RubrovaPOSLocalization` concentra captions y overrides de presentación del primer flujo POS, y `MyCompanyResourceBundle_es_AR.properties` agrega traducciones y claves propias de Rubrova.

**Beneficio previsto.** Facilitar el aprendizaje del cajero y presentar el POS con términos comprensibles para un comercio argentino.

**Estado.** Localización propia parcial y captions del POS incorporados.

**Límites.** La cobertura del ResourceBundle es incompleta y requiere revisión visual de cada módulo. No equivale a adecuación fiscal o legal argentina, ni a integración con ARCA.

## 10. Fiado y cuenta corriente en el POS

**Problema que resuelve.** Los pequeños comercios necesitan vender a clientes conocidos con pago posterior o parcial, pero el saldo debe quedar controlado por cliente, vencimiento, operador y autorización.

**Base original.** MyCompany dispone de deuda comercial sobre `Invoice`, saldos por socio, vencimientos, recibos `IncomingPayment`, imputación de cobros y condiciones de pago. El POS estándar, sin embargo, bloquea la confirmación cuando no se cubre el total.

**Aporte previsto de Rubrova.** Una opción explícita de fiado en el POS que obliga a identificar al cliente; consulta límite, disponible y deuda vencida; requiere autorización de encargado/gerente/administrador; permite pago inicial y pagos parciales posteriores; emite recibos, aplica pagos y muestra la cuenta corriente. Se controlan límites por cliente y alcance operativo. El precio del saldo de mercadería pendiente se actualizará según la lista vigente al momento del pago, conservando factura/precio original y snapshots de cada actualización.

**Beneficio previsto.** Dar flexibilidad comercial sin perder el rastro de quién autorizó, qué se entregó, qué se pagó, cuándo venció y qué saldo queda.

**Estado.** La investigación y el diseño están en [la ficha de Crédito/fiado, consignación y mayorista](RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md). No está implementado ni habilitado en el POS. La decisión técnica sobre cómo representar el cambio de precio dentro de la deuda sin alterar la venta original debe cerrarse antes de programar el LSF y probar pagos parciales, subas/bajas de precio y devoluciones.

## 11. Ventas mayoristas B2B

**Problema que resuelve.** Un comercio que vende a kioscos, revendedores, restaurantes o distribuidores necesita condiciones comerciales diferentes al precio de mostrador y un proceso de pedido/entrega/cobro más completo.

**Base original.** MyCompany ya aporta `SalesOrder`, `SalesPriceType` (Wholesale/Retail/Promotional), `SalesPricelist`, condiciones por cliente, embalajes, reservas, expediciones y facturación según pedido o cantidad entregada.

**Aporte previsto de Rubrova.** Una experiencia de canal mayorista con perfiles B2B, tarifa asignada, vigencia, mínimos por pedido/artículo, cajas/bultos, descuentos por volumen, entrega parcial, crédito disponible y reportes por cliente/canal. Se reutilizan listas, pedidos y ledgers nativos; no se crea un catálogo ni un saldo paralelo.

**Beneficio previsto.** Operar venta minorista y mayorista sobre el mismo catálogo y stock sin mezclar políticas de precios, mínimos ni logística.

**Estado.** La base upstream está investigada; faltan configuración inicial, interfaz orientada al operador comercial, reglas específicas que la base no cubra y pruebas end-to-end de pedido, reserva, entrega, facturación, devolución y cobro. No se presenta aún como canal mayorista disponible.

## 12. Consignación de mercadería en negocios terceros

**Problema que resuelve.** El comercio puede dejar productos en otro negocio, pero necesita seguir siendo dueño de lo no vendido y cobrar sólo lo que el receptor efectivamente rindió.

**Base original.** MyCompany dispone de ubicaciones, traslados entre depósitos, movimientos de stock y aceptación en destino. No se encontró un módulo completo de consignación con rendiciones, comisiones y liquidación al consignador.

**Aporte previsto de Rubrova.** Ubicación externa asignada al receptor; envío y recepción documentados; saldo de stock por producto/lote; rendición periódica de vendidos, devueltos, existentes y dañados; facturación sólo del sell-through aceptado; comisión separada; cobro/liquidación; retorno de sobrantes; investigación y autorización para diferencias.

**Beneficio previsto.** Saber qué mercadería está en cada negocio tercero, cuánto vendió, cuánto debe rendir, qué comisión corresponde y qué unidades siguen siendo propias.

**Estado.** Diseño funcional en [la ficha de Crédito/fiado, consignación y mayorista](RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md). Requiere desarrollo propio y aceptación de movimientos de stock, rendición, comisión, deuda, devoluciones, concurrencia y restore. Entregar stock en consignación no se debe contabilizar como venta.

## 13. Próximos diferenciales: informes y rotisería

La base MyCompany aporta ventas, movimientos de inventario, costos, compras y módulos de fabricación. Rubrova tiene que convertir esos datos en herramientas de gestión comprensibles.

Las líneas previstas son:

- **Informes de gestión:** margen y rentabilidad sólo cuando el costo esté conciliado; rotación, quiebres de stock, devoluciones, descuentos y resultados por producto/categoría/canal.
- **Rotisería y elaboración:** recetas, lotes/tandas, ingredientes consumidos, rendimiento real, porciones obtenidas, ventas, cortesías, vencimientos y desperdicio; costo por tanda y desvío contra receta.
- **Prevención de pérdidas analítica:** diferencias y salidas no comerciales por producto, depósito, ubicación y turno, contextualizadas por cantidad de tickets y volumen.
- **Reposición explicable:** sugerencias respaldadas por ventas y disponibilidad histórica verificadas, con política editable y confirmación humana.

**Estado:** roadmap e investigación. No presentar márgenes completos, pronósticos, producción conectada ni inteligencia artificial como disponibles hasta disponer de datos reales, contratos claros y pruebas de conciliación.

## 14. Qué no prometemos

Rubrova no afirma que hoy:

- impida por sí sola todo robo interno;
- tenga auditoría universal e inmutable contra administradores de base de datos;
- ejecute cobros bancarios o pagos electrónicos reales;
- esté integrada fiscalmente con ARCA o emita comprobantes legales;
- sincronice todas las operaciones offline entre varias cajas;
- genere órdenes automáticas o predicciones fiables a partir de datos sintéticos;
- tenga una versión productiva aprobada.

La propuesta diferencial de Rubrova es avanzar desde una base ERP existente hacia una operación minorista más transparente y explicable, conservando los documentos y ledgers nativos y agregando controles propios allí donde existe una brecha comprobada. Cada avance se presenta con su estado y su evidencia, no como promesa.

## Referencias de proyecto

- [Brief ejecutivo](EXECUTIVE_PRODUCT_BRIEF.md)
- [Seguridad, historial y prevención de pérdidas](SECURITY_AND_AUDIT.md)
- [Postura de seguridad](SECURITY_POSTURE.md)
- [Stock proyectado y reposición](PROJECTED_STOCK_AND_REPLENISHMENT.md)
- [Mapa de integración MyCompany/lsFusion](platform-audit/README.md)
- [Manual técnico y evidencia](ENGINEERING_MASTER.md)
