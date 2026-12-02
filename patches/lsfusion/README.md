# Parches Rubrova sobre lsFusion

Este directorio contiene parches propios que, por su alcance, no conviene implementar como una extensión lsFusion independiente.

Reglas:
- Preferir módulos en extensions/lsfusion/ siempre que el punto de extensión resulte adecuado.
- Un parche debe explicar el problema, los archivos originales afectados, la versión upstream a la que aplica, el motivo por el que una extensión no alcanza y las pruebas que lo protegen.
- Los parches se aplican automáticamente durante el build de Rubrova y deben fallar si el contexto original cambió; nunca usar coincidencias laxas ni editar archivos silenciosamente.
- Ningún parche puede integrarse a producción sin una comparación contra el árbol upstream y una ejecución completa de regresión.
- La actualización de lsFusion se hace en una candidata aislada; si un parche no aplica o rompe una prueba, se mantiene la versión estable.

## Parches activos

### lsFusion 6.2 — POMs de ensamblado y fuentes auxiliares

Archivos afectados durante el build: `vendor/platform/build/assemble/pom.xml` y `vendor/platform/build/platform-assemble/pom.xml`.

- **Problema:** ambos POM upstream configuran `maven-shade-plugin` 3.2.1 con `createSourcesJar=true`. Al volver a empaquetar el servidor y el cliente para el runtime, Shade intenta resolver el clasificador `-sources` de cada dependencia. Fuentes no publicadas o artefactos asociados a otro identificador de repositorio provocan esperas repetidas. El log de CI mostró intentos de aproximadamente 30 segundos y el empaquetado secundario terminó por el límite de 8 minutos (exit code 124).
- **Motivo del ajuste:** Rubrova necesita `server.jar`, `logics.jar` y `client.war` para ejecutar el runtime. Ninguno consume los JAR auxiliares de fuentes sombreadas; su generación no verifica ni modifica los binarios incluidos.
- **Cambio mínimo:** el patcher sustituye únicamente `createSourcesJar=true` por `false` en esos dos POM. Se mantienen el plugin Shade, el conjunto de dependencias, las transformaciones, clases, recursos, GWT, `server.jar` y `client.war`. El parche no desactiva el empaquetado del servidor ni omite dependencias binarias.
- **Seguridad del parche:** valida ambos POM antes de escribir cualquiera, exige una única configuración esperada por archivo, falla ante drift/estado parcial y es idempotente. Tanto el workflow de incorporación de fuentes como el build de plataforma ejecutan el mismo patcher; el primero incorpora en `vendor/` la revisión upstream fijada más los ajustes Rubrova documentados, y el segundo verifica el mismo estado antes de compilar.
- **Regresión:** `test_apply_rubrova_source_patches.py` cubre aplicación limpia, idempotencia, drift y objetivo faltante; `validate-mycompany-extension.test.mjs` verifica que los POM versionados conserven la configuración upstream original y que el patcher la ajuste durante el build.
- **Alcance:** es una optimización de construcción, no una modificación del comportamiento del runtime ni de la lógica de negocio. Si una futura entrega necesita fuentes sombreadas para distribución o depuración, se habilitarán en un build de fuentes separado, no dentro del empaquetado de runtime.
- **Revalidación #46204941590:** prevalidación, Windows y compilación principal pasaron. El paso de reempaquetado arrancó a las 00:33:45 UTC, pero el job completo alcanzó `timeout-minutes: 25` a las 00:34:03 UTC. El runner canceló el comando antes de que pudiera comprobarse si el empaquetado corregido terminaba dentro de sus ocho minutos. No hubo error funcional de Maven registrado ni artefactos finales; el resultado del parche sigue pendiente de validación.
- **Presupuesto de CI:** el job `build-fork` se amplía a 45 minutos para cubrir la compilación principal (que se acercó al límite anterior), el reempaquetado y la publicación. Se conserva `timeout ... 8m` en el paso secundario como protección específica y criterio de rendimiento. Una ejecución posterior debe demostrar que ese paso termina, se publican `server.jar`, `logics.jar` y `client.war`, y el smoke nativo los puede descargar.


### lsFusion — `ZipServerSocket.java`

`ZipServerSocket.java` incorpora la propiedad optativa `lsfusion.rmi.bindAddress`:

- Si no se define, conserva el bind original de lsFusion (todas las interfaces), por lo que los despliegues Docker/LAN existentes mantienen su comportamiento.
- En el runtime nativo local, el supervisor define `-Dlsfusion.rmi.bindAddress=127.0.0.1`; el socket RMI queda limitado al equipo local.
- La compilación aplica el cambio mediante `scripts/platform/apply-rubrova-source-patches.py`, comprueba anclas exactas y vuelve a ejecutar el parche para demostrar idempotencia.
- El smoke nativo inspecciona el socket en escucha y exige `127.0.0.1:7652`; un bind `0.0.0.0` o `[::]` hace fallar la prueba.

Este parche es deliberadamente optativo. Un despliegue de sucursal que necesite acceso desde otras cajas deberá indicar una IP de interfaz privada y proteger el puerto con firewall y autenticación; nunca debe publicar RMI directamente en Internet.


### MyCompany 6.2 — `ReceiptRes.lsf`

Archivo protegido: `vendor/mycompany/src/main/lsfusion/inventory/receipts/ReceiptRes.lsf`.

- **Defecto:** la recepción prevista podía seguir participando en `ReceiptResLedger` después de la cancelación nativa. Si luego se regeneraba una recepción, la cantidad antigua se sumaba a la nueva y alteraba `expected`, `planned` y `available`.
- **Motivo de parche directo:** el agregado `resLedger` pertenece al módulo upstream `ReceiptRes` y no expone un filtro/override equivalente para excluir cancelaciones desde `RubrovaCustom`. La extensión no puede retirar la fila agregada sin cambiar esa definición.
- **Cambio mínimo:** el módulo requiere `ReceiptCanceled` además de `ReceiptDone`, y el filtro añade `AND NOT canceled(receipt(line))`. No se usa `active(receipt)`: esa propiedad exige que la recepción esté `done` y excluiría indebidamente recepciones previstas todavía activas.
- **Aplicación:** `scripts/platform/apply-rubrova-source-patches.py` verifica anclas exactas, se niega ante drift/estado parcial y debe pasar dos ejecuciones consecutivas sin producir cambios adicionales.
- **Regresión:** `scripts/platform/test_apply_rubrova_source_patches.py` cubre aplicación limpia, idempotencia, estado parcial, drift y objetivo inexistente. La fixture runtime invoca `Inventory.cancel` nativo; no borra ni edita ledgers manualmente.
- **Evidencia:** [run #609](https://github.com/JavierGrecco/Rubrova/actions/runs/46113654320) terminó en `success` e informó valores conciliados iguales antes y después del reinicio. La prueba cubre recepción prevista Ready/no Done y generación de otra recepción; no cubre todavía cancelar una recepción Done, su stock por ubicación, put-away ni costo.

Este parche es de alcance MyCompany 6.2 fijado en `platform/source-lock.json`. Toda actualización upstream debe volver a aplicar la comparación, ejecutar el patcher y superar los smokes nativos antes de conservarlo.

### MyCompany 6.2 — Fechas programadas de ResLedger

Archivos protegidos: `vendor/mycompany/src/main/lsfusion/inventory/receipts/ReceiptRes.lsf` y `vendor/mycompany/src/main/lsfusion/inventory/shipments/ShipmentRes.lsf`.

- **Defecto:** las dos clases de reserva pendientes (`ReceiptResLedger` y `ShipmentResLedger`) asignaban `dateTime` desde `executionDateTime`. En MyCompany 6.2, ese valor se completa al marcar el documento como Done; sin embargo, ambos ledgers representan documentos todavía no completados. Sus filas podían quedar sin fecha y desaparecer del detalle del `InventoryReport` al elegir un corte.
- **Semántica correcta:** para las reservas futuras, `dateTime(ResLedger)` debe reflejar `scheduledDateTime` del documento. `ManufacturingOrderRes` ya utiliza la fecha programada; la exportación nativa de reposición de Rubrova también expone `Receipt.scheduledDateTime` como `incomingScheduledDateTime`.
- **Cambio mínimo:** ReceiptRes y ShipmentRes sustituyen sólo la asignación de fecha; no se alteran signos, cantidades, estados, filtros, productores ni cálculos de disponibilidad. `InventoryReport` filtra después cada fila de reserva por `dateTime(rl)`, no por la fecha de una fila `InvLedger`.
- **Aplicación:** el patcher valida ambos archivos antes de escribir cualquiera. Acepta únicamente el estado upstream limpio o ambos cambios ya aplicados; falla ante drift, ausencia o estado mixto para evitar una instalación parcial. Es idempotente.
- **Regresión de fuente:** `test_apply_rubrova_source_patches.py` cubre aplicación limpia, preservación del resto del archivo, segunda ejecución, estado mixto, drift y destino faltante.
- **Regresión runtime añadida:** los fixtures efímeros de CI consultan la fecha efectiva de `ReceiptResLedger` y `ShipmentResLedger` después de crear reservas mediante flujos nativos. El inspector exige que ambas coincidan con `scheduledDateTime`; no inserta ni modifica filas de ledger directamente.
- **Límite de aceptación:** el código y las aserciones están integrados en `main`, pero la nueva punta aún necesita ejecutar el workflow de plataforma y completar el smoke nativo. La selección histórica visual de `InventoryReport` sigue siendo una aceptación separada.

### MyCompany 6.2 — Guard de agregados actuales en InventoryReport

Archivo protegido: `vendor/mycompany/src/main/lsfusion/inventory/reporting/InventoryReport.lsf`.

- **Riesgo:** con `dt` informado, el stock físico y los movimientos son históricos, pero `expected`, `reserved` y `available` siguen consultando agregados actuales de `ResLedger`. Mostrarlos en el mismo corte atribuye al pasado compromisos que pueden haber cambiado después.
- **Cambio mínimo:** el patcher oculta esos tres valores en la grilla y el pivot cuando se selecciona una fecha. Las opciones de filtro Expected/Reserved/Available permanecen disponibles en la interfaz, pero sus expresiones devuelven `TRUE` en modo histórico para que no filtren por cifras actuales; al quitar `dt`, recuperan su comportamiento nativo.
- **Qué permanece:** `onHandA` sigue mostrando la existencia física al corte y los ledgers de movimiento/reserva conservan sus detalles filtrados por fecha.
- **Qué no resuelve:** no calcula `expected`, `reserved` o `available` históricos. Para eso hacen falta snapshots o datos comprobables del ciclo de vida de las reservas. No interpretar el filtro de fecha como una reconstrucción histórica completa.
- **Protección:** `apply_inventory_report_historical_aggregate_guard()` acepta sólo el archivo upstream intacto o el estado ya parcheado; falla ante mezcla, drift o anclas ausentes. Las pruebas cubren aplicación, idempotencia, estado parcial, drift y archivo faltante.
- **Aceptación pendiente:** la compilación y el smoke general no reemplazan la prueba visual específica del informe con reservas a ambos lados del corte.

Este backport está limitado al snapshot MyCompany 6.2 fijado en `platform/source-lock.json`. En una actualización upstream deben repetirse la comparación de fuente, el patcher, las pruebas unitarias, la compilación y las pruebas nativas.
