# Brief ejecutivo de producto — Rubrova

**Revisión:** 6 de diciembre de 2026  
**Etapa:** cierre de validación transaccional y preparación del primer producto Retail; todavía no es una versión productiva.

## 1. Qué es Rubrova

Rubrova es una plataforma de operación y gestión comercial orientada a negocios que necesitan unificar su punto de venta, inventario, compras, proveedores, clientes, caja y análisis de gestión.

La ambición de producto no es sumar pantallas administrativas. Es ofrecer una única secuencia operativa verificable: una venta queda registrada como operación comercial interna y se refleja en los cobros, la caja y el inventario; una compra y su recepción actualizan el abastecimiento; y los reportes se construyen sobre los movimientos reales que originaron cada indicador. La emisión fiscal y la conexión con ARCA no son requisitos para aceptar el primer circuito interno de Retail.

**Idea central:** simplificar la operación diaria y mejorar la calidad de las decisiones sin perder control sobre el dato.

El primer Retail debe entregar un ticket comercial claro y detallado a cada cliente, con la misma trazabilidad del cobro y de la caja que conserva la administración.

El catálogo [Diferenciales propios de Rubrova](PRODUCT_DIFFERENTIATORS.md) explica qué amplía el producto sobre MyCompany/lsFusion, el problema de negocio, el beneficio, los límites y el nivel de evidencia de cada capacidad.

## 2. Problema y oportunidad

En comercios y empresas de distribución, la información suele quedar separada entre caja, planillas, sistemas administrativos, marketplaces, mensajería, terminales de pago y transportistas. Esa separación dificulta:

- conocer el disponible real después de reservas y compromisos;
- conciliar ventas, cobros, movimientos de caja, registros comerciales internos e inventario;
- medir margen real por artículo, marca, canal, área y sucursal;
- distinguir una caída de demanda de un período sin stock;
- reponer con anticipación sin duplicar compromisos ni generar compras a ciegas;
- conservar trazabilidad cuando una integración externa falla.

Rubrova aborda estos problemas desde un núcleo transaccional común y una arquitectura que permite incorporar capacidades de forma progresiva.

## 3. Usuarios y segmentos objetivo

El diseño contempla distintos perfiles sobre un núcleo compartido:

| Perfil | Necesidad principal |
|---|---|
| Kioscos, almacenes y autoservicios | Cobro rápido, caja, catálogo, stock y reposición |
| Supermercados y comercios minoristas | Sucursales, depósitos, precios, promociones y control de margen |
| Panaderías, rotiserías y gastronomía | Productos, recetas, producción, mermas, costos y turnos |
| Mayoristas y distribuidores | Escalas de precio, mínimos, crédito, compras y entregas |
| Servicios B2B | Clientes empresariales, contratos, SLA, agenda y seguimiento |
| Administración y dirección | Caja, compras, costos, rentabilidad, riesgos y rendimiento por área/canal |

Estos son segmentos previstos por el diseño; todavía no representan instalaciones ni clientes comerciales validados.

## 3.1 Prioridad de entrada al mercado

La primera entrada comercial se enfoca en **kioscos, almacenes y minimercados** con una sucursal, una caja y un depósito. Son el primer contexto para validar que una venta cotidiana quede conciliada con su registro comercial interno, los cobros, la caja y el inventario, y que el administrador pueda abastecerse y controlar gastos y resultados sin operar un ERP complejo.

El orden de expansión previsto es:
1. Retail básico para kiosco/almacén/minimercado.
2. Piloto real con una operación y catálogo representativos; consolidación de caja, stock, compras y soporte.
3. Informes y sugerencias de reposición sobre los datos verificados que el negocio genere desde la primera venta.
4. Rotisería como primer perfil de producción alimentaria; luego panadería sobre el mismo motor común.
5. Multisucursal, supermercados, mayorista, ecommerce, marketplaces, WhatsApp, distribución y otros canales.

Es una secuencia de enfoque, no una reducción de la visión de Rubrova. La arquitectura conserva las dimensiones futuras desde el inicio, pero no se intentan implementar ni lanzar todos los perfiles en paralelo. Los segmentos indicados son objetivos; no representan clientes ni instalaciones ya validados.

## 4. Propuesta de valor prevista

1. **Operación integrada:** POS y gestión trabajan sobre una única autoridad de inventario, ventas, pagos y caja.
2. **Ticket verificable:** cada compra deja un detalle histórico con artículos, cantidades, precios, descuentos, local, caja, turno y medios de pago; se puede reimprimir sin rehacer la venta.
3. **Continuidad local:** el núcleo debe seguir operando en la red local aunque un proveedor externo o Internet no esté disponible.
4. **Trazabilidad:** anulaciones y devoluciones generan movimientos auditables; no se corrige historia mediante borrado silencioso.
5. **Reposición responsable:** el planificador distingue existencia física, disponibilidad, reservas, compromisos y recepciones previstas; sus recomendaciones no crean órdenes automáticamente.
6. **Inteligencia explicable:** cada métrica y recomendación debe poder rastrearse a los hechos, reglas y supuestos que la produjeron.
7. **Extensibilidad controlada:** los canales, adquirentes y proveedores se incorporan con contratos, idempotencia, límites y recuperación.

No se presentan estas capacidades como resultados comerciales medidos: son objetivos de producto y criterios de aceptación.

## 5. Diferenciadores que se están construyendo

### Control del inventario y abastecimiento

MyCompany mantiene separados el stock físico y el disponible. Rubrova trabaja sobre esa semántica: el disponible descuenta reservas que participan en la disponibilidad, mientras que los compromisos de salida y las recepciones previstas se concilian por identidad de línea para evitar dobles conteos.

La primera integración del planificador es estrictamente de lectura. Necesita políticas explícitas de demanda, lead time, stock de seguridad, MOQ y múltiplos; no inventa esos valores.

### Operación local con resiliencia

La ruta prioritaria de desarrollo es Java 21, PostgreSQL 18 y Tomcat 9 ejecutándose de forma nativa. Docker se mantiene como diagnóstico y empaquetado, no como dependencia obligatoria de la operación local prevista.

### Rentabilidad y demanda con historia

El modelo contempla vigencias de precios y costos, disponibilidad, quiebres de stock, devoluciones, promociones, canales, marca y unidad de negocio. El objetivo es distinguir demanda observada, demanda censurada y pronósticos, evitando presentar estimaciones como ventas reales.

### Historial profesional y transparencia operativa

MyCompany aporta historiales selectivos por módulo; Rubrova está construyendo una capa transversal propia para que el recorrido de una operación no dependa de que cada pantalla haya declarado manualmente qué propiedad registrar. La base `RubrovaAuditTrail` captura usuario, roles vigentes al momento, equipo, instante, acción, entidad, estado anterior/posterior saneado, motivo, autorización y contexto de negocio/sucursal/caja/turno. Los eventos deben confirmarse junto con la transacción comercial, sin dejar un "éxito" registrado cuando la operación se revierte.

Rubrova también elimina la opción heredada que permite desactivar el historial genérico dentro de la aplicación. El historial propio no depende de ese interruptor y sus eventos no se pueden editar/borrar desde la lógica de negocio; una corrección se registra como otro evento relacionado.

**Estado:** la base del módulo ya está incluida en la composición, lock y rutas de despliegue. Falta superar el build/runtime de esta iteración, instrumentar todos los módulos, completar permisos por alcance, consulta Timeline, exportación auditada, archivo y protección frente a cambios directos en PostgreSQL. No se presenta todavía como auditoría universal aceptada.

### Control interno y prevención de pérdidas

El diferencial de Rubrova no será sólo mostrar existencias y ventas, sino ayudar a explicar dónde se producen pérdidas: anulaciones, devoluciones, cortesías, consumos internos, mermas, ajustes, gastos y diferencias por caja/turno/producto. La política prevé que las excepciones sensibles necesiten gerente o propietario, con separación entre quien solicita y quien aprueba. Para el arqueo de mercadería se diseña conteo ciego, reconteo independiente, corte temporal y ajuste autorizado.

La base MyCompany `Scrap`/`ScrapType` se reutiliza como salida no comercial para cortesías, muestras, consumo de personal y mermas, valorizando la salida por los ledgers nativos de inventario y costo. No se deben disfrazar como ventas ficticias ni duplicar el ledger.

**Estado:** investigación de módulos y puntos transaccionales documentada; todavía faltan las autorizaciones server-side, la interfaz y aceptación runtime del conteo ciego, las reglas de `Scrap`, alertas explicables y conciliación completa. Los indicadores orientan una revisión humana, nunca una acusación automática.

## 6. Arquitectura actual

Rubrova parte de MyCompany 6.2 y lsFusion 6.2, con fuentes vendorizadas y versiones fijadas. El núcleo funciona como una suite integrada; no se etiqueta como microservicios.

- **Servidor y lógica:** Java 21 / lsFusion 6.2.
- **Aplicación base:** MyCompany 6.2.
- **Cliente web:** GWT / Apache Tomcat 9.
- **Persistencia:** PostgreSQL 18.
- **Extensiones Rubrova:** módulos propios para localización POS, resiliencia, configuración de terminales de pago, exportación de reposición y la base inicial de historial transversal (`RubrovaAuditTrail`), aún pendiente de aceptación runtime.
- **Análisis y herramientas:** adaptadores Python y pruebas reproducibles.

El código de la plataforma y de MyCompany está en vendor; las extensiones y los scripts propios permanecen en sus directorios del repositorio.

## 7. Estado verificable a la fecha

| Hito | Evidencia | Lectura correcta |
|---|---|---|
| Fuentes MyCompany/lsFusion y compilación propia | [CI #916](https://github.com/JavierGrecco/Rubrova/actions/runs/47461005108) | Prevalidación compartida, Windows, compilación lsFusion 6.2/GWT/MyCompany 6.2 y empaquetado pasaron sobre el mismo SHA |
| Runtime nativo Linux x86_64 | CI #916, smoke obligatorio sin Docker | Java 21, PostgreSQL 18, Tomcat y Chromium iniciaron; el POS autenticó y el servidor respondió HTTP 200 |
| Continuidad externa acotada | CI #916 | El egress fue bloqueado durante el smoke. Esto prueba aislamiento de red en ese escenario, no sincronización offline comercial |
| Venta, cobro, devolución y caja | CI #916 | El circuito sintético POS concilió venta, cobro, devolución, gasto RCE, depósito y retiro; los documentos y saldos persistieron después del reinicio |
| Inventario y costo de venta | CI #916 | El informe histórico mostró existencia 10 al corte; ResLedger pasó. Se aceptó el fallback ItemCost de ARS 70 con Shipment Done y CostLocation compartida, sin ledgers de costo de transferencia |
| Backup/restore PostgreSQL | CI #916 | Backup PostgreSQL con verificación y restauración aislada pasaron. No incluye adjuntos, imágenes, documentos externos ni secretos |
| Runtime Docker/Linux | Diagnóstico no bloqueante de CI #916 | Arranque, inspección POS y limpieza finalizaron correctamente; no reemplaza el smoke nativo obligatorio |
| Windows | Job validate-windows de CI #916 | Validación sintáctica de PowerShell; no equivale a instalación y aceptación funcional en Windows |
| macOS ARM64 | CI #916 | Job omitido por política; no se cuenta como aceptación en Apple Silicon ni como prueba en el Mac físico |
| Planificador de reposición | [CI 45854940442](https://github.com/JavierGrecco/Rubrova/actions/runs/45854940442) | Suite automatizada aprobada sobre fixtures; es una sugerencia de lectura y no genera órdenes |
| Terminales bancarias y ARCA | Diseño/documentación | Sin adquirente homologado ni conexión fiscal productiva |
| Historial transversal Rubrova | `RubrovaAuditTrail` incorporado a composición, lock y despliegue; tests estáticos del módulo aprobados en una iteración reciente | Falta build/runtime de la última versión, instrumentación de productores, permisos de consulta, protección DB y pruebas de integridad/restore |

Las ejecuciones [#915](https://github.com/JavierGrecco/Rubrova/actions/runs/47461000519) y [#916](https://github.com/JavierGrecco/Rubrova/actions/runs/47461005108) aprobaron el smoke nativo Linux x86_64. La segunda además contiene la regresión estática que evita que la fixture de CostLocation vuelva a contaminar el depósito general. La cobertura de costos compartidos quedó probada antes y después del reinicio.

La aceptación corresponde a datos sintéticos y a un runner Linux: no demuestra una jornada comercial real, concurrencia de varios cajeros, disponibilidad productiva, sincronización offline ni compatibilidad con dispositivos fiscales/bancarios.

## 8. Qué no está terminado

- Fondo inicial como snapshot de caja y arqueo físico de apertura/cierre por denominación, con diferencia, motivo, responsable, recuento y aprobación.
- Controles negativos de permisos por rol/empresa, egresos superiores al saldo, cancelación coordinada de pagos espejo y concurrencia entre operadores.
- Compensación auditada para corregir depósitos, retiros o gastos ya confirmados; no se permite borrar historia financiera.
- Matriz completa de costos para FIFO, AVCO y standardPrice, fechas retroactivas y ventas sin costo disponible. No publicar todavía ganancia bruta definitiva ni GMROI.
- Cuentas corrientes, deuda y flujo de caja de 13 semanas conciliados con vencimientos reales.
- Instalación limpia offline en Windows/macOS, actualización, rollback y restauración en otro equipo.
- Integración real con terminales/adquirentes, ARCA y canales externos; ninguna es requisito para completar el primer circuito interno.
- Historial transversal: instrumentar ventas, pagos, caja, compras, inventario, producción, usuarios/configuración e integraciones; completar permisos, Timeline, exportación, retención, integridad verificable y aceptación tras reinicio/restore.
- Autorización gerencial en servidor para anulaciones, devoluciones, cortesías, mermas, ajustes y gastos sensibles; inventario ciego, reconteo y conciliación end-to-end.
- Pruebas prolongadas de rendimiento, estabilidad y recuperación.
- Piloto comercial con un negocio real y métricas de uso/resultado.

Hasta cerrar estas brechas, Rubrova se considera un proyecto de ingeniería en etapa de piloto; no una solución lista para venta o uso diario.

## 9. Próximos hitos
La investigación upstream, el diseño y los criterios de aceptación de esos tres circuitos están en [Crédito/fiado, consignación y ventas mayoristas](RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md).


1. Compilar y aceptar `RubrovaCustomerTicket` en runtime: ticket multiartículo y pago mixto, encabezado local/caja/turno/operador, reimpresión después de cambios en datos maestros, fallo de impresora y prueba física de 80 mm.
2. Completar la aceptación runtime de `RubrovaAuditTrail` y conectarlo primero a venta/cobro, anulación, devolución/reintegro, gasto de caja, `Scrap` y ajuste de inventario, con rollback y persistencia verificados.
3. Implementar autorizaciones server-side para operaciones sensibles y arqueo ciego de mercadería con reconteo independiente, sin duplicar documentos ni ledgers nativos.
4. Completar la aceptación del Retail interno: venta y registro comercial, cobros por medio, sesión/caja, fondo inicial, depósitos y retiros como transferencias, gastos operativos separados, arqueos físicos y diferencias explicadas, devoluciones/reintegros vinculados al cobro original, inventario y persistencia tras reinicio. Este hito no depende de emitir comprobantes fiscales ni de reemitir facturas de proveedor.
5. Cerrar inventario, abastecimiento y costos con documentos y ledgers nativos.
6. Probar instalación local, continuidad ante cortes de Internet, backup/restauración en otro equipo, actualización y rollback; validar fiscalidad y medios externos antes de producción.
7. Definir y aceptar el MVP de una sucursal/caja/depósito para kiosco, almacén y minimercado.
8. Ejecutar un piloto comercial controlado y mejorar usabilidad, catálogo, caja, compras y soporte a partir de incidencias reales.
9. Construir informes iniciales y sugerencias de reposición sólo después de verificar la captura, integridad y conciliación de los hechos históricos: ventas, pagos, caja, gastos, compras, stock y costos.
10. Extender el núcleo aceptado a rotisería y luego panadería; después ampliar sucursales y canales.
11. Implementar Fiado POS y cuenta corriente: cliente identificado, aprobación por encargado/gerente/administrador, límite, mora, pagos parciales, recibos, vencimientos y política de actualización del precio del saldo al pagar sin reescribir el ticket/venta original.
12. Habilitar el canal mayorista sobre los pedidos, listas de precios, plazos, embalajes, expediciones y ledgers nativos de MyCompany; completar perfiles, mínimos, descuentos por volumen y aceptación end-to-end.
13. Implementar consignación como circuito separado: traslado a ubicación externa de stock propio, aceptación, rendición por período, sell-through facturado, comisión, liquidación, devoluciones y conciliación de faltantes.


## 10. Mensaje de posicionamiento

**Una venta sencilla para quien atiende, una gestión completa para quien administra y una única información confiable para tomar decisiones.**

Rubrova Retail comienza por el comercio minorista de proximidad y crece hacia producción alimentaria y operaciones más complejas sin duplicar las autoridades de ventas, pagos, stock ni auditoría.

El mensaje público debe hablar de la dirección del producto y de la evidencia disponible. No debe prometer todavía operación offline comercial, integración fiscal, pagos reales, precisión predictiva ni disponibilidad productiva que aún no se hayan homologado.
