# Ficha de integración — RubrovaRetailCashExpenses

**Identificador real:** `MODULE RubrovaRetailCashExpenses` · **Namespace:** `Retail`  
**Fuente propia:** [RubrovaRetailCashExpenses.lsf](../../../extensions/lsfusion/RubrovaRetailCashExpenses.lsf)  
**Dependencias:** `MyCompany`, `Numerator`  
**Composición:** `RubrovaCustom` incorpora `RubrovaPOSLocalization`, que requiere esta extensión.  
**Autoridad de movimientos:** MyCompany `OutgoingPayment` + `Payment`; no crea una entidad ni un ledger paralelo.  
**Evidencia de runtime:** aceptación funcional RCE-01 agregada en commit `a10d30f`; workflow #708 todavía en ejecución al redactar esta ficha. No elevar a aceptado hasta que el smoke nativo termine en verde.

## 0. Resumen de integración — lectura de 2 minutos

La extensión registra egresos operativos pagados desde el efectivo del POS. El documento es un `OutgoingPayment` nativo, asociado al turno mediante `Retail.session(OutgoingPayment)`, con tipo de pago propio no interno y categoría `AnalyticAccount`. El usuario crea un borrador desde el POS y lo marca como pagado cuando el efectivo realmente sale. El borrador no debe reducir el saldo; el pago sí.

| Pregunta | Respuesta |
|---|---|
| Caso de uso | Registrar un gasto operativo en efectivo y asociarlo al turno POS |
| Punto de escritura | `rubrovaNewCashExpense(Pos)` y formulario nativo `Invoicing.outgoingPayment` |
| Confirmación del pago | `rubrovaMarkCashExpensePaid(OutgoingPayment)` |
| Lectura | Grilla `Gastos del turno`, documento y ledger `Payment` |
| Documento dueño | MyCompany `OutgoingPayment` |
| Clasificación | `AnalyticAccount` habilitada para el tipo `rubrova-cash` |
| Efecto económico | Un egreso de signo negativo al pasar a Done |
| Límite | No crea facturas de proveedor, deuda, comprobantes fiscales ni movimientos para gastos todavía no pagados |

## 1. Identidad, versión y composición

- **Módulo:** `RubrovaRetailCashExpenses`.
- **Namespace:** `Retail`.
- **Ruta:** `extensions/lsfusion/RubrovaRetailCashExpenses.lsf`.
- **REQUIRE:** `MyCompany, Numerator`.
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

Los textos es_AR se definen en `RubrovaPOSLocalization`. La extensión utiliza formularios, diálogos, sesiones y acciones nativas; no se comunica por HTTP con otros módulos de la misma instancia.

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
- Done requiere importe positivo, nota, categoría y sesión todavía abierta.
- El tipo tiene efectivo habilitado y banco, interpay y auto-creación de ingreso espejo deshabilitados.
- Un gasto Done no se puede borrar ni cancelar. Cancelarlo después de que el dinero salió falsearía la caja.
- `Payment.balance` suma movimientos activos; `OutgoingPaymentLedger.signedAmount` aporta `-amount`.

**Pendiente antes de producción:** una corrección posterior al pago debe ser un movimiento compensatorio enlazado al egreso original, con actor, motivo y permisos. No habilitar cancelación genérica.

## 8. Seguridad, permisos y auditoría

Las validaciones de negocio se ejecutan en el servidor: sesión válida, misma empresa, cuenta de efectivo del POS, importe positivo, nota y categoría obligatorios, turno abierto al pagar, ausencia de espejo y protección frente a eliminación/cancelación de un egreso pagado.

La extensión no define roles propios. Está pendiente verificar permisos negativos por rol, sucursal y empresa, visibilidad de las acciones y auditoría de actor/fecha/origen. Ocultar un botón en la UI no sustituye una autorización de servidor.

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
| Arqueo físico | No existe aquí | Módulo separado ligado a Session |
| Reporte de gastos | No se implementa aquí | Agregación por cuenta, categoría, turno y fecha |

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

Datos, moneda y unidades: importes sintéticos expresados en ARS; tolerancia de conciliación 0,001. La fixture prepara/lee datos; la edición y pago del gasto se hacen desde la UI nativa. La prueba no demuestra arqueo físico, permisos por rol ni corrección compensatoria.

**Estado observado en #714:** compilación, empaquetado y arranque del runtime nativo macOS ARM64 correctos. La UI creó y persistió el Draft `RCE/000001` por ARS 300, con nota, categoría `RCE-OTR`, cuenta de efectivo correcta, un gasto, cero pagos espejo y saldo ARS 500. Se confirmó también que `formOk()` cerró el diálogo de alta y que el documento apareció en la grilla.

Al intentar cerrar el turno, MyCompany aceptó la confirmación nativa «Cerrar turno» y ejecutó el hook `beforeClose`: el modal mostró «Hay gastos de caja en borrador. Pagalos o eliminá los borradores antes de cerrar el turno», mientras la pantalla conservó el estado «Abierto». El run falló después porque el helper del test trató ese modal informativo `MESSAGE` como si fuera una confirmación `CONFIRM` y buscó un botón `btn-primary`. La captura real muestra que el modal informativo ofrece un único botón neutral «Cerrar». Por eso el fallo #714 es del harness de UI, no evidencia de que el hook de cierre esté mal; sin embargo, la fixture de lectura del estado posterior al intento no se ejecutó y RCE-01d aún debe validarse en el siguiente run.

**Corrección incorporada:** el helper ahora exige exactamente un botón visible, habilitado y rotulado «Cerrar», lo pulsa y exige que el modal desaparezca. Sólo después consulta la fixture independiente para demostrar que la sesión continúa OPEN, conserva el Draft y no altera el saldo. Se agregaron guardas estáticas que impiden volver a confundir `MESSAGE` con `CONFIRM`.

RCE-01b/c tienen evidencia positiva; RCE-01d tiene evidencia visual del hook, pendiente de reconciliación de estado tras descartar el mensaje; RCE-01e/f siguen pendientes de ejecución. No se cambió la lógica comercial ni se relajaron restricciones. Los diagnósticos Linux/Docker con estado `skipped` no se cuentan como aprobados.


## 12. Decisión reuse-first y plan

| Alternativa | Decisión | Motivo |
|---|---|---|
| Nativo configurable | Reutilizar | `OutgoingPayment`, `Payment`, `Account`, `Session`, `AnalyticAccount` ya existen |
| Extensión nativa | Elegida | Aporta tipo, categorías, acción POS y hook de cierre |
| Adaptador externo | No aplica | No hay proveedor externo |
| Clase/ledger propio | Rechazado | Duplicaría documento, sesión y saldo |
| Parche upstream | No necesario | La brecha está en la composición funcional de Rubrova |

**Cambios explícitamente prohibidos:** escribir directamente en tablas del ledger, crear otra cuenta de saldo, sumar gastos a `SessionPayment` de ventas/devoluciones o convertir depósitos/retiros espejo en gastos.

Próximos pasos: completar RCE-01; diseñar compensación auditada; probar permisos/concurrencia; abordar el arqueo físico por separado; incluir gastos en reportes conciliados sin duplicar costos de inventario.

## 13. Relaciones y rutas de lectura

- [PosDashboardCash](PosDashboardCash.md): depósitos/retiros internos, pagos espejo y diferencia entre saldo y arqueo.
- [Session](Session.md): apertura, cierre y hooks.
- [Pos](Pos.md): empresa, caja lógica y cuenta.
- [Mapa Retail/POS/sesiones](../MYCOMPANY_6_2_RETAIL_POS_SESSIONS_MAP.md).
- [Mapa de facturación, pagos y cuentas](../MYCOMPANY_6_2_INVOICING_LEDGER_MAP.md).
- [Seguridad](../../SECURITY_POSTURE.md) y [resiliencia](../../INTEGRATION_RESILIENCE_AND_ERROR_HANDLING.md).
- [Plantilla de integración](../MODULE_INTEGRATION_PASSPORT_TEMPLATE.md).
