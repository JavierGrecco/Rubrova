# Ficha de integración — InventoryReport

**Identificador real:** `MODULE InventoryReport` · **Namespace:** `Inventory`  
**Fuente fijada:** MyCompany 6.2 · commit `d21ca6978717b98b6300d90267f9767db7414008` · licencia Apache-2.0.  
**Archivo:** `vendor/mycompany/src/main/lsfusion/inventory/reporting/InventoryReport.lsf`.  
**Blob upstream del snapshot:** `b0399f474b7790ed2d07d1724b9a2ddf0f7ebf40`.  
**Blob del archivo integrado en `main`:** `cc2090ff53de1dfd2c40f9f8b8f727f36b3b7cbd`.  
**Composición:** `RubrovaCustom → MyCompany → Inventory → InventoryReport`; incluido en el cierre de la aplicación.  
**Evidencia actual:** fuente revisada; UI histórica observada parcialmente en Linux en #827 y #842. En #842 la API confirmó `onHandA=10`, pero la grilla consultó `Depósito Done CI` en vez del depósito de la fixture `Depósito de prueba Rubrova`; la limpieza nativa pasó. El harness debe seleccionar explícitamente la ubicación devuelta por la fixture antes de aceptar el corte. La aceptación E2E y conciliación de filas `ResLedger` siguen pendientes.

## 0. Resumen de integración — lectura de 2 minutos

`InventoryReport` es el informe nativo de existencias y compromisos por producto/ubicación. Reutiliza dos autoridades distintas:

- `InvLedger`: movimientos físicos vigentes, entradas, salidas y existencia.
- `ResLedger`: cantidades esperadas, reservadas, planificadas y disponible.

No es propietario de esos ledgers, no registra una venta/recepción/ajuste y no calcula costo valorizado. Para valuación debe utilizarse `InventoryValuation`; para movimientos de costo, `CostLedgerReport`. El informe no expone una API propia.

| Pregunta | Respuesta |
|---|---|
| Módulo exacto | `InventoryReport` |
| Compositor | `Inventory` requiere `InventoryReport`, `InventoryValuation` y `CostLedgerReport` |
| Entrada de usuario | Navegación nativa `Inventario → Informes → Informe de inventario` |
| Lecturas principales | `onHand`, `onHandRec`, `onHandA`, `expected`, `reserved`, `available`, `InvLedger` y `ResLedger` |
| Datos que posee | Ningún ledger ni documento de movimiento; consulta los productores nativos |
| Corte físico | `onHandA(l,p,dt)`, calculado con movimientos activos y límite inclusivo `dateTime ≤ dt` |
| Corte de reservas | Filas actuales de `ResLedger` con `dateTime(rl) ≤ dt`; no es un historial versionado de reservas |
| API | No declarada en este módulo; la interacción es UI nativa |
| Decisión reuse-first | Reutilizar el informe nativo; no crear un saldo ni un ledger paralelo |
| Estado | Fuente revisada; UI parcial en Linux; aceptación histórica R2 pendiente |

## 1. Identidad, composición y dependencias

El módulo declara:

```lsfusion
MODULE InventoryReport;
REQUIRE InvLedger, ResLedger, ItemImage, ItemAttribute, LocationEmployee, BarCode;
NAMESPACE Inventory;
```

La cadena de composición revisada es:

```text
RubrovaCustom
  └─ MyCompany
       └─ Inventory
            ├─ InventoryReport
            ├─ InventoryValuation
            └─ CostLedgerReport
```

`MyCompany.lsf` requiere `Inventory`; `Inventory.lsf` incorpora los tres informes. `RubrovaCustom` requiere `MyCompany`, por lo que no se necesita agregar `InventoryReport` otra vez desde una extensión Rubrova.

### Dependencias directas

| Módulo | Motivo de uso |
|---|---|
| `InvLedger` | Existencia física, fechas y detalle de movimientos |
| `ResLedger` | Esperados, reservas, disponible y detalle de compromisos |
| `ItemImage` | Imagen del producto en el formulario |
| `ItemAttribute` | Atributos dinámicos y columnas del pivot |
| `LocationEmployee` | Acceso a ubicaciones y jerarquía autorizada |
| `BarCode` | Búsqueda por código de barras en el informe |

El archivo también aplica `@defineBarCodeSeek(inventoryReport, p, lp)` y `@defineItemAttributeForm(inventoryReport, p, lp)`. Son extensiones de la experiencia nativa; no constituyen un API externo.

## 2. Responsabilidad y autoridad de datos

El informe consulta las clases maestras `Location`, `Product` y `Category`, y muestra agregados calculados desde los ledgers. La autoridad de cada dato permanece fuera del informe:

| Dato | Autoridad | Qué hace InventoryReport |
|---|---|---|
| Existencia física | `InvLedger` y sus productores (`ReceiptInv`, `ShipmentInv`, `AdjustmentInv`, `ScrapInv`, fabricación, etc.) | Calcula y muestra existencia por producto/ubicación |
| Reserva positiva | `ResLedger` y productores de despacho/consumo | Muestra filas y agregado actual |
| Entrada esperada | `ResLedger`, por ejemplo `ReceiptRes` | Muestra filas y agregado actual |
| Disponible | Propiedad `available` de `ResLedger` | Presenta `onHand - planned` mientras no hay corte |
| Costo/valuación | `CostLedger` | No lo calcula ni reemplaza; remite a `InventoryValuation` |
| Producto, atributos y unidad | Maestros `Product` / `ItemAttribute` | Consulta nombres, UOM, código, referencia y atributos |

Un pedido pendiente no es stock físico. Una entrada esperada no es una recepción efectiva. Una reserva no es un despacho completado. El valor disponible no debe confundirse con existencia física.

## 3. Formularios, navegación y experiencia

El módulo declara el formulario `inventoryReport` y un objeto `dt = DATETIME PANEL NULL` con la propiedad `dateTime`. El encabezado también contiene el selector `singleLocation()`.

| Área | Contenido |
|---|---|
| Árbol `locations` | Jerarquía de ubicaciones; orden por nombre y filtro `accessChildGranted(lt)` |
| Árbol `categories` | Jerarquía de categorías; grupo `activeCategory` con `active(c)` por defecto |
| Grilla `lp = (l = Location, p = Product)` | Ubicación, producto, unidad, barcode, código, referencia, métricas y fechas |
| Detalle `il = InvLedger` | Clase, tipo, fecha, número, socio, origen/destino, saldo posterior y cantidad |
| Detalle `rl = ResLedger` | Clase, tipo, fecha, número, socio, ubicación y cantidad reservada |
| Pestaña de imagen | Imagen asociada al producto |
| Pivot `rlp` | Ubicación/producto, atributos, categorías jerárquicas y métricas de inventario |

El diseño ubica la grilla de productos junto a las pestañas `Inventory ledger`, `Reservation ledger` e imagen; el pivot aparece como una pestaña independiente. La pestaña Attributes la agrega el macro `defineItemAttributeForm`.

### Filtros de la grilla

- `On hand`: usa existencia actual o `onHandA` según el corte.
- `Received`: usa `dateReceived(l,p)`, que es la última recepción calculada actualmente; no recibe `dt`.
- `Expected`, `Reserved` y `Available`: usan los agregados actuales cuando no hay corte. El parche Rubrova los neutraliza durante el corte histórico para que no filtren por cifras actuales.

El objeto `il` tiene el filtro `Active` habilitado por defecto. Las columnas visibles de sus movimientos son de solo lectura. En las declaraciones de `p`, `il` y `rl` aparece `NEWSESSION EDIT`; la semántica de apertura/edición en nueva sesión debe probarse con permisos reales. No debe interpretarse como autorización para escribir directamente en las tablas del ledger ni sustituir la acción del documento productor.

## 4. Semántica de los cálculos

### 4.1 Existencia física

En el informe, sin fecha:

- Con `singleLocation()`, la grilla usa `onHandRec`, que agrega las ubicaciones descendientes.
- En modo de varias ubicaciones usa `onHand` por ubicación.

Con `dt` informado usa `onHandA(l,p,dt)`. En `InvLedger`, `onHandA` resta del total actual los movimientos activos posteriores a `dt`; sus expresiones excluyen los registros con `dateTime > dt`, por lo que incluye un movimiento exactamente en el instante de corte. `onHandB` emplea `>= dt` y tiene una frontera distinta, pero el informe usa `onHandA`.

Los ingresos físicos excluyen registros `notAccepted`; los egresos se descuentan desde la ubicación de origen. `onHandA` no es un snapshot separado: consulta los movimientos que hoy siguen activos. Una cancelación o modificación posterior del documento productor puede cambiar retrospectivamente el resultado calculado; no hay aquí una reconstrucción del estado que veía un operador en esa fecha.

### 4.2 Reservas, esperados y disponible

`ResLedger` usa el signo para separar conceptos:

- `reserved > 0`: cantidad reservada.
- `reserved < 0`: cantidad esperada; `expected` suma el valor absoluto.
- `reserved(Location, Product)`: agrega valores positivos.
- `planned`: suma reservas/esperados que no tienen `skipAvailable`.
- `available = onHand - planned`.

`expected`, `reserved` y `available` no reciben un parámetro de fecha. Son agregados actuales, aunque se consulten desde una fila del informe con `dt` histórico. Mostrar esos valores junto a una existencia pasada sería semánticamente incorrecto.

### 4.3 Detalle histórico de ResLedger

El snapshot upstream de MyCompany 6.2 contenía un error en el filtro del objeto `rl`: utilizaba `dateTime(il)`, es decir, la fecha del ledger físico seleccionado. La condición de este detalle debe referirse a `dateTime(rl)`. El archivo integrado contiene la condición corregida `dateTime(rl) <= dt OR NOT dt`.

También se corrigen los productores de reservas pendientes: `ReceiptResLedger` y `ShipmentResLedger` deben usar `scheduledDateTime`, no `executionDateTime`, que sólo se completa al marcar el documento como Done. Esta normalización hace que la fecha de la fila de reserva represente el horizonte previsto del compromiso.

El filtro por fecha no convierte a `ResLedger` en un event store. Muestra las filas que existen actualmente y cumplen la fecha; no reconstruye versiones anteriores de una reserva que fue cancelada, modificada o reemplazada después.

## 5. Guard Rubrova para el corte histórico

Rubrova mantiene dos correcciones acotadas en `scripts/platform/apply-rubrova-source-patches.py`: 

1. `apply_inventory_report_reservation_date_filter()` corrige la referencia temporal del detalle de `ResLedger`.
2. `apply_inventory_report_historical_aggregate_guard()` oculta `expected`, `reserved` y `available` en la grilla y el pivot cuando `dt` está informado, y convierte sus filtros en expresiones neutrales (`TRUE`) durante ese modo.

Los patchers fallan cerrados ante archivo ausente, estado parcial o drift del snapshot; las pruebas cubren aplicación, idempotencia y detección de cambios inesperados. El código upstream base no se debe actualizar sin repetir esa comparación.

**Límite:** el guard evita mezclar agregados de hoy con existencia de una fecha pasada; no calcula `expected`, `reserved` ni `available` históricos. No se debe presentar «disponible al corte» hasta disponer de snapshots o de una reconstrucción de eventos con semántica de cancelación y modificación.

## 6. Riesgos temporales adicionales

Además del guard de agregados, la fuente conserva propiedades sin dimensión temporal que deben tratarse expresamente:

- `dateReceived(l,p)` se calcula como última fecha de recepción vigente y `dateShipped(l,p)` como última fecha de salida vigente. Ninguna recibe `dt`; ambas permanecen declaradas en el informe al seleccionar un corte.
- El filtro de filas `Received` usa ese `dateReceived(l,p)` actual y no se neutraliza al establecer `dt`. Por tanto, puede filtrar una consulta histórica usando la última recepción actual, que podría ser posterior al corte.
- Los atributos de producto del pivot son los atributos disponibles actualmente; no se declara un historial temporal de atributos.

Son riesgos de fuente, no defectos de UI reproducidos todavía. Antes de ocultar o cambiar esas columnas se debe diseñar una prueba que cree/registre una recepción y una salida en fechas distintas, compruebe la semántica esperada y defina si la UI debe mostrar fechas «actuales» claramente diferenciadas o valores históricos.

## 7. Seguridad, permisos y alcance de integración

La composición utiliza `LocationEmployee` y aplica tres controles de ubicación observables en fuente: `accessChildGranted(lt)` en el árbol, `accessGranted(l)` en la grilla y `accessGranted(ll)` en el pivot. El modo de una o varias ubicaciones cambia la selección/agrupación, no la autoridad del ledger.

No hay declaración `@@api` en `InventoryReport`. No se debe automatizar su lectura/escritura inventando endpoints ni utilizar HTTP interno para modificar documentos. Para integraciones de reposición debe consultarse el contrato independiente `RubrovaReplenishmentExport`, de sólo lectura. Para cambios operativos, usar las pantallas y acciones nativas de recepción, despacho, ajuste o cancelación.

## 8. Informes relacionados y decisión reuse-first

| Necesidad | Módulo nativo | Decisión |
|---|---|---|
| Existencia física, reservas y compromisos | `InventoryReport` | Reutilizar; no crear un saldo paralelo |
| Cantidad valorizada, costo unitario, importe y último costo | `InventoryValuation` | Usar el informe nativo de `CostLedger`; no inferir costo desde `InvLedger` |
| Movimientos de costo firmados | `CostLedgerReport` | Usar el informe nativo de `CostLedger` |
| Exportación técnica de inventario/compromisos | `RubrovaReplenishmentExport` | Usar su contrato autenticado de sólo lectura; no tratar la pantalla como API |

`InventoryReport` y `InventoryValuation` resuelven preguntas diferentes. La existencia física, el compromiso/reserva, el disponible y el costo valorizado no son intercambiables.

## 9. Matriz de pruebas y evidencia

| ID | Escenario | Resultado requerido | Estado |
|---|---|---|---|
| IR-01 | Vista sin fecha, grilla y pivot | Agregados actuales; existencia física y datos de producto consistentes | Fuente revisada; runtime parcial |
| IR-02 | Corte histórico en grilla principal | Esperado/Reserved/Disponible ocultos; `onHandA` visible; `onHandRec` actual oculto | UI Linux observada en #827; nueva aserción estricta pendiente de CI #835 |
| IR-03 | Corte histórico en Pivot | Agregados actuales ocultos y medida `On hand` de fecha conservada | UI Linux observada en #827; nueva aserción estricta pendiente de CI #835 |
| IR-04 | Limpiar el corte | Restaurar agregados y filtros en grilla y pivot | Marcador UI pasó en Linux #827 |
| IR-05 | Reservas antes y después del corte | Incluir filas previas y excluir futuras por `dateTime(rl)`; conciliar documentos y cantidades | Pendiente; diseño REP-133 R2-H01/H02 |
| IR-06 | Cambio/cancelación posterior de documentos | Medir qué parte de la consulta se recalcula y qué historia no se conserva | Pendiente; el informe no es un snapshot versionado |
| IR-07 | Última recepción/salida y filtro Received | Determinar si los valores/filtrado son actuales o temporales y evitar mezcla silenciosa | Riesgo de fuente; prueba pendiente |
| IR-08 | Acceso a ubicación y jerarquía | Usuario autorizado ve sus ubicaciones; usuario sin acceso no obtiene filas por otra ruta | Pendiente de matriz de permisos runtime |
| IR-09 | Límite exacto del corte | Confirmar inclusión del movimiento con `dateTime = dt` | Semántica inclusiva inferida de la fuente; prueba runtime pendiente |

### Evidencia runtime disponible

En el workflow nativo #827, Linux x86_64 abrió `Inventory.inventoryReport`, eligió el preset nativo `Yesterday`, ocultó los tres agregados en `GRID(lp)` y en el Pivot y restauró las métricas al limpiar el corte. El log emitió `UI_INVENTORY_REPORT_HISTORICAL_CUT_UI_ACCEPTANCE=passed`; el encabezado de la grilla histórica mostró `Existencia`. La ejecución global fue cancelada después, durante el arranque del runtime de demostración posterior al smoke y a la copia de seguridad, por lo que no se declara aceptado el workflow completo. macOS ARM64 no llegó a esta pantalla en #827.

El smoke más reciente añade aserciones explícitas para comprobar `Existencia` y la ausencia del agregado `On hand (including nesting)` en el corte; esa revisión todavía requiere su propia ejecución CI. La prueba de filas de `ResLedger` a ambos lados de la fecha sigue pendiente.

## 10. Diseño de aceptación siguiente

Seguir el diseño R2-H01/H02/H03 de `docs/ENGINEERING_MASTER.md` (REP-133): documentos nativos de compra/venta y sus Receipt/Shipment derivados con fechas programadas anteriores y posteriores al corte, un ajuste físico temporal con fecha anterior y una limpieza que cancele explícitamente cada documento hijo y padre. La UI selecciona el corte; la API de fixture sólo prepara/lee los datos, nunca escribe ledgers directamente.

El resultado debe demostrar la existencia física y las filas de reserva que el informe presenta, pero **no** habilita a afirmar que el informe reconstruya reservas históricas canceladas ni que calcule disponibilidad histórica.

## 11. Lecturas siguientes obligatorias

- [InvLedger](InvLedger.md): existencia física, inclusividad temporal, aceptación y jerarquía.
- [ResLedger](ResLedger.md): signo, `skipAvailable`, `planned`, `available` y límites de reserva.
- [Inventario, reservas y costos](../MYCOMPANY_6_2_INVENTORY_LEDGER_MAP.md): ciclo completo de productores.
- [Mapa de reportes Retail](../MYCOMPANY_6_2_RETAIL_REPORTING_MAP.md): separación entre existencia, valuación y costo.
- `InventoryValuation.lsf` y `CostLedgerReport.lsf`: informes nativos de costo.
- [Manual técnico](../../ENGINEERING_MASTER.md): REP-130/131/132 y diseño R2 REP-133.

**Estado de aceptación:** pendiente. El informe nativo es la opción reuse-first; su corte visual tiene evidencia parcial en Linux, pero la conciliación de reservas históricas, el comportamiento temporal de las fechas de última recepción/salida, los permisos exhaustivos y la aceptación completa en macOS/Linux todavía no están cerrados.