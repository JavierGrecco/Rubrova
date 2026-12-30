# Ficha de integración — RubrovaRetailCashReconciliation

**Identificador real:** `MODULE RubrovaRetailCashReconciliation` · **Namespace:** `Retail`  
**Fuente:** [RubrovaRetailCashReconciliation.lsf](../../../extensions/lsfusion/RubrovaRetailCashReconciliation.lsf)  
**Dependencia:** `MyCompany` · **Consumidor:** `RubrovaPOSLocalization`  
**Autoridad del saldo:** MyCompany `Invoicing.Account` / `Payment.balance`  
**Evidencia histórica:** workflow #1420 (19/12/2026) terminó `success` sobre HEAD `9b62a99`, incluyendo prevalidación, Windows, compilación/empaquetado lsFusion 6.2 + GWT + MyCompany 6.2, diagnóstico POS Docker/Linux y smoke nativo Linux x86_64 sin Docker/egress. También se conserva la aceptación funcional específica del workflow #1279. **Cambio posterior en validación:** HEAD `9e3e568` agrega un gate no interactivo en `beforeClose(Session)`, la validación de cantidades completas y el control de empresa/moneda/POS/cuenta. Plataforma #1448: prevalidación compartida y Windows `success`; compilación/empaquetado en cola; smoke nativo pendiente. Mapa documental #846 y planificador #226 `success` sobre el mismo SHA. No declarar aceptado este gate hasta que cierre el smoke nativo del SHA exacto. El flujo verificó solicitud, revisión por un usuario distinto, confirmación sin efecto en el ledger, dos altas concurrentes desde sesiones autenticadas con un único borrador, transición a `STALE` tras un movimiento y persistencia del conteo/auditoría después de reiniciar servidor y PostgreSQL. También pasó el aislamiento del catálogo por empresa. Siguen pendientes el gobierno de las membresías `UserRole`, el RBAC general de mínimo privilegio, pruebas específicas de revocación y persistencia de cambios de alcance, y la validación runtime de los consumidores de crédito/mayorista/consignación.

## Alcance de esta iteración

Registra un conteo físico de control durante un turno POS abierto. No es aún el arqueo de apertura/cierre y no modifica el ledger.

- Denominaciones configurables por **empresa y moneda**, con clave, código, nombre, valor facial, versión, orden y estado. El catálogo queda filtrado por empresa; las escrituras requieren que el usuario actual sea propietario de esa empresa y pasan por restricciones server-side, no sólo por filtros de formulario.
- Una misma empresa/moneda/código admite una sola versión habilitada y no repite el número de versión. Cuando una denominación ya fue usada en un conteo, sus campos históricos (moneda, código, nombre, valor, versión y orden) no se pueden alterar: se deshabilita la versión y se crea otra. La eliminación está bloqueada.
- Los cambios de alta, actualización y deshabilitación generan `CASH_DENOMINATION_CONFIG_CHANGED` mediante `RubrovaAuditTrail` dentro de la transacción de escritura. Las líneas de conteo siguen conservando sus snapshots de clave/código/nombre/valor/versión/orden.
- **Datos legacy:** denominaciones creadas antes de incorporar empresa quedan con empresa nula, no aparecen en el catálogo de ningún comercio y no se asignan automáticamente. Requieren una migración revisada por negocio o recreación explícita por el propietario; esto evita adjudicar un catálogo global anterior al comercio incorrecto.
- Al iniciar el conteo se copia el saldo actual de MyCompany y cada denominación a una cabecera y sus líneas.
- Las cantidades son enteras y no negativas; el sistema calcula total y diferencia. La revisión se ejecuta con una acción nativa que registra en la cabecera el usuario autenticado y la hora; la columna Revisado queda como indicador de sólo lectura.
- Una diferencia distinta de cero requiere motivo.
- La confirmación vuelve a leer el saldo en una transacción nueva. Si cambió, conserva el intento como `STALE`; si coincide, confirma con usuario y hora mediante `APPLY SERIALIZABLE`.
- La creación vuelve a consultar los borradores dentro de `NEWSESSION` y aplica `APPLY SERIALIZABLE` antes de guardar. El siguiente conteo se enlaza al anterior no anulado. En #1279, dos sesiones autenticadas de cajero sobre el mismo POS/turno dispararon acciones casi simultáneas y el servidor dejó un único borrador con tres líneas. Este escenario de carrera está aceptado en el smoke; no equivale a una prueba de carga/estrés multi-instancia.
- No crea `IncomingPayment`, `OutgoingPayment`, `Payment` ni ajustes contables.

- **Completitud obligatoria:** una línea con cantidad `NULL` significa que la denominación todavía no se contó; una cantidad explícita `0` sí es válida. La acción de revisión y la confirmación bloquean cualquier conteo con cantidades sin cargar, y las restricciones del servidor también impiden escribir directamente `reviewed=true` o `status=CONFIRMED` mientras falte alguna cantidad. El alta ya exige al menos una denominación activa para empresa/moneda.
- **Gate previo al cierre (en validación):** `beforeClose(Session)` no abre formularios ni intenta crear un conteo dentro del hook. Comprueba el último conteo existente y bloquea el cierre si hay borrador, falta conteo, está incompleto/no confirmado, cambió la empresa, moneda, cuenta/POS o cambió el saldo después de confirmar. El control no crea pagos ni movimientos compensatorios.

## Aislamiento del catálogo de denominaciones — implementado y validado en #1279, 16 de diciembre de 2026

El catálogo se transformó de una lista global por moneda a una configuración propiedad de empresa:

- `rubrovaCashDenominationCompany` guarda la empresa titular. El cálculo de denominaciones disponibles y el snapshot de cada conteo reciben la empresa de su POS, además de la moneda. Una segunda empresa con ARS no hereda las denominaciones de la primera.
- El formulario muestra el catálogo de la empresa accesible, pero la protección importante está en las restricciones de escritura del servidor: sólo el propietario con alcance a esa empresa puede crear, editar o deshabilitar. El rol técnico `admin` no se usa como bypass.
- Se bloquean transferencia de una denominación a otra empresa, duplicación de versión dentro de empresa/moneda/código, dos versiones activas simultáneas y modificación de propiedades que ya estén referenciadas por conteos históricos. No se elimina el registro.
- La auditoría `CASH_DENOMINATION_CONFIG_CHANGED` conserva la operación de configuración en el mismo ciclo transaccional.
- La fixture CI ya no crea denominaciones en el `loadDefaultData()` técnico. El smoke autentica al propietario de CI, crea las tres denominaciones sintéticas y comprueba que la empresa de prueba recibe tres y la segunda empresa recibe cero con la misma moneda. La demo local hace lo mismo al iniciar la sesión del propietario de esa base aislada.

**Migración:** los registros previos sin empresa quedan deliberadamente fuera del selector. No hay una migración automática que reparta un catálogo global a varios comercios. Antes de habilitar comercios existentes debe decidirse quién es su dueño y crear o migrar sus versiones explícitamente.

**Estado de prueba — aceptación de aislamiento:** las fallas #1235–#1247 son antecedentes históricos de aserciones estáticas y firma de auditoría. El workflow [#1279 / `49685303647`](https://github.com/JavierGrecco/Rubrova/actions/runs/49685303647), HEAD `337c5f4`, terminó en `success` con compilación y smoke nativo Linux. El log emitió `UI_CASH_DENOMINATION_COMPANY_SCOPE_VERIFIED=true`: el propietario vio tres denominaciones de la empresa principal y cero de la segunda empresa para la misma moneda. También se verificó el inicio de la aplicación y la persistencia del resto del flujo tras reinicio. La aceptación no cubre todavía una prueba específica de alta/edición/deshabilitación de denominaciones con lectura posterior del evento `CASH_DENOMINATION_CONFIG_CHANGED`.
## Incidencia al inicializar el evento de auditoría de denominaciones — 12 de diciembre de 2026

La primera validación de runtime del catálogo aislado llegó a compilar y empaquetar el servidor, pero el smoke nativo #1240 (`48930748707`) falló al inicializar `RubrovaRetailCashReconciliation` en `RubrovaRetailCashReconciliation:170:6`. El parser informó que no encontraba una llamada compatible de `Rubrova.rubrovaAppendAuditEvent`: la composición del snapshot anterior/posterior mediante `CONCAT ' '` no resolvía el helper con su firma de 20 argumentos.

**Diagnóstico refinado:** la versión inicial usó `CONCAT`; el intento siguiente cambió a concatenación `+` con conversiones explícitas, pero el smoke #1245 mostró que el resolver seguía interpretando sólo 12 argumentos. La causa más probable es que los parámetros 12 y 13 del helper son `TEXT`, mientras que la expresión de concatenación produce un valor de cadena y no encaja en esos dos parámetros.

**Corrección actual:** el detalle anterior/nuevo se guarda en `summary` (ISTRING[300]) con código, valor facial, versión y estado habilitado/deshabilitado. Los dos parámetros `TEXT` (`beforeSnapshot`, `afterSnapshot`) se pasan como `NULL`, y el resto de los argumentos conserva el orden de la firma completa de 20 parámetros. Es preferible un evento válido con descripción explícita a mantener una llamada incompatible que impide iniciar toda la instancia. La prueba estática exige el resumen con ambos estados y los dos `NULL` antes de empresa/alcance.

**Evidencia posterior:** #1240 y #1245 compilaron/empaquetaron, pero el arranque nativo falló con la firma de auditoría. La llamada se corrigió llevando el detalle anterior/nuevo a `summary` y dejando `beforeSnapshot`/`afterSnapshot` en `NULL`. El build y arranque que culminaron en #1279 confirman que la extensión carga. La persistencia específica del evento `CASH_DENOMINATION_CONFIG_CHANGED` para alta, actualización y deshabilitación aún debe probarse mediante un escenario dedicado; no inferirla sólo porque el módulo inició.
## Estado de aceptación — workflow nativo #1279

El workflow [#1279 / `49685303647`](https://github.com/JavierGrecco/Rubrova/actions/runs/49685303647), probado sobre `337c5f4`, terminó `success`. Aceptó compilación, arranque del servidor nativo, interacción UI, alta del conteo, revisión por un gerente distinto del operador, motivo de diferencia, confirmación sin efecto contable, carrera de dos altas autenticadas que dejó un solo borrador, movimiento concurrente que produjo `STALE`, auditoría del estado obsoleto y lectura consistente después de reiniciar servidor y PostgreSQL.

La misma ejecución verificó la matriz de roles de conteo, el alcance positivo/negativo por empresa/sucursal/POS/turno y el catálogo de denominaciones aislado por empresa. El saldo contable permaneció sin efecto por confirmar el conteo; el movimiento real que cambió caja fue conciliado y dejó el saldo en ARS 199 antes de las operaciones posteriores del smoke. Después del ciclo completo de venta/devolución/transferencia, la lectura tras reinicio conservó saldo de caja/ledger ARS 3.199, dos gastos pagados por ARS 301 (RCE/000001 por ARS 300 y el movimiento STALE por ARS 1) y `staleAuditEventCount=1`.

**No significa RBAC general listo:** siguen pendientes gobierno de membresías `UserRole`, matriz de mínimo privilegio para navegación/acciones/propiedades/datos, revocación del último alcance y auditoría/persistencia específica de los cambios de asignación. La auditoría de configuración de denominaciones `CASH_DENOMINATION_CONFIG_CHANGED` también requiere una prueba CRUD dedicada. No abrir un conteo ni mostrar un formulario interactivo desde `beforeClose(Session)`, porque el cierre corre dentro de `NEWSESSION`. La rama actual incorpora únicamente un guard no interactivo que valida un conteo previamente confirmado y detiene el cierre con `breakSession()` cuando la evidencia es insuficiente; su aceptación runtime sobre el HEAD actual sigue pendiente.

## Diseño de pruebas RCC

| ID | Prueba | Resultado exigido |
|---|---|---|
| RCC-01 | Conteo con diferencia conocida | Snapshot, total, diferencia, motivo, usuario y hora se conservan; Payment no cambia |
| RCC-02 | Movimiento de caja después del snapshot | El conteo queda STALE y no se confirma |
| RCC-03 | Nueva versión de denominación | El conteo anterior conserva su valor facial/versionado |
| RCC-04 | Total contado igual al ledger | Puede confirmarse sin motivo |
| RCC-05 | Diferencia sin motivo | La confirmación se rechaza y el borrador sigue editable |
| RCC-06 | Anular y crear recuento | Se conserva CANCELLED y se enlaza el conteo nuevo |
| RCC-07 | Dos operadores y un movimiento simultáneo | No se confirma contra un saldo obsoleto; serialización verificada |
| RCC-08 | Denominaciones incompletas | `NULL` bloquea revisión/confirmación; cero explícito es válido; escritura directa `reviewed=true` rechazada |
| RCC-09 | Cierre POS | `beforeClose(Session)` exige último conteo completo, confirmado, misma caja/cuenta y saldo vigente; no altera el ledger |

La configuración inicial de denominaciones es manual. La función no reemplaza un cierre de caja, no aprueba diferencias ni crea movimientos compensatorios.

## Incidencia de persistencia del alta POS — 9 de diciembre de 2026

El workflow [#1069](https://github.com/JavierGrecco/Rubrova/actions/runs/48335604508) reprodujo en Linux nativo y Docker el mismo fallo: tras pulsar `Nuevo conteo físico`, el API devolvió `countFound=0`, aunque el turno seguía abierto y la caja mantenía el saldo contable de ARS 200. Los dos logs registran inicio y fin de `rubrovaNewCashControlCount(p)` sin excepción. El job Docker es no bloqueante y su conclusión `success` no representa aceptación: su paso funcional también terminó en error.

La corrección agrupa la creación del encabezado `RubrovaCashCount`, la asignación de tipo, el snapshot de todas las denominaciones y `APPLY SERIALIZABLE` dentro del mismo bloque `NEW` de la operación. La transacción sigue dentro de `NEWSESSION` y vuelve a verificar que no haya otro borrador antes de crear.

El fixture temporal incorpora contadores globales y por POS/turno, cantidad de denominaciones activas, cuenta/moneda y números de sesión. El smoke verifica que el turno visible corresponda al de la fixture antes del click y exige un encabezado y tres líneas después. Esto permite detectar si el documento se creó fuera del turno esperado en lugar de reducir el fallo a un simple `countFound=0`.

**Pendiente:** build lsFusion 6.2, confirmación de alta en nativo y Docker, carga de denominaciones, conciliación ARS 190 vs snapshot ARS 200, confirmación con motivo, persistencia tras reinicio y prueba negativa de saldo cambiado. El conteo no debe crear ni alterar pagos, recibos ni el ledger.

## Incidencia de fixture global no aislada — 9 de diciembre de 2026

El workflow [#1070](https://github.com/JavierGrecco/Rubrova/actions/runs/48340096904) mostró antes del click un registro global de conteo y una línea (`allCashCountCount=1`, `allCashCountLineCount=1`), pero sin estado `DRAFT`, sin POS, sin sesión y sin correspondencia con la caja CI. La caja que se estaba probando sí tenía el turno correcto abierto, la cuenta/moneda válida, tres denominaciones y cero conteos asociados.

El smoke falló en la precondición global y **no pulsó** `Nuevo conteo físico`. No se encontró en el log una llamada previa a esa acción; el origen del registro sin vínculos no está demostrado y debe seguir investigándose. No se elimina ni se modifica.

La fixture selecciona ahora un conteo por **sesión y POS**. La aceptación captura el total global preexistente y exige deltas exactos tras la acción: +1 encabezado, +1 borrador y +3 líneas; en paralelo exige un registro asociado al POS/turno correcto. Así no confunde basura/legado ajeno con el conteo que debe crear el cajero, ni oculta el crecimiento inesperado de datos globales.

**Pendiente:** nuevo runtime nativo y Docker, confirmar el click real, encabezado/estado/vínculos, tres líneas, ARS 190 contado frente a ARS 200 del ledger, confirmación con motivo, persistencia tras reinicio y ausencia de efectos contables.

## APPLY cancelado o no aplicado — 9 de diciembre de 2026

El workflow [#1071](https://github.com/JavierGrecco/Rubrova/actions/runs/48359564967) superó la precondición de CI y pulsó la acción. El servidor registró inicio y fin de `rubrovaNewCashControlCount(p)`, pero inmediatamente después el API seguía viendo sólo el baseline global anterior, cero conteos para POS/sesión y cero líneas nuevas. El mismo resultado ocurrió en Linux nativo y Docker. La tarea Docker es no bloqueante y su `success` no se interpreta como aceptación.

No se registró una excepción ni un mensaje de validación asociado al evento. Los SQLTimeout/SQLConflict observados en el mismo runtime pertenecen a otras operaciones/instantes; no se atribuye causalidad sin más evidencia. Una hipótesis plausible es que el `APPLY SERIALIZABLE` anterior, ubicado dentro del bloque `NEW c`, se cancele sin que la acción exponga `canceled()`.

La nueva estructura conserva `NEWSESSION` y todos los campos/snapshots, pero cierra el bloque `NEW c` antes del único `APPLY SERIALIZABLE`; después verifica `canceled()` y termina la acción si el APPLY fue cancelado; no agrega un `MESSAGE` redundante, porque la interacción conserva el aviso propio del APPLY. El smoke captura el estado de la UI como `UI_CASH_COUNT_CREATE_FAILED` cuando no se ve el documento.

**Pendiente:** comprobar un encabezado + tres líneas persistidos, asociación a POS/turno, estado DRAFT, snapshot ARS 200, contado ARS 190/diferencia -ARS 10, revisión/motivo/confirmación, persistencia tras reinicio y ausencia de efectos sobre Payment/ledger.

## Carrera de observación del alta POS — workflow #1074, 9 de diciembre de 2026

El run [#1074](https://github.com/JavierGrecco/Rubrova/actions/runs/48364041554), SHA `4f5d9fa8fc6870a2a11261d586762ab476305d96`, permitió identificar por qué el test veía el baseline inmediatamente después del clic. En el log nativo Linux, `rubrovaNewCashControlCount(p)` comenzó a las 17:57:39.235 UTC; el smoke consultó el endpoint de estado y leyó `countFound=0` a las 17:57:39.439; el evento terminó a las 17:57:39.546. La lectura se adelantó al final de la acción del servidor.

El clic de Playwright usa `no_wait_after=True`; no constituye confirmación de que el evento remoto haya terminado ni de que el `APPLY` haya hecho commit. En consecuencia, #1074 **no demuestra** que el `APPLY` se cancelara ni que el alta haya fallado definitivamente. La hipótesis de cancelación de #1071/#1073 queda sin confirmar.

El smoke ahora espera de forma condicionada: vuelve a consultar el API de sólo lectura cada 250 ms, hasta 10 segundos, y sólo avanza al observar un encabezado DRAFT. No relaja los controles de tres líneas, snapshot ARS 200, deltas globales exactos, vínculos de sesión/POS ni saldo contable. El timeout conserva el payload final y continúa siendo un fallo.

**Pendiente:** repetir build y runtime. Sólo aceptar el alta cuando el encabezado y las tres líneas se vean, el conteo pueda editarse/revisarse/confirmarse con diferencia -ARS 10 sin alterar Payment/ledger, y el documento sobreviva al reinicio. El diagnóstico Docker no sustituye la aceptación nativa.


## Alta creada; agregados globales desactualizados — workflow #1075, 9 de diciembre de 2026

El workflow [#1075](https://github.com/JavierGrecco/Rubrova/actions/runs/48371813552), SHA `19b1a29421439f2310d21083e102015a59c2de75`, validó el polling de la acción. En Linux nativo y Docker, la consulta observó `countFound=1`, `status=DRAFT`, `lineCount=3`, `ledgerSnapshot=200`, y un conteo asociado a la caja POS y a `SM/000001`. El saldo contable siguió en ARS 200. Por tanto, la creación de la cabecera y las tres líneas quedó demostrada en ese escenario.

La ejecución todavía falló porque dos agregados de la fixture no reflejaron el incremento: el total global de cabeceras se mantuvo en 1 y el total global de líneas en 1, aunque el filtro por POS/sesión devolvió 1, el total de borradores pasó a 1 y el conteo seleccionado devolvió tres líneas. Los valores globales iniciales eran 1 cabecera y 1 línea. Se conserva el chequeo exacto; no se acepta ni se oculta el desfase.

El `countedTotal=0` y la diferencia -ARS 200 de esa lectura son anteriores a la carga de cantidades de prueba (ARS 100 + 50 + 2×20 = ARS 190), que se realiza en la siguiente etapa del smoke y todavía no llegó a ejecutarse.

La hipótesis es que los agregados globales que dependen sólo de la pertenencia a una clase no se invalidaron tras `NEW`. La fixture ahora agrega dependencias explícitas del timestamp obligatorio de la cabecera y del vínculo obligatorio de la línea para que el motor pueda invalidarlos al persistir esos campos.

**Pendiente:** nueva prevalidación/build/runtime; demostrar deltas globales +1/+1/+3; cargar y conciliar ARS 190 frente a snapshot ARS 200; probar revisión, motivo, confirmación sin movimientos en Payment/ledger y persistencia tras reinicio. La modificación es de instrumentación de CI, no de la lógica del arqueo.


## Columnas editables de revisión y motivo — workflow #1076, 9 de diciembre de 2026

El workflow #1076 (https://github.com/JavierGrecco/Rubrova/actions/runs/48378263326), SHA e9f708b2054fb0d05f52e33953bb5cd8b28d05bf, pasó prevalidación, Windows, compilación y diagnóstico Docker/Linux. El smoke nativo Linux llegó a la pantalla de conteos y comprobó:

- Un encabezado DRAFT, tres líneas vinculadas a POS y turno, y deltas globales exactos de una cabecera y tres líneas.
- Snapshot y saldo contable de ARS 200; cantidades de denominaciones por ARS 190; diferencia -ARS 10.
- La confirmación sin revisión presenta el mensaje nativo y deja el documento en DRAFT, reviewed=0, con ambos saldos en ARS 200.

El fallo posterior estaba en el inspector: intentaba resolver rubrovaCashCountReviewed(rcc) mediante PROPERTY(...), aunque la fuente declara las propiedades dentro de PROPERTIES(rcc) y la interfaz las muestra como columnas de GRID(rcc). La captura muestra una casilla en la columna de revisión, no un editor independiente. Por eso el resultado no indica un fallo de la regla de revisión ni una alteración del ledger.

Se acorta el encabezado a Revisado y se ajusta el inspector para resolver las celdas por el texto del encabezado, interactuar con el checkbox/celda y abrir el editor nativo de la columna de motivo. Cada edición espera una lectura posterior del API de sólo lectura; la fixture no asigna reviewed ni reason.

**Pendiente de aceptación:** comprobar desde UI la persistencia de reviewed=1; confirmar que la segunda confirmación sin motivo se rechaza; ingresar y persistir el motivo; confirmar CONFIRMED con total ARS 190/diferencia -ARS 10 y saldo/snapshot/ledger ARS 200; reiniciar el servidor/PostgreSQL y releer los mismos valores. El diagnóstico Docker no sustituye el smoke nativo Linux.


## Renderer de GRID(rcc): diagnóstico de encabezados — workflow #1077

El workflow #1077 (https://github.com/JavierGrecco/Rubrova/actions/runs/48383737297), SHA 7d1f7eb8af9da5f041e25f69366741483e79899a, compiló y empaquetó correctamente; Docker/Linux pasó. En el smoke nativo Linux, la UI creó el conteo DRAFT con tres líneas, mostró efectivo contado ARS 190, saldo inicial ARS 200 y diferencia -ARS 10. La confirmación sin revisión se rechazó y la lectura posterior conservó DRAFT y reviewed=0.

La prueba falló antes de editar la revisión porque lsFusion 6.2 deja vacías las celdas DOM \`data-grid-column-row-pref-cell\`; las etiquetas se renderizan fuera de esos nodos aunque sean visibles en pantalla. No se alcanzó a probar el clic sobre la casilla ni el motivo.

La próxima iteración resuelve la octava y novena celdas por el orden del formulario LSF (\`rubrovaCashCountReviewed\`, \`rubrovaCashCountReason\`) y valida el checkbox en la primera. El test estático protege la correspondencia entre la declaración de propiedades y la posición visual. No se modifica el mecanismo de confirmación ni se escriben campos desde la fixture.

**Pendiente:** revisar desde UI, rechazar confirmación sin motivo, ingresar motivo, confirmar y comprobar persistencia tras reinicio con ledger/saldo intactos.


## Renderer de GRID(rcc): correspondencia de celdas de datos — workflow #1078

En el workflow #1078 (https://github.com/JavierGrecco/Rubrova/actions/runs/48387450129), la compilación y el diagnóstico Docker/Linux finalizaron correctamente. El smoke nativo Linux creó desde la UI un conteo DRAFT con tres denominaciones; la lectura de sólo lectura mostró total contado ARS 190, snapshot y ledger ARS 200 y diferencia -ARS 10. También se comprobó que confirmar sin revisión queda bloqueado y conserva el documento DRAFT, reviewed=0 y los saldos ARS 200.

El error siguiente era del inspector, no de la lógica del conteo. En el renderer lsFusion 6.2, la fila de encabezado contiene 18 celdas TD porque intercala las nueve celdas de propiedad con nueve celdas auxiliares. La fila de datos contiene sólo nueve celdas, una por propiedad y con `colspan=2`. No existe una correspondencia de índice DOM entre ambas filas.

La corrección usa el orden explícito de las nueve propiedades del formulario: comprueba nueve celdas de encabezado de propiedad, exige nueve celdas en la fila de datos y resuelve la celda editable mediante el índice de propiedad. Se elimina el índice DOM del encabezado y se agrega una regresión estática para proteger esta estructura.

**Pendiente:** volver a ejecutar el smoke nativo Linux y probar el checkbox desde UI con persistencia `reviewed=1`; rechazo por falta de motivo; edición y persistencia del motivo; confirmación `CONFIRMED`; y lectura posterior al reinicio con ARS 190 contados, diferencia -ARS 10 y ledger/saldo ARS 200. No aceptar el flujo hasta completar esas verificaciones.


## Edición de la columna booleana Revisado — workflow #1079

El smoke nativo Linux del workflow #1079 (SHA febc4a3c7e4be9d7fc43ba205ef752945bad81d7) pasó creación, conciliación de denominaciones y rechazo de la confirmación sin revisión. Llegó a localizar la celda octava de `GRID(rcc)`, cuyo checkbox estaba visible y habilitado, pero el uso de Playwright `check()` no cambió el estado.

La causa es la interacción de lsFusion 6.2: el valor predeterminado de `changeBooleanOnSingleClick` es falso, por lo que un clic simple puede no iniciar el cambio de una propiedad lógica. Se configura `changeOnSingleClick = TRUE` exclusivamente en `rubrovaCashCountReviewed(rcc)` dentro del diseño POS. El smoke deja de usar la expectativa instantánea de Playwright `check()`: realiza un clic sobre la celda y exige luego `reviewed=1` desde el endpoint de lectura; además verifica que el checkbox se pinte marcado.

**Pendiente:** build de este diseño y smoke nativo que pruebe revisión, exigencia de motivo, motivo persistido, confirmación y persistencia tras reinicio.


## Incidencia de persistencia del checkbox Revisado y cambio a acción de dominio — workflow #1080

El workflow [#1080](https://github.com/JavierGrecco/Rubrova/actions/runs/48445057150), SHA `d639f673930bb6951950ad6b947e306c36594498`, compiló correctamente. El smoke nativo creó el conteo DRAFT con tres líneas, total ARS 190, snapshot/ledger ARS 200 y diferencia -ARS 10; también comprobó el rechazo de confirmación sin revisión.

La captura final mostró el checkbox marcado visualmente, pero `rubrovaTestCashCountStateApi` leyó `reviewed=0` para el mismo conteo asociado al POS y turno de CI. La prueba no acepta un cambio optimista del navegador como persistencia de dominio. El parámetro `changeOnSingleClick` tampoco resolvió el problema.

La siguiente iteración elimina la edición directa de la columna. `rubrovaCashCountReviewed` queda READONLY y se añade `rubrovaMarkCashControlCountReviewed(c)`, una acción `NEWSESSION` con guardas de DRAFT/turno abierto, que escribe el booleano, fecha y usuario actual y aplica `APPLY SERIALIZABLE`. El smoke invoca la acción desde el control nativo de lsFusion y lee después el estado por el endpoint de sólo lectura. La ficha histórica conserva la fecha y el nombre de quien revisó.

**Límite:** registrar identidad/hora no equivale a aprobación gerencial ni a separación de funciones. La matriz de RBAC comercial, denegaciones por rol y doble control siguen pendientes.

**Pendiente de aceptación:** reviewed=1, hora/usuario persistidos, rechazo sin motivo, motivo persistido, CONFIRMED, y persistencia de estado, identidad, fecha, importes y ledger ARS 200 tras reinicio.
## Identidad histórica del revisor — workflow #1083

El workflow [#1083](https://github.com/JavierGrecco/Rubrova/actions/runs/48448109161), SHA `5e312ba5c6aca961aef5638cc878039470559f2c`, compiló el módulo y llegó a ejecutar el conteo nativo. El smoke creó el borrador, concilió las tres denominaciones (ARS 190), el snapshot/ledger (ARS 200), rechazó confirmar sin revisión y luego persistió `reviewed=1`, fecha y usuario. La prueba se detuvo porque `reviewedByName` no llegó en el JSON.

**Causa confirmada:** el nombre del usuario depende de `name(User)`, que puede estar vacío para cuentas de acceso sin nombre de contacto. MyCompany `Authentication.lsf` define `currentUserLogin()` y Rubrova ya usa el patrón `IF name(currentUser()) THEN name(currentUser()) ELSE currentUserLogin()` al capturar el cajero del ticket.

**Corrección en rama `fix/cash-count-reviewer-identity`:** guardar una instantánea del nombre del revisor al marcar el conteo. Se prefiere el nombre personal y se usa el login sólo cuando falta. La vista histórica usa esa instantánea, con `name(User)` como compatibilidad para registros previos. La regresión estática protege el fallback.

**Estado:** corrección preparada; falta ejecutar prevalidación, compilación y smoke nativo Linux. La aceptación funcional completa sigue pendiente: nombre del revisor no vacío, revisión reflejada en UI, rechazo por falta de motivo, motivo persistido, confirmación `CONFIRMED` y persistencia tras reinicio con el ledger en ARS 200.
## El motivo de la diferencia quedaba visible pero no se confirmaba — workflow #1084

El workflow [#1084](https://github.com/JavierGrecco/Rubrova/actions/runs/48450228568) validó la instantánea de identidad del revisor: el endpoint devolvió `reviewed=1`, `reviewedAtFound=1`, `reviewedByFound=1` y `reviewedByName="admin"`; la grilla mostró la casilla marcada. También bloqueó confirmar sin motivo.

El smoke escribió `Diferencia de prueba CI` y la captura la mostró en la celda, pero la lectura independiente siguió devolviendo `reason` vacío. En ese punto todavía no estaba probado si el editor había cerrado ni si el servidor había recibido un valor persistible. La fuente de lsFusion 6.2 muestra un handler para Enter y para pérdida de foco, pero eso por sí solo no demuestra que la interacción concreta del smoke haya completado el ciclo.

**Estado tras #1084:** la identidad del revisor quedó verificada; persistencia del motivo, confirmación y reinicio seguían pendientes. No atribuir el fallo a Tab sin una observación del cierre real del editor.

## El intento con Enter tampoco cerró el ciclo de edición — workflow #1085

El workflow [#1085](https://github.com/JavierGrecco/Rubrova/actions/runs/48454359499), SHA `fb5775e5f6f4352576e8f45a86d2b8dfbf67e113`, pasó prevalidación, Windows y compilación lsFusion/MyCompany. El diagnóstico Docker/Linux también pasó. El smoke nativo Linux volvió a demostrar creación del borrador, tres denominaciones, total contado ARS 190, snapshot/ledger ARS 200, diferencia -ARS 10, identidad `admin` y rechazo de confirmación sin motivo.

Al escribir `Diferencia de prueba CI`, el endpoint de lectura siguió devolviendo `reason=null` durante 32 consultas. El log nativo registra el evento remoto `rubrovaCashCountReason(rcc)` iniciado y finalizado, pero el resultado de dominio no refleja el motivo. La captura final conserva el texto en la celda; por tanto, ni el texto visible ni la recepción del evento bastan para declarar guardado. El smoke no alcanzó confirmación `CONFIRMED` ni reinicio.

**Corrección siguiente en `fix/cash-count-reviewer-identity`:** reemplazar la suposición de que Enter confirma por una secuencia de teclado real y una salida explícita de `GRID(rcc)` hacia la pestaña nativa `Denominaciones del conteo seleccionado`. El smoke exige que desaparezca el estado `is-editing`, vuelve a la pestaña de conteos, comprueba el texto renderizado y sólo después consulta el API de lectura. No se modifica la fixture para escribir el motivo.

**Estado:** la corrección del harness está preparada, aún sin ejecución CI. Sigue prohibido aceptar o fusionar el flujo hasta demostrar motivo persistido, confirmación `CONFIRMED`, total ARS 190, diferencia -ARS 10, ledger/saldo ARS 200 y lectura idéntica después de reiniciar servidor y PostgreSQL.


## El blur cerró el editor, pero el selector de grilla quedó ambiguo — workflow #1090

El workflow [#1090](https://github.com/JavierGrecco/Rubrova/actions/runs/48457447910), SHA `8ea53c6317f3b5ab16c46f4dccd729138650fc3f`, pasó prevalidación, validación Windows, compilación lsFusion/MyCompany y diagnóstico Docker/Linux. El smoke nativo volvió a demostrar la creación del conteo, la revisión persistida con usuario `admin`, el bloqueo de confirmar sin motivo y la preservación del ledger.

La nueva secuencia produjo evidencia concreta de salida del editor: `editorStillEditing=false` y el foco quedó fuera del grid. Al regresar a Conteos físicos, la captura mostró `Diferencia de prueba CI` en la celda. Sin embargo, el inspector falló antes de consultar el endpoint porque `reason_grid.wait_for()` usaba un locator global que coincidía con dos nodos `GRID(rcc)` conservados por paneles anidados. Por eso #1090 **no demuestra todavía** que el motivo haya sido persistido en el servidor: el API no llegó a consultarse después del blur.

**Corrección siguiente:** esperar y seleccionar la celda de datos visible que contiene el motivo exacto, evitando esperar sobre un locator global ambiguo. La lectura server-side sigue siendo la prueba final del guardado.

**Estado:** selector ajustado en la rama del PR #21; pendiente repetir el smoke nativo y verificar motivo, `CONFIRMED`, ledger/saldo y reinicio.


## El motivo se veía tras el blur pero no llegaba al estado de dominio — workflow #1092

El workflow [#1092](https://github.com/JavierGrecco/Rubrova/actions/runs/48460331324), SHA `d408e89768059570081cfbcb7b0543954a277000`, pasó prevalidación, Windows, compilación/empaquetado y diagnóstico Docker/Linux. El smoke nativo volvió a demostrar revisión persistida por `admin`, el rechazo al confirmar sin motivo, total ARS 190, diferencia -ARS 10 y saldo/ledger ARS 200.

La nueva secuencia sí cerró el editor inline (`editorStillEditing=false`) y encontró el texto exacto `Diferencia de prueba CI` renderizado en la celda después de volver a la pestaña. Sin embargo, 32 lecturas posteriores del endpoint de estado devolvieron `reason=null`. El log del servidor mostró consultas `getAsyncValues` mientras se escribían prefijos de texto y un evento remoto `rubrovaCashCountReason(rcc)`, pero no una actualización de la propiedad en el estado persistido. La captura y el cierre visual del editor no prueban persistencia.

**Conclusión técnica:** no seguir afinando teclas o blur en esta celda. Para documentar la diferencia, el POS ahora ofrece una acción nativa `rubrovaSetCashControlCountReason(rcc)` con `INPUT motivo = ISTRING[300]`. La acción valida DRAFT, turno abierto, revisión y diferencia no nula; escribe el motivo dentro de `NEWSESSION`, aplica `APPLY SERIALIZABLE` y confirma el resultado con un mensaje. La columna se conserva en la grilla como READONLY. El botón aparece sólo para un conteo revisado en DRAFT con diferencia distinta de cero. Una constraint adicional impide cambiar el motivo antes de marcar la revisión, y otra conserva la inmutabilidad después de que el conteo deja DRAFT.

El smoke abre la acción desde la interfaz POS, resuelve el editor nativo `PROPERTY(motivo)`, confirma el diálogo mediante `formOk()` y exige el texto exacto desde el endpoint de sólo lectura. Después debe confirmar `CONFIRMED` y probar persistencia tras reinicio.

**Estado:** la nueva interacción nativa y las regresiones estáticas están preparadas en el PR #21; falta prevalidación/build y smoke nativo. No se considera aceptado hasta demostrar motivo persistido, confirmación, identidad, ARS 190/-ARS 10 y ledger/saldo ARS 200 tras reinicio.

## La acción de motivo se renderiza como div enfocable y no como button — workflow #1112

El workflow [#1112](https://github.com/JavierGrecco/Rubrova/actions/runs/48463336413), SHA `342b9400e70a5096692a355e868f740df4698fe1`, pasó prevalidación, Windows, compilación/empaquetado y diagnóstico Docker/Linux. El smoke nativo creó el conteo con tres denominaciones, total ARS 190, snapshot/ledger ARS 200 y diferencia -ARS 10. La revisión persistió con `reviewed=1`, fecha, usuario y `reviewedByName="admin"`; la confirmación sin motivo siguió bloqueada.

La prueba llegó a la nueva acción `rubrovaSetCashControlCountReason(rcc)`, pero el helper la rechazó con cero acciones aunque su propio diagnóstico encontró un único contenedor visible. El HTML real era un `div` con `tabindex="0"`, clase `btn` y `lsfusion-container="PROPERTY(rubrovaSetCashControlCountReason(rcc))"`. El helper sólo aceptaba `button` o `input[type=submit]`; la acción estaba presente y habilitada, pero el selector no contemplaba la representación nativa de lsFusion 6.2.

**Corrección en PR #21:** aceptar también `div/span` enfocable con `tabindex="0"` y clase `btn` (o role button) dentro del contenedor exacto de la propiedad. Se conservan scroll, hit-test físico y click de puntero; no se usa un selector global por texto. La regresión estática protege este contrato.

**Estado:** el smoke nativo aún no probó el editor `motivo` de la acción ni su persistencia. Falta prevalidación, build y una pasada nativa que compruebe motivo exacto, `CONFIRMED`, ARS 190/-ARS 10, ledger/saldo ARS 200 y persistencia después del reinicio.

## Bloqueo de cantidades después de la revisión — REP-186

Una revisión no puede ser sólo una marca informativa. Mientras el conteo permanezca en DRAFT, las cantidades determinan el total y la diferencia que el responsable acaba de revisar; permitir cambiarlas después invalidaría esa revisión.

La regla compartida `rubrovaCashCountLinesEditable(c)` sólo permite editar cuando el conteo está en DRAFT y todavía no fue revisado. Se reutiliza en dos capas: `DISABLEIF` para deshabilitar la cantidad en la grilla POS y una constraint `CHANGED(rubrovaCashCountLineQuantity)` para rechazar escrituras de servidor una vez revisado o finalizado. `SET` sólo cubre NULL→valor y no basta para un conteo ya cargado. El motivo permanece editable mientras el conteo revisado siga en DRAFT, ya que aún debe documentarse la diferencia antes de confirmar.

El smoke nativo vuelve a abrir la pestaña de denominaciones después de revisar, intenta editar cada una de las tres cantidades, exige que no aparezca ningún editor nativo y verifica por API de sólo lectura que el total sigue en ARS 190, la diferencia en -ARS 10 y el saldo/ledger en ARS 200.

**Prueba server-side adversarial:** la fixture temporal de CI expone `rubrovaAttemptReviewedCashCountQuantityMutationApi`, que intenta cambiar la cantidad de la denominación ARS 100 de 1 a 99 y, en un segundo endpoint, borrar la cantidad ARS 50 pasando de 1 a NULL después de la revisión. Tras `APPLY SERIALIZABLE`, comprueba `canceled()` y sale antes de exportar el marcador de éxito cuando la constraint rechaza el cambio. Así la prueba no confunde un `APPLY` cancelado con una escritura completada. Sólo existe en el runtime descartable; no se despliega a producción. El smoke debe observar el rechazo y volver a comprobar por API que el total y el ledger permanecen intactos. Esto permite diferenciar la protección de servidor de la mera deshabilitación visual del editor.

**Estado de integración:** la primera pasada del smoke confirmó el bloqueo UI, pero el probe de servidor encontró que `SET(cantidad)` sólo cubría NULL→valor y permitió 1→99. Se sustituyó por `CHANGED`, que cubre también valores no nulos y borrados. La nueva prueba exige el `applyMessage()` exacto de la constraint en ambos intentos. Falta repetir prevalidación/build y smoke nativo integrado. No se declarará aceptado hasta probar ambas protecciones en runtime, junto con identidad histórica, motivo, confirmación y reinicio. La segregación de funciones y RBAC comercial siguen pendientes.

## Corrección de la semántica de la constraint de cantidades — REP-189

El smoke nativo del workflow #1120 compiló y levantó el runtime. Confirmó `reviewed=1`, fecha y revisor `admin`; la interfaz impidió abrir los tres editores y preservó ARS 190/-ARS 10 con saldo/ledger ARS 200.

El probe server-side cambió una cantidad de 1 a 99 y la operación fue aceptada, elevando el total a ARS 9.990. La causa fue semántica, no de despliegue: `SET(f)` sólo cubre NULL→valor; no detecta un cambio entre dos valores ya definidos. La constraint del conteo se cambió a `CHANGED(rubrovaCashCountLineQuantity(l))`, que incluye cambios valor→valor y valor→NULL. También se robustecieron a `CHANGED` las constraints del motivo y de la marca de revisión.

La nueva fixture efímera captura `applyMessage()` del APPLY cancelado. El smoke exige el mensaje exacto de la constraint y consulta el estado después de cada intento: modificación 1→99 y borrado 1→NULL. Ambas pruebas deben conservar total ARS 190, diferencia -ARS 10 y saldo/ledger ARS 200.

**Estado:** corrección y regresiones integradas en `work/cash-count-review-lock-integration`. Pendiente revalidación y smoke nativo; el bloqueo de servidor no se considera aceptado hasta que ambas pruebas adversariales pasen.


## Diálogo de captura del motivo — REP-190

El workflow #1126 (10 de diciembre de 2026) confirmó en el runtime nativo que la restricción `CHANGED` rechaza tanto el cambio 1→99 como el borrado 1→NULL. Los dos intentos conservaron el total contado en ARS 190, la diferencia en -ARS 10 y el saldo/ledger en ARS 200.

La misma corrida detectó que el botón «Registrar motivo de diferencia» recibía el clic, pero no mostraba el editor. La evidencia de #1126 sólo permite afirmar que ese `INPUT motivo = ISTRING[300]` no abrió un editor desde esta acción de toolbar; no demuestra una limitación general del operador, cuya documentación v6 incluye también un ejemplo independiente para seleccionar archivos. Para aislar la interacción y tener un formulario controlado, la captura se movió a un `DIALOG` con un objeto de entrada explícito. Referencias: [INPUT v6](https://docs.lsfusion.org/v6/INPUT_operator/) y [DIALOG v6](https://docs.lsfusion.org/v6/DIALOG_operator/).

**Corrección integrada en la rama:** formulario `rubrovaCashCountReasonInput` con objeto `motivo = ISTRING[300] PANEL` y propiedad `VALUE(motivo)`. La acción abre ese formulario con `DIALOG ... OBJECTS motivo INPUT` y conserva la escritura transaccional en `NEWSESSION` más `APPLY SERIALIZABLE`. El smoke ahora busca la propiedad real del editor, carga el valor, confirma con `formOk()` y exige verificar motivo persistido, confirmación y supervivencia al reinicio.

**Resultado del smoke #1129:** el runtime abrió `Retail.rubrovaCashCountReasonInput` y la captura muestra el modal «Motivo de la diferencia» con el campo `String (Insensitive)` y los botones nativos «Ok» y «Cerrar». El fallo fue del test: buscaba `PROPERTY(VALUE(motivo))`, pero ese contenedor no existe en el DOM generado para el objeto built-in. No es un fallo de compilación ni una ausencia del diálogo.

**Corrección del smoke:** resolver primero el contenedor de propiedad cuando exista y, para este caso, localizar el editor único bajo el ancestro visible que contiene el título del diálogo. La búsqueda queda acotada al modal para no confundir el campo con los editores de fondo del POS; si no encuentra un único control, registra cadena de ancestros y `outerHTML` para diagnóstico.

**Estado:** el DIALOG ya se abre en runtime. Falta validar entrada, guardado, confirmación y persistencia tras reinicio con el selector corregido.


## Aceptación funcional en runtime nativo — workflow #1135, 10 de diciembre de 2026

- **Revisión probada:** rama `work/cash-count-review-lock-integration`, commit `37c30c19755ad257f51f4e0b92ab5581270e1972`, merge ref probado `6b13713284e15491925d733671ded57b096dede2`. Workflow [#1135](https://github.com/JavierGrecco/Rubrova/actions/runs/48559558789), intento 2. Linux x86_64 nativo sin Docker: build, arranque, inspección de interfaz, apagado ordenado y conservación del artefacto completados correctamente.
- **Escenario de conteo:** turno POS `SM/000001`; el conteo se creó en DRAFT con tres denominaciones y snapshot/ledger inicial ARS 200. Se cargó un total físico de ARS 190, diferencia -ARS 10. La revisión persistió con fecha y usuario histórico `admin`.
- **Inmutabilidad:** el intento server-side de cambiar una cantidad de 1 a 99 y el intento de borrarla a NULL fueron rechazados por la constraint nativa; los datos del conteo permanecieron iguales. La UI también mantuvo las cantidades sólo lectura después de revisar.
- **Motivo:** se rechazó confirmar sin motivo. La acción nativa abrió el formulario DIALOG; el smoke introdujo `Diferencia de prueba CI`, verificó su lectura independiente por el endpoint de sólo lectura y encontró el mismo texto renderizado en la grilla.
- **Confirmación:** el registro pasó a `CONFIRMED`; conservó snapshot/ledger ARS 200, total ARS 190, diferencia -ARS 10, revisión, revisor y motivo. En el instante de confirmar, saldo y ledger eran ARS 200; el conteo no generó movimientos financieros.
- **Reinicio:** tras reiniciar runtime y PostgreSQL, la lectura volvió a encontrar el conteo `CONFIRMED`, sus tres líneas, snapshot y saldo observado ARS 200, total ARS 190, diferencia -ARS 10, revisión, fecha, revisor `admin` y motivo exacto. Al momento de esta consulta, el saldo global y ledger eran ambos ARS 3.200 porque otras operaciones del smoke ya habían ocurrido después del conteo; no debe confundirse ese saldo posterior con el snapshot histórico de ARS 200.
- **Artefacto:** [rubrova-native-runtime-smoke — workflow #1135](https://github.com/JavierGrecco/Rubrova/actions/runs/48559558789/artifacts/16415525008) conserva logs y capturas del servidor nativo.

### Alcance y pendientes que no se consideran aprobados por #1135

1. La acción que marca como revisado todavía no exige en servidor el rol comercial de gerente/propietario ni comprueba que revisor y operador sean identidades distintas. El usuario `admin` del escenario CI demuestra identidad histórica, no autorización comercial. **No declarar este flujo listo para operación real ni fusionar el PR mientras ese control siga abierto.**
2. No se ejecutó aún una carrera con dos altas simultáneas para una misma sesión/caja.
3. El escenario no forzó un movimiento de caja concurrente entre snapshot y confirmación para aceptar el cambio a `STALE`.
4. La persistencia del reinicio queda probada para el escenario sintético descrito; no sustituye pruebas de concurrencia, autorización, alcance por sucursal/caja ni revisión independiente de permisos.

## Autorización comercial y separación de funciones — REP-194

La revisión del código en work/cash-count-review-lock-integration incorpora autorización server-side para el flujo de conteo:

- El predicado rubrovaCanRequestCashCount(User) permite solicitar a cajero, vendedor, encargado, gerente y propietario.
- El predicado rubrovaCanApproveCashCount(User) permite aprobar únicamente a gerente o propietario. La variante de dos usuarios exige que aprobador y operador sean identidades distintas; no usa el rol técnico admin ni hereda permisos del encargado o administrador de negocio.
- rubrovaMarkCashControlCountReviewed registra usuario y fecha auténticos. rubrovaConfirmCashControlCount vuelve a validar el rol, exige que confirme el mismo responsable que revisó y revalida el snapshot contra el ledger. Motivo y anulación posterior a la revisión quedan limitados al revisor autorizado.
- Constraints CHANGED vuelven a proteger revisión, identidad histórica, motivo, cantidades y estado ante escrituras que no pasen por los botones de la interfaz. Los eventos de aprobación y denegación se agregan al historial de auditoría dentro de la transacción correspondiente.
- La fixture efímera de CI crea CustomUser reales para los diez perfiles comerciales y verifica la matriz de solicitudes/aprobaciones. El smoke también inicia un conteo como cajero, intenta revisión con el admin técnico y exige denegación sin cambio del documento; luego revisa con un gerente autenticado distinto del operador.

**Estado de aceptación:** la matriz y el smoke están implementados en código, pero su ejecución runtime debe quedar verde en la nueva corrida después de las correcciones de las expectativas de integración. #1135 no demuestra este RBAC: allí el revisor fue admin antes de incorporar el control comercial.

**Pendientes reales:** (1) terminar la ejecución del smoke con esta versión del RBAC; (2) verificar alcance por empresa/sucursal/caja/turno, no sólo el rol global; (3) probar dos altas concurrentes para la misma sesión/caja; y (4) provocar un movimiento contable concurrente entre snapshot y confirmación para demostrar STALE. No fusionar el PR mientras falte cualquiera de estas pruebas.


## Smoke nativo #1213: gate desactualizado y resultado observado — 11 de diciembre de 2026

La ejecución [#1213](https://github.com/JavierGrecco/Rubrova/actions/runs/48860286012), sobre el HEAD `7a990ddd3738c91d31bfa7022dfda36e34bf7b0d`, aprobó la prevalidación compartida, la validación Windows, la compilación completa de lsFusion 6.2/GWT/MyCompany 6.2 y el arranque del servidor nativo. El smoke ejecutó el escenario de conteo y alcanzó la verificación final de marcadores del harness.

**Resultado funcional observado en esa ejecución (todavía no equivale a una corrida CI verde):**

- Dos solicitudes de alta se despacharon con 118 ms de diferencia. La lectura posterior encontró exactamente un encabezado, un único borrador activo para el turno y tres líneas de denominación; quedaron publicados `UI_CASH_COUNT_CREATED=true` y `UI_CASH_COUNT_CONCURRENT_CREATE_SINGLE_DRAFT=true`.
- El cajero `rubrova-ci-cashier` creó el conteo. La acción autenticada de revisión fue rechazada para el administrador técnico (`UI_CASH_COUNT_TECHNICAL_ADMIN_SERVER_ACTION_DENIED=true` y `UI_CASH_COUNT_TECHNICAL_ADMIN_REJECTED=true`).
- Un gerente autenticado distinto del operador revisó el conteo. La revisión persistió y las cantidades quedaron de sólo lectura. Los intentos de modificar y eliminar cantidades directamente contra el servidor fueron rechazados.
- Con una diferencia de ARS -10 respecto del snapshot ARS 200, el sistema exigió el motivo, lo guardó y luego confirmó el conteo. La prueba verificó que no se generara ningún movimiento ni se alterara el saldo/ledger.

**Causa del estado `failure` de #1213:** el script `scripts/platform/test-runtime-native-smoke.sh` seguía exigiendo `UI_CASH_COUNT_ACTION_CLICKED=true`, marcador de una versión anterior del escenario. El flujo actual registra el resultado de creación (`UI_CASH_COUNT_CREATED`) y, de forma más fuerte, el éxito de las solicitudes concurrentes con un solo borrador (`UI_CASH_COUNT_CONCURRENT_CREATE_SINGLE_DRAFT`). La comprobación obsoleta no estaba emitida; por eso el gate terminó con el mensaje `La aceptación comercial nativa no confirmó el resultado esperado`, aunque el escenario funcional había llegado a confirmarse.

**Corrección incorporada en el harness:** se elimina la expectativa del marcador antiguo y se exige el marcador de alta concurrente con borrador único. También se elevan a condiciones obligatorias los marcadores de rechazo del administrador técnico, revisión persistida, bloqueo de cantidades, rechazo de mutaciones server-side y persistencia del motivo. No se cambia código LSF, permisos ni datos de negocio: el cambio alinea el contrato de aceptación del smoke con la evidencia que emite el escenario real.

**Estado:** #1213 permanece registrado como ejecución fallida; no se la convierte retroactivamente en verde. El cambio requiere una nueva ejecución del workflow antes de aceptar este gate.

**Pendientes que siguen fuera de esta corrección:** probar en runtime quién puede administrar membresías nativas `Employee.in(UserRole)`; definir y auditar quién administra el catálogo global compartido de denominaciones por moneda; completar la matriz de alcance por empresa/sucursal/caja/turno (incluidos empleado inexistente, bloqueado/archivado y revocaciones); forzar un movimiento de caja entre snapshot y confirmación y comprobar `STALE`; y verificar la persistencia de los eventos de auditoría del flujo autorizado tras reinicio. La prueba de dos solicitudes simultáneas observada en #1213 debe repetirse con el harness corregido para que forme parte de una corrida aceptada.

La modificación afecta únicamente al script de aceptación y a su documentación. No altera la composición, las dependencias ni el comportamiento de `RubrovaRetailCashReconciliation`; por eso no requiere una nueva integración funcional LSF ni cambia la cobertura del índice de mapeo.

## Aceptación integrada del cierre y persistencia — workflow #50782639107, 21 de diciembre de 2026

La ejecución [#50782639107](https://github.com/JavierGrecco/Rubrova/actions/runs/50782639107), SHA `97276545f261addb8bde3cbcce111b530959bce3`, ejecutó el runtime Linux nativo sin Docker ni salida a Internet y terminó con `RUBROVA_NATIVE_RESTART_PERSISTENCE=passed` y `RUBROVA_NATIVE_SMOKE=passed`.

- **Roles y alcance:** la matriz confirmó quién puede solicitar y quién puede aprobar; cajero, vendedor, encargado, gerente y propietario pueden solicitar. Sólo gerente/propietario aprueba, nunca su propio conteo. La matriz de alcance por empresa, sucursal, POS y turno pasó. Se probaron revocaciones separadas de turno y POS, con denegación posterior y auditoría persistida.
- **Concurrencia:** dos solicitudes de alta para una misma sesión/caja dieron un solo conteo DRAFT activo con tres líneas y bloqueo único.
- **Integridad:** denominaciones NULL impiden revisión; cero explícito es válido. Las escrituras directas sobre conteo incompleto y los cambios 1→99 / 1→NULL después de revisar fueron rechazados por constraints.
- **Revisión y confirmación:** operador cajero distinto del gerente; snapshot/ledger ARS 200, total contado ARS 190, diferencia -ARS 10, motivo y revisor persistidos. Confirmar no creó movimiento contable.
- **STALE:** después de crear el segundo conteo, el gerente pagó un egreso de ARS 1. El snapshot histórico permaneció en ARS 200, el ledger observado pasó a ARS 199 y el registro se marcó STALE con fecha, gerente y evento de auditoría. No se reutilizó como conteo vigente.
- **Cierre:** el cierre fue rechazado con egreso pendiente y sin arqueo vigente. Después de depósito/retiro, el arqueo final tomó snapshot ARS 3.199; las denominaciones totalizaron ARS 3.190, el gerente aprobó la diferencia de ARS -9 y el gate quedó READY. La acción nativa cerró turno `SM/000001`, conservando timestamp y estado CLOSED.
- **Persistencia tras reinicio:** la consulta específica recuperó el primer CONFIRMED con motivo `Diferencia de prueba CI` (snapshot 200, total 190, diferencia -10) y el segundo STALE (snapshot 200, observado 199, total 190, diferencia -10, auditoría 1). Gastos, transferencias y revocaciones también sobrevivieron.

**Estado:** el circuito sintético de conteo/revisión/STALE/cierre alcanza aceptación C3 en el runtime de CI. No equivale por sí solo a C4: siguen faltando instalación/configuración limpia de comercio, guía operativa/backup-restore para un usuario final y verificación física de caja/periféricos. La ejecución automatizada no sustituye una apertura real con fondos, empleados y denominaciones configurados por un comercio.
