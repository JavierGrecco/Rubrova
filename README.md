<p align="center">
  <img src="docs/assets/rubrova-hero.svg" alt="Rubrova: plataforma local de POS, ERP e inteligencia operativa" width="100%"/>
</p>

# Rubrova

<p align="center">
  <strong>POS + ERP + inteligencia operativa para comercios y negocios con múltiples canales.</strong><br/>
  Una operación comercial coherente, trazable y preparada para decidir.
</p>

<p align="center">
  <a href="docs/EXECUTIVE_PRODUCT_BRIEF.md">Brief ejecutivo</a> ·
  <a href="docs/platform-audit/README.md">Mapeo obligatorio MyCompany / lsFusion</a> ·
  <a href="docs/platform-audit/MYCOMPANY_6_2_MODULE_INTEGRATION_DIRECTORY.md">Directorio de integración por módulo</a> ·
  <a href="docs/ENGINEERING_MASTER.md#estado-actual-de-main">Estado y evidencia</a> ·
  <a href="docs/ARCHITECTURE.md">Arquitectura</a> ·
  <a href="docs/SECURITY_POSTURE.md">Seguridad y evidencia</a> ·
  <a href="docs/SECURITY_AND_AUDIT.md">Historial, control interno y prevención de pérdidas</a> ·
  <a href="docs/PRODUCT_DIFFERENTIATORS.md">Diferenciales Rubrova</a> ·
  <a href="docs/RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md">Fiado, mayorista y consignación</a> ·
  <a href="docs/OWNERSHIP_AND_PRODUCT_CATALOG.md">Autoría y catálogo de aportes propios</a> ·
  <a href="docs/RETAIL_LOYALTY_AND_CASHBACK.md">Promociones y fidelización</a> ·
  <a href="docs/ENGINEERING_MASTER.md#cómo-usar-y-mantener-este-manual">Calidad y pruebas</a>
</p>

<p align="center">
  <a href="https://github.com/JavierGrecco/Rubrova/actions/workflows/platform-extension.yml"><img alt="Platform CI" src="https://github.com/JavierGrecco/Rubrova/actions/workflows/platform-extension.yml/badge.svg?branch=main"/></a>
  <a href="https://github.com/JavierGrecco/Rubrova/actions/workflows/replenishment-planner.yml"><img alt="Replenishment tests" src="https://github.com/JavierGrecco/Rubrova/actions/workflows/replenishment-planner.yml/badge.svg?branch=main"/></a>
  <img alt="Etapa piloto en validación" src="https://img.shields.io/badge/etapa-piloto%20en%20validaci%C3%B3n-D69E36?style=flat"/>
  <img alt="Runtime local first" src="https://img.shields.io/badge/runtime-local--first-238A78?style=flat"/>
  <img alt="Java 21" src="https://img.shields.io/badge/Java-21-4776A8?style=flat"/>
  <img alt="PostgreSQL 18" src="https://img.shields.io/badge/PostgreSQL-18-4169E1?style=flat"/>
</p>

Rubrova es una plataforma de gestión comercial en desarrollo. Busca reunir la operación diaria del negocio —ventas, caja, inventario, compras, clientes y administración— sobre una base de datos coherente, trazable y preparada para análisis de gestión.

**Dirección de producto:** experiencia simple en el mostrador, control operativo completo para la administración y datos confiables para decidir.

### Autoría, dirección y desarrollo propio

**Creación y dirección del producto: Javier Grecco (JavierGrecco).** La visión, el alcance, las decisiones funcionales y la evolución de Rubrova se originan y gobiernan dentro de este proyecto. El desarrollo específico de Rubrova —módulos propios, reglas de negocio, modelos, validadores, integraciones, pruebas y documentación— se mantendrá versionado en este repositorio y bajo sus criterios de aceptación.

Rubrova es un producto propio bajo dirección de producto y responsabilidad explícita sobre su evolución. Esto comprende la definición de visión y alcance funcional, priorización de módulos y roadmap, reglas de negocio, criterios de aceptación, evaluación de arquitectura y seguridad, y validación de cada entrega. Las capacidades planificadas se presentan como evolución progresiva; el estado técnico y la documentación distinguen qué está implementado, probado, en validación o pendiente.

**Alcance de la autoría:** Rubrova reconoce y reutiliza la plataforma lsFusion y los módulos upstream de MyCompany 6.2; sus fuentes, licencias y autorías siguen perteneciendo a sus respectivos titulares. La autoría propia se atribuye a la definición del producto y a las extensiones, adaptaciones, lógica, pruebas y documentación desarrolladas para Rubrova. No se presenta el código upstream como creación del proyecto ni se anuncian como implementadas las capacidades que sólo tienen diseño.

El [catálogo integral de autoría y aportes propios](docs/OWNERSHIP_AND_PRODUCT_CATALOG.md) inventaría los módulos LSF, scripts, algoritmos, pruebas, fixtures, herramientas de runtime, build, parches, workflows y capacidades diseñadas. Distingue el valor para el comercio, la ubicación del código, el estado de evidencia y las dependencias upstream. Es la referencia para explicar qué aporta Rubrova por sí mismo y qué reutiliza de la plataforma.

### Diferenciadores propios en desarrollo

Rubrova incorpora lógica propia allí donde el relevamiento de MyCompany/lsFusion encontró una brecha o donde el producto necesita reglas y controles específicos. No duplica ventas, cobros, stock o contabilidad: extiende los documentos y ledgers nativos.

- **Gastos operativos vinculados a caja:** borradores, clasificación, pago explícito y bloqueo de cierre si quedan pendientes. El escenario RCE-01 fue aceptado en runtime en [workflow #781](https://github.com/JavierGrecco/Rubrova/actions/runs/46796279783).
- **Devoluciones y reintegros controlados:** topes acumulados por línea original y por medio de pago; las reglas están en fuente y pruebas parciales, pero falta autorización gerencial completa.
- **Ticket comercial detallado:** snapshot de local, caja, turno, operador, artículos, descuentos y pagos, más plantilla Jasper de 80 mm. La fuente existe; la aceptación runtime e impresora térmica siguen pendientes.
- **Reposición explicable:** exportación nativa de sólo lectura y motor propio Python que separa stock físico, disponible, reservas, compromisos y recepciones. Las pruebas usan fixtures; falta conciliación contra una base real y no crea órdenes automáticamente.
- **Historial transversal:** modelo propio RubrovaAuditTrail con actor, roles, equipo, operación, motivo, snapshots y contexto. La fuente está en composición y compiló en CI; falta instrumentar todos los productores, completar permisos por alcance y aceptar el recorrido runtime.
- **Control físico de efectivo:** RubrovaRetailCashReconciliation modela denominaciones, snapshot, diferencia y revisión. La mejora de flujo y RBAC continúa en el PR #23, aún en borrador; no se presenta como aceptada.
- **Roles operativos:** roles de negocio propios separados del administrador técnico. La base está en fuente; la autorización completa por empresa/sucursal/caja/turno todavía requiere pruebas y aceptación.
- **Resiliencia y terminales:** registro de incidencias, timeout y modelo de terminales/intentos/liquidaciones. Es una base de integración; no hay cobros reales con adquirentes.
- **Experiencia argentina:** captions y traducciones iniciales propias para el POS. La localización es parcial; no equivale a homologación fiscal ni integración con ARCA.
- **Control de pérdidas:** diseño de autorizaciones separadas, conteo ciego de mercadería, reconteos y salidas no comerciales explicables. Las funciones completas siguen en roadmap.

El [catálogo integral de autoría y aportes propios](docs/OWNERSHIP_AND_PRODUCT_CATALOG.md) contiene el inventario técnico completo, las ubicaciones de código y el estado de cada componente. [Diferenciales Rubrova](docs/PRODUCT_DIFFERENTIATORS.md) explica qué problema resuelve cada capacidad, qué aporta la base upstream y qué falta para aceptarla.


### Promociones y fidelización: lógica propia de Rubrova

La primera capacidad prevista de esta línea es un **motor propio de promociones y descuentos comerciales**, integrado al POS y al cálculo nativo de las ventas. El beneficio lo financia el comercio como decisión comercial: no se agrega un cargo al ticket, no se retiene dinero de cada comprador, no se necesita que clientes anteriores aporten fondos y no se crea un pozo común. El costo se refleja como descuento comercial y reducción del ingreso/margen de la operación correspondiente.

El motor deberá poder funcionar también en tickets anónimos cuando la regla no necesite conocer la identidad del cliente. Los beneficios serán ciertos y determinísticos: la misma condición publicada produce el mismo descuento para todas las operaciones elegibles, sin ruleta, sorteo ni elección de un comprador ganador. Cada local podrá partir de plantillas Básica, Intermedia y Agresiva editables y mantener hasta tres estrategias propias adicionales, con topes, vigencia, control de margen y comparación contra un grupo de control o ventanas temporales.

La lógica de reglas, asignación de estrategias, límites, presupuesto promocional, registro de aplicación y medición será desarrollo nativo de Rubrova; no delegaremos el saldo ni las reglas comerciales a un SaaS externo. Se reutilizarán los módulos nativos de ventas, precios, clientes e inventario cuando corresponda. Puntos, cashback monetario y el fondo comunitario opcional «Producto Pendiente» son mecanismos distintos y no son requisitos para otorgar un descuento.

**Estado real:** investigación, diseño funcional y pasaporte de integración documentados; el módulo LSF y la aceptación runtime todavía no existen. No confundir esta definición de producto con una función ya disponible. Ver [diseño de promociones y fidelización](docs/RETAIL_LOYALTY_AND_CASHBACK.md) y [pasaporte de integración](docs/platform-audit/modules/RubrovaLoyalty.md). El catálogo de aportes propios recoge esta capacidad dentro de su roadmap.



> **Estado del proyecto · 11 de diciembre de 2026**
>
> Rubrova sigue en etapa de ingeniería y validación; **no es una versión productiva**.
>
> **Actualización de producto (11 de diciembre):** REP-198 prioriza el motor propio de promociones y descuentos determinísticos financiados por cada comercio. No se cobra un adicional por ticket, no se retiene dinero ni se utiliza un fondo aportado por clientes anteriores. Las reglas deben admitir consumidor final anónimo cuando no requieren identidad y aplicarse de forma igual a todas las operaciones elegibles. Plantillas editables Básica/Intermedia/Agresiva más hasta tres estrategias propias por local; métricas, topes y control de margen. El descuento directo es distinto de puntos, cashback y Producto Pendiente. Todo se encuentra en diseño/documentación; **el módulo LSF aún no fue implementado ni aceptado en runtime**.
>
> **Estado de pruebas POS:** PR #23 sigue en borrador. Workflow #1185 arrancó el servidor nativo y abrió el POS, pero falló por un error de nombre no definido en el helper de prueba (`text_inputs`). La corrección y su regresión estática ya están en la rama del PR, pero todavía no tienen una nueva ejecución runtime confirmada. No se declara aceptado el arqueo de efectivo.
>
 > **Control documental:** la última validación del mapa [ejecutada correctamente](https://github.com/JavierGrecco/Rubrova/actions/runs/48819564457) comprobó YAML/workflows, 118 recursos en `docs/`, 1.152 Markdown totales, CLI de módulos y generadores de inventarios.

> **Iteración de Retail y control interno (8 de diciembre):** el ticket comercial detallado ya está en fuente, con snapshot histórico de artículos, sucursal, caja, turno, pagos y saldo pendiente cuando se usa fiado; la aceptación runtime e impresora física siguen pendientes. `RubrovaAuditTrail` está en la composición, pero falta completar instrumentación y aceptación end-to-end. Se incorporó la investigación de fiado/cuenta corriente, consignación y venta mayorista: MyCompany aporta deuda, cobros, precios B2B, pedidos y expediciones; no encontramos consignación completa y requiere desarrollo Rubrova. Los tres canales todavía no están habilitados. Las últimas corridas #1038–#1041 fallaron antes de compilar por expectativas documentales desactualizadas; estamos corrigiendo el gate, no declarando la versión aceptada.
>
> **Evidencia previa de plataforma — workflow #892 (3 de diciembre de 2026):** [ejecución](https://github.com/JavierGrecco/Rubrova/actions/runs/47222814864), SHA `a779444a093f3b140f287cb1f1b47f90246e28fd`. Prevalidación, Windows, build, WAR y smoke nativo Linux x86_64 terminaron correctamente. El WAR incluye Bean Validation 1.1; el runtime confirmó en UI una factura normal sin despacho con costo `ItemCost` ARS 70, cero `ShipmentLine`/`OutCostLedger` y persistencia tras reinicio. También repitió la venta/devolución FIFO con costo físico ARS 400 y conciliación después del reinicio. **Docker/Linux no quedó aceptado:** el job omitió la variable que crea la fixture de fallback antes de reiniciar y luego intentó leerla. La corrección del entorno y su test de política quedaron preparados en el siguiente commit; falta revalidar Docker.
>
>
> **Historial de corrección del runtime — workflows #886–#888:** el WAR original no incluía `validation-api` y GitHub Actions había rechazado el workflow por jobs duplicados. Se corrigieron el empaquetado Maven (staging + `webResources`), la comprobación del WAR y las definiciones de jobs. El workflow #892 confirmó el build y el smoke Linux nativo; el diagnóstico Docker tiene un pendiente distinto, documentado arriba.
>

> **Último avance POS/Retail, inventario y costo de ventas (3 de diciembre de 2026):** el [workflow #872](https://github.com/JavierGrecco/Rubrova/actions/runs/47180334948), sobre `cca09457610e1552313d8e214cc6297d559c2fcc`, terminó `success`: prevalidación, validación Windows, compilación/empaquetado y smoke nativo Linux x86_64. La UI realizó una venta Retail FIFO de 1 unidad y su devolución con reintegro; tras reiniciar PostgreSQL, `SalesLedger` conservó la venta por ARS 400 y la devolución por -ARS 400, frente a `ItemCost` planificado de ARS 70. La línea de devolución produjo un ledger de costo de recepción (`costLedger(ReceiptLine)`) de +ARS 400, que `SalesLedgerBillReceipt` revierte como costo físico; cantidad devuelta -1 en `BillSalesLedger` y +1 en la recepción. **Esta aceptación corresponde sólo a ese escenario sintético en Linux nativo.** macOS ARM64 fue omitido. El job Docker/Linux no emitió la conciliación de devolución y registró `SQLTimeoutException`; no se presenta como prueba equivalente.
>
La primera línea base POS end-to-end documentada fue el [run #600](https://github.com/JavierGrecco/Rubrova/actions/runs/46108699011), SHA `664aef83fd89a2dd404b3e35ac43e1f2400e825c`: venta sintética en efectivo, documento/pago, stock, turno, devoluciones, stocktake y backup/restauración PostgreSQL aislada. Es una referencia histórica de cobertura, no el estado más reciente ni una autorización de uso diario.
>
> **Factura de proveedor — evidencia funcional disponible:** el [run #645](https://github.com/JavierGrecco/Rubrova/actions/runs/46197696231), SHA `839dde0adccbc7923f2ee47a250b8def114b1180`, compiló y arrancó el runtime nativo macOS ARM64. La UI creó la Bill `PDP/000001`; la lectura independiente confirmó una factura, qty=2, price=$1.000 y vínculos a la orden y a ReceiptLine. El costo observado fue $2.000, pero no demuestra qué productor prevalece porque el precio de pedido y factura eran iguales. La acción `Cancelar factura` se pulsó, pero el endpoint posterior no confirmó `canceled(Bill)`: **la cancelación no está aceptada**. Reemisión, costo diferencial y persistencia tras reinicio siguen pendientes.
>
> **Corrección del diagnóstico:** el [run #647](https://github.com/JavierGrecco/Rubrova/actions/runs/46199159915), SHA `8414d8760990785027c6dfa19eb7d93076c7d01f`, pasó prevalidación, Windows y build, pero el runtime no inició porque una sonda usaba `FALSE` en una expresión lsFusion que requiere `NULL` para ausencia. La corrección está en `f76338e7bb8c639625f489e45e33f7f924e7421f`: usa `NULL` y protege la semántica con una regresión estática.
>
> **Revalidación #648:** el [run #648](https://github.com/JavierGrecco/Rubrova/actions/runs/46200723855), sobre ese SHA, pasó prevalidación, Windows, compilación y empaquetado; el servidor nativo macOS ARM64 inició y autenticó UI. La Bill PDP/000001 se creó y se confirmó con sus vínculos a pedido/recepción. Tras pulsar Cancelar, 26 lecturas independientes no recuperaron las referencias y banderas de Bill de la fixture, por lo que el smoke no pudo confirmar canceled(Bill)=true. No se acepta cancelación ni reemisión. La revisión identificó que el endpoint preparatorio no ejecutaba APPLY para confirmar las referencias diagnósticas entre peticiones; se corrige en la fixture y se repetirá el runtime.
>
> **Empaquetado de runtime — run #46202846306:** [la ejecución](https://github.com/JavierGrecco/Rubrova/actions/runs/46202846306) pasó prevalidación, Windows y compilación principal de lsFusion/MyCompany 6.2. El segundo empaquetado agotó su límite de 8 minutos con exit code 124 al intentar recuperar JAR opcionales de fuentes para dependencias del sombreado. Por eso la tercera etapa, smoke nativo macOS ARM64, quedó omitida; no llegó a probar la cancelación. La causa se localizó en `createSourcesJar=true` de los dos POM ensambladores. El patcher ahora lo desactiva de forma idempotente sólo para esos JAR auxiliares; falta validar el nuevo build y llegar al smoke.
>
> **Revalidación del presupuesto — run #46204941590:** [la ejecución](https://github.com/JavierGrecco/Rubrova/actions/runs/46204941590) pasó prevalidación, Windows y compilación principal. El paso 7 comenzó a las 00:33:45 UTC, pero GitHub canceló el job a las 00:34:03 UTC al alcanzarse el límite global de 25 minutos; el empaquetado sólo tuvo unos 18 segundos y no llegó a probar el límite propio de ocho minutos. No hubo artefactos ni smoke macOS. No se interpreta como fallo del parche ni como validación del empaquetado. Este commit eleva el presupuesto global a 45 minutos y conserva los ocho minutos específicos del reempaquetado.
>
> **Cancelación Supplier Bill y diagnóstico de reemisión — run #654 / #669:** el [run #654](https://github.com/JavierGrecco/Rubrova/actions/runs/46224941275) confirmó desde UI y lectura independiente que `PDP/000001` quedó cancelada, mientras la Receipt permanece activa/Done y el stock físico no se revierte. El [run #669](https://github.com/JavierGrecco/Rubrova/actions/runs/46301121593), SHA `bf0ba29cd33f22a485ef422b8922651eb85f9582`, pasó prevalidación, Windows, compilación/empaquetado y smoke nativo macOS ARM64. Reconfirmó que el vínculo singular ReceiptLine→BillLine persiste y que `toBillShipped=0`; `UI_SUPPLIER_BILL_DELIVERED_REISSUE_BLOCKED=true` es un diagnóstico esperado. **Run #669 verde no significa que la reemisión esté resuelta:** no se creó Bill2; el historial tras reinicio, costo diferencial y ciclo completo siguen pendientes.


**Revalidación integral — run #670:** el [run #670](https://github.com/JavierGrecco/Rubrova/actions/runs/46304407048), sobre SHA `5ac7d9941e0ff240d6b6a3d65f1cd11002a5a4b7`, terminó `success`: prevalidación, validación Windows, compilación completa lsFusion/MyCompany 6.2, smoke nativo macOS ARM64, UI y prueba general de persistencia tras reinicio. Volvió a crear `PDP/000001` desde la UI y confirmó por lectura independiente `canceled(Bill)=true`; Receipt quedó activa/Done, stock 10→12 y sin reversión por cancelar. La relación ReceiptLine→BillLine permaneció; `billed(OrderLine)=0`, `toBillShipped(Order)=0` y `UI_SUPPLIER_BILL_DELIVERED_REISSUE_BLOCKED=true`. **Este run acepta la cancelación y conserva el diagnóstico del bloqueo; no crea Bill2 ni acepta reemisión.** El costo leído fue ARS 2.000 con PO y Bill al mismo precio de ARS 1.000, por lo que no distingue el productor. Linux nativo y Docker/Linux se omitieron; offline no se probó y el egreso no estuvo bloqueado.
 
**Documentación:** el validador documental [#134](https://github.com/JavierGrecco/Rubrova/actions/runs/46304407120) terminó `success` para la ficha individual `PurchaseOrderBillReceipt`, el directorio, el índice y el inventario documental.
>
> **Ramas y PR:** el propietario eliminó `work/pos-refund-cumulative-method-guard` mediante `git push origin --delete ...`. La verificación remota devuelve sólo `main` y cero PR abiertos. La protección de `main` todavía debe configurarse.
>
> **Dirección inicial del producto:** Rubrova Retail para kioscos, almacenes y minimercados, comenzando por una sucursal, una caja y un depósito. Después de aceptar el circuito comercial y realizar un piloto, ampliar a rotisería y luego panadería sobre el mismo núcleo. La estrategia queda desarrollada en el [brief ejecutivo](docs/EXECUTIVE_PRODUCT_BRIEF.md) y el [roadmap canónico](docs/ENGINEERING_MASTER.md#roadmap-técnico-único-y-definición-de-terminado).
>
> **Límites vigentes:** los escenarios usan datos sintéticos. #872 acepta una ruta de venta y devolución Retail FIFO con despacho automático en Linux nativo, incluida conciliación de costo, reintegro, reingreso de stock y persistencia tras reinicio. No demuestra ventas sin despacho, devoluciones AVCO/standardPrice, múltiples monedas/impuestos, todos los escenarios parciales/acumulados, distintas ubicaciones ni recálculos FIFO retroactivos. macOS ARM64 fue omitido; Docker/Linux no validó el costo de la devolución; Windows tiene validación sintáctica, no un recorrido funcional completo. No hay homologación con terminales de pago, ARCA ni jornada comercial real. El backup/restauración PostgreSQL no acredita adjuntos ni recuperación integral en otra PC. No presentar `markupAmount` como ganancia bruta realizada aceptada.
>
> **Mapeo y mantenimiento:** la puerta de relevamiento funcional de MyCompany/lsFusion sigue abierta en el [índice obligatorio](docs/platform-audit/README.md) y el [issue #18](https://github.com/JavierGrecco/Rubrova/issues/18); siguen abiertos también los warnings del build [#9](https://github.com/JavierGrecco/Rubrova/issues/9). La especificación alimentaria continúa siendo diseño: metadata de lotes, retención, vencimiento, FEFO y guardas de producción no están aceptados en runtime.
>
> Seguimiento: [estado, evidencias y criterios de aceptación](docs/ENGINEERING_MASTER.md#estado-actual-de-main) · [roadmap técnico](docs/ENGINEERING_MASTER.md#roadmap-técnico-único-y-definición-de-terminado).

## Mapeo obligatorio de MyCompany 6.2 y lsFusion 6.2

Rubrova parte de dos plataformas con cientos de módulos, utilidades, mecanismos de extensión, APIs y herramientas ya implementados. **Antes de crear una función, integración o módulo propio, el equipo debe verificar qué existe en MyCompany, qué aporta lsFusion y cómo se relaciona con el resto del sistema.**

El mapeo no es una investigación opcional ni conocimiento que dependa de quien inició el proyecto. Es una condición de diseño y desarrollo para evitar duplicaciones, preservar reglas nativas y aprovechar la inversión ya incorporada en `vendor/mycompany` y `vendor/platform`.

- [Índice obligatorio de mapeo y estado de cobertura](docs/platform-audit/README.md): inventarios, dossiers por dominio, módulos fuera de la composición y pendientes reales.
- [Mapa de capacidades de lsFusion 6.2](docs/platform-audit/LSFUSION_6_2_CAPABILITY_MAP.md): lenguaje, runtime, formularios, sesiones, persistencia, APIs, clientes y herramientas.
- [Mapa funcional de MyCompany 6.2](docs/platform-audit/MYCOMPANY_6_2_FUNCTIONAL_MAP.md): composición, 800 módulos, dominios y documentación fuente.
- [Guía obligatoria de Fabricación + Proyectos](docs/platform-audit/MYCOMPANY_6_2_MANUFACTURING_PROJECTS_INTEGRATION.md): BOM, órdenes, operaciones, ledgers, proyectos, asignaciones, partes de horas, costos e integración con ventas. Incluye arquitectura de comunicación, configuración y pruebas requeridas.
- [Manual técnico canónico](docs/ENGINEERING_MASTER.md): decisiones, contratos, evidencias, estado y roadmap.

El relevamiento sigue **EN CURSO**. Que una capacidad esté inventariada, documentada o incluida por `REQUIRE` no demuestra que esté cargada, habilitada, conciliada ni aceptada en runtime. Cada avance debe consultar los mapas, justificar si reutiliza/extiende/adapta/construye y actualizar el dossier y el manual en el mismo cambio.


### Herramienta de consulta de integración por módulo

El repositorio incluye un CLI para localizar el punto de entrada técnico de **cualquier módulo del catálogo de MyCompany 6.2, lsFusion 6.2 o las extensiones de Rubrova**. Evita depender de búsquedas manuales y permite empezar cada cambio desde el nombre real declarado en `MODULE`, su fuente y sus relaciones estructurales.

**Uso desde la raíz del repositorio** (requiere Node.js; no inicia la aplicación ni necesita PostgreSQL, Tomcat o Docker):

```bash
# Consultar por el nombre exacto declarado en MODULE
node scripts/platform/module-integration-route.mjs --module InvLedger

# También acepta el nombre exacto del archivo .lsf o su ruta dentro del repositorio
node scripts/platform/module-integration-route.mjs --module PurchaseOrder.lsf
node scripts/platform/module-integration-route.mjs --module vendor/mycompany/src/main/lsfusion/purchase/orders/PurchaseOrder.lsf

# Obtener las mismas relaciones en JSON para scripts o análisis automatizados
node scripts/platform/module-integration-route.mjs --module InvLedger --json

# Consultar la sintaxis
node scripts/platform/module-integration-route.mjs --help
```

También admite `-m` como alias de `--module` y `--json` para emitir una respuesta JSON sin texto adicional, apta para scripts y otras validaciones. La coincidencia se hace por nombre de módulo, nombre de archivo o ruta exacta (sin distinguir mayúsculas/minúsculas). Si no encuentra una coincidencia exacta, devuelve sugerencias; si hay más de una coincidencia, informa la ambigüedad. Las sugerencias no se deben tratar como una resolución automática.

**Qué devuelve la consulta:**

- **Identidad y procedencia:** nombre `MODULE`, producto de origen, ruta LSF, namespace, dominio y commit/tag del snapshot.
- **Composición:** indica si el módulo aparece dentro o fuera del cierre estático alcanzable desde `RubrovaCustom`. Un módulo fuera del cierre no debe considerarse activo; estar dentro tampoco demuestra por sí solo que esté cargado o habilitado en un runtime concreto.
- **Relaciones de código:** lista `REQUIRE` y consumidores directos, además de sus dependencias y consumidores transitivos. Informa la profundidad de cada relación y separa referencias no resueltas o ambiguas. Es un grafo estructural, no el mapa completo de relaciones funcionales o de negocio.
- **Ruta de lectura:** prioriza una ficha individual cuando existe, enlaza el dossier del dominio y propone lecturas transversales (datos maestros, utilidades compartidas, capacidades lsFusion, arquitectura, composición u otras según corresponda). Cuando falta una ficha individual, señala la plantilla para crearla sin completar vacíos por suposición.
- **Resumen de fuente:** muestra conteos y nombres detectados de clases, propiedades, acciones, formularios, restricciones, eventos y anotaciones API, junto con las limitaciones del análisis. En JSON quedan disponibles los campos `transitiveRequires`, `transitiveConsumers`, `unresolvedTransitiveRequires` y las relaciones ambiguas.

**Cómo usar el resultado:** leer primero la ficha/dossier recomendado, abrir la fuente LSF exacta, revisar por separado dependencias `REQUIRE` y consumidores, y seguir las relaciones de negocio que correspondan (documentos, estados, reservas, pagos, costos y ledgers). Confirmar además la composición real desde `RubrovaCustom`. Si el análisis individual no existe o es insuficiente, completar `docs/platform-audit/MODULE_INTEGRATION_PASSPORT_TEMPLATE.md` y enlazar la nueva ficha en el directorio antes de aprobar la integración.

**Límites importantes:** el CLI genera una ruta de investigación a partir de un catálogo estático de los snapshots fijados en `platform/source-lock.json`. No ejecuta lsFusion/MyCompany, no inspecciona pantallas en funcionamiento, no resuelve por sí solo todas las relaciones de negocio, no expande metacódigo `META`/macros y no prueba permisos, transacciones, efectos, conciliación ni comportamiento de runtime. La detección de algunas declaraciones —en particular acciones— es heurística. Por eso, sus conteos no son una medida de funcionalidad disponible ni reemplazan la lectura de fuente, las fichas funcionales o las pruebas.

**Validación de la herramienta:**

```bash
node --test scripts/platform/module-integration-route.test.mjs
bash scripts/platform/local-preflight.sh --platform
```

El preflight de plataforma ejecuta las pruebas del CLI y varias consultas representativas. Esta herramienta y sus pruebas están versionadas en [`scripts/platform/module-integration-route.mjs`](scripts/platform/module-integration-route.mjs), [`scripts/platform/module-integration-route.test.mjs`](scripts/platform/module-integration-route.test.mjs) y [`scripts/platform/audit-lsf-source.mjs`](scripts/platform/audit-lsf-source.mjs). El procedimiento general de mapeo está en [el índice obligatorio de MyCompany/lsFusion](docs/platform-audit/README.md).

## Propuesta de producto

Rubrova está pensado para negocios que necesitan algo más que una caja registradora:

- **POS y operación comercial:** catálogo, carrito editable, precios, descuentos, pagos, turnos, caja, comprobantes y devoluciones.
- **ERP de gestión:** inventario, depósitos, compras, proveedores, recepción, costos, clientes, cuentas corrientes y sucursales.
- **Múltiples canales y áreas:** local físico, online, WhatsApp, marketplaces, mayorista, distribución y servicios B2B, con lectura consolidada y por unidad de negocio.
- **Control y trazabilidad:** permisos, auditoría, movimientos compensatorios e historial de las operaciones.
- **Inteligencia comercial:** rentabilidad, demanda, estacionalidad, marcas, promociones, reposición y análisis por producto, categoría, canal y cliente.

La primera entrada es Rubrova Retail para kioscos, almacenes y minimercados, con un piloto de una sucursal, una caja y un depósito. Primero se consolida la operación transaccional y el abastecimiento; luego se incorporan informes sobre datos reales. La rotisería será la primera expansión y la panadería la siguiente, ambas sobre el mismo núcleo. Las integraciones externas y la logística avanzada no son el centro de la primera entrega.

La captura histórica se diseña desde la primera venta. La especificación [DATA_CAPTURE_AND_ANALYTICAL_FOUNDATION.md](docs/DATA_CAPTURE_AND_ANALYTICAL_FOUNDATION.md) define qué conservar y cómo hacerlo; es un contrato de diseño que debe validarse contra documentos y ledgers nativos, no una afirmación de que toda la capa analítica ya esté implementada.

## Principios técnicos

**Local-first.** La dirección es que el núcleo POS + ERP pueda ejecutarse en el equipo del negocio sin depender de la disponibilidad de servicios cloud. La sincronización y los conectores externos deben tolerar cortes sin detener la operación local.

**Una autoridad por dato.** Ventas, pagos, caja, inventario y documentos fiscales tienen estados relacionados, pero ciclos de vida separados. Una venta no debe duplicarse ni facturarse dos veces.

**Modularidad pragmática.** El núcleo reutiliza MyCompany/lsFusion como suite integrada. No se presenta como microservicios: se separan servicios propios sólo cuando exista un límite operativo y de datos demostrable.

**Reutilización con control.** El código base está vendorizado y versionado en el directorio vendor; las extensiones Rubrova se mantienen separadas. Los cambios de upstream no se incorporan automáticamente.

**Datos auditables.** Toda recomendación analítica debe distinguir hechos observados, supuestos y estimaciones. El planificador de reposición no crea ni confirma órdenes.

## Arquitectura y tecnología

| Capa | Implementación |
|---|---|
| Núcleo POS + ERP | MyCompany 6.2 sobre lsFusion 6.2 |
| Backend y lógica | Java 21 / lsFusion |
| Cliente web | GWT servido por Apache Tomcat 9 |
| Persistencia | PostgreSQL 18 |
| Extensiones | Módulos Rubrova en extensions/lsfusion |
| Integración de reposición | API autenticada de solo lectura + adaptador Python |
| Validación | GitHub Actions, pruebas Python, pruebas de contrato y smokes de runtime |

El runtime local nativo es la ruta prioritaria para desarrollo en macOS Apple Silicon y Linux. Docker se conserva como entorno de diagnóstico y empaquetado, no como requisito de operación local.

### Mapa del piloto técnico

```mermaid
flowchart LR
    OP["Operación en caja y administración"] --> WEB["Cliente web GWT"]
    WEB --> TOM["Tomcat 9"]
    TOM --> CORE["MyCompany 6.2 + lsFusion 6.2"]
    EXT["Extensiones Rubrova"] --> CORE
    CORE --> DB[("PostgreSQL 18")]
    CI["GitHub Actions"] -. "compila y valida" .-> CORE
```

El diagrama representa el núcleo integrado que estamos construyendo y probando. No describe una arquitectura de microservicios ni implica que todas las integraciones externas estén habilitadas.

## Fortalezas de ingeniería verificables

| Fortaleza | Evidencia actual | Límite conocido |
|---|---|---|
| Control del código base | Fuentes upstream fijadas y compilación propia de lsFusion/MyCompany en CI | No equivale a una auditoría completa de dependencias ni a una SBOM |
| Ejecución local nativa | Arranque, login y recorridos sintéticos verificados en runners macOS ARM64 y Linux x86_64 | Falta aceptación en equipos físicos, Windows y una instalación limpia offline |
| Resiliencia de integraciones | Escenarios CI de timeout, respuestas HTTP 408/429/503, Retry-After y recuperación de proveedor simulado | Cobertura limitada; no valida todos los flujos de escritura ni conectores reales |
| Trazabilidad operativa | Modelo y criterios definidos para relacionar ventas, pagos, caja, inventario y movimientos compensatorios | Devoluciones, arqueo completo y auditoría protegida todavía no están aceptados |
| Permisos del workflow de plataforma | El workflow principal declara `contents: read` | Hay que revisar el mínimo permiso de todos los workflows y fijar las acciones a commits inmutables |

La [postura de seguridad](docs/SECURITY_POSTURE.md) separa expresamente controles verificados, controles diseñados y puertas pendientes antes de producción. No se anuncian certificaciones ni garantías sin evidencia.



## Estado de implementación

| Área | Estado actual |
|---|---|
| Fuentes y compilación propia lsFusion/MyCompany | #872 pasó prevalidación, validación Windows, compilación completa lsFusion/GWT/MyCompany 6.2 y empaquetado |
| Runtime nativo Linux/macOS | #872 aceptó smoke nativo Linux x86_64; macOS ARM64 fue omitido por ser manual/opt-in |
| Diagnóstico POS Docker/Linux | #862 terminó el recorrido funcional; InventoryReport/Pivot pasó dos lecturas, filas ResLedger y limpieza |
| POS básico | #872 ejercitó en UI Linux una venta, devolución y reintegro con conciliación tras reinicio; arqueo físico, otras variantes de devolución y cobertura fuera de la fixture siguen pendientes |
| InventoryReport / R2 | #862 volvió a aceptar corte, filas ResLedger antes/después, Pivot y limpieza en Linux/Docker |
| CostLedger / R3 | #862 aceptó secuencias FIFO/AVCO; #872 midió devolución con costo físico FIFO en Linux; standardPrice, devolución AVCO, recálculos y retroactividad siguen pendientes |
| SalesLedger / COGS | #864 aceptó costo físico ARS 400 frente a ItemCost ARS 70 en venta FIFO; #872 aceptó su reversión -ARS 400 en una devolución UI. Fallback sin despacho y otros métodos siguen pendientes |
| Exportación de reposición |
| Planificador de reposición | Motor y adaptadores con suites aprobadas; no genera órdenes de compra |
| Backup PostgreSQL | Creación, verificación y restauración a base nueva aprobadas en PostgreSQL 18 real de CI |
| Backup completo del negocio | Pendiente: adjuntos, documentos externos, retención, copia a disco y asistente guiado |
| Devoluciones, reintegros y arqueo físico | #872 verificó una devolución de 1 u. desde UI, reintegro, reingreso de stock y persistencia Linux; arqueo físico y variantes adicionales siguen pendientes |
| Offline macOS y Windows nativo | Pendiente de prueba funcional completa |
| Terminales de pago y ARCA | Sin adquirente homologado ni conexión fiscal productiva |
| Uso diario con datos reales | No autorizado todavía |

La evidencia y las limitaciones se mantienen en el [Manual técnico canónico](docs/ENGINEERING_MASTER.md#estado-actual-de-main); no se infieren de una compilación exitosa.

## Ejecutar localmente

El repositorio incluye una vista previa nativa sin Docker. Es un entorno de desarrollo, no un instalador comercial ni una configuración productiva.

**Requisitos:** Java 21, Maven, Python 3, PostgreSQL 18 (herramientas initdb, pg_ctl, pg_isready, createdb y psql) y Tomcat 9.0.124. La primera compilación puede descargar dependencias Maven; la primera preparación también puede descargar Tomcat y verificar su SHA-512.

Desde la raíz del repositorio:

```bash
python3 scripts/platform/runtime-config.py init

mvn -B -ntp -f build/rubrova/pom.xml -Passemble -DskipTests package
mvn -B -ntp -f vendor/platform/pom.xml -pl server,web-client -am -DskipTests package

python3 scripts/platform/run-local-native-preview.py doctor
python3 scripts/platform/run-local-native-preview.py --no-open start
```

Abrí [http://127.0.0.1:8080/login](http://127.0.0.1:8080/login). El supervisor mantiene una base de datos aislada en el directorio de datos de Rubrova y la conserva al detener los procesos con Ctrl+C.

En macOS con Homebrew, indicá las herramientas de PostgreSQL 18 antes de ejecutar el diagnóstico:

```bash
export RUBROVA_POSTGRES_BIN="$(brew --prefix postgresql@18)/bin"
export JAVA_HOME="$(/usr/libexec/java_home -v 21)"
export PATH="$JAVA_HOME/bin:$RUBROVA_POSTGRES_BIN:$PATH"
```

También existen los accesos **Iniciar Rubrova.command** y **Iniciar Rubrova - Demo.command** para macOS. La demostración usa una base separada. Consultá [Compatibilidad con macOS](docs/MACOS_SUPPORT.md) y [Instalación y runtime MyCompany](docs/MYCOMPANY_RUNTIME_INSTALL.md) antes de ejecutar.

**Seguridad de la vista previa:** se enlaza a loopback y usa una configuración local de desarrollo. No la expongas a la red ni cargues información comercial real. La instalación productiva requiere endurecimiento de credenciales, permisos, firewall, backups y restauración verificada.

### Prevalidación rápida antes de compilar

Desde la raíz del repositorio, ejecutá primero:

```bash
bash scripts/platform/local-preflight.sh
```

También podés ejecutar una capa por vez con `--platform` o `--replenishment`. Esta rutina compartida con GitHub Actions valida extensiones, contratos, tests Python/Node, fixtures y scripts sin iniciar servidores. No reemplaza Maven ni el smoke autenticado de lsFusion/MyCompany.


## Organización del repositorio

- **main** es la fuente de verdad.
- `main` es la única línea de trabajo persistente y la fuente de verdad.
- No mantener ramas de desarrollo abiertas una vez validado e integrado un hito.
- Usar una rama temporal sólo cuando el cambio necesite revisión aislada; integrarla y eliminarla al cerrar el hito.
- No apilar PR ni reabrir ramas históricas sin diferencias de contenido demostrables.
- Mantener los checks de CI como puerta previa; la protección obligatoria de `main` debe configurarse en GitHub Settings.

Ver [Política de ramas e integración](docs/BRANCHING_STRATEGY.md).

## Documentación

| Documento | Contenido |
|---|---|
| [Brief ejecutivo](docs/EXECUTIVE_PRODUCT_BRIEF.md) | Propuesta de producto, segmentos, valor, diferenciadores y estado honesto |
| [Manual técnico canónico](docs/ENGINEERING_MASTER.md) | Estado, evidencia, arquitectura, contratos, decisiones, reutilización y roadmap técnico en una sola fuente |


| [Visión de producto](docs/PRODUCT_VISION.md) | Problema, usuarios, objetivos y principios |
| [Alcance funcional](docs/FUNCTIONAL_SCOPE.md) | Capacidades del producto y límites |
| [Requisitos del POS](docs/POS_REQUIREMENTS.md) | Venta, caja, cobro, devoluciones y operación diaria |
| [Arquitectura](docs/ARCHITECTURE.md) | Componentes, límites de dominio y decisiones técnicas |
| [Modelo de dominio](docs/DOMAIN_MODEL.md) | Entidades, estados, movimientos y relaciones |
| [Datos y base analítica](docs/DATA_CAPTURE_AND_ANALYTICAL_FOUNDATION.md) | Captura histórica y dimensiones necesarias para inteligencia |
| [Demanda, rentabilidad y marcas](docs/DEMAND_AND_MARGIN_INTELLIGENCE.md) | Diseño analítico, estimaciones y evaluación reproducible |
| [Stock proyectado y reposición](docs/PROJECTED_STOCK_AND_REPLENISHMENT.md) | Contrato del planificador y semántica de inventario |
| [Resiliencia de integraciones](docs/INTEGRATION_RESILIENCE_AND_ERROR_HANDLING.md) | Timeouts, reintentos, idempotencia y recuperación |
| [Postura de seguridad y evidencia](docs/SECURITY_POSTURE.md) | Qué está verificado, qué está diseñado y qué falta antes de producción |
| [Seguridad y auditoría](docs/SECURITY_AND_AUDIT.md) | Requisitos de identidad, permisos, privacidad, pagos y auditoría |
| [Continuidad y recuperación](docs/OPERATIONAL_RESILIENCE_AND_RECOVERY.md) | Backups, restore, rollback y fallos |
| [Compatibilidad con macOS](docs/MACOS_SUPPORT.md) | Ejecución nativa en Apple Silicon |



## Alcance y responsabilidad

Rubrova está en desarrollo activo. Los resultados de CI demuestran escenarios específicos sobre bases sintéticas y descartables; no equivalen a homologación fiscal, pruebas con adquirentes, instalación limpia, restauración de datos ni validación de operación diaria. Las marcas, integraciones y dominios comerciales se mantienen sujetos a verificación legal y técnica antes de cualquier lanzamiento.

> **Revalidación de Gastos de caja — #751 y #754 (1 de diciembre de 2026):** #751 pasó prevalidación, validación Windows, compilación y empaquetado completos. El runtime nativo Linux x86_64 inició; el POS volvió a conciliar venta, devoluciones, stock y límites de reintegros. La UI creó RCE/000001 por ARS 300 como Draft, sin asiento ni movimiento de caja. El intento de cierre mostró visualmente el mensaje nativo de bloqueo y el botón Cerrar, pero un criterio geométrico del inspector consideró oculto el overlay y no hizo clic. #753 detectó una regresión en el alcance del test estático (46/47 tests); se corrigió el recorte al cuerpo de la función. En #754 la prevalidación y Windows pasaron, mientras la compilación está pendiente de runner. **El cierre, el pago, el informe y la persistencia tras reinicio continúan sin aceptación integrada.**
