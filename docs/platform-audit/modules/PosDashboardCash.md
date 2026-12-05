# Ficha de integración — PosDashboardCash

**Identificador real:** `MODULE PosDashboardCash` · **Namespace:** `Retail`  
**Fuente fijada:** MyCompany 6.2 · commit `d21ca6978717b98b6300d90267f9767db7414008`  
**Fuente principal:** [PosDashboardCash.lsf](../../../vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/cash/PosDashboardCash.lsf)  
**Configuración inicial:** [PosDashboardCashInitial.lsf](../../../vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/cash/PosDashboardCashInitial.lsf)  
**Composición:** incluido en el cierre estático de `RubrovaCustom` (catálogo CI del snapshot; 721 módulos resueltos).  
**Evidencia:** composición estática; POS, gastos y devolución total por UI aceptados en #795 Linux/macOS. La aceptación de depósitos/retiros fue incorporada después; #799 falló al consultar la relación inversa del pago espejo. El fixture ya está corregido en main, pero requiere nueva validación runtime. El arqueo físico sigue pendiente.

**Revalidación adicional — CI #915/#916 (4 de diciembre de 2026):** el smoke nativo Linux x86_64 y el diagnóstico Docker/Linux terminaron correctamente. La lectura tras reinicio volvió a conciliar turno cerrado, venta, devolución, gasto RCE, depósito/retiro y cuentas. También se aceptaron el informe histórico de inventario y el fallback ItemCost con ubicaciones físicas distintas bajo una CostLocation común. Los jobs macOS ARM64 fueron omitidos.

**Nueva primera etapa en fuente — `RubrovaRetailCashReconciliation`:** `main` incorpora un conteo de control por denominación, con copia del saldo contable y de los valores faciales/versiones, total físico, diferencia, revisión, motivo y revalidación antes de confirmar. No crea pagos ni ajustes y no participa del cierre de `Session`. La fuente, el despliegue y el contrato RCC-01…RCC-07 están incorporados, pero su compilación y aceptación de UI/persistencia/concurrencia todavía están pendientes.

## 0. Resumen de integración — 2 minutos

`PosDashboardCash` agrega al tablero del POS dos operaciones: depositar efectivo y retirar efectivo. Cada operación crea un pago nativo ya marcado como terminado y le asigna la sesión abierta del POS. El módulo declara asociaciones Session tanto para IncomingPayment como para OutgoingPayment; la segunda es genérica y también puede reutilizarse para gastos operativos. La configuración inicial conecta los tipos de ingreso y egreso de depósito/retiro con pagos espejo entre la caja del POS y otra cuenta de la empresa.

**No es un módulo de gastos ni de arqueo.** La transferencia de dinero entre la caja del POS y la cuenta central no debe contabilizarse como gasto operativo. Tampoco se encontró en este módulo una captura de efectivo contado, diferencia de arqueo, motivo de diferencia ni aprobación de cierre.

| Pregunta | Respuesta |
|---|---|
| Responsabilidad | Operaciones manuales de depósito/retiro de efectivo desde el dashboard POS |
| Datos propios | Ninguna clase/documento propio; extiende formularios y añade asociaciones `Session` genéricas a `IncomingPayment` y `OutgoingPayment` |
| Autoridad financiera | `IncomingPayment`, `OutgoingPayment` y `Payment` |
| Autoridad de turno | `Session` |
| Punto de escritura | Acciones `deposit(Pos)` y `withdraw(Pos)`, con diálogo de importe y `NEWSESSION` |
| Punto de lectura | Dashboard POS, grillas de depósitos/retiros, saldo de la cuenta y reportes nativos de pagos |
| Consumidores directos | `Retail`, `PosDashboardCashInitial`; `CashRegisterFiscal` aparece como consumidor estático, pero está fuera del cierre de aplicación |
| Brecha que justifica extensión | Gastos identificables asociados al turno, fondo inicial explícito, arqueo físico, diferencia explicada y cierre conciliado |

## 1. Identidad, dependencias y composición

- **Nombre exacto:** `PosDashboardCash`.
- **Ruta:** `vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/cash/PosDashboardCash.lsf`.
- **Namespace:** `Retail`.
- **Módulo raíz:** `RubrovaCustom`, a través de la composición retail.
- **Fuente upstream:** MyCompany 6.2, commit fijado `d21ca6978717b98b6300d90267f9767db7414008`.
- **REQUIRE directos:** `PosDashboard`, `PosPaymentMethod`, `IncomingPaymentDone`, `IncomingPaymentOutgoing`, `OutgoingPaymentDone`, `OutgoingPaymentIncoming`.
- **Configuración:** `PosDashboardCashInitial` requiere `PosDashboardCash` y asigna los tipos predeterminados.
- **Consumidores directos encontrados en el catálogo:** `Retail` y `PosDashboardCashInitial` dentro del cierre; `CashRegisterFiscal` fuera del cierre.
- **Recursos/expansión:** catálogo CI estático detecta un formulario, extensiones de formulario, dos acciones y diseños; no detecta una clase o ledger propio. Los conteos del parser son estructurales y algunos son heurísticos.

No incorporar `CashRegisterFiscal` para resolver el efectivo cotidiano: además de estar fuera de la composición actual, es una ruta de hardware/fiscal ajena al alcance interno de este módulo.

## 2. Responsabilidad y límites

### Lo que sí hace la fuente

1. Define un diálogo numérico compartido para ingresar un importe positivo.
2. Crea un `IncomingPayment` para el depósito, con estado `done`, tipo configurado, cuenta de caja del POS, importe y sesión abierta.
3. Crea un `OutgoingPayment` para el retiro, también en estado `done`, con la cuenta del cajón del POS, importe y sesión abierta.
4. Tras el `APPLY`, ejecuta los hooks abstractos `afterDeposit` o `afterWithdraw` cuando la sesión no quedó cancelada.
5. Muestra el saldo de caja y grillas de depósitos/retiros en el dashboard.

### Lo que no demuestra ni resuelve

- No registra por separado un gasto de alquiler, servicios, flete, insumos, mantenimiento, retiro del dueño o pago a proveedor.
- No distingue semánticamente un retiro de efectivo de un gasto; ambos son operaciones económicas diferentes.
- No registra un fondo inicial como campo de apertura de `Session`.
- No captura el efectivo contado por denominación ni el total contado.
- No almacena diferencia entre saldo esperado y contado, causa, responsable, aprobación ni reconteo.
- No impone una política de cierre cuando hay diferencia.
- El módulo upstream no agrega un informe de gastos ni un reporte de arqueos. Rubrova añade un informe propio de gastos pagados en `RubrovaRetailCashExpenses`; el arqueo físico sigue pendiente.
- No demuestra concurrencia de depósitos/retiros con cierre de turno ni recuperación ante doble confirmación.

## 3. Secuencia operativa nativa

### 3.1 Depósito

1. El usuario opera sobre el POS seleccionado y debe existir una sesión abierta.
2. El botón `deposit(Pos)` abre `inputMoney`.
3. Si el importe numérico es mayor que cero, crea un `IncomingPayment` dentro de `NEWSESSION`.
4. Asigna `done = TRUE`, el tipo `depositPaymentType()`, la empresa como socio, la cuenta central como cuenta del socio, la empresa como titular, la cuenta de efectivo del POS como cuenta propia, importe y `openedSession(Pos)`.
5. Ejecuta `APPLY`; sólo si no queda cancelado ejecuta `afterDeposit`.

### 3.2 Retiro

El flujo es equivalente, pero crea `OutgoingPayment`: la cuenta del socio es la cuenta central y la cuenta propia es la caja del POS. Conserva el vínculo con la sesión abierta.

### 3.3 Qué significan los tipos iniciales

`PosDashboardCashInitial` configura:

| Operación POS | Tipo principal | Contrapartida configurada | Efecto previsto |
|---|---|---|---|
| Depósito | `IncomingPaymentType` con ID `depositpos` | `OutgoingPaymentType` con ID `depositcash`, auto-creada | Aumenta la caja POS y disminuye la cuenta central |
| Retiro | `OutgoingPaymentType` con ID `withdrawpos` | `IncomingPaymentType` con ID `withdrawcash`, auto-creada | Disminuye la caja POS y aumenta la cuenta central |

Las relaciones `IncomingPaymentOutgoing` y `OutgoingPaymentIncoming` sincronizan la contrapartida, incluido el estado y la cancelación. Por lo tanto, estos tipos modelan **transferencias internas entre cuentas de la misma empresa**. No son gastos ni deben sumarse como gastos en informes de rentabilidad.

## 4. Modelo y autoridades por dato

| Dato | Autoridad | Semántica relevante |
|---|---|---|
| Caja/POS | `Pos`, `PosPaymentMethod` | Empresa, caja lógica y cuenta asignada por medio |
| Turno | `Session` + `Retail.session(OutgoingPayment)` / `Retail.session(IncomingPayment)` | Apertura, cierre y POS; PosDashboardCash vincula movimientos de efectivo con el turno, pero Session no contiene campos de arqueo físico |
| Depósito | `IncomingPayment` | Cobro/entrada nativa con estado |
| Retiro | `OutgoingPayment` | Egreso nativo con estado |
| Contrapartida | `IncomingPaymentOutgoing` / `OutgoingPaymentIncoming` | Pago espejo de transferencia según configuración del tipo |
| Saldo de cuenta | `Payment` | Agrega importes firmados de pagos activos |
| Saldo consolidado de caja | `cashBalance(Company)` en `Payment` | Suma saldos de cuentas cuyo titular es la empresa |
| Clasificación analítica | `AnalyticAccount` + `OutgoingPaymentAnalyticAccount` | Catálogo jerárquico y habilitación de cuentas analíticas por tipo de pago; no crea por sí solo un módulo de gastos |
| Efectivo físico | Pendiente de definir | Debe provenir de un conteo del operador, no de recalcular el ledger |

### 4.1 Signos y saldo

La fuente de `Payment` calcula el saldo como la suma de `signedAmount` de pagos activos:

- `IncomingPaymentLedger` aporta `+amount`.
- `OutgoingPaymentLedger` aporta `-amount`.
- La cuenta no puede quedar negativa salvo que `allowNegative(account)` lo permita.

El saldo esperado del sistema no es una medición del dinero que realmente está en el cajón. Un conteo físico es un dato independiente que debe compararse con el saldo esperado al mismo corte temporal.

`PosDashboardPayment` descuenta el vuelto antes de crear el `IncomingPayment` de efectivo: el importe que entra al ledger es el efectivo neto que permanece en el cajón. Por tanto, cuando `Payment.balanceA(cashAccount, cutoff)` se utilice como saldo esperado, no se debe volver a restar el vuelto.

## 5. Gastos: capacidad nativa reutilizable y brecha

La fuente incluye `OutgoingPayment`, `OutgoingPaymentType` y `OutgoingPaymentAnalyticAccount`. Este último permite habilitar cuentas analíticas para tipos de pago y asignar una cuenta analítica al pago saliente; la cuenta puede pertenecer a una jerarquía `AnalyticAccount`.

Esto constituye un **candidato reuse-first** para clasificar egresos como servicios, alquiler, flete, mantenimiento o insumos. La lectura de las fuentes fijadas precisa el contrato:

| Propiedad/capacidad nativa | Semántica verificada | Regla para Rubrova |
|---|---|---|
| `OutgoingPaymentType.interpay` | Identifica transferencias internas; condiciona que el socio sea una Company | Un gasto a proveedor/persona debe usar un tipo no interno |
| `OutgoingPaymentType.cash / bank` | Habilita clases de cuenta; la constraint de `OutgoingPayment` valida la clase de `companyAccount` | Para gasto pagado desde el cajón: `cash=true`, `bank=false`, cuenta POS como `companyAccount` |
| `OutgoingPayment.company / companyAccount` | Empresa y cuenta titular; la constraint exige que la cuenta pertenezca a la empresa | Usar empresa y caja de la sesión; no inventar una cuenta espejo |
| `OutgoingPayment.partner / partnerAccount` | Socio y cuenta de la contraparte; el socio no es NONULL en la fuente | Proveedor/beneficiario cuando corresponda; no obligar a crear un proveedor ficticio para cada gasto menor |
| `OutgoingPayment.amount / note / reference` | Importe, detalle y referencia del pago | El detalle del gasto y una referencia legible deben quedar en el documento nativo |
| `OutgoingPaymentAnalyticAccount` | `AnalyticAccount` jerárquico; `in(type, account)` limita las categorías permitidas | Una sola categoría obligatoria para el tipo de gasto o selección validada entre categorías habilitadas |
| `OutgoingPaymentIncoming` | Puede crear un `IncomingPayment` espejo si hay tipo contraparte y `autoCreateIncomingPayment` | El tipo de gasto no debe configurar contraparte espejo ni auto-creación |
| `OutgoingPaymentLedger` + `Payment` | El egreso activo aporta `-amount` al saldo de cuenta | Un solo egreso nativo; no mantener un segundo ledger de gastos |

La macro de cuentas analíticas asigna automáticamente la única categoría habilitada cuando hay exactamente una; si hay varias, la categoría se puede seleccionar en el formulario. La constraint nativa impide seleccionar una categoría ajena al tipo. Esto permite clasificar por jerarquía sin crear otra entidad financiera.

### Estados, efectos en el saldo y correcciones

- `OutgoingPaymentCanceled.active` define activo como `ready OR done`, siempre que no esté cancelado. `Payment.balance` suma los pagos activos y `OutgoingPaymentLedger.signedAmount` es `-amount`. Por lo tanto, un pago en estado **Ready ya reduce el saldo**; no debe usarse como “gasto todavía no pagado” en el circuito de caja física.
- `OutgoingPaymentDone` permite marcar como Done pagos Draft o Ready. El gasto pagado en efectivo debe entrar al saldo en el momento de su pago efectivo, no al cargar una obligación futura.
- Cancelar un egreso Done lo excluye del saldo. Si el efectivo realmente salió, cancelar el documento por sí solo falsearía la caja; una corrección posterior al pago necesita un movimiento compensatorio de entrada o devolución de dinero, enlazado al egreso original y auditado.
- La relación opcional con `IncomingPayment` se activa por configuración del tipo. El tipo de gasto debe quedar fuera del circuito de auto-espejo usado por depósitos/retiros internos.

La extensión `RubrovaRetailCashExpenses` agrega borradores `OutgoingPayment` desde el POS, asigna cuenta y sesión, y confirma Done sólo mientras el turno está abierto. Exige detalle y categoría, rechaza Ready y bloquea el cierre con borradores. El circuito RCE-01 fue aceptado en [workflow #781](https://github.com/JavierGrecco/Rubrova/actions/runs/46796279783) tanto en Linux x86_64 como en macOS ARM64: alta UI `RCE/000001`, bloqueo con Draft, clic físico en «Cerrar», lectura independiente que conserva sesión OPEN y saldo ARS 500, pago UI ARS 300, saldo ARS 200, informe Categorías/Detalle, cierre normal de `SM/000001` y persistencia tras reinicio. También pasó backup/restore PostgreSQL. La ficha específica [RubrovaRetailCashExpenses](RubrovaRetailCashExpenses.md) contiene la matriz y evidencia.

### Vínculo al turno: capacidad nativa existente, integración pendiente

`PosDashboardCash.lsf` ya declara `session = DATA Session (OutgoingPayment) INDEXED` dentro del namespace `Retail`, además de la asociación equivalente para `IncomingPayment`. La acción nativa `withdraw(Pos)` asigna `session(op) <- openedSession(p)`. Esta propiedad no está limitada a retiros: puede reutilizarse en cualquier `OutgoingPayment`, incluido un gasto operativo.

`SessionPayment` tiene una responsabilidad distinta: sus resúmenes salientes se basan en `paymentMethod(Bill, OutgoingPayment)` y `session(Bill)`, porque cubre los pagos de notas de crédito/reintegros. Por eso un gasto operativo asociado mediante `Retail.session(op)` no aparecerá automáticamente en el total de `SessionPayment`; el informe de gastos/caja debe agregar los pagos activos por esa asociación genérica, sin modificar los importes de cobros ni devoluciones.

La extensión propia no debe crear otra propiedad de sesión. Debe validar que:

1. `Retail.session(op)` sea la sesión abierta del POS que originó la operación.
2. `company(op)` coincida con `company(pos(session(op)))`.
3. `companyAccount(op)` sea `cashAccount(pos(session(op)))`, con titularidad de la misma empresa.
4. el egreso se confirme únicamente cuando el efectivo haya salido; los estados `Ready` también participan del saldo del ledger.
5. el tipo de gasto sea no interno y no cree un `IncomingPayment` espejo.
6. el gasto quede ligado a una sola sesión y no pueda trasladarse a otro turno después de confirmarse.

**Decisión de integración:** reutilizar `Retail.session(OutgoingPayment)` y `OutgoingPaymentAnalyticAccount`; no crear una clase de gasto paralela, una segunda relación a `Session` ni otro ledger. Mantener `withdraw` y los tipos `depositpos/withdrawpos` exclusivamente como transferencias internas.
## 6. Arqueo físico: brecha demostrada

La ficha `Session` de la versión fijada contiene `openingDateTime`, `closingDateTime`, POS y número; la acción de cierre asigna la fecha/hora, llama a `beforeClose`, aplica la sesión y luego ejecuta `afterClose`. `SessionPayment` resume cobros de facturas y reintegros de notas de crédito por medio; los gastos genéricos se consultan mediante `Retail.session(OutgoingPayment)`.

En las fuentes revisadas no se encontró un campo ni un flujo que registre:

- conteo físico de apertura y fondo operativo declarado; distinguir el conteo del movimiento financiero de fondeo inicial o de un depósito desde la cuenta central;
- ventas cobradas en efectivo, depósitos, retiros y gastos separados para calcular efectivo esperado;
- contado físico por denominación;
- diferencia firmada;
- explicación obligatoria, operador y fecha/hora;
- aprobación/recuento y cierre condicionado por diferencia.

No afirmar que el arqueo está implementado porque exista `cashBalance` o porque el smoke actual diga `UI_SESSION_CASH_RECONCILED=true`: ese marcador demuestra el escenario sintético que ejecutó el smoke, no un conteo físico informado por una persona.

### Módulos de hardware/fiscal fuera del alcance del arqueo interno

La revisión de los módulos no incorporados a la composición confirma que no sustituyen un conteo físico de efectivo:

| Módulo | Responsabilidad encontrada | Decisión |
|---|---|---|
| `CashRegister` | Configura `CashDriver`, host, puerto, usuario y contraseña del dispositivo asociado al POS | No aporta denominaciones, cantidades contadas ni diferencia de caja |
| `CashRegisterFiscal` | Declara hooks abstractos `openShift`, `closeShift`, `cashIn`, `cashOut`, `sell`, `return` y `reportX` para control fiscal/hardware | No incorporarlo para el control interno; no es un libro de arqueos |
| `CashRegisterAtol` | Driver regional ATOL que envía solicitudes HTTP a un servicio local de dispositivo e informa estado fiscal | Es integración específica de hardware/región; fuera del MVP argentino no fiscal |

**Conclusión:** el arqueo Rubrova debe vivir como registro interno asociado a `Session`; no depende de un controlador fiscal, impresora ni terminal de caja. Mantener estos módulos fuera del cierre actual evita introducir credenciales de dispositivo y protocolos que no resuelven el problema de negocio.

`Payment.balanceA(Account, DATETIME)` permite reconstruir un saldo a una fecha restando del saldo actual los movimientos posteriores. Es útil como punto de partida para el valor esperado al corte, pero no es un snapshot inmutable: cambios posteriores en estado/cancelación de pagos históricos pueden cambiar el resultado. El arqueo debe guardar el importe esperado observado, el importe contado, la cuenta, la hora de corte y el responsable al confirmar el conteo. Los reportes históricos deben leer ese snapshot, no recalcular silenciosamente el esperado con estados actuales.

### Fórmula de conciliación por sesión

Definir, para la cuenta de efectivo del POS y cortes explícitos:

- `L0`: saldo del ledger observado y guardado al abrir (`Payment.balanceA(cashAccount, openingCutoff)`).
- `C0`: efectivo físico contado al abrir, suma de denominación × cantidad.
- `D0 = C0 - L0`: diferencia heredada al inicio. No atribuirla al cajero del nuevo turno.
- `L1`: saldo del ledger observado y guardado al cerrar.
- `E1 = C0 + (L1 - L0)`: efectivo esperado al cierre, partiendo del efectivo físico de apertura y sumando los movimientos que el ledger registró durante el turno.
- `C1`: efectivo físico contado al cierre.
- `D1 = C1 - E1`: diferencia generada durante este turno.
- `Dtotal = C1 - L1 = D0 + D1`: diferencia física total contra el ledger al cierre.

Los valores `L0`, `C0`, `L1` y `C1` se guardan como snapshots confirmados; los valores derivados no se recalculan a partir del estado actual de pagos históricos. El método por variación del saldo captura ventas, vuelto neto, devoluciones, depósitos, retiros y gastos pagados sin sumar cada tipo de movimiento manualmente ni duplicar contrapartidas. El cajón debe ser una cuenta específica del POS; pagos ajenos al turno deben quedar fuera de esa cuenta o identificados como movimiento externo.

### Momento del conteo y concurrencia

MyCompany ejecuta `close(Session)` dentro de `NEWSESSION`, fija `closingDateTime`, llama a `beforeClose` y recién después aplica la sesión si `breakSession()` no quedó activo. No se debe abrir un conteo largo y asumir que el saldo permanece quieto mientras el turno sigue abierto.

Diseño a validar antes de programar:

1. El inicio del cierre establece un estado de cierre en progreso, persistido de forma transaccional.
2. Las acciones que crean o confirman ventas, devoluciones y movimientos de efectivo asociados a esa sesión se rechazan en el servidor mientras el cierre está en progreso.
3. Se registra el conteo por denominación y el snapshot de saldo correspondiente.
4. El cierre sólo puede aplicar si el snapshot sigue vigente, todos los gastos Draft están resueltos y la diferencia está dentro de política o tiene motivo y aprobación.
5. Si se cancela el procedimiento, se libera el bloqueo y queda un evento auditado; si se reintenta, no se duplica el conteo ni el cierre.

Una lectura de saldo seguida de un cierre en otra transacción deja una ventana de carrera. El camino de aceptación debe probar dos operadores intentando cobrar y cerrar simultáneamente; si el mecanismo no serializa el cierre, no se acepta para operación diaria.

### Modelo de arqueo completo propuesto (etapa posterior; no implementado)

- Cabecera de conteo: sesión, POS, cuenta, tipo (apertura/cierre/recuento), fecha/hora de corte, operador, saldo de ledger observado, total contado, diferencia, motivo, estado, aprobador y fecha de aprobación.
- Líneas: denominación configurable por moneda y cantidad entera no negativa; el total se calcula desde las líneas, no se introduce por separado.
- Historial: no editar ni borrar conteos confirmados; cada reconteo es otro registro enlazado al anterior.
- Moneda: ARS como primera configuración del piloto. Las denominaciones deben ser datos configurables y versionados; no codificar billetes/monedas en expresiones ni asumir que la lista no cambia.
- Ajustes: el conteo no escribe en Payment. Una diferencia sólo se corrige mediante movimiento compensatorio separado, autorizado y relacionado con el conteo y la causa.


El conteo físico no debe generar por sí mismo un `IncomingPayment` ni `OutgoingPayment`. Una diferencia negativa/positiva se registra con causa y autorización; cualquier ajuste aprobado será una operación compensatoria separada y trazable. El fondo inicial también es una medición del dinero contado al abrir, no un ingreso externo ficticio. Si se agrega efectivo desde la cuenta central, se registra por separado mediante la transferencia nativa de depósito.

## 7. Formularios, permisos y comunicación

| Elemento | Fuente/comportamiento | Límite |
|---|---|---|
| Diálogo `inputMoney` | Captura un número decimal | Se usa para un único importe positivo |
| Acción `deposit` | Crea `IncomingPayment` | Requiere sesión abierta y tipo/cuenta configurados |
| Acción `withdraw` | Crea `OutgoingPayment` | Es transferencia según los tipos iniciales; no gasto |
| Panel POS | Conserva `cashBalance`, depósitos/retiros y suma el conteo de control por denominación | La nueva extensión aún requiere aceptación de compilación, UI y persistencia |
| `afterDeposit` / `afterWithdraw` | Hooks abstractos tras APPLY exitoso | Revisar overrides reales antes de agregar otra extensión |
| Seguridad | Depende de permisos MyCompany sobre formularios, acciones, pagos, POS y cuentas | No se ha probado autorización negativa por rol/empresa en runtime |

La acción utiliza controles nativos `DIALOG`, `NEWSESSION` y `APPLY`. La integración interna debe seguir en lsFusion; no introducir HTTP entre módulos de la misma instancia ni escribir tablas directamente.

## 8. Diseño previo de iteraciones y aceptación

CASH-01, CASH-02 y CASH-06 fueron aceptados en el escenario CI #801. Las cifras de esas dos filas se reproducen de los logs: el cajón tenía ARS 200 después de las pruebas anteriores de POS y la cuenta central ARS 100.000. Las demás filas siguen siendo criterios pendientes o históricos, según se indica en su descripción.

| ID | Estado inicial y datos | Acción / mecanismo | Resultado esperado e invariantes |
|---|---|---|---|
| CASH-01 | Cuenta central ARS 100.000; cajón POS ARS 200 tras la venta/devolución/gasto del escenario CI; turno abierto | Depósito ARS 5.000 desde la UI nativa | Caja POS 5.200; cuenta central 95.000; total conjunto 100.200; par VNV/000001 ↔ KDV/000001; sesión y cuentas conciliadas. **Aceptado en #801 Linux/macOS/Docker** |
| CASH-02 | Resultado CASH-01; misma sesión abierta | Retiro ARS 2.000 desde la UI nativa | Caja POS 3.200; central 97.000; total conjunto 100.200; par VNI/000001 ↔ CDI/000001; sesión y cuentas conciliadas. **Aceptado en #801 Linux/macOS/Docker** |
| CASH-03 | Cuenta POS con efectivo disponible y tipo no interno de gasto | Aceptado por RCE-01 en #717: crear Draft ARS 300 en UI, mantener saldo ARS 500, marcar Done, saldo ARS 200 y sin espejo | Documento `RCE/000001`, categoría RCE-OTR, turno asociado; cierre y reinicio conservan el egreso |
| CASH-04 | Cuenta con `allowNegative = FALSE`, saldo ARS 1.000 | Intentar egreso ARS 1.001 | Rechazo del ledger; saldo sin cambios; sin contrapartida huérfana |
| CASH-05 | Depósito/retiro terminados y ambos lados enlazados | Cancelar por el mecanismo permitido | Ambos lados dejan de impactar saldo una sola vez; no quedan pagos espejo activos |
| CASH-06 | Sesión con CASH-01/CASH-02 y pagos persistidos | Reiniciar el runtime y volver a consultar sesión, pagos y cuentas | Sesión CLOSED; cuatro identidades documentales, estados, vínculos y saldos 97.000/3.200/100.200 conservados sin duplicados. **Aceptado en #801 Linux/macOS/Docker** |
| CASH-07 | Saldo esperado de efectivo ARS 13.000; operador cuenta ARS 12.500 | Registrar arqueo por UI | Diferencia -500, usuario, hora y motivo obligatorios; no crear ajuste automático no aprobado |
| CASH-08 | Arqueo con diferencia abierta de -500 | Recuento ARS 13.000 y cierre autorizado / o rechazo según política | Historial de ambos conteos preservado; cierre refleja la aprobación y la diferencia final, sin borrar el primer conteo |
| CASH-09 | Usuario de caja sin permiso de aprobar retiros ni diferencias | Intentar crear egreso/cambiar arqueo/aprobar cierre | Rechazo en servidor, no sólo botón oculto; ningún ledger alterado |
| CASH-10 | Venta ARS 1.000; se reciben ARS 1.100 en efectivo y se devuelve ARS 100 | Confirmar el cobro nativo y consultar `Payment.balance` | El IncomingPayment y el incremento de caja son ARS 1.000; no descontar otros ARS 100 en el arqueo |

**Criterio de aceptación:** conciliar por cuenta, pago origen, pago espejo, estado, turno y fecha de corte; reiniciar y volver a conciliar. Un HTTP 200, una grilla visible o la compilación no bastan.

## 9. Rentabilidad y procedencia del costo: condición antes de publicar margen

La lectura de las fuentes fijadas detecta dos rutas de costo que deben conciliarse antes de presentar `markupAmount` como margen realizado:

1. `SalesLedger.costAmount` tiene una implementación base que calcula `quantity(SalesLedger) * MasterData.cost(item, date)`; `ItemCost` obtiene el último costo planificado del artículo con fecha menor o igual al movimiento.
2. `SalesLedgerInvoiceShipment` extiende `costAmount(InvoiceSalesLedger)) usando `amount(outCostLedger(ShipmentLine))` para las líneas de despacho asociadas a la línea de factura.
3. El tipo de factura `retail` recibe `shipmentType` y `autoCreateShipment = TRUE` desde `InvoiceShipmentInitial`. `InvoiceShipment.newShipment` crea un despacho inmediato y marca sus líneas Done cuando `plannedShipment` no está activo. El costo efectivo depende de que `ShipmentCost` genere el `OutCostLedger` correspondiente.
4. Las devoluciones llegan al `SalesLedger` como valores negativos mediante `SalesLedgerBill`; `SalesLedgerBillReceipt` agrega el costo ligado a la recepción de la devolución.

La existencia de los módulos en `Sales.lsf` no basta para demostrar que cada venta POS produjo una salida de costo. Hay que leer el vínculo `InvoiceLine → ShipmentLine → OutCostLedger` y conciliarlo con `CostLedger`, incluyendo la política de costo del producto. `CostProduct` contempla `standardPrice`, `avco` y `fifo`; el valor por defecto de producto es FIFO salvo que la categoría establezca otra política.

La condición exacta de `ShipmentCost.outCostLedger` es: línea de despacho Done, despacho activo y `costLocation(location(shipment(line))) != costLocation(toLocation(shipment(line)))`. El constructor de `InvoiceShipment.newShipment` asigna el origen desde `location(invoice)`, pero no asigna directamente `toLocation`; ese dato puede provenir de defaults o de otros hooks. Por tanto, la prueba debe conservar en su evidencia `location(shipment)`, `toLocation(shipment)`, ambos `costLocation`, `done(ShipmentLine)`, `active(Shipment)` y la existencia/importes de `OutCostLedger`. Sin esa evidencia, no se afirma que el costo de despacho haya sido registrado.

**Regla de presentación:** hasta aprobar la prueba de procedencia de costo, llamar a `SalesSummary.markupAmount` “margen calculado por SalesLedger”, no “ganancia neta”. La utilidad operativa debe descontar gastos propios sólo después de conciliar COGS, devoluciones y gastos; no restar dos veces el costo de mercadería ni mezclar impuestos con margen.

### Iteraciones de aceptación de costo para el futuro tablero

| ID | Preparación | Acción | Evidencia obligatoria |
|---|---|---|---|
| COST-SALE-01 | Artículo con 10 unidades recibidas a costo real ARS 100; costo planificado ARS 120; producto con política FIFO | Vender 2 unidades en POS minorista con precio ARS 200 | Factura Done, despacho inmediato Done, vínculo InvoiceLine–ShipmentLine, origen/destino y sus CostLocation, OutCostLedger, CostLedger y SalesLedger costAmount conciliados; sin doble costo planificado/real |
| COST-SALE-02 | Repetir con política AVCO y luego standardPrice | Venta POS de 2 unidades | El costo usado coincide con cada política y con la fuente de valoración |
| COST-SALE-03 | Venta sin despacho/costo vinculado o producto sin costo previo | Intentar calcular margen | El reporte marca costo no disponible/estimado; no lo sustituye silenciosamente por cero |
| COST-SALE-04 | Venta Retail FIFO con despacho automático y `ItemCost` ARS 70/u. frente a costo físico ARS 400; devolución de 1 unidad desde UI | Completar devolución y reintegro, reingresar stock y reiniciar PostgreSQL | **Aceptado sólo este escenario en #872/Linux nativo:** `BillSalesLedger` cantidad -1/costo -ARS 400, `ReceiptLine` +1 y `costLedger(ReceiptLine)` +ARS 400; persistencia confirmada. Otras políticas/variantes siguen pendientes |
| COST-SALE-05 | Varias ubicaciones físicas y CostLocation compartida/diferente | Vender y transferir stock | Se verifica cuándo ShipmentCost genera salida/entrada; no atribuir costo a una ubicación equivocada |

**Evidencia de devolución — CI #872** ([run](https://github.com/JavierGrecco/Rubrova/actions/runs/47180334948), SHA `cca09457610e1552313d8e214cc6297d559c2fcc`): la UI completó una venta de una unidad, su devolución y el reintegro. Tras reiniciar PostgreSQL se observó `BillSalesLedger` con cantidad -1, `costAmount` -ARS 400 y costo planificado -ARS 70; la `ReceiptLine` quedó con cantidad +1 y `costLedger(ReceiptLine)` por +ARS 400. La fórmula upstream de `SalesLedgerBillReceipt.lsf` resta `amount(costLedger(ReceiptLine))` a `costAmount(BillSalesLedger)`, de modo que el stock reingresa con costo positivo y COGS se revierte con importe negativo. El marcador fue `physical_cost_reversed`.

Esta prueba no certifica devoluciones de otros métodos, monedas/impuestos, varias líneas, otras ubicaciones, cancelación/reintento, ni el caso sin despacho; R3/R4 continúan abiertos.

Fuentes: `SalesLedger.lsf`, `SalesLedgerInvoice.lsf`, `SalesLedgerInvoiceShipment.lsf`, `SalesLedgerBill.lsf`, `SalesLedgerBillReceipt.lsf`, `SalesSummary.lsf`, `SalesLedgerReport.lsf`, `InvoiceShipment.lsf`, `InvoiceShipmentInitial.lsf`, `ShipmentCost.lsf`, `CostLedger.lsf`, `CostProduct.lsf`, `ItemCost.lsf`.

## 10. Decisiones de diseño para el próximo incremento

1. Mantener `PosDashboardCash` como propietario de las acciones nativas de transferencia de efectivo.
2. Extender `OutgoingPayment` como único documento y ledger del gasto; tipo no interno, cuenta de empresa POS, categoría analítica validada, reutilizar `Retail.session(OutgoingPayment)`, pago Done sólo cuando el dinero sale y compensación auditada para correcciones posteriores.
3. Definir un registro separado e inmutable de arqueo ligado a `Session`, con conteo por denominación, snapshot del saldo esperado, operador, corte, diferencia, motivo, recuentos y aprobación; no generar movimientos de caja automáticamente.
4. Definir política de fondo inicial y de efectivo esperado: saldo inicial validado + cobros en efectivo + depósitos − retiros − gastos pagados en efectivo − reintegros en efectivo, sin sumar movimientos no efectivo.
5. Definir si el cierre se bloquea ante diferencias o requiere una aprobación excepcional; registrar la decisión y sus permisos.
6. RCE-01a…RCE-01f conserva su aceptación histórica en runtime nativo macOS ARM64 (#717) y quedó revalidado en Linux x86_64 y macOS ARM64 (#781 y #795). En #795 los dos runtimes completaron venta/cobro ARS 1.250, devolución total desde la UI, reintegro por ARS 1.250, conciliación del ledger, reingreso de stock, gasto POS RCE/000001 por ARS 300, bloqueo de cierre con Draft, pago único, saldo ARS 200, informe Categorías/Detalle, cierre de SM/000001, backup/restore PostgreSQL y persistencia tras reiniciar. Los escenarios parciales/acumulados, rechazo de sobredevolución y concurrencia también conservan sus pruebas específicas por fixtures/API. En #801 se aceptaron CASH-01, CASH-02 y CASH-06: depósito y retiro por UI con cuatro documentos nativos, ambas cuentas, vínculos con la sesión y persistencia tras reinicio en Linux, macOS y diagnóstico Docker. La siguiente brecha es CASH-05 (cancelación coordinada), egresos sin saldo, concurrencia/permisos y después el arqueo físico y las compensaciones auditadas.

## 11. Relaciones y lecturas obligatorias

- [Session](Session.md): apertura/cierre y hooks.
- [Pos](Pos.md): POS, empresa y configuración de cuentas.
- [Retail/POS/sesiones](../MYCOMPANY_6_2_RETAIL_POS_SESSIONS_MAP.md): mapa funcional retail.
- [Facturación, pagos y cuentas](../MYCOMPANY_6_2_INVOICING_LEDGER_MAP.md): `Payment`, `Account`, `IncomingPayment`, `OutgoingPayment` y ledgers.
- Fuentes: `PosDashboardCash.lsf`, `PosDashboardCashInitial.lsf`, `Session.lsf`, `SessionPayment.lsf`, `OutgoingPayment.lsf`, `OutgoingPaymentType.lsf`, `OutgoingPaymentAnalyticAccount.lsf`, `AnalyticAccount.lsf`, `Payment.lsf`, `IncomingPaymentLedger.lsf`, `OutgoingPaymentLedger.lsf`, `IncomingPaymentOutgoing.lsf`, `OutgoingPaymentIncoming.lsf`.
- [Plantilla de pasaporte](../MODULE_INTEGRATION_PASSPORT_TEMPLATE.md), [seguridad](../../SECURITY_POSTURE.md) y [resiliencia](../../INTEGRATION_RESILIENCE_AND_ERROR_HANDLING.md).

## 12. Estado

**Fuente y composición:** confirmadas. `PosDashboardCash` conserva las operaciones nativas y los tipos iniciales configuran pagos espejo entre cuentas de la misma empresa. Las operaciones no deben contabilizarse como gastos.

**Aceptado en runtime Linux x86_64, macOS ARM64 y diagnóstico Docker/Linux (#801):** el smoke abrió el turno `SM/000001`, ejecutó el depósito ARS 5.000 y el retiro ARS 2.000 desde los controles nativos del POS, y comprobó ambos pares: `VNV/000001 ↔ KDV/000001` y `VNI/000001 ↔ CDI/000001`. Después del depósito, caja POS ARS 5.200 y cuenta central ARS 95.000; después del retiro, caja ARS 3.200 y cuenta central ARS 97.000; el total combinado permaneció ARS 100.200. Cada documento quedó enlazado a la sesión y con contrapartida activa única. Tras reiniciar, el turno CLOSED, las cuatro identidades y los saldos persistieron (`UI_RESTART_PERSISTENCE_CASH_TRANSFERS_LEDGER_RECONCILED=true`). En Linux y macOS también pasó `RUBROVA_NATIVE_RESTART_PERSISTENCE=passed`. El job Docker era no bloqueante por política, pero su paso funcional terminó `success` y registró los marcadores de depósito, retiro y persistencia.

**También aceptado en runtime Linux/macOS (#795):** ambos smokes registraron la venta POS por ARS 1.250 y completaron desde la interfaz la devolución total de esa venta. El inspector confirmó `UI_NATIVE_RETURN_LEDGER_RECONCILED=true`, `UI_NATIVE_RETURN_STOCK_REENTERED=true` y `UI_NATIVE_RETURN_COMPLETED_END_TO_END=true`. También se conciliaron el gasto `RCE/000001` por ARS 300, el bloqueo de cierre con Draft, el pago único, el saldo ARS 200, el informe Categorías/Detalle, el cierre de `SM/000001`, backup/restore PostgreSQL y persistencia después del reinicio. Los reintegros parciales/acumulados, sobrelímite y concurrencia mantienen además sus pruebas específicas por fixtures/API.

**Pendiente de aceptación:** CASH-04 (egreso superior al saldo con `allowNegative = FALSE`), CASH-05 (cancelación coordinada de ambos documentos espejo), CASH-09 (permisos negativos por rol/empresa y autorización), concurrencia entre operadores y compensaciones posteriores a un movimiento pagado. La aceptación de transferencia no demuestra que un usuario sin permiso no pueda iniciarla ni que la cancelación desde la UI esté protegida.

**Implementado en fuente, pendiente de aceptación runtime:** conteo de control durante turno abierto, denominaciones configurables, snapshots de saldo y líneas, cantidades, total, diferencia, motivo, operador, estados y revalidación STALE. El pasaporte [RubrovaRetailCashReconciliation](RubrovaRetailCashReconciliation.md) define RCC-01…RCC-07.

**No implementado ni aceptado:** fondo inicial formal, arqueo de apertura/cierre, bloqueo de movimientos durante el cierre, aprobación por supervisor/rol, compensación autorizada y conciliación del cierre contra efectivo contado. No se parchea MyCompany upstream: se mantiene la extensión Rubrova y el ledger nativo como autoridad.
