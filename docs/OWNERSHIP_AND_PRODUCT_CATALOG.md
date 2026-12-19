# Desarrollo propio y catálogo de aportes de Rubrova

**Revisión:** 19 de diciembre de 2026  
**Estado general:** producto en ingeniería y validación; no es una versión productiva.

## 1. Para qué existe este catálogo

Este documento identifica el desarrollo específico de Rubrova, las capacidades reutilizadas de plataformas externas, la evidencia disponible y lo que sigue en diseño o roadmap. Es la referencia de atribución del proyecto y debe actualizarse cada vez que se incorpora una extensión, una herramienta, una integración o una capacidad funcional.

Rubrova no es simplemente una instalación de MyCompany con otro nombre. El proyecto agrega dirección de producto, decisiones de arquitectura, módulos de negocio, controles, modelos, scripts, adaptadores, pruebas, automatización y experiencia comercial propios. La base ERP se conserva como autoridad para ventas, pagos, inventario, costos y demás documentos nativos; Rubrova añade lógica donde el relevamiento demuestra una necesidad o una brecha.

**Definición de producto:** Rubrova se enfoca inicialmente en Retail de proximidad y evoluciona desde una base operativa integrada hacia controles comerciales, analítica y perfiles sectoriales. La visión, las reglas, las extensiones y los criterios de aceptación quedan versionados en este repositorio.

## 2. Procedencia del código y alcance del desarrollo propio

| Capa | Qué contiene | Atribución correcta |
|---|---|---|
| Producto Rubrova | Visión, alcance, experiencia, reglas, prioridades, roadmap y criterios de aceptación | Decisiones y especificaciones de producto mantenidas en este repositorio |
| Código propio | Módulos LSF de `extensions/lsfusion/`, algoritmos y herramientas de `scripts/`, fixtures, pruebas, plantillas, configuración y workflows | Desarrollo específico de Rubrova |
| Adaptaciones controladas | Extensiones sobre puntos de integración nativos, captions, bundle regional y parches de build/runtime | Adaptación propia sobre una plataforma de terceros; el origen sigue atribuido |
| Plataforma reutilizada | `vendor/mycompany/` y `vendor/platform/` | MyCompany y lsFusion conservan su autoría, licencia y avisos originales |
| Referencias externas | OfferKit, ERPNext, Odoo, Open Loyalty, Talon.One, StatsForecast y otros candidatos estudiados | Investigación/comparación; no significa que estén instalados ni que su código sea propio |

**Regla de atribución:** se presenta como diferencial de Rubrova el trabajo efectivamente desarrollado para el producto. Cuando una función proviene de MyCompany/lsFusion, se identifica la base reutilizada y se explica con precisión qué se amplía.

## 3. Inventario del repositorio propio

Corte del árbol recursivo de `main`, sin contar los archivos de terceros como desarrollo propio:

| Área mantenida por Rubrova | Inventario observado | Para qué sirve |
|---|---:|---|
| Extensiones y composición LSF | 12 declaraciones de módulo: raíz `RubrovaCustom` + 11 extensiones | Reglas, modelos y presentación funcional propios |
| Recursos de extensiones | 14 archivos en `extensions/lsfusion/` | Los 12 módulos LSF, un informe Jasper y un ResourceBundle es_AR |
| Automatización, algoritmos y pruebas | 54 archivos bajo `scripts/` | Herramientas de desarrollo, despliegue, inspección, validación, adaptación y análisis |
| Workflows CI | 6 workflows | Build, runtime, fixtures, catálogo documental, reposición, forecasting y sincronización de fuentes |
| Parches locales de mensajes | 4 archivos bajo `patches/lsfusion/` | Recursos/cadenas localizadas con procedencia explícita |
| Build y empaquetado | 3 archivos bajo `build/rubrova/` | Reactor Maven y empaquetado servidor/cliente |
| Configuración de plataforma | 4 archivos bajo `platform/` | Locks de versiones, esquema de runtime y composición local |
| Identidad visual Rubrova | 1 SVG principal en `docs/assets/` | Imagen vectorial propia utilizada por la portada del README |
| Documentación de producto/ingeniería | 113 Markdown en `docs/` y 8 recursos complementarios | Investigación, diseño, arquitectura, aceptación, operación y evidencia |

El inventario documental de la rama Retail en trabajo se cuenta incluyendo este catálogo y el nuevo plan de salida: 113 Markdown y 121 recursos en `docs/`. El índice de plataforma registra 1.155 Markdown en el árbol completo y 117 documentos mantenidos por Rubrova fuera de `vendor/`. Estos conteos se actualizan con el índice y las pruebas de cobertura al incorporar documentación.

El repositorio también contiene snapshots amplios de MyCompany y lsFusion bajo `vendor/`. Esos archivos hacen posible inspeccionar, modificar, compilar y operar la base desde el mismo repositorio, pero no cambian su autoría ni su licencia. El detalle de procedencia está en [Fuentes upstream](../vendor/UPSTREAM_SOURCES.md) y [Propiedad de fuentes y operación local](SOURCE_OWNERSHIP_AND_OFFLINE_RUNTIME.md).

## 4. Código propio que ya existe en la composición

Los estados describen el nivel de evidencia, no el tamaño del desarrollo. Una fuente LSF incluida en la composición no equivale automáticamente a una función aceptada.

Cobertura de pasaportes técnicos individuales: el árbol de documentación contiene tres fichas de módulos propios con implementación (gastos de caja, ticket comercial y conteo de efectivo) y un pasaporte previo a implementación para RubrovaLoyalty. Los demás módulos propios están inventariados y explicados en esta matriz y en sus dossiers funcionales; completar sus pasaportes individuales forma parte del mantenimiento técnico antes de cambios transaccionales importantes.

| Componente propio | Qué construye Rubrova | Valor para el negocio | Estado comprobado |
|---|---|---|---|
| `RubrovaRetailCashExpenses` | Gastos operativos vinculados al turno: borrador, categoría, pago explícito, efecto sobre el ledger nativo y bloqueo de cierre si quedan borradores | Explica por qué sale dinero de la caja y separa un gasto pendiente de uno efectivamente pagado | **Aceptado en el escenario RCE-01** — workflow [#781](https://github.com/JavierGrecco/Rubrova/actions/runs/46796279783). Aceptación limitada a ese escenario sintético; faltan compensaciones auditadas y cobertura completa de permisos/concurrencia |
| `RubrovaRetailReturns` + `RubrovaRetailRefundLimits` | Límites acumulados de cantidad devuelta por línea original y de reintegro por medio de pago frente a lo cobrado originalmente | Evita devoluciones repetidas por encima de lo vendido o reintegros superiores al importe recibido por cada medio | **Implementado en fuente y con pruebas de contrato/parciales**; no es un circuito completo de autorización. Falta aprobación gerencial y conciliación E2E de todos los escenarios |
| `RubrovaReplenishmentExport` | APIs autenticadas de sólo lectura que separan stock físico/disponible, reservas, compromisos y recepciones previstas | Da al planificador datos de origen trazables sin modificar el ERP ni crear compras automáticamente | **Fuente y pruebas CI/fixtures**; falta conciliación contra una base comercial real y validación de políticas por artículo/local/proveedor |
| `RubrovaCustomerTicket` + `Retail_printRubrovaCustomerTicket.jrxml` | Sucursal comercial separada del depósito, snapshots históricos de encabezado y renglones, distribución de pagos y plantilla interna Jasper de 80 mm | El cliente ve artículos, cantidades, descuentos, medios de pago, local, caja, turno y operador; una reimpresión conserva la venta original | **Fuente y composición incorporadas; compilación general de plataforma #1420 aprobada**. Falta aceptación de UI, reimpresión y prueba física de impresora térmica. No es factura fiscal ni comprobante ARCA |
| `RubrovaAuditTrail` | Modelo de eventos con actor y roles capturados, equipo, acción, entidad, snapshots saneados, motivo, correlación y contexto de negocio/local/caja/turno | Hace posible reconstruir quién hizo qué y por qué, cuando los eventos se conecten a las operaciones | **Módulo y contrato en fuente/composición**; aún no están instrumentados todos los productores ni aceptadas la consulta por alcance, exportación, retención, integridad y restore |
| `RubrovaRetailCashReconciliation` | Denominaciones versionadas por empresa/moneda, conteo físico, snapshot de saldo esperado, diferencia, motivo, revisión por otra identidad, revalidación `STALE` y auditoría; no crea movimientos de caja | Permite comparar efectivo contado contra el saldo teórico sin alterar el ledger para hacer cuadrar los números | **Aceptado en runtime en escenarios sintéticos**: solicitud/revisión/confirmación, carrera de creación con un único borrador, `STALE`, aislamiento por empresa y persistencia tras reinicio (#1279/#1399); compilación y smoke #1420 pasaron para el HEAD anterior. El HEAD actual del PR #23 añade cierre bloqueado hasta tener conteo completo/confirmado y distingue `NULL` de cero; #1448 pasó prevalidación y Windows; build en cola y smoke pendiente. PR sigue draft, no fusionado. No es arqueo formal de apertura/cierre ni RBAC general |
| `RubrovaRetailRoles` | Roles comerciales propios separados del administrador técnico de plataforma | Permite distinguir cajero, vendedor, encargado, gerente, propietario y otras responsabilidades de negocio | **Base de roles en fuente**; alcance completo por empresa/sucursal/caja/turno y aceptación RBAC multiámbito pendientes |
| `RubrovaPaymentTerminals` | Modelo de cuentas de proveedor, terminales, asignaciones, intenciones, intentos, eventos, devoluciones y liquidaciones | Prepara la trazabilidad necesaria para integrar adquirentes sin mezclar un intento externo con el pago contable confirmado | **Modelo/configuración en fuente**; no ejecuta cobros reales en terminal ni tiene adquirente homologado |
| `RubrovaIntegrationResilience` | Registro persistente de incidencias, correlación, clasificación, retryability, timeout máximo y manejo de respuestas HTTP de lectura | Evita dejar errores externos sin contexto y prepara adaptadores con límites y mensajes claros | **Base técnica en fuente**; no acredita conectores de pagos, marketplace, webhooks ni operaciones POST productivas |
| `RubrovaPOSLocalization` + `MyCompanyResourceBundle_es_AR.properties` | Captions propios para el primer flujo POS y traducciones iniciales al español argentino | Reduce fricción para cajeros y adapta términos del flujo minorista | **Parcial y visible en fuente**; no localiza íntegramente MyCompany ni implica adecuación fiscal argentina |
| `RubrovaCustom` | Raíz de composición que declara los módulos propios sobre MyCompany | Mantiene una composición verificable y permite compilar el producto desde los locks del repositorio | **Raíz de composición**; inclusión mediante `REQUIRE` no demuestra por sí sola aceptación funcional de cada módulo |

### 4.1 Qué no debe confundirse

- El módulo de gastos operativos tiene una aceptación runtime acotada; no significa que todo Retail esté aceptado.
- El ticket interno no sustituye una factura fiscal, un voucher de pago o una impresora homologada.
- Los límites matemáticos de devolución no son una aprobación gerencial ni un sistema completo contra fraude.
- `RubrovaAuditTrail` es una base de auditoría propia; no es todavía un registro universal, inmutable frente a administradores de base ni completamente instrumentado.
- El conteo de efectivo es distinto del arqueo ciego de mercadería y no corrige el saldo contable.
- Las terminales están modeladas; no hay cobros bancarios reales ejecutados por el módulo.
- La resiliencia HTTP no implica que exista una integración externa productiva.

## 5. Lógica y herramientas propias fuera de los módulos LSF

### 5.1 Reposición explicable

Código:
- `scripts/replenishment/plan_replenishment.py`
- `scripts/replenishment/import_mycompany_snapshot.py`
- `scripts/replenishment/adapt_mycompany_native_export.py`

Rubrova desarrolló un contrato de lectura y un planificador por períodos que:
- conserva cantidades con precisión de tres decimales mediante unidades enteras de milésimas;
- distingue inventario físico, disponibilidad, compromisos de salida y recepciones elegibles;
- valida identidades y evita contar dos veces reservas o recepciones;
- exige políticas explícitas de demanda, lead time, revisión, seguridad, MOQ y múltiplos;
- rechaza datos incompletos o inconsistentes en vez de inventar cantidades;
- entrega sugerencias explicables y no crea ni modifica órdenes de compra, reservas ni stock.

**Estado:** algoritmos, adaptadores, pruebas y fixtures en el repositorio; integración con datos sintéticos/CI. No es un planificador conectado a una tienda real ni una compra automática.

### 5.2 Investigación reproducible de demanda y quiebres de stock

Código:
- `scripts/forecasting/benchmark.py`
- `scripts/forecasting/stockout_adjustment.py`
- `scripts/forecasting/test_stockout_adjustment.py`

Rubrova creó un benchmark reproducible que compara líneas base con AutoETS, AutoTheta y CrostonSBA usando StatsForecast, y un ajuste conservador para demanda censurada por quiebres. El ajuste se abstiene cuando la disponibilidad observada es insuficiente.

**Estado:** pruebas y workflow sobre datos sintéticos. StatsForecast es una dependencia externa identificada; no se presenta como motor propio. No hay pronóstico productivo ni prueba de precisión con ventas reales.

### 5.3 Integridad de fixtures y escenarios

Código:
- `scripts/evaluation/fixture-validator.mjs`
- `scripts/evaluation/validate-fixture.mjs`
- `docs/fixtures/platform-evaluation.json`

El validador propio impone invariantes sobre catálogos, ventas sintéticas, medios de pago, identidad del pagador y minimización de datos sensibles. Evita que una fixture incoherente se convierta en evidencia engañosa.

**Estado:** suite automatizada; valida el dataset y sus invariantes, no el runtime productivo ni una integración bancaria.

### 5.4 Herramientas propias de ingeniería y operación

| Área | Herramientas de Rubrova | Aporte |
|---|---|---|
| Relevamiento | `module-integration-route.mjs`, `audit-lsf-source.mjs`, `audit-source-docs.mjs` | CLI por módulo, catálogo estructural de fuentes y registro documental upstream |
| Validación | `local-preflight.sh`, pruebas estáticas, inspectores Playwright y validadores de workflows | Reglas reproducibles para evitar cambios sin contratos o evidencia |
| Runtime local | `run-local-native-preview.py`, `run-local-preview-macos.sh`, `native_runtime_url.py`, `native-listener-check.sh` | Arranque/supervisión nativa, comprobación de URL y límites de escucha |
| Backup | `native-postgres-backup.py` y sus pruebas | Backup PostgreSQL nativo, verificación y restauración aislada |
| Build y despliegue | `build-rubrova-runtime-images.sh`, scripts `prepare`/`deploy`, Dockerfiles y reactor Maven | Preparación reproducible desde fuentes fijadas |
| Parches controlados | `apply-rubrova-source-patches.py` | Aplicar cambios mínimos sobre archivos upstream con anclas exactas, idempotencia y regresiones |
| Fixtures y demos | `scripts/platform/fixtures/` | Escenarios efímeros para CI y demos; no son datos reales de un comercio |

**Estado:** hay herramientas y pruebas operativas en uso en CI. La presencia de supervisores, scripts y backups no equivale a instalador comercial terminado, continuidad offline completa ni recuperación integral de adjuntos/documentos externos.

## 6. Adaptaciones y parches propios sobre la base

- `extensions/lsfusion/` contiene las extensiones Rubrova separadas de los fuentes upstream.
- `patches/lsfusion/` contiene recursos de mensajes/cadenas que requieren ajuste directo.
- `scripts/platform/apply-rubrova-source-patches.py` aplica parches de build/runtime controlados, entre ellos ajustes en POM de ensamblado y bind local de RMI. Se documentan en [Parches Rubrova sobre lsFusion](../patches/lsfusion/README.md).
- `platform/source-lock.json`, `platform/mycompany-6.2.lock.json`, `build/rubrova/pom.xml` y los Dockerfiles fijan la composición y las fuentes usadas para construir Rubrova.

Estos cambios son trabajo de integración/adaptación propio del proyecto, no una afirmación de autoría sobre el código original de MyCompany/lsFusion.

## 7. Capacidades propias diseñadas o planificadas

Las siguientes capacidades representan diseño, investigación o roadmap. Se muestran porque forman parte de la propuesta de Rubrova, no porque estén disponibles en el runtime.

| Capacidad futura | Aporte original de Rubrova | Base que se reutiliza | Estado |
|---|---|---|---|
| Motor de promociones y descuentos del comercio | Reglas determinísticas por sucursal/canal, descuentos garantizados también para tickets anónimos, versiones, presupuestos internos, límites de margen y experimentos comparables | Precios, descuentos y ventas nativos | **Diseño funcional prioritario**; sin módulo LSF ni aceptación runtime |
| Puntos, niveles y recompensas | Ledger append-only, reglas de acumulación/canje, vencimientos, reversas y gobierno local | Partner, DiscountCard, Invoice, CreditNote y cobros | **Investigación y pasaporte**; sin módulo LSF |
| Cashback monetario/crédito de tienda | Saldo y obligación separada de efectivo y pagos | Documentos y pagos nativos como fuente transaccional | **Diseño posterior** |
| Producto Pendiente comunitario | Pool por local, aportes voluntarios y retiro anónimo de unidades sin compra adicional | Inventario, documentos comerciales y control contable nativo | **Diseño separado**; pendiente de política fiscal/contable |
| Fiado y cuenta corriente POS | Solicitud, autorización, límites, mora, pagos parciales, recibos y política de actualización de precio del saldo | InvoiceDebt, Debt, IncomingPayment y aplicaciones nativas | **Investigación/diseño**; la ruta POS propia no está implementada |
| Ventas mayoristas | Experiencia B2B, mínimos, múltiplos, perfil, límites y reporting por cliente/canal | SalesOrder, SalesPricelist, SalesPriceType, expediciones y facturación | **Base upstream investigada**; falta experiencia y aceptación end-to-end |
| Consignación | Stock propio en ubicación externa, aceptación, rendición, comisión, sell-through, liquidación y faltantes | Location, Shipment, ShipmentAcceptance e inventario | **Diseño funcional**; requiere módulo propio |
| Prevención de pérdidas | Autorizaciones separadas, conteo ciego, reconteo, salidas no comerciales clasificadas y alertas explicables | Roles, Scrap, ajustes y ledgers nativos | **Diseño y bases iniciales**; no aceptado en runtime |
| Rotisería y panadería | Recetas/BOM, tandas, rendimiento, consumo real, mermas, costos y trazabilidad | BOM, ManufacturingOrder, Inventory y CostLedger | **Investigación y roadmap** |
| Integraciones ARCA/adquirentes/canales | Adaptadores con idempotencia, evidencia, recuperación y confirmación real | Módulos nativos de deuda/pagos más APIs de proveedores | **Diseño**; sin homologación fiscal, bancaria o marketplace productiva |
| Analítica de negocio | Margen conciliado, cobertura, rotación, demanda censurada, estacionalidad y rendimiento | Ledgers de venta/costo/inventario | **Diseño y experimentos sintéticos**; no dashboard productivo |
| Sincronización offline multi-caja | Operación local más reconciliación segura entre dispositivos/sucursales | Runtime local y futuras capas de sincronización | **Roadmap**; no prometer sincronización distribuida aceptada |

## 8. Mensaje de valor de los aportes propios

Rubrova busca que el comercio pueda **explicar sus operaciones, no sólo registrarlas**:

- Entender por qué disminuyó el efectivo: venta, gasto pagado, retiro o diferencia de conteo, cada uno con su documento correcto.
- Entregar al cliente un ticket detallado que conserve lo que se vendió y cómo se pagó, aunque después cambie el catálogo.
- Reducir excesos en devoluciones y reintegros con límites vinculados a la venta y el cobro originales.
- Distinguir stock físico, disponible, reservado y esperado para que la reposición no cuente dos veces la misma mercadería.
- Construir una historia operativa con actor, motivo, autorización y contexto, en vez de depender sólo de totales finales.
- Permitir futuras promociones que el propio comercio financia y gobierna, sin recargos ni fondos de compradores anteriores.

El mensaje comercial correcto es una dirección de producto respaldada por módulos y pruebas parciales; no una promesa de que todos estos circuitos estén ya aceptados para uso diario.

## 9. Límites de atribución, licencias y comunicación pública

1. MyCompany 6.2 mantiene su licencia Apache-2.0 y sus avisos originales; lsFusion 6.2 mantiene LGPL-3.0 y sus avisos. La carpeta `vendor/` conserva snapshots fijados.
2. Las extensiones, scripts, fixtures, adaptadores, parches y documentación específicos de Rubrova son aportes del proyecto. No se debe atribuir a Rubrova la autoría de la plataforma upstream.
3. Proyectos estudiados como OfferKit, ERPNext, Odoo, Open Loyalty, Talon.One y StatsForecast son referencias/dependencias sólo en el alcance indicado; la investigación no implica que se haya incorporado su código.
4. En el árbol actual no hay un `LICENSE` en la raíz para el conjunto original Rubrova. Antes de autorizar la reutilización externa del código propio conviene declarar expresamente su licencia, sin alterar las licencias upstream.
5. Comunicar siempre el estado: diseñado, en fuente, probado en CI, aceptado en runtime o validado en piloto real. No usar "disponible", "integrado" o "aceptado" como sinónimos.

## 10. Documentos de autoridad y actualización

- [README principal](../README.md): presentación y rutas públicas.
- [Diferenciales propios](PRODUCT_DIFFERENTIATORS.md): explicación orientada al problema y beneficio de cada función.
- [Brief ejecutivo](EXECUTIVE_PRODUCT_BRIEF.md): propuesta, segmentos, estado y próximos hitos.
- [Manual técnico](ENGINEERING_MASTER.md): decisiones, evidencias y roadmap único.
- [Mapa de capacidades](PRODUCT_CAPABILITY_MAP.md): alcance completo y estados.
- [Índice de auditoría MyCompany/lsFusion](platform-audit/README.md): qué se reutiliza y cómo se integra.
- [Propiedad de fuentes y operación local](SOURCE_OWNERSHIP_AND_OFFLINE_RUNTIME.md): procedencia y límites de independencia.

Todo nuevo módulo, script o flujo propio debe entrar en este catálogo en el mismo cambio que lo añade al repositorio. El inventario de fuentes se valida con CI; la atribución funcional se revisa con evidencia, no por cantidad de archivos.
