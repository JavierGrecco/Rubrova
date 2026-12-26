# Ficha de integración — RubrovaRetailRoles

**Identificador real:** `MODULE RubrovaRetailRoles` · **Namespace:** `Retail`  
**Fuente:** [RubrovaRetailRoles.lsf](../../../extensions/lsfusion/RubrovaRetailRoles.lsf)  
**Dependencias directas:** `MyCompany`, `SystemEvents`, `RubrovaCustomerTicket`, `RubrovaAuditTrail`  
**Composición:** `RubrovaCustom` lo requiere directamente; `RubrovaRetailCashReconciliation` también lo requiere y `RubrovaPOSLocalization` compone ese flujo para el POS.  
**Estado:** catálogo de diez roles y alcance comercial por empresa/sucursal/POS/turno implementados en fuente. El smoke nativo [#1311 del 16/12/2026](https://github.com/JavierGrecco/Rubrova/actions/runs/49829603196), sobre HEAD `2118cbbb`, volvió a aprobar el flujo POS, el arqueo y la persistencia offline. Confirmó revocación separada de POS/turno, denegación de acciones derivadas y, tras reinicio, el conteo `STALE` con un evento de auditoría persistido. Esto no constituye RBAC general de mínimo privilegio: el gobierno de membresías `UserRole`, los permisos de navegación/acciones/datos y los consumidores de crédito/mayorista/consignación siguen pendientes.

## Semántica nativa de navegación — REP-251

La política de navegación utiliza `dataPermission(UserRole, NavigatorElement)` y su valor efectivo `permission(UserRole, NavigatorElement)`, heredado del padre más cercano. MyCompany/lsFusion 6.2 sincroniza los padres en el arranque: `initReflectionTask` espera a `prereadSecurityPoliciesTask`, que depende de `syncNavigatorElementParentsTask`, después de sincronizar los elementos. La rutina reconstruye el árbol desde `NavigatorElement.getChildrenList()`.

**Aceptación runtime:** el smoke [#1399](https://github.com/JavierGrecco/Rubrova/actions/runs/50324620419), HEAD `e07b59b`, aceptó el catálogo schema 8: 215 elementos en 27 namespaces; 214 relaciones padre/hijo y un único root (`System.root`), sin padres desconocidos. Se comprobaron 2.150 pares rol/navegación (10 × 215), completos y sin duplicados. Todos tienen regla directa vacía y permiso efectivo `default`.

El motor Java combina políticas de todos los roles activos con concesión prevalente: una concesión de cualquier rol habilitado prevalece sobre denegaciones de otros; si ninguno decide, el resultado queda permitido. Por ello no se puede usar `Forbid` en un rol como veto de un `Permit` de otro. La matriz general sigue sin configurar.

## Evidencia runtime de política nativa — REP-250 / REP-251

En el smoke [#1399 del 18/12/2026](https://github.com/JavierGrecco/Rubrova/actions/runs/50324620419) se cubrieron los diez SID `rubrova_*` y los 14 `PropertyGroup`: 140 pares completos, cero reglas directas en las cuatro dimensiones y valor efectivo `default`. La sonda de overrides `ActionOrProperty` devolvió cero filas con regla directa. El artefacto schema 8 contabiliza 8.533 propiedades, 29.894 acciones y 215 elementos de navegación. La prueba de membresía confirmó el camino alternativo `mainRole(User)` → `has(User, UserRole)`.

**Conclusión:** los diez roles existen como registros nativos, pero no tienen una matriz de mínimo privilegio configurada en `Security.securityPolicy`. La auditoría de navegación/elementos está aceptada como inventario, no como autorización. Los predicados de negocio de Rubrova son otra capa y no sustituyen esa matriz. No se debe presentar RBAC general como terminado ni conceder carpetas/hojas basándose solamente en el SID.

## Deuda operativa hallada en #1399 — REP-252

El smoke terminó en `success`, pero el artefacto de logs conserva 82 `SQLTimeoutException`, siete conflictos `UPDATE_CONFLICT`, un conflicto de serialización, cuatro intentos de crear la base ya existente y dos referencias tempranas a `dumb`. Entre las firmas recurrentes destacan 30 consultas/proyecciones que cruzan `OutgoingPayment` con empresa/POS/sesión, nueve de iconos, ocho de inventario/costo y seis de metadata Reflection. No son una prueba de exposición ni una denegación incorrecta; requieren asociar SQL con formularios, propiedades, acciones y arranque antes de tocar rendimiento o autorización.

## Revalidación integral del runtime — workflow #1555, 26 de diciembre de 2026

La ejecución [#1555 / run `51952339887`](https://github.com/JavierGrecco/Rubrova/actions/runs/51952339887), sobre HEAD `af770bbc9ca99dddf41ecb66d780b0e167c4878c`, terminó en `success` en el segundo intento. La prevalidación, Windows, compilación lsFusion 6.2 + MyCompany 6.2 + GWT, diagnóstico Docker/Linux y smoke nativo Linux x86_64 finalizaron correctamente; macOS ARM64 quedó `skipped`. El job nativo se ejecutó sin Docker.

**Aceptación funcional del segundo intento:**

- `RUBROVA_NATIVE_POS_ACCEPTANCE=passed`, `RUBROVA_NATIVE_UI_SMOKE=passed`, `RUBROVA_NATIVE_POSTGRES_BACKUP_RESTORE=passed`, `RUBROVA_NATIVE_RESTART_PERSISTENCE=passed`, `RUBROVA_NATIVE_DEMO_ACCEPTANCE=passed` y `RUBROVA_NATIVE_SMOKE=passed`.
- La orden `ZKP/000005` se llevó a recepción `PIC/000005`: 10 unidades recibidas, costo contabilizado ARS 4.000, orden pendiente 0 y stock final 10, desde stock inicial 0.
- La sesión `SM/000001` quedó cerrada. La fixture conservó una venta y una devolución de ARS 1.250 cada una; saldo de caja conciliado ARS 3.199.
- Se persistieron dos egresos pagados por ARS 301 y movimientos espejo de caja central: ingreso ARS 5.000 y retiro ARS 2.000. El backup/restore de PostgreSQL también fue aceptado.
- El conteo confirmado conservó snapshot y ledger observado de ARS 200, total contado ARS 190 y diferencia -ARS 10, con revisor distinto del operador. El conteo desactualizado conservó snapshot ARS 200, saldo observado ARS 199, estado `STALE`, identidad/fecha del revisor y un evento de auditoría; no quedó bloqueo de borrador activo.
- La revocación POS/turno quedó persistida: el cajero no tenía ninguno de los dos alcances, el gerente no podía aprobar el turno revocado y se mantuvo un evento de auditoría por ámbito.

El artefacto [rubrova-native-runtime-smoke del intento 2](https://github.com/JavierGrecco/Rubrova/actions/runs/51952339887/artifacts/17915512473) incluye capturas, logs de interfaz, diagnóstico SQL y catálogo runtime de Security/Reflection.

**Diagnóstico SQL del mismo runtime (no bloqueante en CI, pero pendiente de explicación antes de producción):**

| Indicador | Resultado |
|---|---:|
| `SQLTimeoutException` | 79 |
| `UPDATE_CONFLICT` | 7 |
| Conflictos de serialización | 1 |
| Sentencias canceladas por petición | 53 |
| Base ya existente durante inicialización | 4 |
| Referencias tempranas a `dumb` | 2 |

Los 79 timeouts se clasificaron en 27 consultas `OutgoingPayment` (las 27 atribuidas a fixtures del smoke; cero sin atribución), 18 de autenticación/seguridad de sesión, 12 de inventario/costo, 10 de búsqueda de iconos, 9 de Reflection/metadatos, 1 de facturación y 2 de otras categorías. En el log de conflicto aparecen escrituras sobre la fecha del sistema, el numerador y el bloqueo del borrador de arqueo. El artefacto no correlaciona cada excepción con una interacción final de usuario ni demuestra por sí mismo una denegación incorrecta; tampoco permite marcar los timeouts como inocuos. Deben analizarse por firma, usuario, fase y formulario antes de cambiar índices, fórmulas, concurrencia o límites de espera. No se aumentan timeouts sólo para ocultar estas observaciones.

**Alcance:** esta ejecución acepta los recorridos de fixture descritos y su persistencia después del reinicio. No acepta el gobierno productivo de membresías `in`/`mainRole`, el RBAC general de mínimo privilegio ni los consumidores reales de crédito/fiado, mayorista y consignación. Mantener esos gates abiertos; el smoke verde no convierte la instalación en una versión lista para producción.

## Responsabilidad y límites

`RubrovaRetailRoles` separa dos preguntas:

- **Qué puede intentar hacer una persona:** predicados derivados de sus membresías `UserRole`.
- **Dónde puede hacerlo:** autorizaciones comerciales por empresa, sucursal, caja/POS y turno, vinculadas a `MasterData.Employee`.

El módulo reutiliza `Employee`/`CustomUser`, `UserRole`, `Session`, `Pos`, `MasterData.Company` y `RubrovaRetailStore`. No crea una identidad ni una tabla paralela de usuarios. Tampoco configura por sí solo una matriz completa de permisos de navegación, acciones, propiedades o datos; la existencia de un SID de rol no restringe automáticamente la aplicación al mínimo privilegio.

**Decisión de reutilización:** la membresía de empleado se administra en el formulario nativo `employee` de MyCompany y la política de acceso se configura en `securityPolicy` de lsFusion. Los perfiles `rubrova_*` son objetos `UserRole` nativos. El próximo trabajo es configurar y probar `dataPermission`, `dataPermissionView`, `dataPermissionChange`, `dataPermissionEditObjects`, `dataPermissionGroupChange` y `disableRole` en el motor existente, no crear otra tabla ni otro formulario de roles. Cualquier protección de altas/revocaciones debe actuar sobre las propiedades nativas `in(CustomUser, UserRole)` y `mainRole(User)`.

**Límite importante:** `UserRole` y las políticas de `Security` son globales por usuario/rol; `Employee.legalEntity` representa una empresa principal. La asignación contextual distinta por empresa sólo se evaluará si el producto requiere realmente roles diferentes para la misma persona en varias empresas y el modelo nativo no alcanza. No es parte de la implementación base.

## Catálogo de roles

`onStarted()` invoca `createSystemUserRoles()` y crea idempotentemente los diez `UserRole` de Rubrova por `userRoleSID`. La inicialización no reasigna ni reescribe membresías existentes.

| SID | Etiqueta | Alcance de los predicados de este módulo |
|---|---|---|
| `rubrova_cajero` | Cajero | Puede solicitar crédito/fiado y pedir conteo físico; no aprueba conteos. |
| `rubrova_vendedor` | Vendedor | Puede solicitar crédito/fiado y pedir conteo físico; no aprueba conteos. |
| `rubrova_encargado` | Encargado | Puede aprobar crédito/fiado con separación de solicitante, solicitar conteo y administrar la política de consignación; no aprueba conteos físicos. |
| `rubrova_gerente` | Gerente | Puede aprobar crédito/fiado, solicitar y aprobar conteos físicos, y administrar políticas de crédito, mayorista y consignación. |
| `rubrova_administrador` | Administrador de negocio | Puede aprobar crédito/fiado y administrar políticas de crédito, mayorista y consignación; no recibe permiso de conteo físico por estos predicados. |
| `rubrova_propietario` | Propietario | Puede administrar alcance de su empresa, solicitar/aprobar conteos y utilizar los predicados de crédito, mayorista y consignación. |
| `rubrova_deposito` | Depósito / Compras | Rol declarado; no está incluido en los predicados de crédito, conteo, aprobación ni políticas descritos arriba. |
| `rubrova_cocina` | Preparación / Cocina | Rol declarado; no está incluido en los predicados de crédito, conteo, aprobación ni políticas descritos arriba. |
| `rubrova_contador` | Contador | Rol declarado; no está incluido en los predicados de crédito, conteo, aprobación ni políticas descritos arriba. |
| `rubrova_auditor` | Auditor | Rol declarado; no está incluido en los predicados de crédito, conteo, aprobación ni políticas descritos arriba. |

**Importante:** esta tabla describe únicamente los predicados definidos aquí. No es una matriz de acceso de la interfaz ni prueba que todos los flujos comerciales consuman cada predicado.

## Predicados y reglas de autorización

- `rubrovaIsCashier`, `rubrovaIsSeller`, `rubrovaIsSupervisor`, `rubrovaIsManager`, `rubrovaIsBusinessAdministrator`, `rubrovaIsOwner`, `rubrovaIsWarehouse`, `rubrovaIsKitchen`, `rubrovaIsAccountant` y `rubrovaIsAuditor` consultan la membresía `has(User, userRoleSID(...))`.

La función nativa `has(User, UserRole)` puede resultar verdadera por la asignación directa `in(CustomUser, UserRole)` o por `mainRole(User)`, que se incorpora mediante `overIn`. La misma propiedad `in` se expone en dos pantallas upstream: `MasterData.Employee` mediante `PROPERTIES(e,ur) in` y `Security.customUser` mediante `PROPERTIES(u, ur) in`; ambas escriben la misma relación nativa, no dos catálogos. El rol principal llega a `has()` por otra entrada (`mainRole(User)` → `overIn`), por lo que proteger sólo la edición de `employee` o sólo `in` no cubriría toda la membresía efectiva.

El barrido dirigido de 115 archivos LSF de identidad/seguridad/empleados/importación no encontró una escritura de `mainRole`; el guard estático CI también la busca en los 868 archivos LSF, pero esa detección no equivale a un parser completo ni a una barrera server-side. El gobierno pendiente debe cubrir ambas entradas y cualquier canal real de escritura, sin inventar un writer alternativo que la fuente inspeccionada no demuestra. La fixture CI mantiene once asignaciones `in` porque prueba diez perfiles y un segundo contador con el mismo rol en otra empresa; el inventario estático espera quince escritores en total junto con los tres del bootstrap técnico y el de la demo aislada.
- `rubrovaCanRequestCredit` incluye cajero, vendedor, encargado, gerente, administrador de negocio y propietario. `rubrovaCanApproveCredit` incluye encargado, gerente, administrador de negocio y propietario. La variante de dos argumentos exige que aprobador y solicitante sean personas distintas.
- `rubrovaCanRequestCashCount` incluye cajero, vendedor, encargado, gerente y propietario. `rubrovaCanApproveCashCount` se limita a gerente y propietario. Sus variantes con operador/turno añaden separación de funciones y alcance de sesión.
- `rubrovaCanManageCreditPolicy` y `rubrovaCanManageWholesalePolicy` incluyen gerente, administrador de negocio y propietario. `rubrovaCanManageConsignment` incluye encargado, gerente, administrador de negocio y propietario.

**Límite de uso:** las variantes de un argumento son clasificadores de rol, no autorización suficiente para una operación comercial. El módulo ahora expone variantes con `MasterData.Company` para solicitar/aprobar crédito y administrar políticas de crédito, mayorista y consignación. La aprobación de crédito exige que aprobador y solicitante sean identidades distintas y que ambos tengan empleado activo en la empresa principal indicada. El consumidor debe pasar la empresa derivada del documento/operación, nunca una empresa libre elegida por el cliente.

Los predicados de crédito/fiado, crédito mayorista y consignación están definidos, incluidas sus variantes con empresa, pero el barrido actual no identifica todavía acciones o constraints comerciales que los invoquen. Por eso aún no son controles efectivos de esos procesos. No deben presentarse como tales hasta que cada flujo los consuma server-side con solicitante, documento, alcance y auditoría.

## Catálogo runtime de Security/Reflection

**REP-247 + REP-248 aceptados en runtime — plataforma [#1389 / run `50303559706`](https://github.com/JavierGrecco/Rubrova/actions/runs/50303559706), HEAD `c264a79f67b1ee0f2898d6c1f1775d0059ba9517`:** la prevalidación, Windows, compilación lsFusion 6.2 + MyCompany 6.2, smoke nativo Linux x86_64 y diagnóstico POS Docker/Linux terminaron success. El artefacto [rubrova-native-runtime-smoke #1389](https://github.com/JavierGrecco/Rubrova/actions/runs/50303559706/artifacts/17231242708) devuelve 215 `NavigatorElement`, 14 `PropertyGroup`, 8.533 `Property` y 29.888 `Action`. El esquema 6 contiene SID, caption y SID padre; `hierarchyIncluded=true`, todos los padres están resueltos y sólo `System_root` carece de padre. Se confirmaron también las firmas `Security.in[Authentication.CustomUser,Security.UserRole]` y `Security.mainRole[Authentication.User]`, junto con `UI_MAIN_ROLE_MEMBERSHIP_RESOLUTION_VERIFIED=true`. macOS ARM64 quedó skipped.

**Límite explícito:** `formPropertyDrawsIncluded=false`; los draws de formulario no se exportaron. No son el árbol que utiliza `securityPolicy`: la fuente declara `TREE properties ... PropertyGroup PARENT parent(...), ActionOrProperty` y además `OBJECTS pr = ActionOrProperty`. La disponibilidad de árbol y canonical names no implica que haya reglas Permit/Forbid configuradas ni que las operaciones de negocio estén autorizadas.

## Contrato nativo de permisos — REP-249

El formulario nativo `securityPolicy` es el almacenamiento y editor que Rubrova debe reutilizar. `userRolePropertyGroup(UserRole, PropertyGroup)` y `userRoleActionOrProperty(UserRole, ActionOrProperty)` representan las dos superficies. La tabla plana `pr` es una selección directa de la misma clase `ActionOrProperty`, no otra tabla de permisos.

La macro `initPropertyPermission` crea cuatro dimensiones distintas:

| Dimensión | Grupo | Acción/propiedad |
|---|---|---|
| Ver | `dataPermissionView(UserRole, PropertyGroup)` | `dataPermissionView(UserRole, ActionOrProperty)` |
| Cambiar | `dataPermissionChange(UserRole, PropertyGroup)` | `dataPermissionChange(UserRole, ActionOrProperty)` |
| Editar objetos | `dataPermissionEditObjects(UserRole, PropertyGroup)` | `dataPermissionEditObjects(UserRole, ActionOrProperty)` |
| Cambiar grupos | `dataPermissionGroupChange(UserRole, PropertyGroup)` | `dataPermissionGroupChange(UserRole, ActionOrProperty)` |

El permiso efectivo de un grupo se deriva de su regla directa o de la regla del ancestro más cercano. Para una acción/propiedad se aplica la regla directa de ese elemento; si falta, se resuelve desde el grupo padre más cercano. `Permission.default` es un estado heredable/sin regla directa, no una denegación explícita. Las actualizaciones pasan por los manejadores nativos y la invalidación de caché del rol.

No se agrega todavía una matriz de permisos a los roles Rubrova. Primero se necesita un inventario runtime de reglas directas y efectivas para las cuatro dimensiones, y después probar la unión multirol con los roles técnicos. Esta ficha no afirma que una configuración manual persistente de una instalación esté ausente: describe el código fuente y la instancia efímera del smoke.



**REP-247 — grupos recuperados en runtime; jerarquía todavía pendiente:** la plataforma [#1385 / run `50297554597`](https://github.com/JavierGrecco/Rubrova/actions/runs/50297554597), HEAD `c1b206c32cdeaa65bf729d5429e95075060d0a53`, terminó success y exportó 14 `PropertyGroup`, 215 `NavigatorElement`, 8.533 `Property` y 29.888 `Action`. También verificó las firmas nativas `Security.in[Authentication.CustomUser,Security.UserRole]` y `Security.mainRole[Authentication.User]`. El artefacto [#1385](https://github.com/JavierGrecco/Rubrova/actions/runs/50297554597/artifacts/17229216115) confirma que REP-247 recuperó la lista de grupos. Sin embargo, sus campos `caption` y `parentSid` estaban vacíos y `hierarchyIncluded=false`; no se debe afirmar todavía que la herencia de grupos está validada. **REP-248** modifica la API para exportar `Reflection.parent[PropertyGroup]`, caption y SID padre, y agrega controles de padres resolubles. El smoke de ese nuevo código está pendiente.



La sonda temporal de CI inspecciona las entidades que el motor nativo utiliza para resolver **Security.securityPolicy**: **NavigatorElement**, **ActionOrProperty** y **PropertyGroup**. Para evitar la propiedad abstracta **canonicalName[ActionOrProperty]** (definida como MULTI entre Property y Action), la fixture enumera por separado las clases concretas **Reflection.Action** y **Reflection.Property**, y las dos subclases concretas del navegador.

El catálogo se obtiene de Reflection sincronizado en runtime: canonical names de navegación, propiedades y acciones; y grupos de propiedades que tienen SID. El test exige los elementos de navegación prioritarios y las firmas completas de las dos propiedades nativas: **`Security.in[Authentication.CustomUser,Security.UserRole]`** y **`Security.mainRole[Authentication.User]`**. La segunda es la propiedad de datos sobre `User`; la sobrecarga `Security.mainRole[Authentication.CustomUser]` no la sustituye. Reflection incluye tipos de parámetros en `canonicalName`, por lo que no se deben comparar nombres cortos sin firma. La plataforma #1385 recuperó los 14 grupos en el endpoint independiente REP-247, pero aún no exportaba captions ni SID padre (`hierarchyIncluded=false`). REP-248 agrega esas columnas mediante las propiedades nativas `caption[PropertyGroup]` y `parent[PropertyGroup]`; su salida debe validarse en el siguiente smoke. Los draws por formulario siguen fuera. Los permisos directos por entidad siguen siendo configurables mediante la pantalla nativa **securityPolicy**; la sonda no crea una política paralela.

**Corrección del control de firmas — REP-245 / 18 de diciembre de 2026:** la ejecución #1378 inició el servidor y alcanzó `UI_MAIN_ROLE_MEMBERSHIP_RESOLUTION_VERIFIED=true`, pero el inspector buscaba `Security.in` y `Security.mainRole` sin sus parámetros. Eso producía un falso negativo: Reflection entrega canonical names con firma completa y `mainRole` tiene una sobrecarga adicional para `CustomUser`. El control ahora exige `Security.in[Authentication.CustomUser,Security.UserRole]` y `Security.mainRole[Authentication.User]` exactamente. Una prueba separada impide que la sobrecarga de `CustomUser` satisfaga el requisito de la propiedad de datos sobre `User`. La corrección no modifica Security ni sus permisos. La ejecución nativa Linux x86_64 #1381 del 18/12/2026 (run `50287580894`, HEAD `9a54a46`) confirmó `UI_SECURITY_POLICY_RUNTIME_CATALOG_VERIFIED=true` con ambas firmas exactas y sin modificar Security upstream. Esto acepta el catálogo base de navegación/propiedades/acciones y las dos firmas nativas de membresía. El JSON #1381 registró 0 `PropertyGroup` en la API combinada (`hierarchyIncluded=false`, `formPropertyDrawsIncluded=false`). REP-247 separa la agregación y vuelve obligatorio el catálogo de grupos; la aceptación depende del nuevo smoke. Tampoco acepta una matriz de permisos efectiva ni RBAC general.

**Evidencia runtime posterior — plataforma #1381 / 18 de diciembre de 2026:** el smoke nativo Linux x86_64 completó `UI_SECURITY_POLICY_RUNTIME_CATALOG_VERIFIED=true`. Los nombres verificados son `Security.in[Authentication.CustomUser,Security.UserRole]` y `Security.mainRole[Authentication.User]`; también pasó `UI_MAIN_ROLE_MEMBERSHIP_RESOLUTION_VERIFIED=true`. La prevalidación, Windows, build, smoke nativo, diagnóstico Docker/Linux y validación documental asociada terminaron success. El job macOS ARM64 quedó skipped. Esta evidencia cierra el falso negativo de REP-245 y el requisito de catálogo Reflection en Linux; no demuestra la matriz de permisos Permit/Forbid ni la protección server-side de las escrituras de membresía.

**Diagnóstico actualizado en Property/Action:** #1368 permitió ejecutar POS/devoluciones/arqueo, pero el catálogo no exportó filas Property/Action. #1369 detectó `OVERRIDE` incompatibles; #1370 una redeclaración de aliases; #1371 una combinación no admitida de agregados canonicalName/caption; y #1373 volvió a detectar agregaciones múltiples en el mismo GroupingType pese a omitir caption. REP-240 separó los endpoints de conteo y filas; #1375 confirmó que faltaba `ORDER` en los dos `GROUP CONCAT`, corregido por REP-242. #1376 confirmó que los contadores `GROUP SUM 1 IF Reflection.Property/Action` devolvían `1`; REP-243 eliminó esos contadores y derivó las métricas de las filas canonicalName verificadas. #1377 mostró que los dos recorridos de `NavigatorAction` y `NavigatorFolder` duplicaban exactamente 215 identificadores porque ambas subclases se sincronizan a la tabla base `NavigatorElement`. REP-244 cambia la exportación a un único `GROUP CONCAT` sobre `Reflection.NavigatorElement`; el inspector mantiene la detección de duplicados. Pendiente de aceptación del nuevo HEAD; no se considera aceptado el catálogo.

**PropertyDraw no es la fuente del catálogo de permisos.** Es metadata de presentación asociada a un formulario y una propiedad/acción. El sincronizador upstream sólo materializa esos draws para formularios que requieren sincronización; por eso no se exige una exportación de PropertyDraw para considerar disponible el catálogo de entidades de Security.

**Límite:** el catálogo es evidencia de metadata Reflection cargada en una instancia efímera de CI. No asigna reglas Permit/Forbid, no prueba precedencia multirol ni mínimo privilegio, ni gobierna escrituras sobre in/mainRole. Los campos de jerarquía permanecen incompletos. El PR no debe presentarse como RBAC general aceptado hasta completar las pruebas server-side y de permisos efectivos.

## Estado de la política nativa de Security

La extensión crea idempotentemente los diez SID comerciales como objetos `UserRole`, pero la fuente actual no carga una matriz de permisos de esos roles. En particular, no hay asignaciones de política en `RubrovaRetailRoles.lsf` para `dataPermission`, `dataPermissionView`, `dataPermissionChange`, `dataPermissionEditObjects`, `dataPermissionGroupChange` o `disableRole`. Esto describe el código versionado: no permite inferir si una instalación concreta tiene además configuración manual guardada desde el formulario nativo.

**Precedencia multirol confirmada en Java 6.2:** `SecurityPolicy.checkPermission` combina navegación, lectura, cambio, edición de objetos y cambio de grupos con concesión prevalente: cualquier rol activo que permita la operación hace que el resultado sea permitido; un `Forbid` sólo produce denegación cuando ningún otro rol concede; y si todos dejan `Default`/sin regla, el resultado predeterminado es permitido. `disableRole` excluye un rol de la colección que evalúa el servidor. La navegación en LSF expresa la misma precedencia en `permit(User, NavigatorElement)`.

**Herencia de permisos y reglas por tipo:** en `Security.lsf`, el permiso directo de un `PropertyGroup` sustituye al permiso del padre más cercano; para un `ActionOrProperty`, la regla directa sustituye a la heredada del grupo padre más cercano. La navegación usa el mismo criterio con `NavigatorElement`. La jerarquía organiza la regla dentro de un rol; no cambia la combinación multirol del servidor.

**Implicación para la matriz:** `SecurityPolicy.checkPermission` empieza permitido, registra las denegaciones explícitas y retorna permitido inmediatamente si algún rol activo concede. Por eso `forbid` no prevalece sobre un `permit` de otro rol. Si todos los roles dejan la regla en `Default`/ausente, el resultado sigue siendo permitido. La configuración segura debe probar el usuario efectivo con todas sus membresías simultáneas, incluido el rol técnico `default`, y no puede usar un rol restrictivo como veto frente a cualquier otro permiso.

**Acciones y sólo lectura:** `RoleSecurityPolicy` puede denegar la visualización de una `Action` cuando su permiso de cambio está prohibido, salvo la configuración de plataforma que desactiva esa relación. A su vez, `ignoreReadOnlyPolicy` e `ignoreChangeSecurityPolicy` pueden hacer que el control de cambio devuelva `null` (sin regla). Esas acciones deben identificarse y probarse en el inventario; no se debe suponer que todos los botones siguen la misma regla.

El rol `default` se agrega automáticamente al usuario y todavía carece de una matriz explícita. `readonly`, `selfRegister` y `admin` traen reglas nativas propias. Para las acciones hay además excepciones de plataforma (`ignoreReadOnlyPolicy`, `ignoreChangeSecurityPolicy`) que deben auditarse. Por eso la política efectiva no puede diseñarse considerando sólo navegación ni asumiendo que la denegación de un rol anula a los demás.

La matriz debe tratarse como unión de capacidades. La opción de usar `default` como base restrictiva exige primero reconstruir y probar el comportamiento de los cuatro roles técnicos, más cada combinación comercial; no se aplicará un bloqueo global con la evidencia actual. Consultar el [inventario de superficies y secuencia de configuración](../RETAIL_SECURITY_SURFACE_INVENTORY.md).

**Dónde se aplica dentro de formularios:** `FormInstance` agrega las propiedades visibles sólo cuando `checkPropertyViewPermission()` concede y filtra los eventos automáticos mediante `checkPropertyChangePermission()`. En modo `showReadOnly`, agrega el policy nativo `readonly` a la misma lista multirol. Como la composición es de concesión prevalente, otro rol activo que permita la modificación puede imponerse a esa denegación. Por tanto, la pantalla de sólo lectura se debe probar con roles individuales y combinados; no sustituye constraints server-side de operaciones sensibles ni prueba todos los canales API/acciones externas.

## Modelo de alcance comercial

### Identidad y empresa

`rubrovaEmployeeForUser(User)` resuelve el `MasterData.Employee` asociado al usuario. `rubrovaEmployeeIsActive(Employee)` deniega empleados bloqueados o archivados. `rubrovaCanAccessCompany(User, Company)` requiere ese empleado activo y valida su `legalEntity` o una concesión adicional `rubrovaEmployeeCompanyAccess`. Un usuario sin `Employee` no obtiene acceso comercial implícito.

El propietario puede administrar el alcance sólo si `rubrovaCanManageCompanyScope(User, Company)` confirma el rol `rubrova_propietario`, el acceso efectivo y la coincidencia de `Employee.legalEntity` con la empresa objetivo. Desde `c9b17bc`, los roles globales sólo autorizan gestión y operaciones sensibles del conteo en esa empresa primaria; un acceso adicional no hereda el rol. El `admin` técnico de lsFusion no constituye una excepción. Esta es la regla adoptada para el alcance actual: una concesión de acceso a otra empresa no traslada autoridad de propietario, gerente ni administrador. No hay una asignación contextual de roles por empresa implementada ni aprobada.

### Sucursal, caja y turno

- `rubrovaEmployeeStoreAccess(Employee, RubrovaRetailStore)` concede acceso explícito a una sucursal. El propietario hereda acceso a las sucursales de su empresa; los demás empleados requieren asignación. `Department` y `Inventory.Location` no se reutilizan como sucursal comercial.
- `rubrovaEmployeePosAccess(Employee, Pos)` puede restringir a cajas concretas. `rubrovaCanAccessPos` comprueba la empresa del POS, la empresa de la sucursal y el acceso a esa sucursal.
- `rubrovaEmployeeSessionAccess(Employee, Session)` puede delegar un turno abierto específico. `rubrovaCanReadSession` aplica el alcance para lectura histórica; `rubrovaCanAccessSession` además exige que el turno siga abierto.
- `rubrovaEmployeePosScopeRestricted` y `rubrovaEmployeeSessionScopeRestricted` mantienen el modo restrictivo tras activar asignaciones específicas. Revocar la última asignación no amplía silenciosamente el acceso; sólo el propietario autorizado puede cambiar el modo.

### Restricciones de servidor, formulario y auditoría

Las `CONSTRAINT CHANGED` exigen propietario autorizado para administrar las asignaciones, empleado activo y coherencia entre empleado/empresa/sucursal/POS/turno. Las reglas se aplican en servidor y no dependen de ocultar controles visuales.

`EXTEND FORM employee` reutiliza el formulario nativo para mostrar concesiones de empresa, sucursal, POS y sesión. No existe una pantalla Rubrova independiente de credenciales o administración de membresías.

Los triggers `WHEN CHANGED` registran cambios de acceso de empresa, sucursal, POS y sesión y de los modos restrictivos mediante `RubrovaAuditTrail`. Entre los eventos declarados están `EMPLOYEE_COMPANY_SCOPE_CHANGED`, `EMPLOYEE_STORE_SCOPE_CHANGED`, `EMPLOYEE_POS_SCOPE_CHANGED`, `EMPLOYEE_SESSION_SCOPE_CHANGED`, `EMPLOYEE_POS_SCOPE_MODE_CHANGED` y `EMPLOYEE_SESSION_SCOPE_MODE_CHANGED`. El smoke #1289 aceptó la revocación de POS/turno y persistencia de ambos eventos tras reinicio; la cobertura de empresa/sucursal, cambio de modo y rollback de todos los eventos sigue pendiente.

### Informe de gastos de caja: lectura por empresa y sesión

`RubrovaRetailCashExpenses.lsf` requiere ahora directamente `RubrovaRetailRoles`. El informe de egresos pagados filtra sus tres datasets por un predicado de lectura que exige perfil financiero (gerente, administrador de negocio, contador, auditor o propietario), empresa principal del empleado coincidente con `Invoicing.company` y sesión POS legible con `rubrovaCanReadSession`. La sesión puede estar cerrada: se autoriza lectura histórica, no escritura. Los documentos sin sesión se excluyen deliberadamente.

La pantalla sólo ofrece lectura; este filtro limita sus resultados, pero no constituye una política nativa `dataPermissionView` global ni una barrera para interfaces externas que consulten `OutgoingPayment` por otros medios.

## Integración y consumidores

`RubrovaRetailCashReconciliation.lsf` requiere directamente este módulo. Sus acciones de alta, revisión, documentación de diferencia y confirmación consumen los predicados de solicitud/aprobación y las variantes con alcance de POS/turno. Los filtros históricos separan `rubrovaCanReadSession` de la operación sobre un turno abierto con `rubrovaCanAccessSession`.

`RubrovaCustom.lsf` requiere `RubrovaRetailRoles` directamente. `RubrovaPOSLocalization.lsf` compone `RubrovaRetailCashReconciliation` junto con POS y gastos. Las demás políticas de negocio deben integrarse siguiendo el CLI por nombre exacto y los módulos/consumidores reales antes de añadir una alternativa.


## Configuración de impresión automática del ticket

`rubrovaAutoPrintTicket(Pos)` es propiedad de configuración por caja definida por `RubrovaCustomerTicket`. La visibilidad del control en el formulario POS se delega a este módulo mediante `rubrovaCanManageCustomerTicketPrinting(User, Pos)`, que exige dos condiciones simultáneas:

1. Acceso efectivo del usuario a la caja, incluidas empresa, sucursal y asignaciones POS.
2. Rol de gerente, administrador de negocio o propietario, validado contra la empresa principal del POS mediante `rubrovaCanManageCreditPolicy(User, Company)`.

La misma regla se aplica a las escrituras mediante `CONSTRAINT CHANGED`; ocultar el control no es la barrera de autorización. El trigger `WHEN CHANGED` registra `CUSTOMER_TICKET_AUTO_PRINT_CHANGED` con caja, empresa, sucursal y valor nuevo. Se reutilizan `Employee`, `UserRole`, el POS nativo y `RubrovaAuditTrail`; no se crean permisos ni tablas paralelas.

**Evidencia pendiente:** fuente y regresión estática incorporadas. El smoke nativo todavía debe probar denegación de cajero/vendedor, autorización administrativa con POS asignado, aislamiento de otra empresa y persistencia del evento tras reinicio. Esto no cierra la brecha general de `securityPolicy`/`dataPermission` ni el gobierno productivo de membresías `in`/`mainRole`.

## Evidencia runtime — workflow #1279

Run [#1279 / `49685303647`](https://github.com/JavierGrecco/Rubrova/actions/runs/49685303647), HEAD `337c5f486759aeb82e8ae15b139fda5fe1578376`, terminó `success`. La prevalidación, Windows, compilación/empaquetado lsFusion 6.2/GWT/MyCompany 6.2 y el smoke nativo Linux finalizaron correctamente.

Marcadores observados en el log nativo:

- `UI_CASH_COUNT_ROLE_MATRIX_VERIFIED=true`: matriz de solicitud/revisión y separación de funciones.
- `UI_CASH_COUNT_SCOPED_AUTH_VERIFIED=true`: accesos positivos y negativos de empresa, sucursal, POS y turno, incluida la denegación del `admin` técnico.
- `UI_CASH_DENOMINATION_COMPANY_SCOPE_VERIFIED=true`: tres denominaciones para la empresa principal y cero para la segunda empresa con la misma moneda.
- `UI_CASH_COUNT_CONCURRENT_CREATE_SINGLE_DRAFT=true`: dos sesiones de cajero autenticadas dispararon altas concurrentes sobre el mismo POS/turno y quedó un único borrador.
- `UI_CASH_COUNT_STALE_AFTER_MOVEMENT=true` y `UI_CASH_COUNT_STALE_AUDIT_RECORDED=true`: un movimiento concurrente dejó el conteo `STALE` y generó su evento.
- `UI_RESTART_PERSISTENCE_CASH_COUNT_STALE=true` y `UI_RESTART_PERSISTENCE_VERIFIED=true`: el estado `STALE` y su auditoría sobrevivieron al reinicio.
- `RUBROVA_NATIVE_RESTART_PERSISTENCE=passed` y `RUBROVA_NATIVE_SMOKE=passed`: el flujo completo de persistencia y la aceptación de la segunda instancia demo terminaron correctamente.

El payload tras reiniciar conservó dos egresos pagados por ARS 301 (gasto de ARS 300 más movimiento de ARS 1), saldo de caja/ledger ARS 3.199 y el gasto original `RCE/000001` con importe ARS 300. Esta distinción corrigió la regresión del selector por gasto más reciente.

El job Docker/Linux terminó `success`, pero su paso de reporte funcional quedó `skipped`; por ello no se cuenta como una aceptación POS equivalente al smoke nativo.

## Revocación separada de alcance POS/turno — workflow #1289

Run [#1289 / `49788208402`](https://github.com/JavierGrecco/Rubrova/actions/runs/49788208402), HEAD `8155648d191c40f5de8f4503ee901ced1d31606b`, terminó `success`. La prevalidación compartida, validación Windows, compilación/empaquetado lsFusion 6.2 + GWT + MyCompany 6.2, diagnóstico Docker/Linux y smoke nativo Linux x86_64 finalizaron correctamente. La matriz macOS ARM64 quedó `skipped`.

La fixture efímera de CI ejercitó dos revocaciones independientes sobre el mismo cajero:

- **Revocación del turno:** el payload confirmó `cashierHasPosScope=1`, `cashierHasSessionScope=0`, POS accesible y turno denegado; el cajero no pudo solicitar el conteo y el gerente no pudo aprobarlo. Se registró un evento de revocación de turno.
- **Revocación del POS:** el payload confirmó `cashierHasPosScope=0`, `cashierHasSessionScope=0`, ambos accesos denegados y ambos modos restrictivos activos. El operador no pudo solicitar el conteo y el gerente no pudo aprobar el conteo de ese operador. Se registró un evento por cada ámbito.
- **Persistencia tras reinicio:** se observaron los dos ámbitos revocados, ambos modos restrictivos activos, acceso POS/turno denegado, solicitud y aprobación denegadas, y contadores de auditoría en `1` para POS y `1` para turno.

Marcadores exactos del smoke:

- `UI_CASH_COUNT_SCOPE_SESSION_REVOCATION_VERIFIED=true`
- `UI_CASH_COUNT_SCOPE_POS_REVOCATION_VERIFIED=true`
- `UI_RESTART_PERSISTENCE_CASH_SCOPE_REVOCATION=true`
- `RUBROVA_NATIVE_RESTART_PERSISTENCE=passed`
- `RUBROVA_NATIVE_DEMO_ACCEPTANCE=passed`
- `RUBROVA_NATIVE_SMOKE=passed`

Las fases Playwright finalizaron en 183 s (POS), 19 s (persistencia) y 16 s (demo local), dentro del watchdog compartido. Los endpoints que producen la revocación existen sólo en la fixture temporal de CI; no agregan APIs de administración a producción. Esta aceptación cubre estos escenarios concretos de POS/turno; no prueba rollback, revocación de empresa/sucursal, cambio explícito de modo ni el gobierno de membresías UserRole.

## Decisión multiempresa — alternativa histórica no adoptada

Una versión anterior de este pasaporte proponía una relación `Employee + Company + UserRole` (nombre tentativo `rubrovaEmployeeCompanyRole`). Esa propuesta queda **relegada y no forma parte de la arquitectura aprobada**. No se implementará como continuación automática de este módulo.

El alcance inicial del producto es un comercio con varias sucursales y cajas. Para ese escenario se reutiliza el catálogo global `UserRole` de lsFusion y se combina con el alcance comercial de `Employee`, sucursal, POS y turno. La autorización por empresa principal se valida con `Employee.legalEntity`; una concesión `rubrovaEmployeeCompanyAccess` sólo concede acceso al ámbito y **no crea ni hereda** un rol comercial en esa empresa.

**Reglas vigentes:**
- Los diez perfiles `rubrova_*` permanecen como `UserRole` nativos.
- La membresía efectiva sigue siendo la nativa `in(CustomUser, UserRole)` y/o `mainRole(User)`; no se replica en otra tabla.
- Ser propietario de una empresa no concede autoridad de propietario sobre otra.
- El `admin` técnico de plataforma no recibe un bypass comercial.
- Las operaciones que ya exigen empresa primaria deben seguir cerrando el paso fuera de ella; no se debe ampliar ese alcance sólo porque exista una concesión de acceso.

**Cuándo reabrir el análisis:** únicamente si un requisito comercial validado exige que la misma identidad sea, por ejemplo, gerente en una empresa y cajera en otra al mismo tiempo. En ese caso, primero se debe comprobar el límite exacto del modelo nativo y evaluar la extensión mínima necesaria; no se debe partir directamente de una tabla nueva. La aceptación deberá cubrir asignación, revocación, último propietario, bootstrap, separación de funciones, auditoría atómica y las mismas denegaciones desde formulario, acción e integración.

Esta decisión mantiene el modelo simple para el primer producto y evita duplicar una capacidad ya existente antes de demostrar que falta.

## Revalidación runtime — 16 de diciembre de 2026

- **HEAD probado:** `2118cbbb32d75a3f6892c0736042a9332d932f36`.
- **Ejecución:** [run #1311 — validación de plataforma](https://github.com/JavierGrecco/Rubrova/actions/runs/49829603196). Prevalidación, Windows, compilación/empaquetado, smoke nativo Linux x86_64 y validación documental #709 finalizaron en `success`. El smoke completo terminó con `RUBROVA_NATIVE_POS_ACCEPTANCE=passed`, `RUBROVA_NATIVE_RESTART_PERSISTENCE=passed` y `RUBROVA_NATIVE_SMOKE=passed`.
- **Revocación POS/turno:** se revocaron ambos alcances por separado. Después del reinicio, el cajero no conservaba acceso a POS ni a turno; ambos modos continuaban restrictivos; el acceso a POS, sesión y solicitud de sesión seguía denegado; el gerente no podía aprobar el turno revocado. Los eventos de auditoría de revocación POS y turno permanecían presentes (un evento por cada alcance).
- **Conteo desactualizado:** un egreso real de ARS 1 después del snapshot (ARS 200) dejó el saldo observado en ARS 199. Tras el reinicio, el segundo conteo conservó estado `STALE`, snapshot ARS 200, saldo observado ARS 199, revisor `CI Manager`, `staleAt` y `staleBy` presentes, y `staleAuditEventCount=1`. El bloqueo del borrador quedó liberado.
- **Límite de lo demostrado:** es evidencia de los escenarios y las identidades aisladas de CI de esta ejecución. No autoriza afirmar que todas las rutas de membresía están gobernadas, que cada pantalla/acción tiene mínimo privilegio ni que los predicados de crédito, mayorista y consignación ya protegen sus operaciones reales.

## Revalidación de caja y alcance — workflow #1326, 16 de diciembre de 2026

La ejecución [#1326 / `49851486598`](https://github.com/JavierGrecco/Rubrova/actions/runs/49851486598), HEAD `9407528ee77c7f2cc9c2a64d5900ccee5d6441c4`, terminó `success`: prevalidación compartida, Windows, compilación/empaquetado y smoke Linux nativo aprobados. El diagnóstico Docker/Linux terminó success como prueba complementaria; macOS ARM64 quedó skipped.

**Matriz de conteo aceptada en runtime:**
- Solicitan: cajero, vendedor, encargado, gerente y propietario.
- No solicitan: administrador de negocio, administrador técnico, depósito, cocina, contador y auditor.
- Aprueban: gerente y propietario, únicamente sobre otra persona.
- No aprueban: cajero, vendedor, encargado, administrador de negocio, depósito, cocina, contador, auditor y administrador técnico.
- El solicitante no puede aprobar su propio conteo.

El smoke emitió `UI_CASH_COUNT_ROLE_MATRIX_VERIFIED=true`. El alcance emitió `UI_CASH_COUNT_SCOPED_AUTH_VERIFIED=true`: cajero con acceso asignado a empresa, sucursal, POS y turno; denegaciones cruzadas de empresa/sucursal/POS y al vendedor no asignado; gerente con aprobación del turno asignado; propietario con alcance heredado de sus sucursales; y denegación comercial al `admin` técnico. `UI_CASH_DENOMINATION_COMPANY_SCOPE_VERIFIED=true` confirmó tres denominaciones para la empresa principal y cero para la segunda.

**Revocación POS/turno:** la revocación del turno dejó al cajero con POS pero sin turno, solicitud ni capacidad del gerente para aprobar el turno revocado. La revocación posterior del POS denegó ambos ámbitos. Tras reiniciar, los dos modos restrictivos, las denegaciones y un evento por ámbito persistieron:
- `UI_CASH_COUNT_SCOPE_SESSION_REVOCATION_VERIFIED=true`
- `UI_CASH_COUNT_SCOPE_POS_REVOCATION_VERIFIED=true`
- `UI_RESTART_PERSISTENCE_CASH_SCOPE_REVOCATION=true`

**Conteo STALE:** el saldo cambió de ARS 200 a ARS 199 por un egreso real de ARS 1 después del snapshot. El conteo quedó `STALE`; tras reiniciar conservó snapshot 200, observado 199, revisor `CI Manager`, `staleAt`, `staleBy`, un evento de auditoría y ningún borrador pendiente. El ledger de caja quedó conciliado en ARS 3.199:
- `UI_CASH_COUNT_STALE_AFTER_MOVEMENT=true`
- `UI_CASH_COUNT_STALE_AUDIT_RECORDED=true`
- `UI_RESTART_PERSISTENCE_CASH_COUNT_STALE=true`

También finalizaron POS/cierre de turno, devoluciones, gastos/movimientos de caja, informe histórico de inventario, backup/restore PostgreSQL y demo local aislada (`RUBROVA_NATIVE_POS_ACCEPTANCE=passed`, `RUBROVA_NATIVE_POSTGRES_BACKUP_RESTORE=passed`, `RUBROVA_NATIVE_RESTART_PERSISTENCE=passed`, `RUBROVA_NATIVE_DEMO_ACCEPTANCE=passed`, `RUBROVA_NATIVE_SMOKE=passed`).

**Alcance exacto:** #1326 valida los predicados propios usados por el conteo y el contexto empresa/sucursal/POS/turno. No configura el `securityPolicy` general de lsFusion ni prueba mínimo privilegio para todas las navegaciones, formularios, acciones, propiedades y datos. Tampoco gobierna las escrituras de membresía `in`/`mainRole`, no acepta revocación de empresa/sucursal ni rollback completo de auditoría, y no convierte en operativos los predicados de fiado/mayorista/consignación sin consumidores reales.

## Cobertura y límites del inventario estático de membresías

El guard de CI analiza recursivamente 868 archivos LSF de `extensions/lsfusion`, `vendor/platform/server/src/main/lsfusion`, `vendor/mycompany/src/main/lsfusion` y `scripts/platform/fixtures`. Detecta concesiones directas por `userRoleSID(...)`, variables declaradas en las formas revisadas como `UserRole`, y escrituras a `mainRole(...)` o `mainRole[User](...)`; ignora comentarios/cadenas y soporta llamadas multilínea. En ese alcance inventaría 15 concesiones explícitas por SID en tres archivos: tres asignaciones técnicas, once en la fixture CI (diez perfiles y un segundo contador de otra empresa) y una en la demo aislada. Encuentra una única escritura `mainRole` allow-listed en `RubrovaCISalesFixture.lsf` para probar la ruta alternativa; no hay writers en los módulos de producción revisados.

Esto no equivale a analizar semánticamente todo LSF ni a bloquear escrituras. Las expresiones de rol dinámicas que no coincidan con las formas de declaración reconocidas, SQL/Java externo, cambios manuales de PostgreSQL e integraciones fuera del repositorio quedan fuera. La autorización de membresías requiere igualmente restricciones server-side y pruebas negativas en cada canal.

## Brechas y criterios pendientes

1. **Gobierno de membresías:** `has(User, UserRole)` acepta tanto `in(CustomUser, UserRole)` como `mainRole(User)` a través de `overIn`. `Employee` y `customUser` exponen la propiedad `in`; la ruta `mainRole` también debe quedar gobernada. El guard permite una escritura `mainRole` deliberada sólo en la fixture efímera CI, para un empleado sin `in(..., rubrova_gerente)`. El smoke exige `in` ausente, `mainRole` igual a gerente, `has()` verdadero y `rubrovaIsManager()` verdadero. Esto prueba la semántica efectiva de lectura, no gobierna escrituras productivas. Se necesita control server-side sobre ambas entradas, autoridad de propietario, denegación del `admin` técnico, protección del último propietario, bootstrap inicial de un solo uso y pruebas por ambas pantallas/API.
2. **Mínimo privilegio general:** los diez `UserRole` están declarados, pero `RubrovaRetailRoles.lsf` todavía no siembra una matriz de `dataPermission`, permisos de navegación/acciones/propiedades ni `disableRole`. La política debe configurarse en el `securityPolicy` nativo y verificarse con combinaciones multirol, herencia `Default`, ejecución directa de acciones/formularios y permisos de datos antes de asignar perfiles a operadores reales.
3. **Revocación del alcance:** la revocación separada de turno y POS, las denegaciones derivadas y la persistencia de ambos eventos de auditoría tras reinicio quedaron aceptadas en #1289. Siguen pendientes la revocación de empresa/sucursal, el cambio explícito de modo, las pruebas de rollback y escenarios adicionales de concesiones/revocaciones.
4. **Procesos no conectados:** integrar y probar los predicados de crédito/fiado, mayorista y consignación en cada acción de servidor; hoy las definiciones no demuestran autorización efectiva de esos procesos.
5. **Empresa y bootstrap:** resolver y probar propietarios con más de una empresa y el alta inicial del primer propietario sin excepción permanente para `admin`.
6. **Roles multiempresa:** la arquitectura base es deliberadamente global para el primer comercio: `UserRole` identifica qué puede hacer la persona y las restricciones `Employee`/sucursal/POS/turno delimitan dónde. `rubrovaEmployeeCompanyAccess` no otorga un rol adicional. Los predicados que requieran autoridad del propietario se mantienen ligados a `Employee.legalEntity`; si aparece el requisito de roles diferentes simultáneos por empresa, se reabre el análisis como alternativa condicional, no como implementación pendiente.

**Decisión:** el conteo, el estado `STALE`, la revocación POS/turno y su persistencia volvieron a aprobarse en #1311, además de la evidencia previa de #1279 y #1289. Esto no cierra el gobierno de membresías ni el RBAC general; no anunciar seguridad lista para producción. Mantener PR #23 en borrador hasta cerrar los gates enumerados.
