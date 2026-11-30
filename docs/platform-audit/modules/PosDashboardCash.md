# Ficha de integración — PosDashboardCash

**Identificador real:** `MODULE PosDashboardCash` · **Namespace:** `Retail`  
**Fuente fijada:** MyCompany 6.2 · commit `d21ca6978717b98b6300d90267f9767db7414008`  
**Fuente principal:** [PosDashboardCash.lsf](../../../vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/cash/PosDashboardCash.lsf)  
**Configuración inicial:** [PosDashboardCashInitial.lsf](../../../vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/cash/PosDashboardCashInitial.lsf)  
**Composición:** incluido en el cierre estático de `RubrovaCustom` (catálogo CI del snapshot; 719 módulos resueltos).  
**Evidencia:** lectura de fuente y catálogo estático. No equivale a aceptación de depósitos/retiros en runtime, gastos, arqueo ni conciliación.

## 0. Resumen de integración — 2 minutos

`PosDashboardCash` agrega al tablero del POS dos operaciones: depositar efectivo y retirar efectivo. Cada operación crea un pago nativo ya marcado como terminado y le asigna la sesión abierta del POS. La configuración inicial conecta los tipos de ingreso y egreso con pagos espejo automáticos entre la caja del POS y otra cuenta de la empresa.

**No es un módulo de gastos ni de arqueo.** La transferencia de dinero entre la caja del POS y la cuenta central no debe contabilizarse como gasto operativo. Tampoco se encontró en este módulo una captura de efectivo contado, diferencia de arqueo, motivo de diferencia ni aprobación de cierre.

| Pregunta | Respuesta |
|---|---|
| Responsabilidad | Operaciones manuales de depósito/retiro de efectivo desde el dashboard POS |
| Datos propios | Ninguna clase/documento propio; extiende formularios y añade asociaciones `Session` a pagos entrantes/salientes |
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
- No demuestra un informe de gastos por categoría/turno ni un reporte de arqueos.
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
| Turno | `Session` | Apertura, cierre y POS; no contiene campos de arqueo físico |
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

## 5. Gastos: capacidad nativa reutilizable y brecha

La fuente incluye `OutgoingPayment`, `OutgoingPaymentType` y `OutgoingPaymentAnalyticAccount`. Este último permite habilitar cuentas analíticas para tipos de pago y asignar una cuenta analítica al pago saliente; la cuenta puede pertenecer a una jerarquía `AnalyticAccount`.

Esto constituye un **candidato reuse-first** para clasificar egresos como servicios, alquiler, flete, mantenimiento o insumos. Sin embargo, la lectura estática no demuestra un flujo POS de gastos porque:

1. `PosDashboardCash` no crea pagos salientes de gasto: crea transferencias preconfiguradas.
2. La acción nativa `withdraw` asigna explícitamente los tipos internos de transferencia.
3. La asociación `Session` que añade este módulo está declarada para los pagos de depósito/retiro; no se observó aquí un vínculo general entre cualquier `OutgoingPayment` y la sesión.
4. Una cuenta analítica clasifica el pago, pero no demuestra por sí misma proveedor, comprobante interno, autorización, adjunto, centro de costo, ni un reporte de gasto conciliado.

**Decisión provisional:** investigar y probar el pago saliente y su clasificación analítica antes de crear una entidad de gasto nueva. Si puede extenderse el formulario/acción nativa y asociarse con la sesión mediante un hook seguro, preferir esa extensión. Sólo crear un módulo propio si la fuente y el runtime demuestran que faltan datos/estados esenciales. No reutilizar `withdraw` ni los tipos `depositpos/withdrawpos` para gastos.

## 6. Arqueo físico: brecha demostrada

La ficha `Session` de la versión fijada contiene `openingDateTime`, `closingDateTime`, POS y número; la acción de cierre asigna la fecha/hora, llama a `beforeClose`, aplica la sesión y luego ejecuta `afterClose`. `SessionPayment` resume importes asociados al turno y medios de pago.

En las fuentes revisadas no se encontró un campo ni un flujo que registre:

- efectivo inicial contado/fondo de apertura;
- ventas cobradas en efectivo, depósitos, retiros y gastos separados para calcular efectivo esperado;
- contado físico por denominación;
- diferencia firmada;
- explicación obligatoria, operador y fecha/hora;
- aprobación/recuento y cierre condicionado por diferencia.

No afirmar que el arqueo está implementado porque exista `cashBalance` o porque el smoke actual diga `UI_SESSION_CASH_RECONCILED=true`: ese marcador demuestra el escenario sintético que ejecutó el smoke, no un conteo físico informado por una persona.

## 7. Formularios, permisos y comunicación

| Elemento | Fuente/comportamiento | Límite |
|---|---|---|
| Diálogo `inputMoney` | Captura un número decimal | Se usa para un único importe positivo |
| Acción `deposit` | Crea `IncomingPayment` | Requiere sesión abierta y tipo/cuenta configurados |
| Acción `withdraw` | Crea `OutgoingPayment` | Es transferencia según los tipos iniciales; no gasto |
| Panel POS | Muestra `cashBalance`, lista depósitos y retiros | No presenta arqueo físico |
| `afterDeposit` / `afterWithdraw` | Hooks abstractos tras APPLY exitoso | Revisar overrides reales antes de agregar otra extensión |
| Seguridad | Depende de permisos MyCompany sobre formularios, acciones, pagos, POS y cuentas | No se ha probado autorización negativa por rol/empresa en runtime |

La acción utiliza controles nativos `DIALOG`, `NEWSESSION` y `APPLY`. La integración interna debe seguir en lsFusion; no introducir HTTP entre módulos de la misma instancia ni escribir tablas directamente.

## 8. Diseño previo de iteraciones y aceptación

Los importes siguientes son **datos de prueba propuestos**, no resultados ya observados. Todas las pruebas deben ejecutarse con una empresa, moneda ARS y cuentas aisladas de CI.

| ID | Estado inicial y datos | Acción / mecanismo | Resultado esperado e invariantes |
|---|---|---|---|
| CASH-01 | Cuenta central ARS 100.000; cajón POS ARS 10.000; turno abierto | Depósito ARS 5.000 por acción UI nativa | Caja POS 15.000; cuenta central 95.000; total conjunto 110.000; un par vinculado; depósito asociado al turno |
| CASH-02 | Resultado CASH-01; misma sesión abierta | Retiro ARS 2.000 por acción UI nativa | Caja POS 13.000; central 97.000; total conjunto 110.000; contrapartida espejo única |
| CASH-03 | Cuenta POS ARS 13.000; pago saliente no interno configurado para categoría Servicios | Crear pago saliente ARS 3.500 y asignar categoría por mecanismo nativo; comprobar si puede ligarse al turno sin duplicar ledgers | Caja POS 9.500; central sin contrapartida automática; gasto clasificable y trazable. La prueba debe determinar si la asociación a Session es extensible o requiere un módulo propio |
| CASH-04 | Cuenta con `allowNegative = FALSE`, saldo ARS 1.000 | Intentar egreso ARS 1.001 | Rechazo del ledger; saldo sin cambios; sin contrapartida huérfana |
| CASH-05 | Depósito/retiro terminados y ambos lados enlazados | Cancelar por el mecanismo permitido | Ambos lados dejan de impactar saldo una sola vez; no quedan pagos espejo activos |
| CASH-06 | Sesión abierta y pagos CASH-01/CASH-02/CASH-03 persistidos | Reiniciar el runtime y volver a consultar sesión, pagos y cuentas | Identidades, estados, asociación y saldos conservados sin duplicados |
| CASH-07 | Saldo esperado de efectivo ARS 13.000; operador cuenta ARS 12.500 | Registrar arqueo por UI | Diferencia -500, usuario, hora y motivo obligatorios; no crear ajuste automático no aprobado |
| CASH-08 | Arqueo con diferencia abierta de -500 | Recuento ARS 13.000 y cierre autorizado / o rechazo según política | Historial de ambos conteos preservado; cierre refleja la aprobación y la diferencia final, sin borrar el primer conteo |
| CASH-09 | Usuario de caja sin permiso de aprobar retiros ni diferencias | Intentar crear egreso/cambiar arqueo/aprobar cierre | Rechazo en servidor, no sólo botón oculto; ningún ledger alterado |

**Criterio de aceptación:** conciliar por cuenta, pago origen, pago espejo, estado, turno y fecha de corte; reiniciar y volver a conciliar. Un HTTP 200, una grilla visible o la compilación no bastan.

## 9. Decisiones de diseño para el próximo incremento

1. Mantener `PosDashboardCash` como propietario de las acciones nativas de transferencia de efectivo.
2. Diseñar gastos como pagos salientes reales, separados de transferencias internas, y estudiar primero `OutgoingPaymentAnalyticAccount`; no duplicar pagos ni saldos.
3. Definir un modelo explícito de conteo/arqueo ligado a `Session`, con detalle por medio y denominación, operador, fechas, diferencia, motivo, recuentos y aprobación.
4. Definir política de fondo inicial y de efectivo esperado: saldo inicial validado + cobros en efectivo + depósitos − retiros − gastos pagados en efectivo − reintegros en efectivo, sin sumar movimientos no efectivo.
5. Definir si el cierre se bloquea ante diferencias o requiere una aprobación excepcional; registrar la decisión y sus permisos.
6. Sólo entonces implementar hooks/extensiones, fixtures y UI; hacer aceptación runtime de operaciones, concurrencia, cancelación, reinicio e informes.

## 10. Relaciones y lecturas obligatorias

- [Session](Session.md): apertura/cierre y hooks.
- [Pos](Pos.md): POS, empresa y configuración de cuentas.
- [Retail/POS/sesiones](../MYCOMPANY_6_2_RETAIL_POS_SESSIONS_MAP.md): mapa funcional retail.
- [Facturación, pagos y cuentas](../MYCOMPANY_6_2_INVOICING_LEDGER_MAP.md): `Payment`, `Account`, `IncomingPayment`, `OutgoingPayment` y ledgers.
- Fuentes: `PosDashboardCash.lsf`, `PosDashboardCashInitial.lsf`, `Session.lsf`, `SessionPayment.lsf`, `OutgoingPayment.lsf`, `OutgoingPaymentType.lsf`, `OutgoingPaymentAnalyticAccount.lsf`, `AnalyticAccount.lsf`, `Payment.lsf`, `IncomingPaymentLedger.lsf`, `OutgoingPaymentLedger.lsf`, `IncomingPaymentOutgoing.lsf`, `OutgoingPaymentIncoming.lsf`.
- [Plantilla de pasaporte](../MODULE_INTEGRATION_PASSPORT_TEMPLATE.md), [seguridad](../../SECURITY_POSTURE.md) y [resiliencia](../../INTEGRATION_RESILIENCE_AND_ERROR_HANDLING.md).

## 11. Estado

**Fuente revisada / composición estática confirmada.** Los depósitos y retiros existen como pagos nativos y se enlazan con la sesión. Los tipos iniciales generan pagos espejo, por lo que el flujo es una transferencia entre cuentas de la empresa.

**No aceptado en runtime:** depósitos/retiros completos con conciliación de ambas cuentas, cancelación de ambos lados, pagos con autorización negativa, reinicio, permisos y concurrencia.

**No implementado ni aceptado en esta ficha:** gastos operativos POS asociados al turno, fondo inicial como dato de apertura, arqueo físico, diferencia/motivo/aprobación y reporte conciliado de gastos/caja.

No se propone parchear MyCompany upstream en esta etapa. La ruta preferida es extensión nativa después de cerrar el contrato y las pruebas de aceptación.
