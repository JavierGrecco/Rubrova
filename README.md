<p align="center">
  <img src="docs/assets/rubrova-hero.svg" alt="Rubrova: gestión comercial, POS e inteligencia operativa" width="100%"/>
</p>

# Rubrova

<p align="center">
  <strong>Gestión comercial para comercios que necesitan operar con claridad y control.</strong><br/>
  POS, inventario, compras y administración sobre una misma base operativa.
</p>

<p align="center">
  <a href="docs/EXECUTIVE_PRODUCT_BRIEF.md">Producto</a> ·
  <a href="docs/PRODUCT_DIFFERENTIATORS.md">Diferenciales</a> ·
  <a href="docs/OWNERSHIP_AND_PRODUCT_CATALOG.md">Desarrollo propio y procedencia</a> ·
  <a href="docs/ENGINEERING_MASTER.md#estado-actual-de-main">Estado y evidencia</a> ·
  <a href="docs/ARCHITECTURE.md">Arquitectura</a> ·
  <a href="docs/platform-audit/README.md">Mapeo técnico</a> ·
  <a href="docs/platform-audit/MYCOMPANY_6_2_MODULE_INTEGRATION_DIRECTORY.md">Integración por módulo</a>
</p>

<p align="center">
  <a href="https://github.com/JavierGrecco/Rubrova/actions/workflows/platform-extension.yml"><img alt="Platform CI" src="https://github.com/JavierGrecco/Rubrova/actions/workflows/platform-extension.yml/badge.svg?branch=main"/></a>
  <a href="https://github.com/JavierGrecco/Rubrova/actions/workflows/replenishment-planner.yml"><img alt="Replenishment tests" src="https://github.com/JavierGrecco/Rubrova/actions/workflows/replenishment-planner.yml/badge.svg?branch=main"/></a>
  <img alt="Etapa de ingeniería y validación" src="https://img.shields.io/badge/etapa-ingenier%C3%ADa%20y%20validaci%C3%B3n-D69E36?style=flat"/>
  <img alt="Java 21" src="https://img.shields.io/badge/Java-21-4776A8?style=flat"/>
  <img alt="PostgreSQL 18" src="https://img.shields.io/badge/PostgreSQL-18-4169E1?style=flat"/>
</p>

Rubrova es una plataforma de gestión comercial en desarrollo. Busca reunir la operación diaria de un negocio —ventas, caja, inventario, compras, proveedores y clientes— sobre datos consistentes, con movimientos que puedan rastrearse y resultados que se puedan explicar.

La primera versión está enfocada en **kioscos, almacenes y minimercados**: una sucursal, una caja y un depósito. La prioridad es consolidar primero la operación minorista y su control; después ampliar el mismo núcleo hacia rotisería y panadería.

## Qué aporta Rubrova

Rubrova parte de **MyCompany 6.2 y lsFusion 6.2**. Reutiliza sus documentos, reglas y ledgers cuando ya resuelven el problema, y desarrolla extensiones propias donde hace falta una experiencia o un control específico.

| Área | Trabajo específico de Rubrova | Estado |
|---|---|---|
| Gastos de caja | Registrar gastos operativos asociados al turno, distinguir borradores de pagos confirmados y evitar cerrar con gastos pendientes | **Escenario RCE-01 aceptado en runtime** con datos sintéticos |
| Devoluciones y reintegros | Limitar las cantidades devueltas según la venta original y el reintegro según el medio de pago cobrado | **Implementado con validación parcial**; falta completar autorizaciones y pruebas end-to-end |
| Ticket comercial | Conservar una captura histórica de la venta y preparar un ticket interno detallado con plantilla Jasper de 80 mm | **Código incorporado**; runtime e impresora física pendientes |
| Reposición | Exportar datos nativos en modo lectura y calcular sugerencias con adaptadores y un planificador Python propio | **Pruebas automatizadas aprobadas con fixtures**; falta conciliación con datos reales. No crea órdenes de compra |
| Historial operativo | Incorporar un modelo transversal de eventos con actor, contexto, motivo y snapshots saneados | **Base en composición**; faltan instrumentación integral, permisos de consulta y aceptación end-to-end |
| Conteo de efectivo | Conteo por denominación, revisión independiente, detección `STALE` y comparación con el ledger sin crear movimientos | **Escenarios anteriores aceptados con datos sintéticos** (#1279/#1399). El PR #23 agrega el gate obligatorio previo al cierre y la regla `NULL` = no contado / `0` = contado; validación de build y smoke de esta ampliación pendiente en #1448 (prevalidación y Windows success; build en cola) |
| Terminales de pago | Modelar proveedores, terminales, intentos, devoluciones y liquidaciones para futuras integraciones | **Modelo de configuración**; no ejecuta cobros bancarios |
| Promociones | Diseñar descuentos determinísticos financiados por el comercio, configurables por local y aplicables a ventas anónimas cuando no se necesita identificar al cliente | **Diseño funcional**; todavía no existe el módulo ejecutable |

El detalle de cada capacidad, sus dependencias, límites y evidencia está en [Diferenciales de Rubrova](docs/PRODUCT_DIFFERENTIATORS.md). El inventario de módulos, scripts, algoritmos, pruebas, herramientas y adaptaciones propias está en [Desarrollo propio y procedencia](docs/OWNERSHIP_AND_PRODUCT_CATALOG.md). La definición de los gates de salida del producto está en [Retail MVP punta a punta](docs/RETAIL_MVP_END_TO_END.md).

## Estado del proyecto

**Rubrova está en etapa de ingeniería y validación. No es todavía una versión productiva ni un piloto comercial.**

La compilación y los smokes de CI prueban escenarios concretos sobre entornos y datos sintéticos. No demuestran por sí solos una jornada real de comercio, una instalación limpia en equipos de usuarios ni la aceptación de todas las funciones.

Actualmente:

- Hay una ruta de compilación desde las fuentes versionadas de la plataforma y extensiones propias.
- Se han validado en runtime escenarios específicos de venta, devolución, persistencia y gastos de caja.
- La reposición, los validadores y varias herramientas de desarrollo cuentan con pruebas automatizadas.
- El conteo físico de control superó escenarios nativos Linux x86_64 anteriores (#1279/#1399) con revisión, `STALE`, revocaciones y persistencia sintética. La rama del PR #23 suma un conteo final obligatorio antes del cierre: todas las denominaciones deben tener cantidad explícita (`0` válido; `NULL` incompleto). La nueva ampliación sigue pendiente de compilación y smoke sobre su HEAD actual (#1448: prevalidación/Windows success, build en cola); el PR continúa draft y la matriz general de seguridad sigue pendiente.
- No hay integración fiscal productiva con ARCA ni adquirentes bancarios homologados.
- La sincronización offline entre varias cajas y la operación diaria con datos reales siguen pendientes.

El estado vigente, las ejecuciones, las decisiones y los criterios de aceptación se mantienen en el [manual técnico](docs/ENGINEERING_MASTER.md). No se duplican aquí los registros históricos de cada ejecución para evitar que la portada quede desactualizada.

## Decisiones técnicas

**Reutilizar antes de construir.** Antes de agregar una capacidad, se inspeccionan MyCompany, lsFusion, sus utilidades y sus consumidores. La nueva lógica debe ampliar el sistema sin crear catálogos, saldos o ledgers paralelos.

**Una autoridad por dato.** Ventas, pagos, caja, inventario, costos y documentos relacionados conservan sus propios ciclos de vida. Un descuento no se convierte en un pago; una devolución no se resuelve borrando la venta; un conteo no modifica el saldo para hacerlo coincidir.

**Suite integrada, modularidad pragmática.** La aplicación se construye como una suite lsFusion/MyCompany con extensiones separadas. No se fuerza una arquitectura de microservicios sin una necesidad de operación y propiedad de datos que la justifique.

**Local-first como objetivo de arquitectura.** La prioridad es que la operación central pueda ejecutarse en el equipo del comercio y no dependa de servicios cloud para cada venta. La aceptación completa de instalación offline y continuidad local todavía está pendiente.

**Evidencia antes que promesas.** Las métricas deben distinguir hechos, supuestos y estimaciones. Las funciones diseñadas no se describen como disponibles y los resultados de pruebas sintéticas no se presentan como resultados de clientes.

## Arquitectura y tecnología

| Capa | Tecnología |
|---|---|
| Base de gestión y POS | MyCompany 6.2 sobre lsFusion 6.2 |
| Servidor y lógica | Java 21 / lsFusion |
| Cliente web | GWT / Apache Tomcat 9 |
| Persistencia | PostgreSQL 18 |
| Extensiones de negocio | Módulos propios en extensions/lsfusion/ |
| Adaptadores y herramientas | Python y Node.js |
| Construcción y validación | Maven y GitHub Actions |

Los snapshots de MyCompany y lsFusion están versionados en vendor/ y mantienen sus licencias y avisos originales. Las extensiones, scripts, pruebas, fixtures, parches y documentación específicos de Rubrova se mantienen separados. La [guía de procedencia y reutilización](docs/SOURCE_OWNERSHIP_AND_OFFLINE_RUNTIME.md) explica esta división.

## Desarrollo local

La vista previa nativa sirve para desarrollo y pruebas; **no es un instalador comercial ni una configuración productiva**.

Requisitos principales: Java 21, Maven, Python 3, PostgreSQL 18 y Apache Tomcat 9. La primera preparación puede descargar dependencias Maven y Tomcat.

Desde la raíz del repositorio:

~~~bash
python3 scripts/platform/runtime-config.py init

mvn -B -ntp -f build/rubrova/pom.xml -Passemble -DskipTests package
mvn -B -ntp -f vendor/platform/pom.xml -pl server,web-client -am -DskipTests package

python3 scripts/platform/run-local-native-preview.py doctor
python3 scripts/platform/run-local-native-preview.py --no-open start
~~~

La vista previa queda disponible en [http://127.0.0.1:8080/login](http://127.0.0.1:8080/login). El supervisor mantiene la base en el directorio local de datos de Rubrova.

En macOS con Homebrew:

~~~bash
export RUBROVA_POSTGRES_BIN="$(brew --prefix postgresql@18)/bin"
export JAVA_HOME="$(/usr/libexec/java_home -v 21)"
export PATH="$JAVA_HOME/bin:$RUBROVA_POSTGRES_BIN:$PATH"
~~~

La configuración es local y de desarrollo: no se debe exponer a la red ni utilizar con información comercial real. Antes de una instalación productiva faltan endurecimiento de credenciales, permisos, firewall, backups y restauración integral.

## Validaciones

Prevalidación de la plataforma:

~~~bash
bash scripts/platform/local-preflight.sh --platform
~~~

Pruebas del planificador:

~~~bash
python3 -m unittest discover -s scripts/replenishment -p 'test_*.py'
~~~

Consulta de integración por módulo:

~~~bash
node scripts/platform/module-integration-route.mjs --module InvLedger
~~~

Estas herramientas ayudan a reproducir validaciones y entender dependencias. No reemplazan la compilación completa, los smokes autenticados ni las pruebas funcionales de cada flujo.

## Estructura del repositorio

| Ruta | Contenido |
|---|---|
| extensions/lsfusion/ | Composición y extensiones propias de Rubrova |
| scripts/ | Algoritmos, adaptadores, validadores, runtime y herramientas |
| docs/ | Producto, arquitectura, investigación, seguridad y criterios de aceptación |
| docs/platform-audit/ | Mapeo de MyCompany/lsFusion y pasaportes de integración |
| vendor/ | Fuentes upstream versionadas, con sus licencias originales |
| platform/ y build/rubrova/ | Locks, configuración y construcción del runtime |

## Documentación principal

- [Brief de producto](docs/EXECUTIVE_PRODUCT_BRIEF.md): problema, usuarios, enfoque y etapas.
- [Diferenciales propios](docs/PRODUCT_DIFFERENTIATORS.md): aportes, beneficios y estado de cada capacidad.
- [Desarrollo propio y procedencia](docs/OWNERSHIP_AND_PRODUCT_CATALOG.md): código, herramientas, pruebas y límites de atribución.
- [Arquitectura](docs/ARCHITECTURE.md): componentes, dependencias y límites de dominio.
- [Seguridad y auditoría](docs/SECURITY_AND_AUDIT.md): permisos, historial, privacidad y control interno.
- [Mapeo de MyCompany y lsFusion](docs/platform-audit/README.md): investigación reuse-first y rutas técnicas.
- [Manual técnico y roadmap](docs/ENGINEERING_MASTER.md): estado vigente, evidencia, decisiones y próximos hitos.

---

Rubrova prioriza una operación comercial sencilla, con registros confiables y controles que puedan verificarse. Cada capacidad se incorpora cuando su comportamiento, sus efectos sobre los datos y su recuperación pueden probarse; lo que aún es diseño se mantiene identificado como tal.
