# Seguridad, permisos y auditoría

> **Estado de implementación:** este documento define requisitos y controles objetivo; no es una declaración de que todos estén implementados. Para distinguir las capacidades verificadas en CI de las diseñadas o pendientes, consultar [Postura de seguridad y confianza operacional](SECURITY_POSTURE.md). La vista previa actual es de desarrollo y no está aprobada para datos reales ni exposición a redes. El resumen comprensible para usuarios y evaluadores está en [Diferenciales propios de Rubrova](PRODUCT_DIFFERENTIATORS.md).

## Objetivo

Proteger dinero, inventario, datos personales, información fiscal y continuidad. El sistema debe permitir saber qué ocurrió, quién intervino y qué autorización existió.

## Decisión de arquitectura: reutilizar Security y Authentication de lsFusion 6.2

**No construir un RBAC paralelo.** La identidad, las membresías y el motor de permisos ya existen en la plataforma y deben ser la base de Rubrova:

- `Authentication` aporta `User`, `SystemUser`, `CustomUser`, autenticación, usuario actual y estado de bloqueo.
- MyCompany define `Employee : Individual, CustomUser`. Su ficha nativa `employee` reutiliza `UserRole` y la propiedad `in(Employee, UserRole)`; no corresponde crear credenciales, usuarios ni una segunda pantalla de membresías.
- `Security` aporta `UserRole`, rol principal `mainRole(User)`, membresías adicionales `in(CustomUser, UserRole)` y pertenencia efectiva `has(User, UserRole)`.
- El formulario nativo `securityPolicy` administra permisos por rol sobre navegación, acciones, propiedades y grupos. Se deben reutilizar `dataPermission`, `dataPermissionView`, `dataPermissionChange`, `dataPermissionEditObjects`, `dataPermissionGroupChange`, `Permission.permit/forbid/default` y `disableRole`.
- Los roles `rubrova_*` son registros `UserRole` del mismo catálogo nativo. `RubrovaRetailRoles` puede declarar los nombres y las reglas específicas de negocio, pero no debe duplicar el almacenamiento ni la administración de roles.

La política puede configurarse desde `securityPolicy` o declararse en código sobre las mismas propiedades nativas. Si se inicializan permisos por código, lsFusion indica hacerlo en `onFinallyStarted()`, después de sincronizar la metadata de Reflection; hacerlo antes puede dejar referencias de navegación/propiedades sin resolver. Referencias: [Security](https://docs.lsfusion.org/System_Security/) y [Security policy](https://docs.lsfusion.org/Security_policy/).

**Semántica multirol verificada en LSF y Java 6.2:** `SecurityPolicy.checkPermission` devuelve permitido inmediatamente cuando cualquier rol habilitado concede; si ningún rol concede, una denegación explícita conserva el resultado denegado; si todas las políticas responden `null`/sin regla, el resultado queda permitido. Por tanto, la ausencia de regla no es denegación y `Forbid` no vence a un `Permit` de otro rol. Esto rige también para navegación. La herencia de `NavigatorElement` utiliza la regla directa o la del padre más cercano. `SecurityPolicy.java` recorre las políticas de los roles activos: devuelve permitido en cuanto uno concede; conserva denegado si al menos uno prohíbe y ninguno concede; y deja el resultado permitido si todos responden `Default`/sin regla. `ElementSecurityPolicy` devuelve `null` cuando no hay entrada explícita. Por ello, `Forbid` no vence a un `Permit` de otro rol y la ausencia de configuración no equivale a denegación.

El rol `default` se agrega automáticamente en `WHEN SETCHANGED(User)`; hoy el código nativo lo crea sin matriz. `admin` recibe concesión sobre `System.root` y `System_root`; `readonly` niega cambios sobre `System_root`; `selfRegister` niega la raíz y permite `Authentication.account`. El código Java también contiene excepciones para acciones con `ignoreReadOnlyPolicy` o `ignoreChangeSecurityPolicy`, que pueden devolver decisión neutra para el control de cambio. Por eso no basta con suponer que marcar un grupo como `Forbid` bloquea todo tipo de acción.

**Consecuencia de diseño:** los roles se deben tratar como perfiles de capacidades aditivas. No se puede usar un `Forbid` de un rol como excepción que anule una capacidad concedida por otro. Una política de base en `default` podría restringir el acceso no asignado, pero afectaría también a `readonly`, `selfRegister`, usuarios heredados y todo módulo upstream; requiere definir explícitamente los permisos que esos perfiles necesitan. No activar todavía un bloqueo global ni sembrar permisos por intuición. El inventario dirigido y la secuencia de revisión están en [Inventario de superficies de seguridad Retail](RETAIL_SECURITY_SURFACE_INVENTORY.md).

**Ciclo de sincronización nativo:** el XML de arranque conecta `ReflectionManager.initTask` a `initReflectionTask`; ésta espera `prereadSecurityPoliciesTask`, que espera `syncNavigatorElementParentsTask`, tras la sincronización de `NavigatorElement`. El trabajo de padres reconstruye la jerarquía desde la estructura del navegador y corre cuando cambió el hash de módulos y el servidor no usa `lightStart`. Se añadió una regresión estática que protege ese orden; la prueba runtime verifica el resultado en Reflection.

**Superficie de navegación:** el catálogo runtime previo enumeró 215 elementos de 27 namespaces pero no exportó el padre de cada `NavigatorElement`; no alcanza para validar herencia. REP-251 incorpora una consulta completa de la jerarquía y las 10 × 215 combinaciones de permiso directo/efectivo. Esta matriz requiere ejecución runtime en schema 8 antes de asignar reglas.

**Línea de base observada el 18/12/2026:** el smoke nativo #1393 inspeccionó los diez roles `rubrova_*) contra los 14 `PropertyGroup` del runtime: 140 pares exactos, cero permisos directos de grupo y cuatro dimensiones en `default` efectivo. Por eso, la existencia del catálogo de roles no equivale a una política RBAC configurada. Se auditan también los overrides de `ActionOrProperty` antes de cerrar el diagnóstico; los controles de negocio específicos continúan siendo una capa distinta.

**Aplicación dentro de formularios:** `FormInstance` conserva el `SecurityPolicy` de la sesión. Al construir el formulario, incorpora un `getReadOnlySecurityPolicy(session)` adicional cuando `showReadOnly` está activo; sólo agrega los campos/propiedades cuyo `checkPropertyViewPermission()` devuelve permitido. Al procesar eventos, `getEvents()` sólo incluye los manejadores automáticos cuyo `checkPropertyChangePermission()` devuelve permitido. Esto demuestra filtrado de presentación y eventos de formulario en el motor nativo, no una certificación de todos los puntos de entrada posibles.

**Cuidado con el modo de sólo lectura:** el policy adicional de `showReadOnly` se agrega a la misma `SecurityPolicy`; no sustituye las políticas de los roles activos. Por la precedencia de concesión, un `Permit` de otro rol puede imponerse al `Forbid` del policy `readonly`. No tratar `showReadOnly` ni la existencia del rol `readonly` como barrera absoluta sin probar combinaciones de rol principal, roles adicionales y políticas aplicadas al formulario. Las acciones de dinero, inventario y cambios de membresía necesitan además invariantes/constraints server-side propios, incluso cuando un elemento no se muestre.

### REP-252 — salud operativa del runtime tras la aceptación

El mismo artefacto del smoke #1399 registra 82 `SQLTimeoutException`, siete `UPDATE_CONFLICT`, un conflicto de serialización, cuatro intentos de crear una base ya existente y dos referencias a `dumb` durante el arranque temprano. La aceptación funcional terminó en success, por lo que estos eventos no equivalen a un fallo del smoke; tampoco deben ignorarse. Se detectaron 30 firmas de timeout asociadas a proyecciones que cruzan `OutgoingPayment` con empresa/POS/sesión, nueve en búsqueda/indexación de iconos, ocho en inventario/costo y seis en metadata Reflection. El siguiente análisis debe correlacionar esas consultas con sus formularios, propiedades, acciones y secuencia de arranque antes de aplicar optimizaciones o filtros. La lista global `Invoicing.outgoingPayments` conserva su gate de seguridad por empresa y rol; el timeout no demuestra por sí solo una exposición de datos ni una autorización incorrecta.

### Límite nativo que sí debe respetarse

`UserRole`, `mainRole`, `in` y las políticas de `Security` están modelados globalmente por usuario/rol, no por empresa. En MyCompany, `Employee.legalEntity` es una empresa principal, mientras que departamento y puesto son atributos organizativos; no equivalen automáticamente a sucursal, caja o turno.

Para el primer escenario de Rubrova Retail —una empresa con varias sucursales y cajas— se debe priorizar el rol nativo del empleado y la política nativa de Security, y añadir sólo las restricciones de alcance comercial que hagan falta para sucursal/POS/turno. Una regla de aprobación, separación de funciones, último propietario o auditoría puede proteger las propiedades/acciones nativas en servidor sin sustituir el modelo de identidad y roles.

Una relación contextual `Employee + Company + UserRole` sólo se evaluará si el producto necesita que **la misma identidad** tenga roles diferentes simultáneamente en distintas empresas y las capacidades nativas verificadas no cubren ese caso. No es parte de la arquitectura base ni una tarea aprobada por defecto.


## Evidencia runtime y forma nativa de la política

La extracción de Reflection quedó comprobada en la plataforma [#1389](https://github.com/JavierGrecco/Rubrova/actions/runs/50303559706): 14 grupos de propiedades con captions y padres resueltos (`hierarchyIncluded=true`), 215 entradas de navegación, 8.533 propiedades y 29.888 acciones. Esto permite auditar el árbol nativo; no implica que los roles Rubrova tengan reglas aplicadas.

La pantalla `securityPolicy` conserva dos formas de llegar a los mismos elementos: el árbol `PropertyGroup → ActionOrProperty` y la lista plana `pr = ActionOrProperty`. La macro upstream `initPropertyPermission` mantiene cuatro dimensiones independientes: `view`, `change`, `editObjects` y `groupChange`. Para cada dimensión existe una regla directa en `PropertyGroup` y otra en `ActionOrProperty`; el motor calcula la regla efectiva usando el ancestro más cercano. La regla directa del elemento tiene prioridad sobre la del grupo. El valor `Permission.default` representa ausencia de regla explícita y no es equivalente a `Permission.forbid`.

Rubrova debe configurar estas reglas en el motor nativo, después de construir y probar la matriz por rol; no debe crear una segunda tabla o formulario de RBAC. La protección server-side de las escrituras de membresía `in(CustomUser, UserRole)` y `mainRole(User)` es un control separado y todavía pendiente.


## Identidad individual

- Cada persona opera con su propio usuario.
- Se permite PIN rápido después de identificar al usuario, sin reemplazar autenticación apropiada.
- No se comparten credenciales de caja.
- Sesiones bloqueadas por inactividad según riesgo.
- Autenticación reforzada para propietarios y administradores.
- Recuperación de cuenta controlada y auditada.

## Roles y permisos

Roles iniciales: propietario, administrador, encargado, cajero, vendedor, depósito/compras, preparación/cocina, contador y auditor.

Los roles son configurables. El permiso se evalúa por acción, negocio, sucursal, caja, importe y contexto.

Acciones sensibles:
- Cambiar precios.
- Aplicar descuentos fuera de límite.
- Anular ventas.
- Devolver dinero.
- Reabrir turnos.
- Ajustar stock.
- Dar de baja productos.
- Registrar retiros y gastos.
- Crear salidas internas.
- Exportar datos.
- Ver información financiera o fiscal.
- Consultar auditorías.

La aprobación es obligatoria para anulaciones de ventas confirmadas, devoluciones, cortesías manuales y ajustes por diferencias de stock: debe autorizarla un gerente o superior. Los límites de otras acciones sensibles se configuran por comercio. La regla debe cumplirse en servidor y respetar separación de funciones.

### Matriz inicial de roles de Rubrova Retail

Los roles de negocio se deben implementar sobre `UserRole` y las membresías de `CustomUser` existentes. No crear una tabla paralela de usuarios, PIN o credenciales.

| Rol de negocio | Alcance operativo | Puede solicitar | Puede aprobar |
|---|---|---|---|
| Propietario | Administración del comercio, políticas, sucursales y supervisión integral | Sí | Sí, como autoridad de negocio |
| Gerente | Operación y control de las sucursales/cajas que tiene asignadas | Sí | Sí: anulaciones, devoluciones, cortesías, mermas y ajustes de stock |
| Encargado / supervisor | Supervisión diaria, revisión de turno, asignaciones y reconteos | Sí | No por defecto; sólo con rol de gerente explícito o delegación vigente |
| Cajero / vendedor | POS, ventas y cobros en cajas asignadas | Sí | No |
| Depósito / compras | Recepción, preparación, transferencias y conteos físicos | Sí | No |
| Preparación / cocina | Producción, consumo de ingredientes y declaración de mermas | Sí | No |
| Contador | Consulta financiera y reportes según autorización | No para ejecutar excepciones de POS/stock | No |
| Auditor | Consulta de registros, diferencias e historial | Puede abrir observaciones | No modifica documentos ni aprueba operaciones |

**Importante:** el rol técnico `admin` de lsFusion no debe equivaler automáticamente a gerente de negocio. La autorización comercial debe exigir el rol de propietario o gerente de Rubrova y el alcance correcto de negocio/sucursal/caja/ubicación. La asignación de esos perfiles debe realizarse mediante usuarios individuales; no utilizar cuentas compartidas ni PIN genérico de gerente.

### Matriz de autorización por operación

| Operación | Quién inicia | Quién autoriza | Efecto nativo que se conserva |
|---|---|---|---|
| Anular una venta confirmada | Cajero / vendedor | Gerente / propietario | Acción de cancelación de Invoice |
| Devolver mercadería y reintegrar dinero | Cajero / vendedor | Gerente / propietario | CreditNote, recepción/stock y OutgoingPayment según corresponda |
| Cortesía manual o entrega gratuita | Cajero / encargado / cocina | Gerente / propietario | Salida de stock clasificada y costo; no ocultar una entrega gratuita como venta ordinaria |
| Faltante/sobrante de inventario | Depósito / encargado / contador de zona | Gerente / propietario | AdjustmentDone y sus ledgers nativos |
| Merma, rotura o vencimiento | Cocina / depósito | Gerente / propietario según política | Documento/movimiento nativo clasificado |
| Transferencia entre ubicaciones | Responsable de origen | Usuario autorizado de destino acepta | ShipmentAcceptance y movimiento de inventario |
| Descuento o cambio manual de precio | Cajero / vendedor | Automático dentro del límite; gerente sobre el umbral | Precio/descuento nativo y evento de auditoría |
| Gasto/retiro extraordinario | Operador habilitado | Gerente / propietario según categoría y límite | OutgoingPayment y asociación al turno |

Un gerente/propietario puede ejecutar directamente una operación para la que tiene autoridad; en ese caso queda identificado como ejecutor y responsable. Cuando se crea una solicitud de aprobación, quien la inició nunca puede aprobar su propia solicitud. Si un gerente solicita una excepción que requiere segundo control, debe aprobar otro gerente o propietario.

### Secuencia obligatoria de autorización

1. La solicitud queda pendiente y no produce cambios de factura, pago, sesión, stock ni costo.
2. El gerente se autentica con su usuario personal. El servidor verifica rol de negocio, alcance, vigencia y que el solicitante sea distinto.
3. La aprobación queda ligada al documento y a su contenido: sucursal, caja/turno, artículos, cantidades, importes, moneda, medio de pago, ubicación y motivo, según el tipo de operación.
4. La aprobación vence, se consume una sola vez y queda obsoleta cuando cambian los datos aprobados o el documento original.
5. La ejecución invoca el flujo nativo dueño del efecto. No escribir directamente en Invoice, CreditNote, Payment, InvLedger o CostLedger.
6. Solicitud, aprobación/rechazo y ejecución quedan registradas como eventos relacionados. Si el proceso falla antes del efecto, no debe quedar una operación parcialmente aprobada ni duplicarse ante un reintento.

### Criterios de arqueo físico de mercadería

- El contador trabaja en una pantalla de conteo ciego: no ve stock teórico, diferencias previas ni último conteo.
- El universo incluye productos activos con existencia positiva, productos con existencia teórica cero y mercadería hallada físicamente sin saldo; la lista automática basada sólo en `onHand` no basta.
- El conteo conserva hora de inicio/corte, ubicación, contador y snapshot teórico. Los movimientos concurrentes se bloquean durante la ventana o se concilian por fecha/hora; nunca se compara sin más una cuenta antigua con el saldo actual.
- Una diferencia material, un artículo de alto riesgo o una diferencia repetida exige reconteo independiente por otra persona, también ciego.
- El contador puede explicar la diferencia y adjuntar evidencia; no puede aprobar ni aplicar el ajuste.
- Sólo gerente/propietario autoriza la diferencia. Después, el documento nativo Adjustment se completa mediante su transición protegida y se concilian InvLedger, CostLedger, lote, unidad, ubicación e informe.
- Un conteo nunca actualiza existencias por sí mismo. Un ajuste incorrecto se corrige con otro documento/movimiento compensatorio, sin borrar el registro anterior.

### Señales de prevención de pérdidas

Las alertas deben combinar anulaciones, devoluciones, cortesías, descuentos, salidas gratuitas, gastos, faltantes, ajustes negativos, diferencias repetidas y rendimiento de producción. Normalizar por cantidad de tickets, horas trabajadas, función, sucursal y permisos; mostrar importe/costo y evolución, sin establecer rankings acusatorios ni presumir culpabilidad. Toda alerta se revisa y resuelve por una persona autorizada.

## Lectura del informe de gastos de caja

El informe propio `rubrovaRetailCashExpenseReport` no debe heredar la lectura global de `OutgoingPayment`. Sus tres datasets (evolución semanal, categorías y detalle) filtran ahora por `rubrovaCanReadCashExpenseReport`: perfil gerente/administrador de negocio/contador/auditor/propietario, empresa principal coincidente con `Employee.legalEntity` y `rubrovaCanReadSession` sobre el POS/turno asociado. Los documentos sin sesión quedan fuera de este informe.

Este filtro protege los resultados del formulario; no reemplaza una política de lectura nativa `dataPermissionView` ni demuestra el control de cualquier consulta directa externa. La configuración general de `securityPolicy` y la auditoría de todos los canales siguen siendo gates antes de producción.

**Listado genérico upstream `Invoicing.outgoingPayments`:** la fuente `OutgoingPayment.lsf` guarda `company(OutgoingPayment)` como propiedad obligatoria y valida que `companyAccount` pertenezca a esa empresa, pero el formulario estándar lista pagos sin declarar filtro por empresa. Los filtros upstream actuales son fecha, tipo, socio y estado; no aíslan empresa. Además, un pago genérico puede no tener sesión POS (por ejemplo, proveedor o transferencia bancaria), por lo que no se debe reutilizar el predicado del informe de gastos de caja, que exige turno/sesión.

**Contrato de lectura candidato, no implementado:** gerente, administrador de negocio, contador, auditor o propietario sólo pueden leer pagos de la empresa principal de su empleado (`Employee.legalEntity`). Una concesión de acceso adicional a otra empresa no equivale a recibir allí un rol financiero; el `admin` técnico sin empleado comercial no obtiene lectura de negocio por defecto. El flujo debe permitir pagos sin sesión cuando la empresa principal coincide, y denegar empresa secundaria, cajeros/vendedores sin rol financiero y administración técnica.

La aceptación pendiente cubre listado, apertura de documento y acciones/API directas; un `FILTERS` visual por sí solo no sustituye `dataPermissionView`, validación de servidor ni auditoría. No extender todavía un filtro global al formulario upstream ni concederlo a perfiles operativos: primero cerrar canonical names/grupos en Reflection y probar todos los casos positivos y negativos. El catálogo debe resolver también los overloads de Reflection mediante selectores de clase; `Reflection.` sin especialización no basta.

## Registro de auditoría

Registrar:
- Inicio/cierre de sesión e intentos fallidos.
- Cambios de roles y permisos.
- Descuentos manuales y excepciones.
- Anulaciones, devoluciones y reembolsos.
- Ajustes y salidas de inventario.
- Modificaciones de precio y costo.
- Cierres, diferencias y reaperturas de caja.
- Cambios de configuración e integración.
- Exportaciones y consultas sensibles.

Cada evento incluye id, fecha, actor, negocio, sucursal, dispositivo, turno, acción, entidad afectada, valores relevantes, motivo, autorización y resultado.

Los logs no almacenan contraseñas, tokens, PAN completo, CVV, PIN, track ni datos personales innecesarios.
- Los datos de pagador recibidos para conciliación permanecen separados del CustomerAccount y no se exponen a CRM, RFM ni campañas.
- Marca y últimos cuatro dígitos de tarjeta son referencias de conciliación, no identidad.
- CBU/CVU/alias, tokens e IDs de instrumentos no se utilizan como claves universales de persona.

## Protección de registros

- Eventos append-only desde la aplicación.
- Sin edición o borrado de auditoría desde la interfaz.
- Controles de integridad y detección de alteración.
- Acceso restringido y registrado.
- Retención definida por tipo de dato y obligación legal.
- Backups separados y restauración probada.
- Protección contra inyección de logs.
- Exportaciones con alcance, fecha y responsable.

La inmutabilidad lógica no sustituye backups ni controles de acceso.

## Historial profesional y auditoría Rubrova

**Decisión:** el historial propio de Rubrova será la fuente autoritativa para operaciones, autorizaciones y cambios relevantes. Los macros de lsFusion/MyCompany siguen disponibles como ayuda de presentación y compatibilidad, pero no limitan qué debe registrar Rubrova ni pueden apagar el registro propio.

### Qué limitaciones eliminamos

La lectura de las fuentes 6.2 confirma cuatro límites del mecanismo heredado:

- `ObjectUtils.defineHistoryProperty` sólo registra las propiedades que cada módulo declara explícitamente. Captura fecha, usuario, equipo, tipo y una descripción textual; el evento no tiene por diseño un esquema común de aprobación, motivo, alcance, correlación ni valores tipados.
- `disableHistory()` aparece como opción global de `System.options`. Los macros `defineHistoryProperty` y varios registros documentales la consultan, por lo que un operador con acceso a esa opción puede dejar huecos en el historial nativo.
- `Doc.defineDocHistoryLineProperty` y `defineDocHistoryLine` excluyen documentos en estado Draft y también respetan `disableHistory()`. Esto deja sin timeline de cambios de borrador que sí pueden ser importantes para investigar quién preparó o modificó una operación.
- `defineHistoryModify` registra alta y baja genéricas, pero no convierte todos los campos en cambios tipados ni agrega motivo, aprobación o resultado. `defineDocStatusChange` conserva otra historia de estados con su propio esquema.

La plataforma también registra sesiones y cambios mediante `SystemEvents.Session`, pero ese registro es operativo y tiene una acción de limpieza por antigüedad (`clearApplicationLog`); no es la única fuente que debe demostrar la historia comercial.

**Cambio en Rubrova:** la opción heredada `disableHistory` queda retirada de la interfaz, se fuerza a falso al iniciar y una restricción impide volver a activarla desde la aplicación. Más importante aún, `RubrovaAuditTrail` no consulta ese flag: su registro propio funciona aunque un macro antiguo tenga una omisión. No se modifica el código upstream.

### Modelo propio incorporado

El módulo `extensions/lsfusion/RubrovaAuditTrail.lsf` incorpora `RubrovaAuditEvent` con:

- instante del evento, usuario, nombre/roles capturados al momento y equipo;
- código, categoría, severidad, resultado, módulo y acción que lo originaron;
- vínculo al objeto afectado y snapshot de tipo, clave y referencia visible;
- descripción, estado anterior y posterior saneados y motivo;
- referencia de aprobación y correlación de la operación;
- alcance de negocio, sucursal, caja y turno.

`rubrovaAppendAuditEvent` inserta el evento en la misma sesión del llamador. El `APPLY` que confirma la venta, devolución, recepción o ajuste debe confirmar también el evento; si la transacción se cancela, no debe quedar un evento de éxito huérfano. Los intentos denegados que deban persistir se registrarán en un flujo separado, después del rechazo, con resultado DENIED.

Las restricciones globales impiden editar o borrar los eventos desde la aplicación. La corrección se registra mediante otro evento relacionado, sin sobrescribir la evidencia original. La consulta creada es de sólo lectura. No se habilita todavía en el navegador general: antes debe quedar configurado el acceso por rol, negocio y sucursal.

### Qué falta para considerarlo profesional y completo

La primera versión es una **base de captura**, no un historial universal terminado. Las siguientes tareas obligatorias son:

1. Instrumentar los productores de eventos críticos: login/bloqueo, cambios de usuarios/roles, cambios de configuración, altas/bajas y modificaciones de catálogo/precios, ventas, descuentos, anulaciones, devoluciones, pagos, gastos, caja/turnos, compras/recepciones, lotes, producción, Scrap, inventario y ajustes.
2. Instrumentar cambios relevantes durante Draft, guardados, confirmaciones, rechazos, cancelaciones y compensaciones, distinguiendo una edición preparatoria de un hecho confirmado.
3. Reemplazar los snapshots libres por un esquema versionado y saneado: campos cambiados, antes/después, moneda, cantidad/unidad, costo/precio y referencias tipadas cuando apliquen. No registrar contraseñas, tokens, datos completos de tarjeta ni información personal que no aporte a la investigación.
4. Agregar identificador de evento exportable, secuencia/correlación estable y deduplicación de eventos para los puestos offline y reintentos.
5. Completar la vista Timeline por entidad y una búsqueda global con filtros por período, actor, negocio, sucursal, caja, turno, módulo, tipo, resultado y severidad; agregar paginación y exportación auditada.
6. Configurar permisos de lectura diferenciados: operador consulta el historial de sus operaciones dentro de su alcance; gerente consulta su negocio/sucursales; auditor consulta el alcance asignado; sólo perfiles de auditoría/propietario consultan el registro global. Cada consulta/exportación sensible genera otro evento.
7. Reforzar integridad fuera de la capa LSF: privilegios de base de datos de sólo inserción, controles contra UPDATE/DELETE directos, verificación periódica de integridad y anclaje de resúmenes firmados en una copia separada. Las constraints de aplicación actuales no protegen contra un administrador que modifica PostgreSQL directamente.
8. Definir retención, archivo, exportación y restauración. No borrar el evento original por corrección ni purgarlo con la limpieza general de sesiones; la política debe separar auditoría, datos personales y logs operativos.
9. Probar concurrencia, rollback, cancelación de formularios, reinicio, restauración, accesos cruzados y rendimiento con un volumen representativo.

**Aclaración sobre “eliminar restricciones”:** se eliminan los límites funcionales del historial heredado (captura optativa, omisión de Draft y el interruptor global). No se abre la auditoría sin control de acceso: ver datos de otra sucursal, sueldos, clientes, pagos o información sensible sigue requiriendo un permiso explícito y auditado.

## Cajas, turnos y arqueos

Asignar operador, caja, sucursal y período. Registrar fondo inicial, medios de pago, entradas, retiros, gastos y reembolsos. Permitir arqueo ciego, diferencia explicada y autorización para reapertura o ajuste.

### Autorización del conteo físico de efectivo

El conteo físico de efectivo implementa una matriz propia, más estricta que la de fiado:

- **Pueden iniciar y cargar el conteo:** cajero, vendedor, encargado, gerente y propietario. El operador queda fijado en el documento y sólo esa identidad puede cargar cantidades mientras el conteo siga sin revisar.
- **Pueden revisar y confirmar:** gerente o propietario con usuario individual, siempre distinto del operador. El administrador de negocio, encargado, cajero, vendedor, depósito, cocina, contador, auditor y el usuario técnico admin no obtienen permiso de aprobación por pertenecer a esos perfiles.
- La misma persona gerente/propietaria que revisó debe confirmar; el sistema no permite sustituir ni borrar la identidad o fecha histórica de revisión. Esto separa al operador del responsable de control sin simular dos aprobaciones distintas.
- El operador puede anular su propio borrador antes de la revisión. Una vez revisado, sólo el gerente/propietario que hizo esa revisión puede anularlo.
- El motivo de una diferencia sólo lo registra quien revisó. Es obligatorio para confirmar si la diferencia no es cero.
- Las acciones y constraints de servidor vuelven a comprobar el rol y las identidades. No alcanza con ocultar botones: CHANGED protege las escrituras directas de revisión, motivo, estado y cantidades; las operaciones usan APPLY SERIALIZABLE y registran eventos de auditoría.
- Al confirmar se compara otra vez el saldo contable con el snapshot. Si cambió, el documento queda STALE; si coincide, queda CONFIRMED. Un conteo no crea ajustes ni movimientos de caja.

**Límite pendiente antes de habilitarlo en producción:** la matriz actual autoriza por rol global, pero aún debe integrarse y probarse el alcance por empresa, sucursal, caja y turno. También faltan pruebas de concurrencia para dos altas sobre la misma caja/turno y para un movimiento de caja durante el conteo. La prueba histórica #1135 valida el flujo funcional anterior a la incorporación de este RBAC; la aceptación runtime del control de roles corresponde a una nueva ejecución de CI.

Los indicadores de desempeño deben contextualizar volumen, horas, función y permisos. Una mayor cantidad de anulaciones no prueba por sí sola una conducta incorrecta.

## Anulaciones y devoluciones

La operación original se conserva. Se genera un movimiento compensatorio relacionado. Se actualizan stock, pagos, cuentas y documentación fiscal según reglas. Una devolución no implica necesariamente que el artículo vuelva a stock vendible. El reembolso es un movimiento separado y debe prevenirse la duplicación.

## Movimientos internos no comerciales

Clasificaciones:
- Consumo propio o de personal.
- Muestra o degustación.
- Compensación autorizada a cliente.
- Promoción sin cargo.
- Donación.
- Uso interno o producción.
- Rotura, pérdida o vencimiento.
- Devolución a proveedor.

Se excluyen de reportes de ventas y demanda cuando no representan venta. Sí aparecen en movimientos de stock, costo, control administrativo, auditoría y documentación fiscal que corresponda.

Puede existir un menú restringido a administración para mantener la caja simple. La restricción de visibilidad no elimina registros ni impide el acceso de auditoría autorizado. No se implementan ventas no declaradas ni mecanismos para ocultar ingresos u operaciones.

El tratamiento documental y fiscal de cada salida debe configurarse con asesoramiento contable y conforme a normativa vigente.

## Control de pérdidas y prevención de mermas en Retail

**Estado:** requisito funcional obligatorio y diseño documentado. No significa que las autorizaciones, alertas o arqueos de mercadería estén implementados o aceptados en runtime.

### Autorización obligatoria de operaciones sensibles

En el POS minorista, las siguientes operaciones requieren autorización de un usuario con rol **gerente o superior** (administrador o propietario), cualquiera sea el importe:

- **Anulación de una venta confirmada:** el cajero puede solicitarla y aportar el motivo; no puede ejecutar la anulación por sí solo.
- **Devolución:** la aprobación debe existir antes de confirmar la nota de crédito, el reintegro y cualquier efecto de inventario derivado. La aprobación cubre la venta original, artículos, cantidades, importes y medio de reintegro.
- **Cortesía o entrega sin cargo:** incluye regalar productos, bonificar una línea al 100 %, degustaciones, muestras y compensaciones a clientes. Debe quedar clasificada, justificada y aprobada; nunca debe convertirse en una venta normal con importe cero que oculte la salida física.
- **Ajuste de inventario por diferencia:** un conteo no modifica existencias. La diferencia sólo llega al ledger cuando un ajuste separado fue validado y aprobado.

El permiso debe verificarse en el servidor, dentro de la transacción que cambia el estado o genera los documentos/ledgers. Ocultar un botón o pedir una confirmación visual no constituye autorización. Un usuario de caja o depósito no puede elevar sus propios permisos. El rol de encargado/supervisor no alcanza por defecto; sólo puede actuar como gerente cuando exista una delegación explícita, vigente, acotada a negocio/sucursal y registrada.

### Flujo de aprobación y separación de funciones

1. El operador inicia una solicitud vinculada a una operación concreta y el sistema conserva su borrador, contexto y motivo.
2. El gerente se identifica con su propia cuenta; no se admiten usuarios genéricos ni un PIN de gerente compartido.
3. El servidor comprueba rol, negocio, sucursal, caja, turno, vigencia y alcance de la autorización.
4. La aprobación queda vinculada al contenido exacto: documento original, líneas, productos, cantidades, moneda, importe, medio de pago y motivo. Si alguno cambia, la autorización deja de ser válida.
5. La aprobación es de un solo uso, vence según una política configurable y se consume atómicamente junto con la operación. No puede reutilizarse para otra venta, otra devolución ni un importe distinto.
6. Se registran por separado solicitud, aprobación/rechazo y ejecución. El operador que solicita no puede aprobar su propia solicitud. Una excepción de emergencia del propietario, si alguna vez se habilita, debe ser una política explícita y auditable, desactivada por defecto.

Una aprobación no debe crear el documento dos veces ni dejar una autorización consumida cuando la operación fue cancelada antes de producir efecto. Los reintentos deben ser idempotentes. Si el servidor no puede verificar identidad, permisos o estado actual, la operación queda pendiente y no genera efectos de dinero ni stock.

### Registro obligatorio de cortesías y consumos

Cada salida sin venta debe tener una clasificación y un documento trazable, por ejemplo: cortesía a cliente, degustación/muestra, consumo de personal, uso interno, producción, donación, rotura, merma, vencimiento o devolución a proveedor. La clasificación define tratamiento de stock, costo e informes; no borra el movimiento. Una promoción automática previamente configurada se distingue de una cortesía manual, pero conserva su campaña/regla y líneas en la auditoría.

El registro conserva producto, unidad, cantidad, lote cuando aplique, costo utilizado, sucursal/ubicación, operador, aprobador, fecha, turno, motivo y documento relacionado. Los informes deben separar ventas, descuentos comerciales, cortesías, consumos internos y mermas. Una salida gratuita nunca puede desaparecer del inventario ni quedar fuera de los reportes de control.

### Arqueo físico de mercadería

El control de stock debe soportar inventarios completos y conteos cíclicos por ubicación, familia o producto. El flujo esperado es:

- **Conteo ciego:** quien cuenta ve artículo, código de barras, unidad y ubicación, pero no la existencia teórica. Se puede asignar el conteo por zonas y turnos.
- **Corte temporal:** cada conteo conserva fecha/hora y el saldo teórico al mismo corte. Los movimientos que ocurran mientras se cuenta deben conciliarse por secuencia/fecha; no se compara ingenuamente una cantidad antigua con el saldo actual.
- **Cobertura real:** incluir productos con existencia teórica cero, mercadería encontrada sin saldo, ubicaciones secundarias, unidades/embalajes, lotes y vencimientos. No asumir que una lista creada sólo desde productos con `onHand` cubre los artículos en cero.
- **Doble conteo:** una diferencia material, un producto de alto riesgo o una discrepancia repetida requiere reconteo ciego por otra persona antes de ajustar.
- **Causa y autorización:** toda diferencia debe tener motivo tipificado y comentario cuando sea necesario. El ajuste negativo o positivo requiere aprobación de gerente o superior; el contador no puede aprobar su propia diferencia.
- **Aplicación controlada:** el conteo es evidencia física, no un movimiento. Una vez aprobado, se crea/termina el documento nativo de ajuste y se concilian cantidad, ubicación, costo y ledgers. Se conserva el conteo inicial, los reconteos, la aprobación y el ajuste resultante.

El control debe calcular faltantes/sobrantes por unidades y costo, por producto, categoría, depósito, ubicación y período. No se permite borrar un conteo confirmado ni sobrescribir su resultado: una corrección genera un nuevo conteo o un movimiento compensatorio relacionado.

Para una rotisería o elaboración propia, el alcance también debe poder comparar ingredientes consumidos, producción obtenida, porciones vendidas, cortesías, desperdicio y rendimiento de cada tanda. Los consumos y mermas se registran como movimientos internos clasificados, no como ventas ficticias.

### Señales de alerta para reducir el robo hormiga

El sistema debe detectar patrones y pedir revisión, no acusar automáticamente a una persona. Entre las señales configurables:

- anulaciones después de cobrar o cerca del cierre del turno;
- devoluciones repetidas, devoluciones sin reingreso físico cuando corresponde, diferencias entre nota de crédito y pago, o múltiples devoluciones de la misma venta/línea;
- cortesías, descuentos manuales, cambios de precio o cantidades modificadas fuera de la política;
- diferencias negativas recurrentes por producto/ubicación, ajustes manuales repetidos, stock negativo y movimientos fuera del horario/turno asignado;
- salidas de caja, apertura de cajón sin venta cuando el hardware permita registrar el evento, y diferencias reiteradas entre saldo esperado y efectivo contado;
- desvíos de consumo/rendimiento en producción, mermas y cortesías por encima de parámetros configurados.

Los indicadores se normalizan por cantidad de tickets, horas/turnos trabajados, volumen, función y permisos; un número bruto de anulaciones o devoluciones no basta para concluir mala conducta. Las alertas requieren revisión humana y quedan registradas con su resolución.

### Reutilización nativa y brechas comprobadas en la fuente

- `InvoiceCanceled` contiene la acción nativa de cancelar una factura confirmada; en la fuente revisada no se observó una aprobación de gerente integrada en esa acción.
- `CreditNote`, `PosDashboardReturn` y `PosDashboardReturnPayment` proporcionan el circuito nativo de devolución y reintegro. `RubrovaRetailReturns` limita la cantidad acumulada devuelta y `RubrovaRetailRefundLimits` limita el reintegro por medio al importe efectivamente cobrado; esos límites no sustituyen una aprobación de gerente.
- `Adjustment` registra el ajuste y la cantidad teórica; `AdjustmentList` permite capturar cantidades físicas; `AdjustmentDone` calcula la diferencia y materializa las líneas de ajuste. Ésta es la base a reutilizar para afectar el inventario, no un segundo ledger Rubrova.
- La carga automática nativa de `Adjustment` se basa en productos con `onHand`; por eso la integración debe probar expresamente productos en cero y productos encontrados sin saldo teórico.
- `RubrovaRetailCashReconciliation` es un conteo de efectivo por denominación. No es un arqueo de mercadería y no debe reutilizarse como tal. La acción de revisión guarda usuario y hora en el conteo; no constituye por sí sola aprobación gerencial, doble control ni RBAC comercial aceptado.

Estas observaciones son lectura de fuente, no aceptación runtime de permisos, concurrencia, persistencia ni conciliación. Antes de modificar los módulos se debe ejecutar el CLI obligatorio de integración para cada `MODULE` exacto, revisar `REQUIRE` y consumidores, y comprobar el modelo de identidad/permisos nativo de MyCompany/lsFusion.

### Pruebas mínimas de aceptación

| ID | Escenario | Resultado exigido |
|---|---|---|
| LP-01 | Cajero intenta anular una venta confirmada sin aprobación | Rechazo del servidor; factura, pago, caja y stock sin cambios |
| LP-02 | Gerente aprueba una anulación concreta | Se anula una sola vez; autorización, motivo y documentos relacionados quedan auditados |
| LP-03 | Operador intenta autoaprobar, reutilizar, usar una aprobación vencida o cambiar líneas/importes después de aprobar | Rechazo; la autorización no se consume para otra operación |
| LP-04 | Devolución sin gerente, con cantidad excedida o reintegro por encima de lo cobrado por el medio | Rechazo sin nota confirmada, reembolso ni movimiento de stock indebido |
| LP-05 | Devolución parcial aprobada y repetida | Cantidades, crédito, medio de pago, reintegro, sesión, recepción y ledgers concilian sin duplicados |
| LP-06 | Cortesía/manual free item sin aprobación y luego con aprobación | Primer caso bloqueado; segundo deja salida física, costo, clasificación y autorización auditables |
| LP-07 | Conteo ciego con existencia cero, sobrante, faltante, lote y unidad de medida | El contador no ve el saldo teórico; todos los artículos físicos/esperados quedan representados |
| LP-08 | Diferencia material y reconteo por otro usuario | Se preservan ambos resultados; sólo el ajuste autorizado afecta el ledger nativo una vez |
| LP-09 | Movimiento de stock concurrente durante el conteo | El conteo queda obsoleto o se concilia al corte correcto; nunca ajusta sobre una base inconsistente |
| LP-10 | Usuario sin alcance intenta aprobar en otra sucursal/negocio | Rechazo de servidor; no hay fuga ni efecto cruzado |
| LP-11 | Reinicio después de solicitud, aprobación, rechazo y ajuste | Estados, identidades, vínculos, cantidades, importes y auditoría persisten |
| LP-12 | Revisión de alertas de riesgo | Señales explicables, normalizadas y revisables; ninguna sanción o acusación automática |

**Gate de liberación:** no considerar esta capacidad terminada hasta probar controles negativos por rol, autorización de servidor, separación de funciones, un solo efecto por operación, conciliación de inventario/costo/dinero, concurrencia y persistencia tras reinicio. La compilación o la presencia del formulario no bastan.

## Investigación de capacidades nativas de seguridad y trazabilidad

**Alcance y evidencia:** revisión estática de las fuentes fijadas en `vendor/platform` y `vendor/mycompany`. Confirma capacidades declaradas en código; no demuestra por sí sola su configuración en cada instalación, autorización efectiva en runtime, protección contra manipulación ni aceptación funcional.

### 1. Identidad y autorización de la plataforma

- `Authentication` define `User`, `SystemUser` y `CustomUser`, con identidad/login, usuario actual y estado de bloqueo. `Employee` de MyCompany hereda de `Individual` y `CustomUser`, y su formulario permite asignar membresías `UserRole`.
- `Security` proporciona `UserRole`, rol principal y membresías adicionales, más una política configurable `permit / forbid / default` sobre elementos de navegación, acciones y propiedades. También contempla permisos de lectura, cambio, edición de objetos y cambio de grupos de propiedades. Es una base RBAC real que conviene reutilizar.
- La fuente incluye roles de plataforma como `admin`, `readonly`, `default` y `selfRegister`. No se encontró en el circuito Retail una matriz terminada de `cajero`, `encargado`, `gerente` y `propietario`, ni evidencia de que las acciones críticas tengan permisos configurados y probados por esos perfiles.
- Un permiso que reserva una acción al gerente no sustituye una aprobación separada. Para los casos de Rubrova se necesita que un empleado solicite una operación pendiente y que otra identidad, con rol suficiente, apruebe el contenido exacto antes de que el servidor produzca sus efectos.

**Fuentes:** [`Authentication.lsf`](../vendor/platform/server/src/main/lsfusion/system/Authentication.lsf), [`Security.lsf`](../vendor/platform/server/src/main/lsfusion/system/Security.lsf), [`Employee.lsf`](../vendor/mycompany/src/main/lsfusion/masterdata/partners/employees/Employee.lsf).

### 2. Historial y auditoría disponibles

- `ObjectUtils` proporciona macros para crear historial por objeto y registrar cambios de propiedades. Los registros incluyen entidad relacionada, fecha/hora, usuario, equipo, tipo y descripción con valor anterior/nuevo. También ofrece formularios para consultar el historial.
- La cobertura es optativa: cada módulo debe invocar las macros correspondientes y elegir qué propiedades registrar. Existe además `disableHistory()` como interruptor global; los cambios cubiertos por `defineHistoryProperty` y varios macros de documentos no se registran cuando ese interruptor está activo.
- `Doc` aporta historial de cambios de estado con usuario y fecha/hora, y macros para registrar cambios de cabecera y líneas. No todos los datos/operaciones quedan registrados automáticamente por el solo hecho de usar MyCompany.
- Por lo tanto, estas utilidades son una buena base de transparencia e investigación, pero **no equivalen a un log universal append-only, inmutable y resistente a administradores**. Se deben restringir las políticas de historial, proteger las clases de historia, auditar cambios y probar intentos de borrado/modificación.

**Fuentes:** [`ObjectUtils.lsf`](../vendor/mycompany/src/main/lsfusion/utils/ObjectUtils.lsf), [`Doc.lsf`](../vendor/mycompany/src/main/lsfusion/utils/Doc.lsf), [mapa de utilidades MyCompany §2.20](platform-audit/MYCOMPANY_6_2_UTILITY_MODULES.md).

### 3. Controles de inventario y movimientos internos

- `Adjustment` calcula la cantidad teórica por producto/ubicación y permite preparar el documento de ajuste. Usa el control de acceso por ubicación del dominio de inventario.
- `AdjustmentList` permite capturar cantidades físicas por código de barras, producto, unidad y ubicación. Es una base útil para el recorrido de conteo, pero el formulario general de `Adjustment` también expone la cantidad teórica; no se puede anunciar como inventario ciego sin configurar y probar una interfaz/permisos separados.
- La acción nativa `AdjustmentDone` calcula `real - theoretical` y materializa `InvAdjustment` por la diferencia. No aparece una etapa obligatoria de aprobación de gerente entre el conteo y el efecto sobre stock. El ajuste terminado puede cancelarse por `AdjustmentCanceled`, conservando el mecanismo documental nativo.
- El llenado automático de `Adjustment` se basa en productos con `onHand`; por eso no garantiza una lista completa de productos con existencia teórica cero ni de artículos encontrados físicamente sin saldo. La cobertura de esos casos debe diseñarse expresamente.
- `ShipmentAcceptance` exige que el usuario que acepta tenga acceso a la ubicación de destino. Cuando el usuario de origen no tiene ese acceso, el ingreso en destino puede quedar pendiente de aceptación. Es un control nativo útil para separar responsabilidades entre depósitos, aunque no reemplaza el arqueo físico ni la aprobación de ajustes por diferencia.

**Fuentes:** [`Adjustment.lsf`](../vendor/mycompany/src/main/lsfusion/inventory/adjustments/Adjustment.lsf), [`AdjustmentDone.lsf`](../vendor/mycompany/src/main/lsfusion/inventory/adjustments/AdjustmentDone.lsf), [`AdjustmentCanceled.lsf`](../vendor/mycompany/src/main/lsfusion/inventory/adjustments/AdjustmentCanceled.lsf), [`AdjustmentList.lsf`](../vendor/mycompany/src/main/lsfusion/inventory/adjustments/lists/AdjustmentList.lsf), [`ShipmentAcceptance.lsf`](../vendor/mycompany/src/main/lsfusion/inventory/shipments/acceptance/ShipmentAcceptance.lsf), [mapa de inventario](platform-audit/MYCOMPANY_6_2_INVENTORY_LEDGER_MAP.md).

### 4. Controles Retail existentes

- La cancelación de factura está implementada por el módulo nativo `InvoiceCanceled`; en la acción revisada no se encontró un flujo de solicitud/aprobación gerencial.
- `CreditNote`, `PosDashboardReturn` y `PosDashboardReturnPayment` componen la devolución y el reintegro. Las extensiones Rubrova `RubrovaRetailReturns` y `RubrovaRetailRefundLimits` ya limitan las cantidades devueltas y el importe reintegrado por medio al cobrado originalmente. No proporcionan por sí solas aprobación de gerente.
- La devolución separa el documento de crédito, el retorno físico de mercadería y el egreso de dinero. Esos efectos tienen que permanecer conciliados y no se deben tratar como un único evento.
- `RubrovaRetailCashReconciliation` agrega un conteo de efectivo por denominación y comparación con el saldo de cuenta. Es control de caja, no inventario de mercadería; su aceptación de UI, concurrencia, persistencia y permisos sigue pendiente según su ficha.

#### Puntos transaccionales que deben protegerse

- `InvoiceCanceled.cancel` cambia `canceled(Invoice)` dentro de una sesión nueva. No basta con ocultar el botón; el cambio de estado debe ser rechazado por servidor cuando no exista autorización vigente.
- `PosDashboardReturn.return` crea una `Bill` de devolución en borrador y la vincula con la factura original mediante `CreditNote.create`. El efecto de reintegro aparece después: `PosDashboardReturnPayment.posPayment` crea `OutgoingPayment` con `done=TRUE`, lo relaciona con la deuda de la nota mediante `paid(Bill, OutgoingPayment)`, marca la nota `ready=TRUE` y aplica todo con `APPLY SERIALIZABLE`. La ruta de cancelación del diálogo elimina las salidas y limpia `ready`.
- Por ello, la aprobación de una devolución debe cubrir la nota exacta y los medios/importes que se van a reintegrar; la autorización tiene que proteger el commit de la nota y de los pagos salientes relacionados. No es suficiente aprobar la apertura del borrador ni sólo la nota sin el reintegro.
- `AdjustmentDone.validate` cambia `done(Adjustment)` y activa el documento de diferencia. `ScrapDone.markAsDone` cambia `done(Scrap)` y activa la salida. Son puntos concretos de transición que deben bloquearse sin autorización.
- Los módulos revisados usan acciones concretas. La instrucción `ACTION+` de lsFusion agrega implementaciones a acciones declaradas `ABSTRACT`; no es un mecanismo para envolver arbitrariamente `InvoiceCanceled.cancel` o `AdjustmentDone.validate`. La integración no debe fingir un override que la plataforma no ofrece.
- El mecanismo a validar es una **restricción global del servidor** vinculada al cambio de estado (`SETCHANGED` sobre `canceled(Invoice)`, `ready(Bill)`, `done(OutgoingPayment)`, `done(Adjustment)` y `done(Scrap)`, con relaciones tipadas e indexadas). En una devolución, la condición debe reconocer que la deuda es una nota de crédito y que el pago saliente está imputado a esa nota.
- `CHECKED BY` puede filtrar los selectores nativos, pero no reemplaza la restricción global: la documentación de lsFusion aclara que las asignaciones realizadas por otras acciones no pasan por el filtro de selección; la regla debe comprobarse al aplicar la transacción.
- Las restricciones deben hacer una búsqueda acotada por documento/solicitud aprobada, no agregaciones históricas pesadas. La autorización se valida y consume de forma idempotente; una modificación posterior del documento invalida el visto bueno.

**Referencias de lenguaje:** [ACTION+ en lsFusion 6.x](https://docs.lsfusion.org/v6/ACTION_plus_statement/), [CONSTRAINT en lsFusion 6.x](https://docs.lsfusion.org/v6/CONSTRAINT_statement/) y [reglas de constraints/cambios](https://docs.lsfusion.org/Rules_changes/).

**Fuentes:** [`InvoiceCanceled.lsf`](../vendor/mycompany/src/main/lsfusion/invoicing/invoices/InvoiceCanceled.lsf), [`CreditNote.lsf`](../vendor/mycompany/src/main/lsfusion/invoicing/invoices/creditnotes/CreditNote.lsf), [`PosDashboardReturn.lsf`](../vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/return/PosDashboardReturn.lsf), [`PosDashboardReturnPayment.lsf`](../vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/return/PosDashboardReturnPayment.lsf), [`RubrovaRetailReturns.lsf`](../extensions/lsfusion/RubrovaRetailReturns.lsf), [`RubrovaRetailRefundLimits.lsf`](../extensions/lsfusion/RubrovaRetailRefundLimits.lsf), [ficha de arqueo de caja](platform-audit/modules/RubrovaRetailCashReconciliation.md).

### 4.1. Salidas no comerciales: reutilizar primero Scrap

La revisión de fuente identifica una base más adecuada que registrar cortesías como ventas ficticias:

- `ScrapType` permite configurar `id`, nombre, numerador y ubicación predeterminada por tipo de salida. `ScrapInitial` carga solamente un tipo inicial genérico llamado `Scrap`; no incorpora automáticamente las clasificaciones que necesita Rubrova.
- `Scrap` contiene ubicación, tipo, fecha, nota y líneas de artículo/cantidad. No incluye de base un destinatario/cliente ni un aprobador específico.
- `ScrapDone` marca el documento como terminado. `ScrapInv` proyecta sus líneas activas a `InvLedger` como egresos físicos; `ScrapCost` genera `OutCostLedger` para valorizar la salida.
- Esta estructura es candidata para registrar cortesía a cliente, consumo de personal, degustación/muestra, donación, rotura, vencimiento y otras salidas sin venta. Deben ser tipos separados, no un único cajón genérico. Para cortesías a clientes Rubrova debe agregar el destinatario y el motivo; para producción, los consumos normales de receta deben seguir el circuito de fabricación y reservar `Scrap` para desperdicio o pérdida real.
- La transición `done(Scrap)` debe estar protegida por el mismo esquema de autorización de servidor para las categorías sensibles. La cancelación nativa se mantiene y debe producir una reversión conciliable.
- **No se activa aún como política final:** validar que los informes distingan cada `ScrapType`, que las salidas no se mezclen con ventas/demanda, y que cantidad, unidad, lote, costo y ubicación concilien tras reinicio.

**Fuentes:** [`Scrap.lsf`](../vendor/mycompany/src/main/lsfusion/inventory/scraps/Scrap.lsf), [`ScrapType.lsf`](../vendor/mycompany/src/main/lsfusion/inventory/scraps/ScrapType.lsf), [`ScrapInitial.lsf`](../vendor/mycompany/src/main/lsfusion/inventory/scraps/ScrapInitial.lsf), [`ScrapDone.lsf`](../vendor/mycompany/src/main/lsfusion/inventory/scraps/ScrapDone.lsf), [`ScrapCanceled.lsf`](../vendor/mycompany/src/main/lsfusion/inventory/scraps/ScrapCanceled.lsf), [`ScrapInv.lsf`](../vendor/mycompany/src/main/lsfusion/inventory/scraps/ScrapInv.lsf), [`ScrapCost.lsf`](../vendor/mycompany/src/main/lsfusion/inventory/scraps/ScrapCost.lsf).

### 5. Dictamen de reutilización

| Necesidad | Base aprovechable | Brecha de Rubrova |
|---|---|---|
| Identidad del personal | `Authentication` + `Employee` | Definir altas, bajas, bloqueo, sesiones y recuperación; probar identidades individuales |
| Roles y permisos | `Security` + `UserRole` | Configurar matriz por rol, negocio, sucursal, caja, acción e importe; ejecutar pruebas negativas |
| Auditoría | `ObjectUtils` + `Doc` | Completar cobertura, impedir desactivación/borrado no autorizado y agregar registro protegido de aprobaciones/ejecuciones |
| Anulaciones y devoluciones | `InvoiceCanceled`, `CreditNote`, POS y límites Rubrova | Solicitud, aprobación separada del gerente y ejecución atómica en servidor |
| Cortesías y consumo interno | `Scrap` + `ScrapType` + `ScrapInv`/`ScrapCost` como base candidata de salida no comercial | Extender con destinatario/solicitante/aprobador y clasificar tipos; validar informes antes de habilitar |
| Arqueo de mercadería | `Adjustment`, `AdjustmentList`, `AdjustmentDone`, `InvLedger` | Conteo ciego, corte temporal, doble conteo, artículos en cero, diferencias autorizadas y conciliación |
| Transferencias internas | `ShipmentAcceptance` y permisos por ubicación | Probar separación de funciones y recepción efectiva por otro usuario |
| Robo hormiga / patrones | Historial, documentos, caja, ventas y ledgers | Construir indicadores explicables, alertas y seguimiento; no hay detector automático acreditado |

### 6. Ruta de integración ejecutable por módulo

La guía integrada de seguridad también es la primera lectura obligatoria para las rutas CLI de los módulos que participan del circuito. El catálogo debe mostrar dependencias, consumidores, cierre de composición y referencias sin resolver antes de modificar cualquiera de ellos.

El workflow documental y `scripts/platform/local-preflight.sh --platform` ejecutan el resolvedor exacto para:

- Identidad y roles: `Authentication`, `Security`, `Employee`.
- Historial: `ObjectUtils`, `Doc`.
- Anulaciones/devoluciones: `InvoiceCanceled`, `CreditNote`, `PosDashboardReturn`, `PosDashboardReturnPayment`, `RubrovaRetailReturns`, `RubrovaRetailRefundLimits`.
- Inventario/ajustes/traslados: `Adjustment`, `AdjustmentList`, `AdjustmentDone`, `AdjustmentCanceled`, `ShipmentAcceptance`.
- Salidas no comerciales/mermas: `Scrap`, `ScrapType`, `ScrapInitial`, `ScrapDone`, `ScrapCanceled`, `ScrapInv`, `ScrapCost`.

Las rutas `InvLedger` y `CostLedger` conservan sus pasaportes individuales: [InvLedger](platform-audit/modules/InvLedger.md) y [CostLedger](platform-audit/modules/CostLedger.md). Para inventario, seguir además [el mapa de ledgers](platform-audit/MYCOMPANY_6_2_INVENTORY_LEDGER_MAP.md); para POS, [el mapa Retail](platform-audit/MYCOMPANY_6_2_RETAIL_POS_SESSIONS_MAP.md).

**Criterio de puerta:** no iniciar cambios LSF hasta que cada módulo requerido tenga ruta exacta sin ambigüedad, consumidores y dependencias revisados, composición conocida y pruebas de aceptación diseñadas. Que el CLI resuelva un módulo es inventario estructural, no aprobación funcional ni evidencia runtime.

### 7. Estado de la investigación del proyecto

Sí existe investigación previa y utilizable, pero está distribuida y es parcial; no hay un pasaporte de seguridad completo para cada módulo:

- [`SECURITY_POSTURE.md`](SECURITY_POSTURE.md): madurez, límites y puertas pendientes de aceptación productiva.
- Este documento: objetivos de seguridad, auditoría y prevención de pérdidas.
- [`LSFUSION_6_2_CAPABILITY_MAP.md`](platform-audit/LSFUSION_6_2_CAPABILITY_MAP.md): mapa general de autenticación, seguridad, roles y permisos de plataforma.
- [`MYCOMPANY_6_2_UTILITY_MODULES.md`](platform-audit/MYCOMPANY_6_2_UTILITY_MODULES.md): historial y utilidades compartidas.
- [`MYCOMPANY_6_2_INVENTORY_LEDGER_MAP.md`](platform-audit/MYCOMPANY_6_2_INVENTORY_LEDGER_MAP.md): ajustes, ledgers, ubicaciones, transferencias y diferencias.
- [`MYCOMPANY_6_2_RETAIL_POS_SESSIONS_MAP.md`](platform-audit/MYCOMPANY_6_2_RETAIL_POS_SESSIONS_MAP.md): anulaciones, devoluciones, sesiones, reintegros y caja.
- [`MYCOMPANY_6_2_MODULE_INTEGRATION_DIRECTORY.md`](platform-audit/MYCOMPANY_6_2_MODULE_INTEGRATION_DIRECTORY.md) y `scripts/platform/module-integration-route.mjs`: rutas para investigar módulos exactos, consumidores y dependencias.

El relevamiento general de MyCompany/lsFusion permanece abierto. Antes de modificar fuentes se deben ejecutar las rutas CLI de `Authentication`, `Security`, `Employee`, `ObjectUtils`, `Doc`, `InvoiceCanceled`, `CreditNote`, `PosDashboardReturn`, `PosDashboardReturnPayment`, `Adjustment`, `AdjustmentList`, `AdjustmentDone`, `AdjustmentCanceled`, `ShipmentAcceptance`, `Scrap`, `ScrapType`, `ScrapInitial`, `ScrapDone`, `ScrapCanceled`, `ScrapInv`, `ScrapCost`, `InvLedger` y `CostLedger`, y completar los pasaportes/matrices que correspondan. La lectura estática no reemplaza esa puerta ni los tests de runtime.

**Conclusión:** los proyectos base sí aportan autenticación, control de acceso, historial selectivo, ajustes de inventario, transferencias con aceptación, un documento configurable de salida no comercial (`Scrap`) y circuitos de devolución. No aportan, tal como está hoy configurado y probado Rubrova, un sistema terminado de prevención de robo hormiga, aprobaciones gerenciales obligatorias, inventario ciego con reconteo independiente ni auditoría inmutable. La decisión correcta es reutilizar la infraestructura y desarrollar las brechas como extensiones propias, con pruebas negativas y conciliación.

## Otras brechas transversales detectadas

La revisión no termina en el historial. Estas brechas deben formar parte del plan de profesionalización de Rubrova:

| Prioridad | Área | Brecha que falta cerrar | Dirección de Rubrova |
|---|---|---|---|
| P0 | Autorización de servidor | Roles de negocio, alcance multiempresa/sucursal/caja/ubicación y aprobaciones separadas aún no están aceptadas en runtime | Implementación propia sobre `UserRole`, restricciones globales y solicitudes de aprobación de un solo uso |
| P0 | Auditoría | El nuevo helper aún no está conectado a todos los productores ni tiene protección frente a SQL directo | Instrumentación por dominio, permisos de DB, verificación y anclaje externo |
| P0 | Integridad de operaciones | Anulación, devolución, ajuste, Scrap y gastos requieren evento, autorización y efecto nativo en el mismo commit | Pruebas negativas, serialización, idempotencia, conciliación y compensaciones |
| P0 | Inventario | Falta aceptar conteo ciego, artículos en cero, reconteo independiente, corte temporal y ajuste autorizado | Extender `Adjustment` sin duplicar `InvLedger`/`CostLedger` |
| P0 | Continuidad | Los backups y restore deben demostrar recuperación de ventas, pagos, stock, costos, auditoría y configuración en equipo limpio | Ensayos de restore, checksum, RPO/RTO y conciliación posterior |
| P1 | Pagos y caja | Un timeout puede dejar un cobro en estado incierto; falta cobertura completa por terminal, webhook y reembolso | Estados pendientes/confirmados/rechazados, outbox/inbox, idempotencia y conciliación por proveedor |
| P1 | Offline multi-caja | Dos cajas sin comunicación no pueden asegurar la última unidad si no existe reserva exclusiva o coordinación local | Servicio de inventario de sucursal, cuotas offline, secuencia local y resolución explícita de conflictos |
| P1 | Integraciones | La resiliencia actual tiene evidencia más fuerte en lecturas GET/simulaciones que en escrituras externas | Contratos POST/webhook por proveedor, firma, replay protection, idempotencia y estados inciertos |
| P1 | Rotisería/producción | BOM/Manufacturing aporta una base, pero faltan lotes/tandas, rendimiento real, vencimientos, mermas y trazabilidad de ingredientes/porciones | Producción por lote, consumo real vs receta, FEFO, merma y costo por tanda |
| P1 | Reportes e inteligencia | No se debe inferir rentabilidad sólo de ventas: faltan hechos históricos coherentes de precio, costo, descuentos, cortesías, faltantes y stockout | Modelo analítico versionado y reconciliado con ledgers; indicadores explicables |
| P1 | Privacidad | Faltan pruebas de acceso/exportación, retención por categoría, minimización y redacción de logs | Clasificación de datos, consentimiento cuando aplique, acceso registrado y borrado/anónimo conforme a política |
| P2 | Operación y soporte | Falta una consola de salud que una backups, colas, terminales, integraciones, trabajos y alertas sin exponer secretos | Observabilidad con correlación, métricas, alertas y procedimientos de recuperación |
| P2 | Cadena de suministro | Debe completarse fijación de Actions por SHA, SBOM, escaneo de dependencias y revisión continua | Release reproducible, manifiestos, hashes y gestión de vulnerabilidades |

No todo debe implementarse antes de vender un primer piloto, pero P0 sí bloquea una instalación que maneje dinero, stock o información comercial real. P1 debe diseñarse desde ahora para no perder datos históricos que después no se pueden reconstruir.

## Privacidad y aislamiento

- Separación estricta por negocio.
- Acceso mínimo necesario.
- Cifrado en tránsito y protección de secretos.
- Cifrado de datos almacenados cuando corresponda.
- Minimización y retención definida.
- Consentimiento y preferencias de comunicación.
- Acceso a datos sensibles auditado.
- Datos sintéticos para pruebas.
- No mostrar datos comerciales de un negocio a otro sin base legal, anonimización robusta y controles aprobados.

## Estándares

Usar OWASP ASVS 5.0 como catálogo verificable de controles. La adopción se registra con requisitos, pruebas y evidencias; no se declara certificación por el solo hecho de consultar el estándar.

Para pagos con tarjeta se priorizan terminales, tokenización y formularios hospedados por proveedores, minimizando el alcance de datos de tarjeta. Rubrova no almacena PAN completo, CVV/CVC, PIN/PIN block ni datos de banda/track. El alcance PCI aplicable debe ser revisado por especialistas antes de procesar o almacenar datos.

La identidad de comprador, pagador y titular del instrumento son conceptos distintos. Los datos de pagador limitados por el proveedor a conciliación no pueden usarse para identificar o perfilar clientes.


## Referencias y normativa a validar

- OWASP ASVS 5.0: catálogo de requisitos verificables para controles de aplicación. Se seleccionará el nivel de requisitos según riesgo y se mantendrá evidencia de pruebas: https://asvs.owasp.org/.
- NIST SSDF SP 800-218 v1.1 es la referencia final publicada. NIST SP 800-218 Rev. 1 / v1.2 seguía figurando como borrador en la consulta del 19/11/2026; no se tratará como versión final hasta su publicación: https://csrc.nist.gov/Projects/ssdf/publications.
- PCI DSS v4.0.1: revisar el alcance aplicable con un especialista y el adquirente. La primera estrategia es no almacenar ni procesar datos completos de tarjeta y delegar el pago a terminales/proveedores: https://www.pcisecuritystandards.org/es/document_library/.
- Ley argentina 25.326 y normativa complementaria: definir finalidad, minimización, acceso, retención, derechos del titular y seguridad de datos personales: https://www.argentina.gob.ar/normativa/nacional/ley-25326-64790/actualizacion.
- RG 1415 actualizada: el texto vigente incluye modificaciones posteriores, entre ellas RG 5678/2025 y RG 5866/2026. El artículo 27 contempla documentación del traslado y entrega aun cuando no sea una compraventa, con el detalle y excepciones que establezca la norma: https://www.argentina.gob.ar/normativa/nacional/resoluci%C3%B3n-1415-2003-81316/actualizacion.

La aplicación concreta de normas fiscales y de privacidad debe revisarse con profesionales responsables antes de producción. Esta documentación no reemplaza asesoramiento legal o contable.

## Estado comprobable de RubrovaRetailRoles — actualización 16 de diciembre de 2026

La extensión `RubrovaRetailRoles.lsf` ya forma parte del `REQUIRE` de `RubrovaCustom`. Su fuente declara diez roles comerciales y los predicados centrales para identificar cajero, vendedor, encargado, gerente, administrador de negocio, propietario, depósito, cocina, contador y auditor. La creación inicial se hace de forma idempotente en `onStarted()` mediante `UserRole` y `userRoleSID`, sin crear una identidad ni credenciales paralelas.

**Alcance implementado en la fuente:** además del catálogo de diez roles, el módulo ya contiene autorizaciones por empresa, sucursal, POS y turno abierto. Usa `Employee`/`CustomUser` nativo, exige empleado activo y empresa autorizada, permite al propietario acceder a las sucursales de su empresa y admite asignaciones específicas de sucursal, caja y turno. Las restricciones de caja/turno se mantienen en modo restrictivo después de activar asignaciones específicas, y los cambios de alcance generan eventos en `RubrovaAuditTrail`. La extensión del formulario nativo `employee` expone esos ámbitos. El smoke nativo #1289 verificó por separado revocar un turno conservando temporalmente el POS, revocar luego el POS y persistir ambos eventos y denegaciones después del reinicio. No existe una pantalla independiente de credenciales ni un control de asignación/revocación de las membresías `in(Employee, UserRole)`: eso sigue siendo una brecha distinta. Tampoco existe todavía una matriz completa de mínimo privilegio para navegación, acciones, propiedades y datos.

**Diferencia entre autorización de fiado y otras operaciones sensibles:**

- El predicado específico `rubrovaCanApproveCredit(User)` incluye al encargado, gerente, administrador de negocio y propietario. Esto es coherente con permitir que un encargado autorizado apruebe fiado; no lo convierte en gerente para anulaciones, devoluciones, cortesías o ajustes de inventario.
- El predicado de dos argumentos `rubrovaCanApproveCredit(approver, requester)` agrega la condición de que aprobador y solicitante sean personas distintas. Todo flujo que requiera separación de funciones debe invocar la variante de dos argumentos con el solicitante real. Usar sólo la variante de un argumento no impide la autoaprobación.
- Las reglas generales de este documento para anulación de ventas, reintegros, cortesías y diferencias de stock siguen exigiendo gerente o superior, salvo delegación explícita y acotada, cuya vigencia y alcance todavía deben implementarse y probarse.
- El rol técnico `admin` de lsFusion no forma parte de los predicados de aprobación de negocio y no debe otorgar facultades comerciales por sí solo.

**Evidencia runtime — workflow #1279:** la ejecución [#1279 / `49685303647`](https://github.com/JavierGrecco/Rubrova/actions/runs/49685303647), sobre HEAD `337c5f4`, terminó `success`. El smoke Linux nativo emitió `UI_CASH_COUNT_ROLE_MATRIX_VERIFIED=true`, `UI_CASH_COUNT_SCOPED_AUTH_VERIFIED=true` y `UI_CASH_DENOMINATION_COMPANY_SCOPE_VERIFIED=true`. Además, verificó dos altas concurrentes desde sesiones de cajero con un único borrador, transición a `STALE` por movimiento concurrente, auditoría y persistencia del estado `STALE` después del reinicio. El gasto quedó reconciliado con dos egresos pagados por ARS 301 y el gasto original RCE/000001 de ARS 300 identificado por su descripción. El smoke también completó la aceptación de la instancia demo aislada y publicó `RUBROVA_NATIVE_SMOKE=passed`. Esto acepta los escenarios concretos ejecutados; no completa la gobernanza de membresías ni la matriz de permisos general.

**Evidencia adicional de revocación — workflow #1289, 16 de diciembre de 2026:** [run #1289 / `49788208402`](https://github.com/JavierGrecco/Rubrova/actions/runs/49788208402), HEAD `8155648d191c40f5de8f4503ee901ced1d31606b`, terminó `success` en Linux nativo. La prueba revocó primero el alcance de turno: el cajero conservó el POS, perdió el turno y no pudo solicitar el conteo; el gerente no pudo aprobar el conteo del turno revocado. Luego revocó el POS: ambos accesos quedaron denegados y los modos restrictivos siguieron activos. El log publicó `UI_CASH_COUNT_SCOPE_SESSION_REVOCATION_VERIFIED=true` y `UI_CASH_COUNT_SCOPE_POS_REVOCATION_VERIFIED=true`. Tras reiniciar, `UI_RESTART_PERSISTENCE_CASH_SCOPE_REVOCATION=true` confirmó que ambas revocaciones, las dos denegaciones, la imposibilidad de solicitar/aprobar y un evento de auditoría por ámbito persistían. Las tres fases watchdog fueron aceptadas: POS 183 s, persistencia 19 s y demo local 16 s; el smoke terminó con `RUBROVA_NATIVE_SMOKE=passed`. macOS ARM64 quedó omitido por la matriz. Esto prueba sólo esos escenarios de POS/turno y no completa gobernanza de membresías, rollback ni mínimo privilegio general.
## Revalidación integral de caja y alcance — workflow #1326, 16 de diciembre de 2026

El workflow [#1326 / `49851486598`](https://github.com/JavierGrecco/Rubrova/actions/runs/49851486598), HEAD `9407528ee77c7f2cc9c2a64d5900ccee5d6441c4`, terminó `success` en Linux nativo x86_64. También finalizaron correctamente prevalidación compartida, Windows, compilación/empaquetado lsFusion 6.2 + GWT + MyCompany 6.2 y diagnóstico Docker/Linux. macOS ARM64 quedó `skipped`.

**La matriz probada corresponde a las reglas propias de autorización del conteo de efectivo; no es todavía la política global `securityPolicy` de lsFusion.** El payload `UI_CASH_COUNT_ROLE_MATRIX_VERIFIED=true` verificó:

- Cajero, vendedor, encargado, gerente y propietario pueden solicitar el conteo.
- Administrador de negocio, administrador técnico, depósito, cocina, contador y auditor no pueden solicitarlo.
- Gerente y propietario pueden aprobar un conteo de otra persona, pero no el propio.
- Cajero, vendedor, encargado, administrador de negocio, depósito, cocina, contador, auditor y administrador técnico no pueden aprobarlo.

El marcador `UI_CASH_COUNT_SCOPED_AUTH_VERIFIED=true` confirmó acceso de cajero a empresa/sucursal/POS/turno asignados; denegación de otra empresa, sucursal y POS de reintegro no asignado; denegación al vendedor sin sucursal; aprobación del gerente dentro del turno; alcance heredado del propietario a las sucursales de su empresa; y denegación de acceso comercial al administrador técnico. La empresa principal tenía tres denominaciones activas y la empresa secundaria cero para la misma moneda (`UI_CASH_DENOMINATION_COMPANY_SCOPE_VERIFIED=true`).

**Revocación independiente:** primero se revocó el turno conservando el POS. El cajero perdió acceso/solicitud al turno y el gerente no pudo aprobarlo; quedó un evento de auditoría. Luego se revocó el POS: ambos ámbitos quedaron denegados, los modos restrictivos siguieron activos y se registró un evento de POS. Tras reiniciar persistieron las dos revocaciones, denegaciones y contadores de auditoría (`UI_CASH_COUNT_SCOPE_SESSION_REVOCATION_VERIFIED=true`, `UI_CASH_COUNT_SCOPE_POS_REVOCATION_VERIFIED=true`, `UI_RESTART_PERSISTENCE_CASH_SCOPE_REVOCATION=true`).

**Conteo obsoleto:** el smoke probó un egreso real de ARS 1 después de un snapshot de ARS 200. El saldo observado quedó en ARS 199 y el conteo pasó a `STALE`; después del reinicio mantuvo snapshot 200, observado 199, operador `CI Cashier`, revisor `CI Manager`, `staleAt`, `staleBy`, exactamente un evento `CASH_COUNT_STALE` y ningún borrador pendiente. Los ledgers de caja se mantuvieron conciliados en ARS 3.199 (`UI_RESTART_PERSISTENCE_CASH_COUNT_STALE=true`).

El smoke además aceptó POS, cierre de turno, movimientos de efectivo, devoluciones, gastos, arqueo, informe histórico de inventario, backup/restore PostgreSQL, reinicio y demo aislada (`RUBROVA_NATIVE_POS_ACCEPTANCE=passed`, `RUBROVA_NATIVE_POSTGRES_BACKUP_RESTORE=passed`, `RUBROVA_NATIVE_RESTART_PERSISTENCE=passed`, `RUBROVA_NATIVE_DEMO_ACCEPTANCE=passed`, `RUBROVA_NATIVE_SMOKE=passed`).

**Límites que siguen vigentes:** esta ejecución demuestra los escenarios de conteo, empresa/sucursal/POS/turno y revocación enumerados; no siembra ni valida los permisos nativos generales de navegación, formularios, acciones, propiedades y datos para los diez perfiles. Tampoco gobierna altas/revocaciones de `in(CustomUser, UserRole)` o `mainRole(User)`, no prueba revocación de empresa/sucursal ni rollback de todas las auditorías, y no conecta todavía los predicados de crédito/fiado, mayorista y consignación. No ampliar esta evidencia específica a “RBAC general aceptado”.

## Riesgo de permisos predeterminados en roles comerciales — 9 de diciembre de 2026

**Hallazgo verificado en las fuentes 6.2:** la asignación de roles a una persona ya está disponible en la pantalla nativa `MasterData.Employee`: el formulario presenta `UserRole` y la propiedad `in` sobre el empleado. Por tanto, Rubrova debe reutilizar esta pantalla/membresía `CustomUser` y no crear otra tabla o formulario de credenciales.

**La membresía efectiva no se reduce a la propiedad `in`:** `Security.lsf` declara `TABLE customUserRole (CustomUser, UserRole)` y `in(CustomUser, UserRole)`. El formulario nativo `customUser` escribe `PROPERTIES(u, ur) in`; `Employee` hereda `CustomUser` y su formulario escribe `PROPERTIES(e,ur) in`. Además, lsFusion define `mainRole = DATA UserRole (User)`, proyecta esa propiedad sobre `CustomUser` mediante `mainRole(CustomUser user) = mainRole[User](user)` y suma esa relación a `overIn(User, UserRole)`. Finalmente, `has(User, UserRole)` combina `in(user, role) OR overIn(user, role)`. Por eso `mainRole(User)` también puede satisfacer las comprobaciones `has()` que consumen los predicados de Rubrova: proteger solamente `in` dejaría sin cubrir una ruta efectiva de membresía.

El gate pendiente debe gobernar en servidor las escrituras de `in` y de `mainRole`, sin depender de qué pantalla, acción o API las origine. El barrido de fuentes productivas revisadas no encontró una escritura de `mainRole`; REP-224 añadió una única escritura deliberada y efímera en la fixture CI para probar que `mainRole` alimenta `has()` mediante `overIn`; no se ha completado un inventario exhaustivo de todos los puntos de escritura de `mainRole` en módulos, acciones, importaciones e interfaces API. La sonda CI no se instala en producción y no demuestra que la vía esté gobernada: sólo comprueba la semántica de lectura efectiva. La protección server-side y las pruebas negativas de cada canal siguen pendientes.

**Resultado del barrido dirigido de escritores — 16 de diciembre de 2026:** se inspeccionaron 115 archivos LSF del HEAD de trabajo: las 12 extensiones propias, los 49 archivos LSF de la plataforma incluidos en el árbol vendor, 47 archivos de MyCompany cuyos nombres/localización corresponden a usuarios, autenticación, seguridad, empleados, personas, individuos o importación de identidad, y los 7 archivos LSF de fixtures/demo bajo `scripts/platform/fixtures`. En las fuentes de implementación de producción revisadas no apareció una asignación de escritura a `mainRole`. La única escritura actual del repositorio es una sonda deliberada y efímera en `scripts/platform/fixtures/RubrovaCISalesFixture.lsf`: crea un empleado sintético sin membresía directa de gerente y le asigna `mainRole[User] = rubrova_gerente` para comprobar la ruta `overIn` → `has()`. No se instala en la composición de producción. Los puntos de escritura de membresía observados fueron:

- formulario nativo `customUser`: `PROPERTIES(u, ur) in`;
- formulario nativo `employee`: `PROPERTIES(e,ur) in`;
- bootstrap de plataforma: asignación de `admin` al usuario cuyo login es `admin`, `default` durante `WHEN SETCHANGED(User)` y `selfRegister` en `onUserRegister`;
- `scripts/platform/fixtures/RubrovaCISalesFixture.lsf`: en `onFinallyStarted()` realiza once asignaciones `in` para los diez perfiles de negocio: diez identidades de prueba y un segundo contador con el mismo rol en la otra empresa;
- La misma fixture CI asigna una sola vez `mainRole[User]` al empleado `rubrova-ci-main-role-only`, sin concederle `in(..., rubrova_gerente)`; su API verifica que `mainRole`, `has()` y `rubrovaIsManager()` resuelvan el rol y que la membresía directa siga ausente;
- `scripts/platform/fixtures/RubrovaLocalDemoRetail.lsf`: en `onFinallyStarted()` asigna `rubrova_propietario` únicamente a la identidad `rubrova-demo-owner` de la base demo aislada.

`RubrovaRetailRoles.onStarted()` crea los diez objetos `UserRole` de negocio, pero no asigna membresías a personas. Las escrituras bajo `scripts/platform/fixtures` son preparación efímera de CI/demo, no funciones disponibles para usuarios de producción; aun así, cualquier constraint global deberá contemplarlos mediante un bootstrap técnico acotado, nunca mediante un bypass genérico para `admin`.

También se revisaron los módulos de importación de Employee e Individual del vendor sin encontrar escrituras de esos roles en el código inspeccionado. Este barrido es una reducción importante de incertidumbre, pero **no equivale a una prueba exhaustiva de todo canal de escritura**: no inspecciona SQL directo, modificaciones manuales de PostgreSQL, bytecode/dependencias externas, código Java fuera de la ruta LSF revisada ni integraciones desplegadas fuera del repositorio. La decisión correcta sigue siendo diseñar una protección server-side que cubra las dos propiedades efectivas (`in` y `mainRole`) y preserve explícitamente el bootstrap técnico legítimo, antes de habilitar asignación de roles comerciales a usuarios reales.

## Precedencia efectiva de Security 6.2 — fuente Java y LSF

La revisión de `SecurityPolicy.java`, `RoleSecurityPolicy.java` y `ElementSecurityPolicy.java` confirma que los permisos entre roles se combinan como unión de capacidades: el servidor retorna permitido si algún rol activo concede; una denegación sólo deja el resultado en falso si no existe otra concesión; sin regla explícita, `checkPermission` conserva el valor inicial `true`. El `permit(User, NavigatorElement)` de LSF refleja la misma regla: concede si algún rol permite o, en ausencia de cualquier `forbid`, conserva acceso.

Dentro de cada rol, el permiso asignado directamente a un elemento prevalece sobre el más cercano de su jerarquía padre (`PropertyGroup` → `ActionOrProperty`, y `NavigatorElement` → elemento hijo). La jerarquía resuelve de dónde hereda una regla; no transforma la precedencia multirol en un sistema de denegación absoluta.

La fuente Java también confirma dos excepciones que deben quedar en el inventario de acciones: una acción puede quedar oculta cuando su permiso de cambio está prohibido; pero `ignoreReadOnlyPolicy` o `ignoreChangeSecurityPolicy` pueden devolver `null` para el control de cambio. Por lo tanto, hay que revisar los flags de las acciones sensibles y validar directamente en servidor.

**Decisión:** la matriz no se sembrará todavía. Un `forbid` del rol auditor o cajero no puede usarse como veto frente a un `permit` de otro rol activo. Hay que decidir qué combinaciones de roles están permitidas, modelar la base técnica `default`, probar las políticas efectivas por usuario y mantener constraints server-side independientes para aprobaciones y movimientos sensibles.

**Inventario dinámico de Security — sonda CI en diagnóstico, aceptación runtime pendiente:** la fixture temporal consume Reflection y obtiene canonical names/captions de navegación, SIDs/captions de grupos y los PropertyDraw de formularios seleccionados. El primer intento de exportar relaciones `parent` desde agregados falló en el arranque nativo #1364 con `ClassCastException: MeanClassWheres cannot be cast to ClassExprWhere` durante la inicialización de propiedades agregadas. La sonda se redujo temporalmente: enumera por separado las clases concretas `NavigatorAction` y `NavigatorFolder`, deja vacíos los campos de padre y reutiliza `Reflection.canonicalNameActionOrProperty(PropertyDraw)` para no reconstruir el `MULTI` nativo en la consulta. Esta salida parcial sirve para aislar la causa; **no constituye el catálogo jerárquico requerido para configurar permisos**. Sigue exigiéndose el contraste de cantidades/filas, la distinción Purchase.orders/Sales.orders y la propiedad nativa `in` en Authentication.customUser y MasterData.employee. No configura ninguna concesión ni afirma que la matriz esté aplicada.

**Alcance de roles y empresas — decisión vigente para el primer escenario:** `UserRole`, `mainRole`, `in` y `has(User, UserRole)` son globales por identidad, tal como los proporciona Security. Esto es deliberado para el primer producto: un comercio con varias sucursales y cajas, donde la persona opera para su empresa principal y los permisos del rol se combinan con el contexto comercial. `Employee.legalEntity` identifica esa empresa principal; `rubrovaEmployeeCompanyAccess` permite un alcance adicional, pero no convierte ese acceso en un rol de propietario, gerente o administrador.

Los permisos de cada rol deben configurarse en `securityPolicy` nativo. Los predicados de un argumento (`rubrovaIsOwner(User)`, `rubrovaCanManageCreditPolicy(User)`, etc.) identifican el rol, pero no bastan para autorizar una operación en una empresa. Los consumidores de procesos de negocio deben usar variantes que reciban la `MasterData.Company` derivada del documento/POS/turno y validen en servidor la empresa principal del empleado. El conteo ya usa variantes de alcance para operador, aprobador y turno. Se añadieron variantes con contexto de empresa para solicitud/aprobación de crédito y políticas de crédito, mayorista y consignación.

**Límite actual de integración:** el barrido de las 12 extensiones propias y las 7 fixtures LSF no encontró consumidores de los predicados de crédito/fiado, políticas de mayorista ni consignación. Por tanto, las nuevas variantes sólo fijan el contrato de autorización para futuras integraciones: no prueban que esos procesos estén protegidos ni que estén implementados. Cada consumidor deberá derivar la empresa del objeto de negocio en servidor, invocar la variante con empresa, comprobar solicitante/aprobador y separación de funciones, y registrar la autorización/ejecución en la misma transacción.

La decisión para el alcance inicial es **no crear una relación paralela `Employee + Company + UserRole`**. La concesión adicional de empresa no eleva privilegios. Si en el futuro se necesita que una misma identidad sea gerente en A y cajera en B simultáneamente, se reabre la evaluación como requisito distinto: primero se probará si el modelo nativo y los filtros de contexto pueden expresarlo; sólo si no alcanza se diseñará la extensión mínima, conservando `UserRole` y `Security` como motor de permisos.

## Alternativa condicional para roles diferentes por empresa (no aprobada ni implementada)

Esta alternativa sólo se abrirá si un requisito real exige que la misma persona sea, por ejemplo, gerente en una empresa y cajera en otra al mismo tiempo. Antes se debe probar el modelo nativo con `Employee.legalEntity`, las membresías `UserRole`, las políticas de `Security` y los filtros de datos existentes. Si el caso no puede resolverse de forma segura con esas capacidades, se diseñará la extensión mínima que aporte contexto empresarial, conservando `UserRole` y `Security` como motor de permisos. No crear una tabla paralela de roles, usuarios o credenciales ni avanzar con `rubrovaEmployeeCompanyRole(Employee, Company, UserRole)` por anticipado. Esta alternativa no es una tarea pendiente del primer escenario ni bloquea la configuración del RBAC nativo.

- **Acceso adicional no equivale a rol.** `rubrovaEmployeeCompanyAccess` permite entrar al ámbito, pero no concede gerente ni propietario en esa empresa.
- Ser propietario de A no concede autoridad de administración sobre B.
- Los SID `rubrova_*` permanecen como roles nativos globales. Cada consumidor de negocio debe agregar contexto de empresa en servidor; una membresía global no autoriza por sí sola operar como gerente/propietario en una empresa secundaria.
- El `admin` técnico de la plataforma no puede obtener un bypass comercial.
- **Proteger al último propietario.** No se puede quitar ni bloquear al último propietario activo de una empresa; una transferencia requiere un segundo propietario activo confirmado.
- **Bootstrap inicial de un solo uso.** El primer propietario se crea mediante un flujo explícito de instalación, con consumo persistido; no se admite una excepción permanente para `admin`, `default` o el primer usuario autenticado.
- **Auditoría transaccional.** La asignación, revocación y transferencia se valida en servidor y transacción. Actor, empresa, empleado, rol, resultado y motivo se registran en `RubrovaAuditTrail` en la misma transacción.
- **Migración explícita.** Las membresías globales existentes no se copian a todas las empresas. Se genera un informe previo y cada rol se asigna a una empresa por decisión explícita del responsable.

### Escenarios obligatorios antes de habilitarlo

1. Una persona es gerente en A y cajera en B: puede aprobar en A y no puede aprobar en B.
2. Tener acceso adicional a B sin rol asignado en B no concede gerente ni propietario.
3. El propietario de A no puede administrar personal, sucursales o cajas de B sólo por ser propietario en A.
4. El `admin` técnico sin asignación comercial no puede conceder roles, administrar alcances ni aprobar operaciones de negocio.
5. La revocación del último propietario activo se rechaza; una transferencia válida deja dos propietarios activos durante el cambio y queda auditada.
6. El bootstrap se consume una sola vez; repetirlo no crea ni reemplaza propietarios.
7. Formulario, acción, API e importación aplican las mismas restricciones server-side y la auditoría sobrevive al reinicio.

**Gate:** el caso multiempresa con roles diferentes no se habilita ni se declara listo hasta que exista un requisito, una decisión de arquitectura y pruebas específicas. Este gate no obliga a crear un RBAC paralelo ni debe retrasar la configuración y validación del RBAC nativo para el escenario de una empresa con varias sucursales.



La extensión `RubrovaRetailRoles.lsf` crea los diez roles de negocio y predicados de consulta/autorización, pero no configura `dataPermission`, `dataPermissionView`, `dataPermissionChange`, `dataPermissionEditObjects`, permisos de navegación ni `disableRole` para esos perfiles. En `Security.lsf`, `permit(User, NavigatorElement)` devuelve acceso si algún rol activo concede el elemento **o si ningún rol activo lo prohíbe explícitamente**. En consecuencia, un rol nuevo sin prohibiciones no constituye por sí mismo una restricción de navegación por función. Esta observación se limita a la política de navegación verificada; las políticas de acciones, propiedades y datos deben auditarse por separado antes de concluir su comportamiento efectivo.

`createSystemUserRoles()` crea los roles técnicos `admin`, `readonly`, `default` y `selfRegister`, pero no asigna un perfil de permisos comercial a los diez roles Rubrova. Tampoco se debe inferir que un usuario con membresía `rubrova_cajero` o `rubrova_encargado` queda automáticamente limitado a su pantalla operativa.

**Cobertura del guard estático en CI — HEAD `75a6be1`:** además del barrido dirigido manual de 115 archivos descripto arriba, la prueba recorre recursivamente los cuatro árboles de código LSF mantenidos por Rubrova: `extensions/lsfusion` (12), `vendor/platform/server/src/main/lsfusion` (49), `vendor/mycompany/src/main/lsfusion` (800) y `scripts/platform/fixtures` (7), un total de **868 archivos LSF** en este HEAD. El guard enmascara comentarios/cadenas, resuelve llamadas multilínea con paréntesis balanceados y separa argumentos anidados. Inventaría concesiones `in(..., userRoleSID('...'))`, detecta variables declaradas como `UserRole` en las formas revisadas y busca escrituras tanto `mainRole(...)` como `mainRole[User](...)`. En este alcance mantiene 15 concesiones directas por SID en tres archivos (3 de plataforma, 11 de la fixture CI y 1 de la demo aislada) y una única escritura `mainRole`, allow-listed en la fixture CI para discriminar la ruta alternativa; no hay escritores `mainRole` en los módulos de producción revisados. 

**Límite del guard:** es un detector estático acotado, no un parser completo de LSF ni una barrera server-side. No resuelve todas las expresiones dinámicas de tipo, alias retornados por funciones, SQL directo, Java/bytecode externo, cambios manuales de PostgreSQL ni integraciones fuera del repositorio. Un nuevo patrón de declaración puede requerir ampliar el inventario y la prueba. La ausencia de hallazgos en esos 868 archivos no demuestra que todo canal externo de escritura esté cerrado.

**Decisión de seguridad:** no asignar estos roles a operadores reales ni anunciar RBAC comercial listo para producción hasta definir permisos explícitos por navegación, acciones, propiedades y datos; probar combinaciones de múltiples roles (incluido un rol con `forbid` y otro con `permit`), permisos directos/API, separación entre `admin` técnico y propietario de negocio, y ámbito por empresa/sucursal/caja/ubicación. La matriz debe aplicar mínimo privilegio, con denegación explícita donde corresponda, sin depender de ocultar botones. La asignación de membresías debe reutilizar `Employee` nativo y los cambios de roles deben quedar auditados.

## Estado de consumo de predicados comerciales — 9 de diciembre de 2026

Los predicados de alcance y caja sí tienen consumidores: `RubrovaRetailCashReconciliation.lsf` invoca `rubrovaCanRequestCashCount(currentUser(), Pos)`, `rubrovaCanApproveCashCount(approver, operator, Session)`, `rubrovaCanReadSession` y `rubrovaCanAccessSession` en sus operaciones y filtros. Por eso la autorización del conteo no depende únicamente de ocultar botones.

En cambio, las búsquedas de referencias para `rubrovaCanRequestCredit`, `rubrovaCanApproveCredit`, `rubrovaCanManageCreditPolicy`, `rubrovaCanManageWholesalePolicy` y `rubrovaCanManageConsignment` no encuentran todavía consumidores en acciones, restricciones o procesos comerciales. Esos predicados no protegen hoy solicitudes/aprobaciones de fiado, políticas mayoristas ni consignaciones. Para activarlos, cada flujo debe consumir el predicado adecuado, validar el solicitante, documento y alcance, y registrar autorización/efecto/auditoría en la misma transacción. La variante de dos argumentos de aprobación debe recibir al solicitante real.

La existencia de consumidores para arqueo no completa el RBAC general. Antes de habilitar perfiles comerciales reales se requiere gobernar la membresía `UserRole` y definir/testear permisos explícitos para navegación, acciones, propiedades y datos.


## Alcance implementado por empresa, sucursal, caja y turno — actualización 16 de diciembre de 2026

### Modelo vigente en la fuente

Los roles y el alcance son verificaciones distintas. `has(User, UserRole)` identifica el perfil; los predicados siguientes determinan dónde puede operar. El modelo usa las entidades nativas de MyCompany y la sucursal comercial propia de Rubrova, sin convertir `Department` ni `Inventory.Location` en sucursales.

- **Empresa:** `rubrovaEmployeeForUser` vincula `User` con `MasterData.Employee`; `rubrovaCanAccessCompany` exige empleado activo y valida `Individual.legalEntity` o una concesión explícita `rubrovaEmployeeCompanyAccess`. Sólo el propietario con acceso efectivo puede administrar alcances de esa empresa.
- **Sucursal:** `rubrovaEmployeeStoreAccess` asigna empleados a `RubrovaRetailStore`. El propietario alcanza las sucursales de su empresa; los demás perfiles requieren asignación. Una constraint impide conceder una sucursal de una empresa ajena al empleado.
- **Caja/POS:** `rubrovaEmployeePosAccess` permite limitar a cajas concretas. La asignación de POS activa `rubrovaEmployeePosScopeRestricted`; revocar la última asignación no abre automáticamente todas las cajas. La ampliación o el cambio explícito del modo queda reservado al propietario autorizado.
- **Turno:** `rubrovaEmployeeSessionAccess` permite delegar un turno abierto concreto, derivando empresa/sucursal/caja desde `Session.pos`. La asignación activa `rubrovaEmployeeSessionScopeRestricted`; las operaciones requieren turno abierto mediante `rubrovaCanAccessSession`, mientras la lectura histórica dentro del alcance usa `rubrovaCanReadSession`.
- **Auditoría y formularios:** las concesiones/revocaciones de empresa, sucursal, caja y turno y los cambios de modo restrictivo generan eventos `RubrovaAuditTrail` en el mismo ciclo transaccional. El formulario nativo `employee` expone los alcances; no se crea una tabla paralela de usuarios.

Las constraints validan autoridad del propietario, estado activo/no archivado, coherencia empresa-sucursal-POS y turno abierto. El `admin` técnico no obtiene una excepción comercial por su rol de plataforma.

### Evidencia runtime ya observada

El workflow #1279 (`49685303647`, HEAD `337c5f4`) estableció la primera matriz nativa de alcance:

- `UI_CASH_COUNT_SCOPED_AUTH_VERIFIED=true`: la matriz incluyó acceso de cajero a su empresa/sucursal/POS/turno asignados; denegación a una caja no asignada, otra empresa y otra sucursal; denegación al vendedor sin asignación de sucursal; acceso/aprobación del gerente dentro del turno; acceso heredado del propietario a la sucursal; y denegación del `admin` técnico al alcance comercial.
- `UI_CASH_DENOMINATION_COMPANY_SCOPE_VERIFIED=true`: el propietario administró tres denominaciones de su empresa y la segunda empresa no recibió ninguna para la misma moneda.
- `UI_CASH_COUNT_ROLE_MATRIX_VERIFIED=true`: pasó la matriz de solicitud/revisión y separación de funciones.

El workflow [#1311 del 16/12/2026](https://github.com/JavierGrecco/Rubrova/actions/runs/49829603196), sobre HEAD `2118cbb`, volvió a completar build, smoke nativo Linux x86_64 y demo local:

- **Revocación POS/turno:** se probaron por separado. Tras reiniciar, el cajero conservó ambos modos restrictivos, no tuvo acceso a POS ni sesión ni pudo solicitar la sesión; el gerente tampoco pudo aprobar el turno revocado. Persistieron un evento de auditoría de revocación POS y otro de turno.
- **Conteo STALE:** después de un egreso real de ARS 1, el snapshot de ARS 200 frente al saldo observado de ARS 199 hizo rechazar la confirmación y marcar el conteo `STALE`. Tras reiniciar persistieron `staleAt`, `staleBy`, el revisor `CI Manager` y un evento `CASH_COUNT_STALE`; el bloqueo del borrador quedó liberado.
- **Aceptación del smoke:** `RUBROVA_NATIVE_POS_ACCEPTANCE=passed`, `RUBROVA_NATIVE_RESTART_PERSISTENCE=passed`, `RUBROVA_NATIVE_DEMO_ACCEPTANCE=passed` y `RUBROVA_NATIVE_SMOKE=passed`.

Esto acepta esos escenarios concretos con las identidades y fixtures aisladas de CI. No demuestra revocación de empresa/sucursal, cambio explícito del modo, rollback de auditoría ni gobierno de membresías globales.

### Aceptación todavía pendiente

- Probar revocación de empresa/sucursal, el cambio explícito de modo POS/turno por el propietario y la atomicidad/rollback de concesiones, revocaciones y eventos de auditoría.
- Probar empleado bloqueado/archivado, usuario sin `Employee`, y casos de propietario con más de una empresa.
- Gobernar las dos entradas de membresía que usa `has()`: `in(CustomUser, UserRole)` y `mainRole(User)` mediante `overIn`; cubrir `employee`, `customUser`, escrituras programáticas e interfaces API, proteger el último propietario y auditar cada cambio.
- Definir permisos explícitos de mínimo privilegio para navegación, acciones, propiedades y datos; probar combinaciones de múltiples roles, acceso directo/API y `permit/forbid`.
- Incorporar consumidores y pruebas server-side de los predicados de crédito/fiado, mayorista y consignación antes de habilitar esos circuitos.

**Estado:** el alcance por empresa/sucursal/POS/turno, la solicitud/revisión de conteos, la revocación POS/turno, la denegación derivada y su persistencia se han probado en runtime en los escenarios identificados. No es todavía RBAC comercial completo ni una certificación de seguridad. Siguen pendientes el gobierno de membresías `UserRole`, mínimo privilegio general, revocación de empresa/sucursal, cambio de modo y rollback/auditoría transaccional, casos multiempresa y consumidores de los predicados de crédito/mayorista/consignación.

## Gobierno de las membresías comerciales nativas `UserRole` — gate de seguridad

### Fuente y brecha comprobada

La identidad y las membresías deben seguir siendo las de MyCompany/lsFusion; no se agrega una tabla paralela de usuarios ni de roles:

- `Employee` hereda de `Individual` y `CustomUser`.
- El formulario nativo `MasterData.Employee` expone `UserRole` y la propiedad `in(Employee, UserRole)` como editable.
- El formulario nativo `customUser` también expone la misma propiedad `in(CustomUser, UserRole)`.
- `Security.lsf` define `has(User, UserRole)` combinando la membresía directa `in` con la relación heredada `overIn`.

La extensión propia `RubrovaRetailRoles.lsf` crea los diez roles comerciales y define predicados de rol y alcance. Sus restricciones actuales protegen las asignaciones de empresa, sucursal, caja y turno, pero **no implementan un gobierno de membresías para las dos entradas que alimentan `has()`: `in(CustomUser, UserRole)` y `mainRole(User)` a través de `overIn`**. Proteger el alcance no equivale a proteger la concesión del rol.

Este es un vacío de diseño/implementación observado en las fuentes. No se afirma que exista una vía de explotación productiva confirmada: el impacto efectivo también depende de los permisos que tenga cada sesión sobre los formularios y propiedades nativos, que aún deben verificarse en runtime.

### Política obligatoria antes de habilitar asignaciones comerciales

1. **Autoridad:** en la primera versión sólo un propietario de Rubrova con acceso comprobado a la empresa del empleado puede conceder o revocar roles comerciales de esa empresa. No se infiere autoridad por ser gerente, encargado, administrador de negocio ni auditor.
2. **Denegación del admin técnico:** la membresía comercial no puede concederse por el mero hecho de tener el rol técnico `admin` de lsFusion. No debe existir una excepción oculta en formularios, propiedades, acciones ni API.
3. **Ámbito del objetivo:** el empleado debe existir, estar activo y no archivado/bloqueado; su empresa legal y cualquier asignación adicional deben autorizar la empresa objetivo. Una persona de otra empresa no puede ser administrada por el propietario actual.
4. **Roles protegidos:** la política se limita a los SID de negocio `rubrova_*`. No debe bloquear la inicialización idempotente del catálogo ni alterar automáticamente los roles técnicos `admin`, `default`, `readonly` o `selfRegister`.
5. **Superficie completa:** la validación se aplica en servidor a ambas entradas de `has()`: la propiedad directa `in(CustomUser, UserRole)` y `mainRole(User)` que `overIn` incorpora. Debe cubrir el formulario `employee`, `customUser`, acciones, importaciones y llamadas API autorizadas. Ocultar el control visual o proteger sólo `in` no es suficiente.
6. **Auditoría y atomicidad:** cada concesión o revocación registra actor, empleado afectado, SID del rol, empresa, fecha/hora, resultado y motivo. La auditoría y el cambio de membresía deben confirmarse o revertirse juntos. El evento no debe contener contraseñas ni credenciales.
7. **Último propietario:** no se puede retirar o desactivar la última membresía de propietario que mantiene administrable una empresa, salvo un procedimiento de transferencia de titularidad que deje otro propietario activo y auditado.
8. **Alta inicial:** el primer propietario comercial no se debe crear mediante una excepción permanente para `admin`, una cuenta compartida o una API pública. Hace falta un flujo de bootstrap de instalación de un solo uso, protegido, verificable y separado de las identidades efímeras de CI y de la demostración local. Hasta diseñarlo y probarlo, no se habilitan asignaciones comerciales en instalaciones nuevas.

### Pruebas de aceptación

La aceptación requiere pruebas positivas y negativas sobre la relación nativa, no sólo sobre la interfaz:

- Propietario autorizado concede y revoca un rol dentro de su empresa; el cambio persiste tras reinicio y genera el evento de auditoría correspondiente.
- Usuario sin autoridad, gerente/encargado sin delegación explícita, auditor y `admin` técnico reciben denegación server-side sin cambio parcial.
- Se rechazan objetivos de otra empresa, empleados inexistentes, bloqueados o archivados, y la retirada del último propietario.
- Se comprueba el mismo resultado desde `employee`, `customUser`, escritura directa de `in`, asignación de `mainRole(User)` y cualquier API/importación que exponga esas operaciones.
- Se prueba el bootstrap inicial exactamente una vez, su rechazo al segundo uso y la recuperación/transferencia sin dejar una empresa huérfana.
- La inicialización de roles y las identidades de CI/demo siguen aisladas; las pruebas no relajan permisos productivos para hacer pasar el smoke.

**Estado:** diseño y gate documentados; la restricción LSF, el flujo de bootstrap y la aceptación runtime todavía no están implementados. No presentar la administración de roles ni el RBAC de Rubrova como completos.
