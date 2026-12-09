# Ficha de integración — RubrovaRetailCashReconciliation

**Identificador real:** `MODULE RubrovaRetailCashReconciliation` · **Namespace:** `Retail`  
**Fuente:** [RubrovaRetailCashReconciliation.lsf](../../../extensions/lsfusion/RubrovaRetailCashReconciliation.lsf)  
**Dependencia:** `MyCompany` · **Consumidor:** `RubrovaPOSLocalization`  
**Autoridad del saldo:** MyCompany `Invoicing.Account` / `Payment.balance`  
**Estado:** fuente y despliegue incorporados; el runtime #1069 reveló que la acción POS se ejecuta pero no deja un conteo visible. Corrección y diagnóstico ampliado pendientes de aceptación.

## Alcance de esta iteración

Registra un conteo físico de control durante un turno POS abierto. No es aún el arqueo de apertura/cierre y no modifica el ledger.

- Denominaciones configurables por moneda, con clave, código, nombre, valor facial, versión, orden y estado.
- Al iniciar el conteo se copia el saldo actual de MyCompany y cada denominación a una cabecera y sus líneas.
- Las cantidades son enteras y no negativas; el sistema calcula total y diferencia. El cajero debe marcar la revisión de todas las denominaciones.
- Una diferencia distinta de cero requiere motivo.
- La confirmación vuelve a leer el saldo en una transacción nueva. Si cambió, conserva el intento como `STALE`; si coincide, confirma con usuario y hora mediante `APPLY SERIALIZABLE`.
- La creación vuelve a consultar los borradores dentro de `NEWSESSION` y aplica `APPLY SERIALIZABLE` antes de guardar. El siguiente conteo se enlaza al anterior no anulado. La colisión real entre dos altas simultáneas sigue pendiente de prueba; no se confía en una constraint sobre el agregado para resolverla.
- No crea `IncomingPayment`, `OutgoingPayment`, `Payment` ni ajustes contables.

## Estado de aceptación

La comprobación de borrador se efectúa dentro de la misma `NEWSESSION` de alta y la escritura solicita `APPLY SERIALIZABLE`. El aislamiento efectivo frente a dos altas concurrentes y frente a cobros/movimientos de caja aún debe aceptarse en runtime. Compilación lsFusion, UI real, reinicio/persistencia y autorización negativa por rol siguen pendientes. No integrar todavía con `beforeClose(Session)`: el cierre se ejecuta dentro de `NEWSESSION` y no es seguro abrir allí un conteo interactivo.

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

La configuración inicial de denominaciones es manual. La función no reemplaza un cierre de caja, no aprueba diferencias ni crea movimientos compensatorios.

## Incidencia de persistencia del alta POS — 9 de diciembre de 2026

El workflow [#1069](https://github.com/JavierGrecco/Rubrova/actions/runs/48335604508) reprodujo en Linux nativo y Docker el mismo fallo: tras pulsar `Nuevo conteo físico`, el API devolvió `countFound=0`, aunque el turno seguía abierto y la caja mantenía el saldo contable de ARS 200. Los dos logs registran inicio y fin de `rubrovaNewCashControlCount(p)` sin excepción. El job Docker es no bloqueante y su conclusión `success` no representa aceptación: su paso funcional también terminó en error.

La corrección agrupa la creación del encabezado `RubrovaCashCount`, la asignación de tipo, el snapshot de todas las denominaciones y `APPLY SERIALIZABLE` dentro del mismo bloque `NEW` de la operación. La transacción sigue dentro de `NEWSESSION` y vuelve a verificar que no haya otro borrador antes de crear.

El fixture temporal incorpora contadores globales y por POS/turno, cantidad de denominaciones activas, cuenta/moneda y números de sesión. El smoke verifica que el turno visible corresponda al de la fixture antes del click y exige un encabezado y tres líneas después. Esto permite detectar si el documento se creó fuera del turno esperado en lugar de reducir el fallo a un simple `countFound=0`.

**Pendiente:** build lsFusion 6.2, confirmación de alta en nativo y Docker, carga de denominaciones, conciliación ARS 190 vs snapshot ARS 200, confirmación con motivo, persistencia tras reinicio y prueba negativa de saldo cambiado. El conteo no debe crear ni alterar pagos, recibos ni el ledger.
