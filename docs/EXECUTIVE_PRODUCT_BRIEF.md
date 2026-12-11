# Brief ejecutivo de producto — Rubrova

**Revisión:** 11 de diciembre de 2026  
**Etapa:** cierre de validación transaccional y preparación del primer producto Retail; todavía no es una versión productiva.

## 1. Qué es Rubrova

Rubrova es una plataforma de operación y gestión comercial orientada a negocios que necesitan unificar su punto de venta, inventario, compras, proveedores, clientes, caja y análisis de gestión.

La ambición de producto no es sumar pantallas administrativas. Es ofrecer una única secuencia operativa verificable: una venta queda registrada como operación comercial interna y se refleja en los cobros, la caja y el inventario; una compra y su recepción actualizan el abastecimiento; y los reportes se construyen sobre los movimientos reales que originaron cada indicador. La emisión fiscal y la conexión con ARCA no son requisitos para aceptar el primer circuito interno de Retail.

**Idea central:** simplificar la operación diaria y mejorar la calidad de las decisiones sin perder control sobre el dato.

El primer Retail debe entregar un ticket comercial claro y detallado a cada cliente, con la misma trazabilidad del cobro y de la caja que conserva la administración.

El catálogo [Diferenciales propios de Rubrova](PRODUCT_DIFFERENTIATORS.md) explica qué amplía el producto sobre MyCompany/lsFusion, el problema de negocio, el beneficio, los límites y el nivel de evidencia de cada capacidad. El inventario exhaustivo de autoría, código propio, herramientas, pruebas y roadmap está en [Autoría y catálogo integral de aportes propios](OWNERSHIP_AND_PRODUCT_CATALOG.md).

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
8. **Promociones propias:** el comercio podrá bonificar con su propio margen mediante reglas determinísticas, configurables por local y aplicables a consumidores anónimos cuando no se necesite identidad. No se añade un cargo ni se forma un fondo de aportes. Está diseñado, no implementado.

No se presentan estas capacidades como resultados comerciales medidos: son objetivos de producto y criterios de aceptación.

## 5. Diferenciadores que se están construyendo

**Desarrollo propio:** la lógica específica, los módulos, adaptaciones, algoritmos, herramientas, pruebas y documentación de Rubrova se mantienen versionados en este repositorio. MyCompany 6.2 y lsFusion 6.2 se reutilizan como base y conservan sus licencias y autorías originales. El [catálogo de desarrollo propio](OWNERSHIP_AND_PRODUCT_CATALOG.md) identifica cada aporte y su estado.

### Control del inventario y abastecimiento

MyCompany mantiene separados el stock físico y el disponible. Rubrova trabaja sobre esa semántica: el disponible descuenta reservas que participan en la disponibilidad, mientras que los compromisos de salida y las recepciones previstas se concilian por identidad de línea para evitar dobles conteos.

La primera integración del planificador es estrictamente de lectura. Necesita políticas explícitas de demanda, lead time, stock de seguridad, MOQ y múltiplos; no inventa esos valores.

**Aporte propio:** el exportador LSF, el adaptador estricto y el planificador Python son código de Rubrova; sus pruebas actuales son sintéticas/CI. Falta conciliar el origen con una base comercial real y no se crean órdenes automáticamente.

### Operación local con resiliencia

La ruta prioritaria de desarrollo es Java 21, PostgreSQL 18 y Tomcat 9 ejecutándose de forma nativa. Docker se mantiene como diagnóstico y empaquetado, no como dependencia obligatoria de la operación local prevista.

### Rentabilidad y demanda con historia

El modelo contempla vigencias de precios y costos, disponibilidad, quiebres de stock, devoluciones, promociones, canales, marca y unidad de negocio. El objetivo es distinguir demanda observada, demanda censurada y pronósticos, evitando presentar estimaciones como ventas reales.

### Historial profesional y transparencia operativa

MyCompany aporta historiales selectivos por módulo; Rubrova está construyendo una capa transversal propia para que el recorrido de una operación no dependa de que cada pantalla haya declarado manualmente qué propiedad registrar. La base `RubrovaAuditTrail` captura usuario, roles vigentes al momento, equipo, instante, acción, entidad, estado anterior/posterior saneado, motivo, autorización y contexto de negocio/sucursal/caja/turno. Los eventos deben confirmarse junto con la transacción comercial, sin dejar un "éxito" registrado cuando la operación se revierte.

Rubrova también elimina la opción heredada que permite desactivar el historial genérico dentro de la aplicación. El historial propio no depende de ese interruptor y sus eventos no se pueden editar/borrar desde la lógica de negocio; una corrección se registra como otro evento relacionado.

**Estado actualizado:** el módulo está en composición y sus fuentes y contratos pasan validaciones estáticas/compilación CI. No está aceptado como auditoría end-to-end: falta instrumentar todos los productores, permisos por alcance, Timeline/exportación, retención, integridad verificable y pruebas de restore. No es una auditoría universal ni protege frente a administradores directos de PostgreSQL.

### Control interno y prevención de pérdidas

El diferencial de Rubrova no será sólo mostrar existencias y ventas, sino ayudar a explicar dónde se producen pérdidas: anulaciones, devoluciones, cortesías, consumos internos, mermas, ajustes, gastos y diferencias por caja/turno/producto. La política prevé que las excepciones sensibles necesiten gerente o propietario, con separación entre quien solicita y quien aprueba. Para el arqueo de mercadería se diseña conteo ciego, reconteo independiente, corte temporal y ajuste autorizado.

La base MyCompany `Scrap`/`ScrapType` se reutiliza como salida no comercial para cortesías, muestras, consumo de personal y mermas, valorizando la salida por los ledgers nativos de inventario y costo. No se deben disfrazar como ventas ficticias ni duplicar el ledger.

**Estado:** investigación y reglas de aceptación documentadas. Las autorizaciones server-side, conteo ciego de mercadería, reconteos, reglas completas de `Scrap`, alertas y conciliación end-to-end aún no están aceptados en runtime. Los indicadores orientan una revisión humana, nunca una acusación automática.

## 6. Arquitectura actual

Rubrova parte de MyCompany 6.2 y lsFusion 6.2, con fuentes vendorizadas y versiones fijadas. El núcleo funciona como una suite integrada; no se etiqueta como microservicios.

- **Servidor y lógica:** Java 21 / lsFusion 6.2.
- **Aplicación base:** MyCompany 6.2.
- **Cliente web:** GWT / Apache Tomcat 9.
- **Persistencia:** PostgreSQL 18.
- **Extensiones Rubrova:** once módulos LSF propios además de la raíz de composición: localización, roles, gastos de caja, devoluciones y límites de reintegro, ticket comercial, auditoría, resiliencia, terminales, exportación de reposición y conteo físico de efectivo. Cada uno tiene un estado distinto: fuente incorporada no significa función aceptada.
- **Análisis y herramientas:** adaptadores Python y pruebas reproducibles.

El código de la plataforma y de MyCompany está en vendor; las extensiones y los scripts propios permanecen en sus directorios del repositorio.

## 7. Estado verificable a la fecha

| Capacidad | Estado y evidencia | Qué no demuestra |
|---|---|---|
| Gastos operativos de caja | RCE-01 aceptado en runtime en [workflow #781](https://github.com/JavierGrecco/Rubrova/actions/runs/46796279783) | No acredita todas las políticas, concurrencia ni compensaciones auditadas |
| Fuentes y build de plataforma | Workflows de plataforma recientes compilaron lsFusion 6.2, GWT y MyCompany 6.2 desde los locks del repositorio | Build verde no demuestra aceptación de cada extensión ni de todo POS |
| Reposición propia | Adaptadores y planificador pasan suites con fixtures y escenarios de CI | Los datos aún no se conciliaron contra una base comercial real; no se generan órdenes |
| Ticket comercial | Fuente LSF y plantilla Jasper 80 mm incorporadas, con pruebas estáticas y criterios TKT | Build/runtime de la versión actual y prueba física de impresora pendientes; no es comprobante fiscal |
| Historial Rubrova | Modelo propio en composición, tests de contrato y compilación CI | Falta instrumentación integral, permisos por alcance, Timeline, exportación e integridad/restore |
| Conteo físico de efectivo | Fuente inicial en main; mejoras de revisión y RBAC en PR #23 | PR sigue en borrador; smoke nativo en la rama falló y corrección posterior aún sin nueva ejecución confirmada |
| Terminales y pagos externos | Modelo de cuentas, terminales, intenciones, intentos y liquidaciones | No se ejecutan cobros bancarios/productivos ni webhooks reales |
| Promociones y fidelización | REP-198, diseño funcional y pasaporte RubrovaLoyalty; lógica prevista nativa | No hay módulo LSF ni aceptación runtime; descuentos propios son primera fase, puntos/cashback posteriores |
| Documentación y autoría | Catálogo integral propio e inventario vinculado; validación documental [última validación documental](https://github.com/JavierGrecco/Rubrova/actions/runs/48820064201) | La validación de catálogo no es aceptación funcional de runtime |

**Estado del PR #23:** permanece abierto y en borrador. El workflow #1185 sobre una cabeza anterior inició el servidor nativo y abrió POS, pero terminó por un NameError del helper Python de prueba. Se corrigió en dos commits posteriores de la rama; todavía no hay una nueva ejecución CI/runtime asociada. GitHub marca la rama divergente y no fusionable, por lo que no se considera integrado ni aceptado.

Rubrova sigue en etapa de ingeniería y validación. Las pruebas CI utilizan datos sintéticos salvo que se indique lo contrario; no hay todavía un piloto comercial que permita afirmar resultados reales de ahorro, margen, retención o prevención de pérdidas.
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
