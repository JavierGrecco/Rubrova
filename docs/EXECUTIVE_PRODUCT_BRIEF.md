# Brief ejecutivo de producto — Rubrova

**Revisión:** 29 de noviembre de 2026  
**Etapa:** cierre de validación transaccional y preparación del primer producto Retail; todavía no es una versión productiva.

## 1. Qué es Rubrova

Rubrova es una plataforma de operación y gestión comercial orientada a negocios que necesitan unificar su punto de venta, inventario, compras, proveedores, clientes, caja y análisis de gestión.

La ambición de producto no es sumar pantallas administrativas. Es ofrecer una única secuencia operativa verificable: una venta queda registrada como operación comercial interna y se refleja en los cobros, la caja y el inventario; una compra y su recepción actualizan el abastecimiento; y los reportes se construyen sobre los movimientos reales que originaron cada indicador. La emisión fiscal y la conexión con ARCA no son requisitos para aceptar el primer circuito interno de Retail.

**Idea central:** simplificar la operación diaria y mejorar la calidad de las decisiones sin perder control sobre el dato.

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
2. **Continuidad local:** el núcleo debe seguir operando en la red local aunque un proveedor externo o Internet no esté disponible.
3. **Trazabilidad:** anulaciones y devoluciones generan movimientos auditables; no se corrige historia mediante borrado silencioso.
4. **Reposición responsable:** el planificador distingue existencia física, disponibilidad, reservas, compromisos y recepciones previstas; sus recomendaciones no crean órdenes automáticamente.
5. **Inteligencia explicable:** cada métrica y recomendación debe poder rastrearse a los hechos, reglas y supuestos que la produjeron.
6. **Extensibilidad controlada:** los canales, adquirentes y proveedores se incorporan con contratos, idempotencia, límites y recuperación.

No se presentan estas capacidades como resultados comerciales medidos: son objetivos de producto y criterios de aceptación.

## 5. Diferenciadores que se están construyendo

### Control del inventario y abastecimiento

MyCompany mantiene separados el stock físico y el disponible. Rubrova trabaja sobre esa semántica: el disponible descuenta reservas que participan en la disponibilidad, mientras que los compromisos de salida y las recepciones previstas se concilian por identidad de línea para evitar dobles conteos.

La primera integración del planificador es estrictamente de lectura. Necesita políticas explícitas de demanda, lead time, stock de seguridad, MOQ y múltiplos; no inventa esos valores.

### Operación local con resiliencia

La ruta prioritaria de desarrollo es Java 21, PostgreSQL 18 y Tomcat 9 ejecutándose de forma nativa. Docker se mantiene como diagnóstico y empaquetado, no como dependencia obligatoria de la operación local prevista.

### Rentabilidad y demanda con historia

El modelo contempla vigencias de precios y costos, disponibilidad, quiebres de stock, devoluciones, promociones, canales, marca y unidad de negocio. El objetivo es distinguir demanda observada, demanda censurada y pronósticos, evitando presentar estimaciones como ventas reales.

## 6. Arquitectura actual

Rubrova parte de MyCompany 6.2 y lsFusion 6.2, con fuentes vendorizadas y versiones fijadas. El núcleo funciona como una suite integrada; no se etiqueta como microservicios.

- **Servidor y lógica:** Java 21 / lsFusion 6.2.
- **Aplicación base:** MyCompany 6.2.
- **Cliente web:** GWT / Apache Tomcat 9.
- **Persistencia:** PostgreSQL 18.
- **Extensiones Rubrova:** módulos propios para localización POS, resiliencia, configuración de terminales de pago y exportación de reposición.
- **Análisis y herramientas:** adaptadores Python y pruebas reproducibles.

El código de la plataforma y de MyCompany está en vendor; las extensiones y los scripts propios permanecen en sus directorios del repositorio.

## 7. Estado verificable a la fecha

| Hito | Evidencia | Lectura correcta |
|---|---|---|
| Fuentes MyCompany/lsFusion y compilación propia | [CI 45855055565](https://github.com/JavierGrecco/Rubrova/actions/runs/45855055565) | Servidor, cliente GWT y lógica se compilan desde fuentes fijadas |
| Runtime nativo macOS ARM64 | Mismo workflow, job nativo | Java 21 ARM64, PostgreSQL 18 y Tomcat iniciaron sin Docker; Chromium autenticó |
| POS básico | Mismo smoke | Venta sintética ARS 1.250, efectivo exacto, factura/pago, stock 10 → 9 y cierre de turno conciliados |
| Exportación nativa de reposición | Mismo smoke | Sondas autenticadas HTTP 200 y colecciones verificadas contra fixtures sintéticas; no es conciliación con surtido comercial real |
| Persistencia tras reinicio | Mismo smoke | Venta, pago, stock, turno cerrado e incidencias siguieron verificables |
| Backup/restore PostgreSQL | Mismo smoke | Paquete con SHA-256 verificado y restaurado a `rubrova_restore_ci` sin sobrescribir `rubrova_dev` |
| Planificador de reposición | [CI 45854940442](https://github.com/JavierGrecco/Rubrova/actions/runs/45854940442) | Suite automatizada aprobada sobre fixtures; no genera órdenes |
| Windows | Job `validate-windows` del run 45855055565 | Validación sintáctica PowerShell; no equivale a instalación y aceptación funcional |
| Linux nativo y Docker/Linux | Mismo workflow | Jobs `skipped`; no deben contarse como aprobados |
| Terminales bancarias y ARCA | Diseño/documentación | Sin adquirente homologado ni conexión fiscal productiva |

El backup probado es **sólo PostgreSQL**; todavía no contiene adjuntos, imágenes, documentos externos ni secretos. El smoke usó salida externa habilitada (`RUBROVA_NATIVE_OFFLINE_ACCEPTANCE=not_tested`). La validación del runner Apple Silicon no sustituye la prueba en el Mac físico ni una jornada comercial con datos reales.

## 8. Qué no está terminado

- Devoluciones, reintegros y conciliación completa con la operación original.
- Fondo inicial, depósitos y retiros diferenciados de gastos; arqueo físico, diferencias explicadas y cierre auditable.
- Vuelto, pagos mixtos y aceptación de pagos con terminal real.
- Homologación fiscal ARCA y flujos definitivos de facturación.
- Exportación nativa conciliada contra una base MyCompany real.
- Instalación limpia offline en Windows/macOS y actualización controlada.
- Backup, restauración y rollback demostrados en un equipo limpio.
- Pruebas prolongadas de rendimiento, estabilidad y recuperación.
- Piloto comercial con un negocio real y métricas de uso/resultado.

Hasta cerrar estas brechas, Rubrova se considera un proyecto de ingeniería en etapa de piloto; no una solución lista para venta o uso diario.

## 9. Próximos hitos

1. Completar la aceptación runtime de Retail interno: venta y registro comercial, cobros por medio, sesión/caja, fondo inicial, depósitos y retiros como transferencias, gastos operativos separados, arqueo físico y diferencias explicadas, devoluciones/reintegros vinculados al cobro original, inventario y persistencia tras reinicio. Este hito no depende de emitir comprobantes fiscales ni de reemitir facturas de proveedor.
2. Cerrar inventario/abastecimiento y los costos con documentos y ledgers nativos.
3. Probar instalación local, continuidad ante cortes de Internet, backup/restauración en otro equipo, actualización y rollback; validar fiscalidad y medios externos antes de producción.
4. Definir y aceptar el MVP de una sucursal/caja/depósito para kiosco, almacén y minimercado.
5. Ejecutar un piloto comercial controlado y mejorar usabilidad, catálogo, caja, compras y soporte a partir de incidencias reales.
6. Construir informes iniciales y sugerencias de reposición sólo después de verificar la captura, integridad y conciliación de los hechos históricos: ventas, pagos, caja, gastos, compras, stock y costos.
7. Extender el núcleo aceptado a rotisería y luego panadería; después ampliar sucursales y canales.

## 10. Mensaje de posicionamiento

**Una venta sencilla para quien atiende, una gestión completa para quien administra y una única información confiable para tomar decisiones.**

Rubrova Retail comienza por el comercio minorista de proximidad y crece hacia producción alimentaria y operaciones más complejas sin duplicar las autoridades de ventas, pagos, stock ni auditoría.

El mensaje público debe hablar de la dirección del producto y de la evidencia disponible. No debe prometer todavía operación offline comercial, integración fiscal, pagos reales, precisión predictiva ni disponibilidad productiva que aún no se hayan homologado.
