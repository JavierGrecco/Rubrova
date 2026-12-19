# Ficha de integración — RubrovaRetailCashExpenses

**Identificador real:** `MODULE RubrovaRetailCashExpenses` · **Namespace:** `Retail`  
**Fuente propia:** [RubrovaRetailCashExpenses.lsf](../../../extensions/lsfusion/RubrovaRetailCashExpenses.lsf)  
**Dependencias:** `MyCompany`, `Numerator`, `RubrovaRetailRoles`  
**Composición:** `RubrovaCustom` incorpora `RubrovaPOSLocalization`, que requiere esta extensión.  
**Autoridad de movimientos:** MyCompany `OutgoingPayment` + `Payment`; no crea una entidad ni un ledger paralelo.  
**Evidencia de runtime:** aceptación funcional RCE-01 completada en [workflow #717](https://github.com/JavierGrecco/Rubrova/actions/runs/46561796058), commit `363ac9a`, con compilación completa lsFusion/MyCompany 6.2 y smoke en macOS ARM64. Se verificaron alta UI, borrador sin efecto de caja, bloqueo de cierre, pago, cierre normal del turno y persistencia del gasto después de reiniciar el servidor.

## 0. Resumen de integración — lectura de 2 minutos

La extensión registra egresos operativos pagados desde el efectivo del POS. El documento es un `OutgoingPayment` nativo, asociado al turno mediante `Retail.session(OutgoingPayment)`, con tipo de pago propio no interno y categoría `AnalyticAccount`. El usuario crea un borrador desde el POS y lo marca como pagado cuando el efectivo realmente sale. El borrador no debe reducir el saldo; el pago sí.

| Pregunta | Respuesta |
|---|---|
| Caso de uso | Registrar un gasto operativo en efectivo y asociarlo al turno POS |
| Punto de escritura | `rubrovaNewCashExpense(Pos)` y formulario nativo `Invoicing.outgoingPayment` |
| Confirmación del pago | `rubrovaMarkCashExpensePaid(OutgoingPayment)` |
| Lectura | Grilla `Gastos del turno`, documento/ledger `Payment` e informe de solo lectura `Gastos operativos de caja` |
| Documento dueño | MyCompany `OutgoingPayment` |
| Clasificación | `AnalyticAccount` habilitada para el tipo `rubrova-cash` |
| Efecto económico | Un egreso de signo negativo al pasar a Done |
| Límite | No crea facturas de proveedor, deuda, comprobantes fiscales ni movimientos para gastos todavía no pagados |

## 1. Identidad, versión y composición

- **Módulo:** `RubrovaRetailCashExpenses`.
- **Namespace:** `Retail`.
- **Ruta:** `extensions/lsfusion/RubrovaRetailCashExpenses.lsf`.
- **REQUIRE:** `MyCompany, Numerator, RubrovaRetailRoles`.
- **Módulo raíz:** `RubrovaCustom` incorpora `RubrovaPOSLocalization`, que a su vez requiere este módulo.
- **Fuente upstream:** MyCompany 6.2 fijado en `platform/source-lock.json`, commit `d21ca6978717b98b6300d90267f9767db7414008`.
- **Dependencia de sesión:** `PosDashboardCash` ya declara `Retail.session(OutgoingPayment)`; no se vuelve a declarar.
- **Consumidor:** formulario `posDashboard`.
- **Recursos:** localización es_AR en `RubrovaPOSLocalization.lsf`.

## 2. Responsabilidad y límites

**Sí hace:** crear borradores de egresos operativos de caja, clasificarlos y asociarlos al turno, confirmar su pago mediante una acción explícita y evitar cerrar el turno si hay borradores pendientes.

**No hace:** registrar obligaciones no pagadas, facturas de proveedor, retiros del dueño, transferencias a la cuenta central, arqueo físico, diferencias de caja, aprobación de diferencias, pagos bancarios, impuestos, emisión fiscal ni informes de rentabilidad.

| Dato | Autoridad | Uso |
|---|---|---|
| Documento, importe, nota y estado | MyCompany `OutgoingPayment` | Crea y confirma el egreso |
| Cuenta y saldo | MyCompany `Account` / `Payment` | Usa cuenta POS y ledger nativo |
| Turno | MyCompany `Session` + `Retail.session(OutgoingPayment)` | Relación genérica nativa |
| Categoría | MyCompany `AnalyticAccount` | Jerarquía de clasificación |
| Tipo de egreso | MyCompany `OutgoingPaymentType` | Distingue gasto de transferencia interna |

No se crea una clase `Expense`, una segunda relación a `Session` ni un ledger paralelo.

## 3. Casos de uso y secuencia operativa

### Alta y edición

1. El usuario debe tener un turno abierto en el POS.
2. `rubrovaNewCashExpense(Pos)` crea un `OutgoingPayment` dentro de `NEWSESSION`.
3. Asigna el tipo `rubrova-cash`, empresa, `cashAccount(Pos)`, `openedSession(Pos)` y categoría predeterminada `RCE-OTR`.
4. Conserva el numerador nativo de MyCompany: al cambiar el tipo, `defineNumberType` genera el número desde `numerator(type(op))`. Si ese evento aún no lo asignó durante el alta dentro de `NEWSESSION/DIALOG`, la extensión usa el mismo `series`, `curStringValue` e `incrementValueSession` como respaldo, únicamente cuando `number(op)` sigue vacío.
5. Abre el formulario nativo `Invoicing.outgoingPayment`; el usuario completa importe y nota y confirma.
6. El documento queda en Draft. No debe pasar por Ready porque MyCompany considera Ready o Done movimientos activos para el saldo.

### Confirmación

6. Desde la pestaña `Gastos del turno`, el usuario selecciona el documento y ejecuta `rubrovaMarkCashExpensePaid`.
7. La acción exige que la sesión siga abierta y cambia `done(OutgoingPayment)` a TRUE.
8. El egreso entra en el ledger con signo negativo y reduce la cuenta de efectivo.

### Cierre

`beforeClose(Session)` bloquea el cierre si quedan gastos Draft. El usuario debe pagarlos o eliminar los borradores antes de continuar.

## 4. Modelo de datos y relaciones

| Entidad / propiedad | Dueño | Semántica |
|---|---|---|
| `OutgoingPayment` | MyCompany | Documento de egreso; contiene importe, nota, referencia, estado y cuenta |
| `OutgoingPaymentType` | MyCompany | El tipo `rubrova-cash` identifica el uso operativo en efectivo |
| `Retail.session(OutgoingPayment)` | MyCompany / PosDashboardCash | Relaciona egreso con turno POS |
| `AnalyticAccount` | MyCompany | Cuenta jerárquica para categoría |
| `Payment` / `OutgoingPaymentLedger` | MyCompany | Saldo de cuenta y signo negativo del egreso |
| `OutgoingPaymentIncoming` | MyCompany | Relación opcional de pago espejo; deshabilitada para el tipo Rubrova |

Las categorías habilitadas son `RCE-ALQ` Alquiler, `RCE-SER` Servicios, `RCE-FLE` Fletes, `RCE-MAN` Mantenimiento, `RCE-LIM` Limpieza, `RCE-INS` Consumibles no vendibles y `RCE-OTR` Otros gastos operativos. La última es la categoría inicial.

La selección se valida mediante `OutgoingPaymentAnalyticAccount`; no se duplica el catálogo. Los gastos Done asociados a `Retail.session(OutgoingPayment)` deben agregarse a informes de gasto por turno sin alterar `SessionPayment`, que resume ventas y devoluciones.

## 5. Formularios, navegación y experiencia

| Elemento | Nombre exacto | Uso |
|---|---|---|
| Acción POS | `Registrar gasto` | Crea un borrador |
| Pestaña de sesión | `Gastos del turno` | Lista egresos de la sesión |
| Acción sobre documento | `Marcar como pagado` | Confirma Done |
| Formulario | `Invoicing.outgoingPayment` | Importe, nota y categoría |
| Pantalla | `posDashboard` | Integra acciones y grilla |
| Informe | `Comercio > Informes > Gastos operativos de caja` | Evolución semanal, agregación por categoría y detalle por turno/caja |

Los textos es_AR se definen en `RubrovaPOSLocalization`. La extensión utiliza formularios, diálogos, sesiones y acciones nativas; no se comunica por HTTP con otros módulos de la misma instancia.

### Informe de gastos operativos

El informe es una vista de sólo lectura del mismo `OutgoingPayment`; no introduce otra clase ni otro ledger. Presenta tres cortes sincronizados por fecha: evolución semanal, total por `AnalyticAccount` y detalle con fecha/número, turno, caja, categoría, nota, estado e importe. Las tres vistas filtran por el tipo `rubrova-cash`, `Done`, no cancelado y el predicado server-side `rubrovaCanReadCashExpenseReport(currentUser(), documento)`. Ese predicado combina un único agregado de roles financieros sobre `Security.has(User, UserRole)`, empresa principal del empleado y sesión POS legible cuya empresa coincide con el egreso. Por diseño excluye borradores, Ready, depósitos/retiros internos y pagos de otros tipos. No representa por sí solo el resultado operativo completo ni sustituye los informes de ventas y costo de inventario.

## 6. Contratos de integración y comunicación

| Operación | Mecanismo | Justificación |
|---|---|---|
| Crear gasto | Acción lsFusion `rubrovaNewCashExpense` | Operación interna dentro del POS |
| Completar gasto | Formulario nativo `Invoicing.outgoingPayment` en `DIALOG` síncrono | Confirmar con `System.formOk` para cerrar el formulario; `formApply` sólo guarda y lo deja abierto |
| Marcar pagado | Acción lsFusion `rubrovaMarkCashExpensePaid` | Actualiza el documento y su ledger nativo |
| Bloquear cierre | Hook `beforeClose(Session)` | Regla interna del ciclo de vida de Session |
| Leer conciliación CI | APIs temporales de fixture | Sólo lectura/preparación en entorno efímero, no API de producción |

La creación usa `NEWSESSION` y un `DIALOG` síncrono. La confirmación de alta debe usar `System.formOk`: cierra el formulario y permite continuar el bloque `DO` del diálogo. `System.formApply` (Guardar) sólo aplica cambios y mantiene el formulario abierto; no sustituye la confirmación/cierre. La prueba UI escribe el importe con eventos de teclado, sale del editor con Tab y confirma con `formOk`. La acción posterior de marcar pagado aplica primero la sesión actual, respeta cancelación y después abre una sesión nueva para marcar Done. La fixture de aceptación es temporal, vive en `scripts/platform/fixtures/RubrovaCISalesFixture.lsf` y nunca se incorpora a `RubrovaCustom`. Las APIs de esa fixture preparan y leen datos sintéticos; la escritura del gasto de prueba se hace desde la UI nativa.

Referencias de contrato: [Interactive view v6 — lifecycle actions](https://docs.lsfusion.org/v6/Interactive_view/) distingue Save (`formApply`) de OK (`formOk`); [In an interactive view (SHOW, DIALOG) v6](https://docs.lsfusion.org/v6/In_an_interactive_view_SHOW_DIALOG/) explica que el `DIALOG` síncrono espera el cierre del formulario para continuar.

## 7. Estados, transacciones y efectos

| Estado | Efecto esperado |
|---|---|
| Draft | Documento pendiente; no mueve el saldo |
| Ready | Rechazado para este tipo: MyCompany lo considera activo |
| Done | Gasto pagado; reduce la cuenta por el importe |
| Canceled | Un gasto Done no admite cancelación simple |

- La constraint rechaza `ready(OutgoingPayment)` para el tipo de gasto.
- La transición a Done requiere importe positivo, nota, categoría y turno abierto. Una vez confirmado el pago, el documento mantiene su validez histórica aunque el turno se cierre. La regla de turno abierto se aplica sólo al cambio NULL → valor mediante `SET(Invoicing.done(op))`; no se reevalúa como precondición permanente.
- El tipo tiene efectivo habilitado y banco, interpay y auto-creación de ingreso espejo deshabilitados.
- Un gasto Done no se puede borrar ni cancelar. Cancelarlo después de que el dinero salió falsearía la caja.
- `Payment.balance` suma movimientos activos; `OutgoingPaymentLedger.signedAmount` aporta `-amount`.

**Pendiente antes de producción:** una corrección posterior al pago debe ser un movimiento compensatorio enlazado al egreso original, con actor, motivo y permisos. No habilitar cancelación genérica.

## 8. Seguridad, permisos y auditoría

Las validaciones de negocio se ejecutan en el servidor: sesión válida, misma empresa, cuenta de efectivo del POS, importe positivo, nota y categoría obligatorios, turno abierto al pagar, ausencia de espejo y protección frente a eliminación/cancelación de un egreso pagado.

**Autorización del informe de gastos — runtime #1404:** la lectura financiera se limita con `rubrovaCanReadCashExpenseReport`, aplicada por separado a Evolución (`ew`), Categorías (`ec`) y Detalle (`e`). El agregado `rubrovaFinancialCashExpenseRoleCount(User)` cuenta la relación nativa `has(User, UserRole)` una vez, con los SID gerente, administrador de negocio, contador, auditor y propietario. `has()` conserva la semántica nativa: contempla tanto membresías directas como `mainRole(User)` a través de `overIn`; no se crea un catálogo RBAC paralelo.

El smoke #1404 comprobó desde el servidor: propietario, gerente, administrador de negocio, contador, auditor y un gerente cuyo permiso procede sólo de `mainRole` pueden leer el documento de su empresa/sesión; cajero y administrador técnico no pueden; una persona cuyo empleado pertenece principalmente a otra empresa tampoco puede leerlo, aunque tenga acceso comercial adicional a esa segunda empresa. La API de fixture devuelve `UI_CASH_EXPENSE_REPORT_ROLE_SCOPE_VERIFIED=true`. El formulario también abrió y llegó a estado `ready`, con las tres vistas inspeccionadas. Estos resultados prueban el predicado y la consulta del informe, no una matriz general de `Security.securityPolicy` ni la lista genérica upstream `Invoicing.outgoingPayments`.

La extensión no define roles propios ni reemplaza el RBAC nativo. Las pruebas de permisos de este informe no configuran por sí solas mínimos privilegios en navegación, acciones, propiedades o en otras pantallas financieras. Ocultar un botón en la UI no sustituye una autorización de servidor.

## 9. Configuración y prerrequisitos de runtime

- Empresa y POS con cuenta de efectivo configurada.
- Turno POS abierto.
- Tipos de pago y numerador inicializados por `loadDefaultData`.
- Cuentas analíticas Rubrova inicializadas y habilitadas para `rubrova-cash`.
- Localización es_AR cargada.
- Para la prueba: fixture CI con POS, sesión y cuenta aislados; los importes están expresados en ARS sintéticos.
- No requiere proveedor, terminal de pago, ARCA ni servicio externo.

## 10. Excepciones y límites conocidos

| Situación | Tratamiento actual | Pendiente |
|---|---|---|
| Turno cerrado o inexistente | No permite crear/pagar el gasto | Prueba negativa dedicada |
| Saldo insuficiente | El ledger/constraint de cuenta debe rechazar la operación | Aceptación con saldo insuficiente |
| Borrador olvidado | Bloquea el cierre del turno | UX para resolver varios borradores |
| Error tras pago | Impide borrar/cancelar el documento | Movimiento compensatorio seguro |
| Doble operador/concurrencia | No probado por esta ficha | Prueba con dos operadores y cierre |
| Permisos por sucursal/empresa | Hereda seguridad MyCompany | Pruebas negativas |
| Gasto de proveedor no pagado | Fuera del módulo | Evaluar Bill/Debt, no usar gasto de caja |
| Arqueo físico | `RubrovaRetailCashReconciliation` | Conteo de control por denominación ligado a Session; no crea pagos ni ajustes y aún no es arqueo de apertura/cierre |
| Reporte de gastos | Informe de sólo lectura integrado en `RubrovaRetailCashExpenses` | El resumen por categoría y la fila de detalle estándar quedaron conciliados visualmente en runtime nativo #735: RCE/000001, ARS 300, categoría RCE-OTR, turno SM/000001 y caja de prueba. Falta aceptar el recorrido integrado completo tras la navegación: regreso estable al panel Turno, cierre y persistencia tras reinicio. |

No confundir gasto pagado con recepción/compra de mercadería: el costo del stock se reconoce mediante recepción y valoración; duplicarlo como gasto de caja distorsionaría el resultado.

## 11. Matriz de pruebas y evidencia

| ID | Estado inicial / datos | Acción y mecanismo | Resultado esperado |
|---|---|---|---|
| RCE-01a | Turno abierto; cuenta de efectivo aislada | Fixture prepara fondo ARS 500 | Saldo y fondo = 500; sesión OPEN |
| RCE-01b | Fondo ARS 500 | UI nativa completa importe ARS 300 y nota; confirma el `DIALOG` con `formOk` | Un OutgoingPayment Draft, cuenta y Session correctos, categoría RCE-OTR; el diálogo se cierra y termina su bloque `DO` |
| RCE-01c | Gasto Draft | Consultar estado/ledger | Saldo permanece en ARS 500; no Ready/Done ni espejo |
| RCE-01d | Gasto Draft | Intentar cierre desde UI nativa | Hook bloquea cierre; sesión sigue abierta y Draft no cambia |
| RCE-01e | Gasto Draft; sesión abierta | Acción UI “Marcar como pagado” | Un Done por ARS 300; saldo ARS 200; sin IncomingPayment espejo |
| RCE-01f | Turno cerrado y runtime reiniciado | Lectura independiente de fixture | Estado, nota, categoría, cuenta, turno y saldo ARS 200 persisten sin duplicados |
| RCE-REPORT-01 | Gasto RCE-01e pagado y ligado a `SM/000001` | Abrir `Comercio > Informes > Gastos operativos de caja` desde la UI nativa | Categoría RCE-OTR, RCE/000001, ARS 300, turno y caja visibles; borradores/transferencias no se incluyen |

Datos, moneda y unidades: importes sintéticos expresados en ARS; tolerancia de conciliación 0,001. La fixture prepara/lee datos; la edición y pago del gasto se hacen desde la UI nativa. La prueba no demuestra arqueo físico, permisos por rol ni corrección compensatoria.

**Evidencia funcional aceptada — workflow #717:** [ejecución CI](https://github.com/JavierGrecco/Rubrova/actions/runs/46561796058), commit `363ac9acd51d5e747bb8d9482dc095db3d27a4fe`. Pasaron prevalidación compartida, validación Windows, compilación y empaquetado completo de lsFusion/MyCompany 6.2, y smoke nativo macOS ARM64. El job nativo inició el servidor con Java 21 ARM64, PostgreSQL 18 ARM64, Tomcat y Chromium; HTTP de la aplicación respondió 200.

Los seis puntos de RCE-01 quedaron demostrados:

- **RCE-01a — apertura:** fixture preparada con fondo ARS 500; sesión `SM/000001` OPEN y saldo ARS 500.
- **RCE-01b — alta UI:** se creó `RCE/000001` por ARS 300 desde el formulario nativo, confirmado con `formOk()`. La descripción, categoría `RCE-OTR`, cuenta de efectivo y asociación con el turno quedaron persistidas.
- **RCE-01c — borrador:** `expenseCount=1`, `draftCount=1`, `paidCount=0`, `incomingMirrorCount=0`; el saldo siguió en ARS 500.
- **RCE-01d — protección de cierre:** `beforeClose` mostró el mensaje de borradores y el helper lo descartó mediante el único botón neutral «Cerrar». La API independiente confirmó sesión OPEN, borrador intacto y saldo ARS 500.
- **RCE-01e — pago:** la acción nativa llevó el gasto a Done/Finalizado. La lectura devolvió `paidCount=1`, `paidAmount=300`, `incomingMirrorCount=0` y saldo ARS 200.
- **RCE-01f — cierre y reinicio:** el cierre nativo persistió `closingDateTime=2026-12-01T02:44:38`, con sesión CLOSED, una venta por ARS 1.250, dos devoluciones por ARS 1.250 y saldo de caja ARS 200. Después de detener limpiamente el servidor, reiniciarlo y consultar la fixture independiente, el gasto seguía como `RCE/000001`, ARS 300, Done, sesión CLOSED, nota y categoría `RCE-OTR`, cuenta correcta, `draftCount=0`, `paidCount=1`, `incomingMirrorCount=0` y saldo ARS 200. Se emitieron `UI_RESTART_PERSISTENCE_CASH_EXPENSE=true` y `UI_RESTART_PERSISTENCE_CASH_RECONCILED=true`.

La evidencia visual del artefacto `rubrova-native-runtime-smoke-macos-arm64.zip` (artifact ID `15446492585`) también muestra la fila `RCE/000001`, importe 300, estado «Finalizado» en Gastos del turno y, tras cerrar la sesión, la acción «Abrir turno».

**Corrección confirmada por runtime:** la constraint documental permanente conserva importe positivo, descripción y categoría. La sesión abierta se exige sólo cuando `SET(Invoicing.done(op))` detecta la transición desde Draft a Done; el guard explícito de `rubrovaMarkCashExpensePaid` también impide pagar desde un turno cerrado. Con esta separación, el egreso ya pagado no impide el cierre posterior de su turno.

**Resultado:** RCE-01a…RCE-01f aceptados por el smoke nativo #717. El job principal macOS ARM64 concluyó `success`, al igual que prevalidación, Windows y compilación. Los jobs opcionales Linux x86_64 y Docker/Linux concluyeron `skipped`: no se cuentan como pruebas aprobadas ni bloquean la aceptación del contrato de runtime nativo macOS probado. Esta aceptación no demuestra arqueo físico, permisos negativos por rol ni circuito compensatorio de un gasto ya pagado; siguen siendo pruebas y capacidades separadas.

**Informe RCE:** el primer formulario de reportes quedó incorporado en commit `73c0b93` (evolución semanal, por categoría y detalle), pero el workflow [#718](https://github.com/JavierGrecco/Rubrova/actions/runs/46564747820) falló durante la inicialización de lógica antes de iniciar el servidor. La causa registrada fue una declaración de propiedades calculadas con alias dentro de `PROPERTIES(e)`. La corrección separa esas columnas usando el patrón nativo `PROPERTIES READONLY` y agrega una prueba UI que abre el informe y concilia categoría, documento, monto, turno y caja. No considerar RCE-REPORT-01 aceptado hasta que compile, arranque y pase esa inspección visual.

## 12. Decisión reuse-first y plan

| Alternativa | Decisión | Motivo |
|---|---|---|
| Nativo configurable | Reutilizar | `OutgoingPayment`, `Payment`, `Account`, `Session`, `AnalyticAccount` ya existen |
| Extensión nativa | Elegida | Aporta tipo, categorías, acción POS y hook de cierre |
| Adaptador externo | No aplica | No hay proveedor externo |
| Clase/ledger propio | Rechazado | Duplicaría documento, sesión y saldo |
| Parche upstream | No necesario | La brecha está en la composición funcional de Rubrova |

**Cambios explícitamente prohibidos:** escribir directamente en tablas del ledger, crear otra cuenta de saldo, sumar gastos a `SessionPayment` de ventas/devoluciones o convertir depósitos/retiros espejo en gastos.

Próximos pasos: completar la aceptación integrada del informe después de volver al panel Turno y verificar cierre/reinicio; diseñar compensación auditada; probar permisos/concurrencia; implementar el arqueo físico por separado; ampliar reportes sin duplicar costos de inventario.

## 13. Relaciones y rutas de lectura

- [PosDashboardCash](PosDashboardCash.md): depósitos/retiros internos, pagos espejo y diferencia entre saldo y arqueo.
- [Session](Session.md): apertura, cierre y hooks.
- [Pos](Pos.md): empresa, caja lógica y cuenta.
- [Mapa Retail/POS/sesiones](../MYCOMPANY_6_2_RETAIL_POS_SESSIONS_MAP.md).
- [Mapa de facturación, pagos y cuentas](../MYCOMPANY_6_2_INVOICING_LEDGER_MAP.md).
- [Seguridad](../../SECURITY_POSTURE.md) y [resiliencia](../../INTEGRATION_RESILIENCE_AND_ERROR_HANDLING.md).
- [Plantilla de integración](../MODULE_INTEGRATION_PASSPORT_TEMPLATE.md).


**Seguimiento RCE-REPORT-01 — workflow #730 (1 de diciembre de 2026):**

- Commit probado: `d88dbbfe3c8c5c85a378b03c7a32b470a2f77126`. Prevalidación compartida, validación sintáctica PowerShell y compilación completa lsFusion/GWT/MyCompany 6.2 pasaron. El job de smoke nativo macOS ARM64 falló al verificar la pestaña «Categorías».
- La UI abrió el informe, encontró una única pestaña visible con rectángulo de texto y emitió el clic físico. El inspector posterior contaba todos los nodos con el mismo texto dentro de `.forms-container`, incluidos formularios ocultos que seguían abiertos; el log mostró tres coincidencias homónimas y el control falló por exigir un total global de uno.
- El snapshot GWT fijado confirma que `FlexTabBar` procesa `ONMOUSEDOWN` y `Space`, y que `FlexTabbedPanel` muestra/oculta los paneles asociados. La verificación debe quedar acotada al label visible elegido y al `.tab-pane` hermano con el mismo índice dentro de su `.tab-panel`. No usar un conteo global de textos repetidos ni tratar el foco como prueba suficiente.
- **Alcance observado:** el smoke ya había creado y pagado el gasto sintético `RCE/000001` por ARS 300; la lectura mostró `paidCount=1` y saldo ARS 200. La comprobación visual del resumen por categoría y del detalle no llegó a ejecutarse; por eso no se acepta todavía RCE-REPORT-01. Tampoco se atribuye el fallo al reporte LSF ni a los datos, porque el error se produjo en la aserción del inspector.
- **Corrección de harness incorporada:** la espera observa el candidato visible y comprueba la selección y la visibilidad del panel asociado dentro del mismo `FlexTabbedPanel`. La aceptación depende de una nueva ejecución nativa completa, no de que la corrección estática compile.


**Seguimiento RCE-REPORT-01 — workflow #732 (1 de diciembre de 2026):**

- Commit probado: `b53e2589e13bc24b76852a329e7a8751c328a16a`. Prevalidación compartida, validación PowerShell, compilación completa lsFusion/GWT/MyCompany 6.2 y preparación del runtime nativo macOS ARM64 pasaron.
- La UI seleccionó correctamente «Categorías» y «Detalle» dentro del mismo `FlexTabbedPanel`; el resumen por categoría encontró «Otros gastos operativos» y ARS 300 (`UI_CASH_EXPENSE_REPORT_CATEGORY_RECONCILED=true`). Por lo tanto, el falso negativo de pestañas homónimas de #730 quedó corregido.
- **Nuevo fallo funcional real:** la vista «Detalle» se había declarado `OBJECTS e = OutgoingPayment PIVOT`. La captura `rubrova-native-login-failure.png` muestra el editor de pivot con sus campos configurables, pero sin una dimensión/columna de filas colocada y sin registros visibles. El dato RCE/000001 existe y el resumen por categoría lo lee; el problema está en el tipo de vista predeterminada, no en el documento ni en la pestaña.
- **Corrección incorporada en esta revisión:** «Detalle» pasa a una grilla estándar lsFusion de sólo lectura, con fecha, numerador, turno, caja, categoría, descripción, estado e importe. Los pivots se conservan para «Evolución» y «Categorías», donde sí agregan valor analítico. El inspector ahora exige exactamente una `GRID(e)` visible, exactamente una fila de la fixture y los valores RCE/000001, ARS 300, RCE-OTR, SM/000001 y la caja.
- **Estado:** RCE-01a…RCE-01f continúa aceptado por #717. RCE-REPORT-01 sigue pendiente hasta que una nueva ejecución nativa complete la fila de detalle, regrese al POS y continúe el cierre/reinicio sin fallos. #732 no alcanzó esas etapas porque falló en la lectura visual de detalle. Linux/Docker quedaron omitidos.


**Seguimiento RCE-REPORT-01 — workflow #733 (1 de diciembre de 2026):**

- Commit probado: cc845436738406727824a0431d730a57c88f44b4. Prevalidación, validación PowerShell, compilación completa lsFusion/GWT/MyCompany 6.2, empaquetado y preparación del servidor nativo macOS ARM64 pasaron.
- **La corrección funcional del detalle sí pasó:** el smoke seleccionó «Categorías» y «Detalle»; concilió «Otros gastos operativos» y ARS 300; luego encontró una única fila real en GRID(e) con RCE/000001, turno SM/000001, caja de prueba, descripción, estado «Finalizado» e importe ARS 300. Se emitieron UI_CASH_EXPENSE_REPORT_DETAIL_GRID_RENDERED=true y UI_CASH_EXPENSE_REPORT_DETAIL_RECONCILED=true.
- **El fallo siguiente fue de sincronización del inspector:** después del clic para regresar a «Punto de venta», la pestaña GWT estaba abierta, pero la página aún mostraba «Cargando». El test inspeccionó inmediatamente los encabezados y encontró cero «Turno» visibles. La captura rubrova-native-login-failure.png y UI_FAILURE_BODY_TEXT muestran el spinner; no se registraron solicitudes HTTP fallidas ni errores HTTP. Por tanto, el fallo no demuestra que el turno o el POS hayan desaparecido.
- **Corrección de harness en la revisión siguiente:** esperar hasta que exista exactamente un encabezado visible h6.caption-panel-header «Turno», desaparezca el indicador «Cargando/Loading» y el estado permanezca estable en dos lecturas antes de emitir el marcador de retorno al POS. Se añade una regresión estática para impedir que el smoke declare el retorno antes de finalizar esa espera.
- **Estado:** el tramo RCE-REPORT-01 de resumen por categoría y grilla de detalle quedó demostrado en runtime nativo; el escenario completo sigue pendiente hasta repetir el smoke y comprobar retorno estable al POS, cierre y reinicio. No se acepta todavía la ejecución global #733, cuyo job macOS ARM64 concluyó failure. Los jobs opcionales Linux x86_64 y Docker/Linux quedaron skipped.

 
**Seguimiento RCE-01 — workflow #734 (1 de diciembre de 2026):**

- Commit probado: 66964a5e67507f10c5c0fb56dc048adc84bb6279. Prevalidación compartida, validación PowerShell, compilación lsFusion/GWT/MyCompany 6.2 y empaquetado pasaron. El runtime nativo macOS ARM64 inició y llegó al control del cierre con un gasto en borrador.
- **El bloqueo funcional se mostró correctamente:** la captura rubrova-native-login-failure.png muestra el MESSAGE nativo de lsFusion con «Hay gastos de caja en borrador. Pagalos o eliminá los borradores antes de cerrar el turno» y un único botón «Cerrar». La sesión no se cerró ni se descartó el borrador.
- **Fallo del test:** dismiss_ls_fusion_message no logró relacionar el texto visible con el cuerpo modal-body de modal.show y abortó. Su condición anterior exigía que el modal contuviera exactamente un modal-body en total; esa estructura no debe asumirse si quedan contenedores anidados durante transiciones GWT. No se registra un fallo de la regla beforeClose.
- **Corrección de harness:** recorrer los cuerpos visibles de cada modal y hacer match por el texto esperado; aceptar únicamente un modal coincidente y exigir dentro de éste un único botón visible, habilitado y rotulado exactamente «Cerrar». Si no coincide, imprimir diagnóstico de estructura, visibilidad, cuerpos y botones sin cerrar nada.
- **Estado:** el #734 sigue siendo failure; no completó el pago del gasto, el informe ni el cierre/reinicio. La prueba de la espera del POS de #733 avanzó hasta este control, y #734 confirmó visualmente el bloqueo. RCE-01a…RCE-01f continúa con su aceptación histórica #717; la ejecución actual debe repetirse para demostrar el flujo completo integrado.


**Seguimiento RCE-REPORT-01 — workflow #735 (1 de diciembre de 2026):**

- Commit probado: `823090687c1d5a26413a3d1ea893dfaebda18bfd`. Prevalidación, PowerShell, compilación completa lsFusion/GWT/MyCompany 6.2, empaquetado, Java 21 ARM64, PostgreSQL 18 ARM64, Chromium y arranque del servidor pasaron.
- **Corrección REP-103 confirmada por runtime:** el smoke ahora reconoce el MESSAGE nativo de `beforeClose`, verifica el botón neutral «Cerrar», lo descarta y confirma que el turno sigue abierto. Luego crea el gasto `RCE/000001`, lo marca Done, verifica un único egreso de ARS 300, ningún `IncomingPayment` espejo y el saldo de caja de ARS 500 a ARS 200. El resumen por categoría y la grilla de detalle también se conciliaron visualmente.
- **Nuevo fallo de harness, posterior al informe:** al volver a abrir el formulario Punto de venta, MyCompany conserva seleccionada la pestaña interna «Pantalla táctil». La pestaña «Turno» aparece visible en la barra de pestañas, pero su panel (y el encabezado `h6.caption-panel-header`) permanece oculto. El helper esperaba el encabezado sin activar primero esa pestaña; agotó 45 segundos aunque el POS estaba abierto y visible. La captura `rubrova-native-login-failure.png` muestra «Pantalla táctil» activa y «Turno» disponible.
- **Corrección siguiente:** cuando no haya encabezado «Turno» visible, el helper localizará la etiqueta exacta visible «Turno»; sólo si hay una coincidencia visible la activará y después esperará el encabezado, la ausencia de carga y dos lecturas estables. Más de una coincidencia visible seguirá siendo un error explícito. No cambia la lógica de caja ni llama al cierre por API.
- **Estado:** #735 permanece `failure`; el pago y el informe están demostrados en este run, pero la prueba no llegó al cierre normal y al reinicio posteriores. Linux/Docker opcionales quedaron `skipped`.


## Seguimiento RCE-01 / RCE-REPORT-01 — workflow #747 (1 de diciembre de 2026)

- [Ejecución #747](https://github.com/JavierGrecco/Rubrova/actions/runs/46693843251), SHA `54012e7dfbf6dc7bf0f1197aaff794f489eafe64`. Prevalidación compartida, Windows, build y empaquetado completos pasaron. El smoke se ejecutó sobre Linux x86_64 nativo, sin Docker y con egress bloqueado.
- El runtime inició y completó la preparación de inventario/POS. La prueba de venta `HRD/000001` por ARS 1.250 quedó conciliada. Las devoluciones parciales conservaron la cantidad remanente: el exceso fue rechazado, la unidad devuelta reingresó a stock y los reembolsos en efectivo/tarjeta se conciliaron. La prueba de reintegros acumulados rechazó el exceso, limpió el APPLY rechazado y verificó la concurrencia sin superar el cupo original. Estos pasos emitieron los marcadores de reconciliación de #747.
- RCE-01a/b/c parcial: se abrió `SM/000001` con fondo/saldo ARS 500 y desde la UI se creó `RCE/000001`, categoría `RCE-OTR`, importe ARS 300, nota «Gasto de prueba Rubrova CI - limpieza». La lectura independiente confirmó una línea Draft, `draftCount=1`, `paidCount=0`, `incomingMirrorCount=0` y saldo ARS 500.
- RCE-01d: el operador confirmó el intento de cierre desde la UI. MyCompany mostró el MESSAGE nativo de bloqueo por el gasto en Draft y un único botón neutral «Cerrar». La captura/log de browser registró el modal, el cuerpo visible y el botón.
- **Resultado de #747: failure del inspector, no aceptación del recorrido.** El helper no pudo asociar el texto esperado al locator del body aunque el diagnóstico DOM mostraba exactamente un modal/body/botón visibles. No se descartó el mensaje; no se continuó con el pago, informe, retorno, cierre normal ni reinicio. No declarar RCE-REPORT-01 aceptado con esta ejecución.
- **Corrección en main:** se reemplaza el filtrado fragmentado de locators por un único snapshot DOM que verifica visibilidad de ancestros, contenido y botón; se vuelve a comprobar la misma identidad antes de usar Playwright para pulsar «Cerrar»; se espera estado oculto, no detached. La prueba estática cubre estos contratos. Aún falta el nuevo smoke nativo para aceptar el comportamiento.
- Pendientes de aceptación de esta ficha: completar RCE-01d (mantener turno OPEN y Draft intacto), RCE-01e (pago una vez, saldo ARS 200, sin espejo), RCE-REPORT-01, retorno estable al panel Turno, cierre, reinicio y conciliación persistida. Permisos negativos, concurrencia de dos operadores, arqueo físico y compensación de gastos pagados siguen separados.


## Revalidación RCE-01 — #751 / #753 / #754 (1 de diciembre de 2026)

- [#751](https://github.com/JavierGrecco/Rubrova/actions/runs/46707853501): preflight, Windows, build y packaging pasaron; runtime Linux nativo arrancó y llegó a la UI. El fixture creó SM/000001 con ARS 500 y RCE/000001 por ARS 300 en Draft. La lectura independiente confirmó saldo ARS 500, paidCount=0 y ningún IncomingPayment espejo. El mensaje beforeClose apareció junto con botón Cerrar y se ve en la captura de fallo.
- #751 terminó failure por el inspector: no fue un fallo de la regla de negocio. El nuevo filtro comprobaba que cada ancestro tuviera dimensiones positivas y marcó oculto el contenido visible porque un wrapper sin caja propia permite dibujar overflow. No se pulsó «Cerrar»; no se alcanzaron pago, informe, cierre final ni reinicio.
- [#753](https://github.com/JavierGrecco/Rubrova/actions/runs/46720125513) terminó failure en preflight: 46/47 pruebas estáticas pasaron. La única aserción abarcaba helpers posteriores y rechazaba una lectura geométrica que no pertenecía a dismiss_ls_fusion_message. Se limitó el fragmento inspeccionado a la siguiente función.
- [#754](https://github.com/JavierGrecco/Rubrova/actions/runs/46720222536): preflight, Windows, compilación y empaquetado pasaron. El smoke Linux fue cancelado mientras esperaba el servidor (`HTTP=000` a 0/30/60 s), antes del arranque de la aplicación.
- **Estado de aceptación:** no aceptar todavía RCE-01d, RCE-01e ni RCE-REPORT-01. Requiere que una nueva corrida compile, arranque, mantenga el turno abierto tras rechazar el cierre, permita pagar una sola vez (saldo ARS 200 sin espejo), concilie categoría/detalle, retorne a la pestaña Turno, cierre normalmente y confirme persistencia tras reiniciar.

## Revalidación RCE-01 — #756 (1 de diciembre de 2026)

- [#756](https://github.com/JavierGrecco/Rubrova/actions/runs/46721808577) pasó preflight, Windows, build y packaging. Runtime nativo Linux x86_64 arrancó y autenticó. El servidor informó 158.842 ms.
- La UI abrió `SM/000001` con ARS 500 y creó `RCE/000001` por ARS 300 Draft. `beforeClose` mostró el MESSAGE esperado y el botón neutral «Cerrar»; el inspector verificó `elementFromPoint` y lo cerró. La lectura independiente confirmó sesión OPEN, Draft intacto y saldo ARS 500.
- El pago UI dejó `draftCount=0`, `paidCount=1`, `paidAmount=300`, `incomingMirrorCount=0` y saldo ARS 200. El informe mostró la categoría RCE-OTR y la fila de detalle con RCE/000001, turno SM/000001, caja e importe ARS 300. El retorno al POS activó Turno y comprobó sus marcadores de disponibilidad.
- La ejecución terminó failure al buscar la pestaña de ventas: Playwright `get_by_text(..., exact=True)` coincidió con dos nodos GWT retenidos. El snapshot visible muestra la pestaña operativa; el selector anterior no distinguía el tab del resto de los nodos con texto idéntico. No se llegó al cierre normal ni al reinicio. No es un error de caja/ledger.
- Se cambia el paso a `activate_open_form_tab(page, "Ventas del turno")`, que usa el tab real del FormsController y filtra por caption, visibilidad y contexto. La prueba estática valida el uso del helper y prohíbe el selector global anterior.
- **Aceptación:** #756 valida por separado el guard de cierre, pago y panel de informe. RCE-01 integrado sigue pendiente de volver a Ventas del turno, cerrar el turno con el gasto ya pagado, reiniciar y confirmar persistencia sin duplicados.

## Revalidación RCE-01 — #757 (1 de diciembre de 2026)

- [#757](https://github.com/JavierGrecco/Rubrova/actions/runs/46724559121) pasó preflight, validación Windows, build, packaging y arranque del runtime Linux nativo. Falló al evaluar la grilla de ventas tras activar el tab nativo correcto.
- El selector encontró dos nodos `GRID(si)`, pero la captura del POS muestra una sola grilla operativa visible con `HRD/000001`; el otro nodo está retenido por otra vista/formulario GWT. El fallo es una aserción del smoke (`coincidencias=2`), no prueba de doble venta ni de ledger duplicado.
- Los errores de negocio del log («The returned quantity...», «El total reintegrado...») son respuestas negativas de validaciones ensayadas, no la excepción final. Tampoco se observaron respuestas HTTP fallidas.
- **Corrección aplicada en `main`:** enumerar y diagnosticar todos los nodos, seleccionar con `is_visible()` la única grilla renderizada y mantener esa instancia durante la validación de filas. La prueba de regresión protege el conteo DOM separado del conteo visible.
- **Aceptación:** todavía no se ejecutaron desde este punto la devolución final de venta, el cierre normal del turno ni el reinicio con conciliación de persistencia. No aceptar RCE-01 integrado hasta superar esas comprobaciones.

## Revalidación RCE-01 — #758 (1 de diciembre de 2026)

- [#758](https://github.com/JavierGrecco/Rubrova/actions/runs/46729181377) pasó preflight, Windows, build y packaging. El runtime Linux arrancó y se conectó a la interfaz.
- La corrección de #757 quedó comprobada: de dos nodos `GRID(si)`, el smoke identificó una sola grilla visible y leyó exactamente la venta `HRD/000001`.
- El nuevo límite fue el botón nativo `PROPERTY(return(s,si))`: dos copias DOM, una oculta y otra visible/habilitada. El test falló por exigir un match DOM único, antes de accionar el botón. No fue error de ledger ni de la devolución misma.
- Se incorpora `find_unique_visible_return_action`, con diagnóstico de cada copia, selección fail-closed de exactamente una visible y verificación de habilitación. Se reutiliza en los dos caminos de prueba de devolución.
- **Aceptación:** queda pendiente superar el selector de acción, completar el flujo de devolución que corresponda, cerrar el turno ya sin Draft y reiniciar para comprobar persistencia. RCE-01 permanece abierto.

## Revalidación RCE-01 — #759 (1 de diciembre de 2026)

- [#759](https://github.com/JavierGrecco/Rubrova/actions/runs/46735452687) pasó preflight, Windows, build y packaging; runtime Linux arrancó.
- La selección de grilla y de Devolver pasó: hubo dos nodos `GRID(si)` con uno visible; dos botones `PROPERTY(return(s,si))` con uno visible/habilitado. La operación visible de devolución del caso Draft también quedó accionada en UI.
- El nuevo fallo ocurrió al inspeccionar el botón `PROPERTY(close(s))`: dos nodos DOM causaron strict-mode en `wait_for`, antes del click. La captura demuestra un solo botón «Cerrar turno» operativo visible. Por tanto no se ejecutó cierre ni reinicio y no hay aceptación de persistencia.
- La resolución de acciones nativas se generaliza y se vuelve fail-closed por visibilidad, etiqueta, habilitación y estado readonly; `click_exact_action` acepta duplicados DOM solo si exactamente uno es visible.
- **Aceptación:** quedan pendientes cierre normal, conciliación de importes y fechas, reinicio y relectura independiente sin duplicados.

## Prevalidación del resolver genérico — #760 (1 de diciembre de 2026)

- #760 terminó antes del build con 46/47 pruebas Node. La única aserción obsoleta esperaba el selector CSS literal de Devolver, eliminado al mover la resolución a `find_unique_visible_native_action`. Los tests Python de parches upstream (16) y `py_compile` pasaron.
- Se actualiza la regresión para proteger el contrato actual del resolver (container, caption exacto, visible único, habilitado y no readonly), sin acoplar la prueba al selector CSS interno.
- No hubo ejecución de runtime en #760. La evidencia de cierre normal y persistencia sigue pendiente.


## 14. Validación de autorización y comparación SQL — #1404 (19 de diciembre de 2026)

**Revisión vigente:** rama `work/cash-count-review-lock-integration`, HEAD `a61b3bd90d179a8666cf87df8c2c49474056debc`; PR [#23](https://github.com/JavierGrecco/Rubrova/pull/23) abierto en borrador. `main` permanece en `0e2ae20fa0a9608a892e45e64a2328e71a0f5b01`. La compilación de lsFusion 6.2, GWT y MyCompany 6.2, el empaquetado del runtime, diagnóstico Docker/Linux y smoke nativo Linux sin Docker terminaron en `success` en [platform run #1404](https://github.com/JavierGrecco/Rubrova/actions/runs/50453148411). El mapa documental también pasó en [run #802](https://github.com/JavierGrecco/Rubrova/actions/runs/50453148431).

### Aceptación de permisos en runtime

El smoke ejecutó las APIs temporales de la fixture con HTTP 200 y obtuvo:

| Escenario | Resultado |
|---|---:|
| Propietario, gerente, administrador de negocio, contador y auditor en su empresa/turno | Permitido |
| Gerente con rol únicamente en `mainRole(User)`, sin membresía directa `in` | Permitido |
| Cajero y administrador técnico | Denegado |
| Propietario de empresa distinta / empleado con empresa principal no coincidente | Denegado |
| Empresa del egreso distinta de la empresa del POS de la sesión | Denegado por el contrato del predicado |

La fixture confirma que el egreso de prueba existe y que su empresa coincide con la empresa de la sesión. El marker final fue `UI_CASH_EXPENSE_REPORT_ROLE_SCOPE_VERIFIED=true`. Las tres tablas/gráficos del informe se aplican al mismo predicado, y el smoke abrió el formulario y confirmó el estado `ready`. Las pruebas evalúan el predicado servidor con usuarios de fixture; no implican que se haya realizado una sesión visual separada de cada perfil.

### Comparación de los diagnósticos SQL

Se compararon los artefactos nativos de [#1403 / HEAD `5465ef2`](https://github.com/JavierGrecco/Rubrova/actions/runs/50330572057) y [#1404 / HEAD `a61b3bd`](https://github.com/JavierGrecco/Rubrova/actions/runs/50453148411). Cada run es una ejecución individual del smoke, no un benchmark controlado. La columna de variación es meramente descriptiva y no debe leerse como porcentaje de mejora.

| Métrica | #1403 | #1404 | Variación |
|---|---:|---:|---:|
| `SQLTimeoutException` total | 80 | 79 | −1 (descriptivo) |
| Timeouts clasificados como `OutgoingPayment` | 37 | 26 | −11 (mezcla de fixture no comparable) |
| Firmas SQL normalizadas únicas | 54 | 52 | −2 |
| Seguridad/autenticación/sesión | 15 | 20 | +5 |
| Metadata Reflection | 8 | 14 | +6 |
| Búsqueda de iconos | 9 | 8 | −1 |
| Costos/inventario | 8 | 8 | Sin cambio |
| Conflictos de serialización | 1 | 2 | +1 |

La comparación de SQL completo confirma el cambio estructural, no la desaparición de toda referencia: en consultas representativas de fixture de #1403 aparecen seis referencias a `Security_has_User_UserRole` (cinco roles financieros independientes y la excepción de propietario en el alcance de sucursal); en #1404–#1406 aparecen dos (el agregado financiero y esa misma excepción). El resumen sólo muestra los primeros 320 caracteres de cada firma; por tanto, que el fragmento visible no contenga `Security_has_User_UserRole` no demuestra que la sentencia completa carezca de esa relación. La reducción del contador de timeouts por categoría se debe interpretar con la relectura de fixture de la sección 15, no como una mejora de rendimiento.

**Límite de la conclusión (revisado tras #1406):** la categoría `outgoing_payment` agrupa SQL que contiene nombres de esa entidad; no identifica por sí sola un endpoint ni un recorrido productivo. La caída de 37 a 26 eventos no es un benchmark comparable: las cantidades de consultas emitidas por las APIs de fixture cambiaron entre revisiones y explican la mayoría de los eventos clasificados. La evidencia sólida de esta iteración es estructural —menos referencias duplicadas a la membresía de roles en el predicado—, no una reducción demostrada del tiempo de respuesta del informe. No se modifica el alcance de permisos para reducir cifras.

### Estado de aceptación

- **Aceptado para esta iteración:** la compilación; el contrato del predicado en runtime para perfiles permitidos/denegados; la vía `mainRole`; la denegación multiempresa; la aplicación del filtro a evolución, categorías y detalle; y la consolidación estructural de los cinco roles financieros en un agregado.
- **No aceptado como rendimiento productivo:** la variación 37 → 26 de `OutgoingPayment`; la cantidad está contaminada por llamadas de fixture y por cambios en la propia matriz de prueba. No equivale a 29,7 % menos latencia ni menos consultas para un comercio en operación.
- **Todavía pendiente:** capturar planes de ejecución del informe durante su sesión real (las consultas lsFusion usan relaciones temporales `dumb`/`t_N`, por lo que no alcanza con copiar el SQL del log y ejecutarlo después en otra conexión); separar el recorrido visual del informe de las APIs de prueba multiusuario; repetir con el mismo workload y revisar por separado Reflection, seguridad/sesiones e inventario; analizar la lista genérica `Invoicing.outgoingPayments`; y completar la matriz general de mínimo privilegio de `Security.securityPolicy`.
- **Integridad:** no se fusiona PR #23; `main` permanece sin cambios y el PR sigue en borrador.

## Revalidación posterior — #1405 (19 de diciembre de 2026)

La revisión documental `2cd6323` no cambió el código de la aplicación respecto de `a61b3bd`; el workflow volvió a compilar y ejecutar el mismo runtime desde el nuevo HEAD:

- [Platform run #1405](https://github.com/JavierGrecco/Rubrova/actions/runs/50459072512): prevalidación, Windows, compilación lsFusion 6.2/GWT/MyCompany 6.2, empaquetado, smoke nativo Linux sin Docker/egress y diagnóstico POS Docker/Linux: **success**.
- [Mapa documental #803](https://github.com/JavierGrecco/Rubrova/actions/runs/50459072505) y [planificador #183](https://github.com/JavierGrecco/Rubrova/actions/runs/50459072506): **success**.
- La fixture repitió las seis autorizaciones permitidas (propietario, gerente, administrador de negocio, contador, auditor y `mainRole`), las denegaciones de cajero/administrador técnico y la restricción de empresa principal. Marcadores `UI_CASH_EXPENSE_REPORT_ROLE_SCOPE_VERIFIED=true` y `UI_MAIN_ROLE_MEMBERSHIP_RESOLUTION_VERIFIED=true`. Los tres endpoints de fixture devolvieron HTTP 200.
- El SQL volvió a registrar 79 timeouts, de los cuales 26 se clasificaron como `OutgoingPayment`, exactamente los mismos totales que #1404. Distribución restante: icon search 11, inventory cost 10, Reflection 10, authentication/session/security 19, invoicing other 1 y other 2. No hay evidencia de una mejora global adicional.
- La lectura de las sentencias confirma la separación de responsabilidades: el filtro financiero agregado sigue evitando el OR de cinco `has()` independientes; se conserva el chequeo de membresía usado por la excepción de propietario al alcance de sucursal. Las comprobaciones multirol que siguen apareciendo en otros SQL pertenecen a consumidores diferentes —por ejemplo, solicitud/alcance del arqueo— y no deben quitarse por esta tarea.

**Decisión de rendimiento revisada tras #1406:** no se acepta una mejora de rendimiento localizada a partir de 37 → 26 timeouts `OutgoingPayment`, porque estos eventos proceden del workload automatizado del smoke nativo bajo el usuario sintético `CI Owner`, que mezcla distintas pantallas y acciones; además, la carga no fue idéntica entre revisiones. Los totales globales #1403–#1406 fueron 80, 79, 79 y 80. Se acepta únicamente el cambio estructural de seis a dos referencias de rol en consultas representativas, sin eliminar la excepción de propietario. No agregar índices ni simplificar permisos a partir de los conteos. Para evaluar rendimiento productivo hay que repetir exactamente el mismo recorrido del informe, capturar los planes mientras vive la sesión lsFusion (las relaciones temporales `dumb`/`t_N` no se pueden asumir disponibles en una conexión posterior) y vincular cada sentencia con su acción/formulario.


## 15. Relectura forense de SQL — #1403 a #1406 (19 de diciembre de 2026)

La comparación anterior necesita una precisión adicional después de revisar las sentencias completas de los cuatro artefactos, no sólo los contadores agregados.

| Run | Timeouts totales | Categoría `outgoing_payment` | Consultas de esa categoría con identidad/registro de fixture |
|---|---:|---:|---:|
| #1403 | 80 | 37 | 37 |
| #1404 | 79 | 26 | 26 |
| #1405 | 79 | 26 | 26 |
| #1406 | 80 | 26 | 26 |

El clasificador detecta el nombre `Invoicing_OutgoingPayment`, pero esa categoría por sí sola no identifica pantalla ni endpoint. Al revisar la línea de log completa (no sólo la sentencia SQL), los 37/37 eventos de #1403 y los 26/26 de #1404–#1406 llevan el prefijo de sesión sintética `CI Owner` del smoke nativo. Por tanto, todos pertenecen al workload automatizado de CI, no a sesiones de comercios en producción. Este contexto no demuestra que cada evento provenga de la API de permisos: el smoke también navega el POS y los formularios financieros. Los contadores 37 → 26 reflejan una diferencia en el SQL generado por distintas ejecuciones del smoke y **no son comparables como benchmark de producción**.

La forma SQL sí permite comprobar la consolidación del predicado. En las consultas representativas de #1403 aparecen seis referencias a `Security_has_User_UserRole`: cinco membresías separadas para los roles financieros y una adicional, necesaria, para la excepción de propietario en el alcance de sucursal. En los equivalentes de #1404–#1406 aparecen dos: una para esa misma excepción de sucursal y otra para el agregado financiero. No se eliminó la verificación de propietario ni la restricción de empresa/sucursal. Ésta es una mejora estructural verificable; no prueba por sí sola una reducción de latencia.

También se corrigió una limitación del reporte: `normalizedSqlTemplate` muestra sólo los primeros 320 caracteres de cada firma. Contar referencias de roles en ese fragmento podía ocultar las referencias posteriores. Desde la siguiente ejecución, `native_smoke_diagnostics.py` incluirá `securityHasUserRoleReferences` calculado sobre la sentencia completa, además de `outgoingPaymentTimeoutsByContext` para identificar SQL bajo el contexto de sesión CI sintética a partir del prefijo de log, aunque la sentencia no contenga un literal de fixture. Los valores literales y las identidades no se publican en el resumen.

**Criterio para la próxima medición:** ejecutar el informe como usuario autenticado normal y medir por separado Evolución, Categorías y Detalle; ejecutar las APIs de autorización multiusuario en una fase etiquetada distinta; capturar planes mientras las relaciones temporales de lsFusion siguen disponibles; y comparar varias repeticiones del mismo workload. Hasta entonces se acepta el cambio de forma SQL y de autorización, no una mejora de rendimiento productivo.

