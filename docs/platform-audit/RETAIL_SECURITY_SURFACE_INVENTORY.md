# Inventario de superficies de seguridad Retail — MyCompany 6.2 + Rubrova

> **Estado:** inventario dirigido de declaraciones `NAVIGATOR` observadas en fuentes del repositorio. No es una matriz aplicada ni una prueba de permisos efectivos. Los perfiles de la última columna son candidatos para evaluación funcional, no concesiones ya otorgadas.

## Cobertura del catálogo de navegación — REP-251

El smoke nativo [#1399](https://github.com/JavierGrecco/Rubrova/actions/runs/50324620419), HEAD `e07b59b`, aceptó schema 8: 215 `NavigatorElement` en 27 namespaces, 214 con padre, un único root `System.root` y cero referencias sin resolver. La matriz nativa cubre exactamente 10 roles × 215 elementos = 2.150 pares únicos; no hay reglas directas y los 2.150 permisos efectivos son `default`. La prueba runtime valida el árbol y la herencia, pero no configura una autorización. Los perfiles candidatos de las tablas siguientes no son concesiones ya otorgadas.

## Evidencia runtime disponible — REP-250

En el mismo smoke #1399 se inspeccionaron los diez roles Rubrova contra 14 grupos `PropertyGroup`: 140 pares completos, cero reglas directas en las cuatro dimensiones y valor efectivo `default`. El catálogo de overrides directos `ActionOrProperty` devolvió cero filas. La matriz está íntegramente medida pero no aplicada: el resultado `default` no equivale a denegación. No asignar permisos a partir de la columna “Perfiles a evaluar”.

## Diagnóstico operativo del smoke — REP-252

El smoke #1399 terminó success, aunque su artefacto contiene 82 `SQLTimeoutException`, siete `UPDATE_CONFLICT`, un conflicto de serialización, cuatro intentos de crear `rubrova_dev` ya existente y dos referencias tempranas a `dumb`. Firmas recurrentes: 30 proyecciones con `Invoicing_OutgoingPayment` y empresa/POS/sesión, nueve consultas de iconos, ocho de inventario/costo y seis de Reflection. El inventario global `Invoicing.outgoingPayments` sigue sin filtro de empresa en el formulario upstream y mantiene su gate de seguridad; correlacionar las consultas antes de inferir un defecto de autorización o corregir el vendor.

## Criterio de identificación

Las entradas `NEW` son identificadores simples dentro del `NAMESPACE` actual. La pantalla nativa `securityPolicy` expone el `canonicalName` real de cada `NavigatorElement`; ese valor de runtime es la fuente de verdad para configurar permisos. No se deben construir canonical names concatenando texto a mano ni inferirlos desde el nombre visible.

Las carpetas y elementos heredados pueden contener hijos de varios módulos. Una autorización sobre una carpeta se hereda a sus descendientes. Por ello, la asignación por carpeta sólo es segura cuando todos sus hijos comparten la misma sensibilidad y los mismos roles.

## Superficies nativas observadas

| Namespace y carpeta declarada | Elemento creado | Fuente MyCompany | Perfiles a evaluar, no asignados | Riesgo/validación requerida |
|---|---|---|---|---|
| `MasterData` → `masterData` | `employees` | `masterdata/partners/employees/Employee.lsf` | Propietario; administrador de negocio sólo con delegación explícita | Datos personales y cambios de membresía UserRole. No habilitar a cajero/vendedor. |
| `MasterData` → `masterData` | `companies` | `masterdata/partners/Company.lsf` | Propietario; administrador de negocio con alcance acotado | Configuración de entidades legales. Debe probarse aislamiento de empresas. |
| `Retail` → `settings` | `poss` | `retail/pos/Pos.lsf` | Propietario, gerente; administrador de negocio si se delega configuración | Configuración de cajas; no confundir con operar el POS. |
| `Retail` → `operations` | `sessions` | `retail/sessions/Session.lsf` | Gerente, encargado y propietario | La lista global de turnos puede mostrar turnos fuera del alcance. Cajero debe operar su turno desde el POS y no heredar acceso a toda la lista. |
| `Retail` → `operations` | `posDashboard` | `retail/pos/dashboard/PosDashboard.lsf` | Cajero, vendedor, encargado, gerente y propietario, sujetos al POS/turno asignados | La pantalla contiene ventas, cobros, devoluciones, caja y acciones auxiliares. Cada acción sensible necesita autorización server-side separada; conceder navegación no autoriza todas las operaciones. |
| `Sales` → `operations` | `orders` | `sales/orders/SalesOrder.lsf` | Vendedor, gerente y propietario | El SID `orders` se repite en otro namespace; no tratar Sales y Purchase como el mismo permiso. Verificar filtros por empresa/sucursal. |
| `Purchase` → `operations` | `orders` | `purchase/orders/PurchaseOrder.lsf` | Depósito/compras, gerente y propietario | El SID `orders` también existe en Sales. Verificar recepción, aprobación, costos y datos de proveedores. |
| `Inventory` → `settings` | `locations` | `inventory/locations/Location.lsf` | Depósito, gerente y propietario | La ubicación logística no equivale a sucursal comercial; probar datos por empresa. |
| `Inventory` → `operations` | `receipts` | `inventory/receipts/Receipt.lsf` | Depósito, gerente y propietario | La recepción ejecuta ledgers y costos; distinguir captura, confirmación y cambios posteriores. |
| `Inventory` → `operations` | `shipments` | `inventory/shipments/Shipment.lsf` | Depósito, gerente y propietario | Las transferencias requieren aceptación y control de ubicación de origen/destino. |
| `Inventory` → `operations` | `adjustments` | `inventory/adjustments/Adjustment.lsf` | Gerente y propietario para aprobar/aplicar; depósito para tareas de conteo que no cambien existencias | No conceder al contador de stock el permiso de aplicar el ajuste. Preservar Adjustment y sus ledgers nativos. |

## Superficies propias de Rubrova observadas

| Namespace y carpeta declarada | Elementos creados | Fuente Rubrova | Perfiles a evaluar, no asignados | Riesgo/validación requerida |
|---|---|---|---|---|
| `Retail` → `settings` | `rubrovaRetailStores` | `RubrovaCustomerTicket.lsf` | Propietario; administrador de negocio con autorización explícita | Sucursales y empresas. Las constraints actuales reservan la administración del alcance comercial al propietario. |
| `Retail` → `retail` → carpeta `rubrovaCashControl` | `rubrovaCashDenominations`, `rubrovaCashCounts` | `RubrovaRetailCashReconciliation.lsf` | Conteos: cajero/vendedor/encargado/gerente/propietario según operación. Denominaciones: propietario autorizado | **No conceder la carpeta completa al cajero:** contiene mantenimiento de denominaciones y consulta/operación de conteos, con autoridades distintas. Dar permisos por hoja y conservar los predicados server-side. |
| `Invoicing` → `invoicing` → `operations` | `outgoingPayments` | `vendor/mycompany/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPayment.lsf` | Sólo perfiles financieros cuando se configure Security; ningún perfil operativo por defecto | El formulario estándar `outgoingPayments` no declara filtro por empresa ni sesión. Es una lista general de documentos `OutgoingPayment`; requiere permiso nativo de lectura y aislamiento por empresa antes de concederlo. No confundir con el informe propio ya filtrado. |
| `Retail` → `retail` → carpeta `rubrovaRetailReports` | `rubrovaRetailCashExpenseReport` | `RubrovaRetailCashExpenses.lsf` | Gerente, administrador de negocio, contador, auditor y propietario; siempre con empresa principal y sesión legible | Cada pivot y detalle se filtra por rol financiero, `Employee.legalEntity` y `rubrovaCanReadSession`; no concede lectura global por el mero acceso a otra empresa. Probar acceso directo/API fuera del formulario. |
| `Rubrova` → carpeta `paymentConfiguration` | `rubrovaPaymentProviderAccounts`, `rubrovaPaymentTerminals`, `rubrovaPaymentTerminalAssignments` | `RubrovaPaymentTerminals.lsf` | Propietario y administrador de negocio con autorización explícita | Secretos, cuentas de proveedores y terminales. No mostrar credenciales sensibles por permisos de vista genéricos. |
| `Rubrova` → carpeta `paymentOperations` | `rubrovaPaymentIntents`, `rubrovaPaymentAttempts`, `rubrovaPaymentRefunds`, `rubrovaPaymentProviderEvents`, `rubrovaPaymentSettlements`, `rubrovaPaymentSettlementLines` | `RubrovaPaymentTerminals.lsf` | Gerente, contador, auditor y propietario según lectura/operación; administración de negocio sólo en los casos definidos | No conceder la carpeta completa sin separar lectura, reintentos, reembolsos, eventos y liquidaciones. Los reembolsos siguen requiriendo autorización transaccional. |

## Aplicación de política en formularios MyCompany/lsFusion

La fuente Java `FormInstance` muestra dos puntos concretos de aplicación:

- Al construir un formulario, conserva el `SecurityPolicy` de la sesión y agrega el policy nativo de `readonly` cuando `showReadOnly` está activo.
- Los draws/propiedades sólo se agregan al formulario si `checkPropertyViewPermission(ActionOrProperty)` concede.
- Los manejadores/eventos automáticos sólo se incorporan si `checkPropertyChangePermission(ActionOrProperty, Action)` concede.

El policy `readonly` agregado por `showReadOnly` se combina con los roles activos dentro de la misma `SecurityPolicy`; no actúa como una capa de denegación que anule a los demás. Un `Permit` activo puede prevalecer. Antes de usar `showReadOnly` para información financiera, auditoría o datos sensibles se deben probar los roles acumulados.

Esta evidencia cubre filtros del formulario y de sus eventos. No demuestra por sí sola el control de todas las acciones directas, APIs, imports, jobs o procesos de negocio. Las operaciones críticas deben mantener constraints/predicados server-side, separación de funciones y auditoría transaccional. El informe de gastos de caja es ahora una excepción explícita y acotada: sus tres datasets exigen perfil financiero, empresa principal coincidente y sesión legible. La lista genérica `Invoicing.outgoingPayments` sigue siendo otra superficie independiente y no tiene un filtro de empresa explícito en su formulario estándar; no se debe conceder lectura amplia hasta configurar y probar la política nativa y su aislamiento.

### Hallazgo de fuente upstream: `Invoicing.outgoingPayments`

- `MODULE OutgoingPayment`, namespace `Invoicing`, declara `company(OutgoingPayment)` como `DATA Company ... NONULL`, asigna `defaultCompany()` al crear un documento y valida que el titular de `companyAccount` coincida con `company`. `OutgoingPaymentLedger` copia también `company` y `companyAccount` al ledger.
- `FORM outgoingPayments` muestra número, fecha, socio, tipo, importe, cuenta del socio, empresa, cuenta de empresa, nota y referencia. La declaración estándar no incluye `FILTERS` ni condición de empresa. `OutgoingPaymentFilter` añade fecha/tipo/socio y `OutgoingPaymentDone` añade estado; ninguna de esas extensiones introduce aislamiento de empresa.
- El documento puede no tener `Retail.session(OutgoingPayment)`: la lista genérica incluye pagos a proveedores y movimientos bancarios que no nacen de un turno POS. Por tanto, no se debe reutilizar `rubrovaCanReadCashExpenseReport`, que exige sesión legible, como autorización global del listado.

**Contrato de lectura candidato (no implementado):** consulta de pagos de la empresa principal del empleado, con uno de los perfiles financieros ya usados por el informe (gerente, administrador de negocio, contador, auditor o propietario). El predicado debe validar `rubrovaEmployeePrimaryCompanyMatches(User, Company)`; una concesión `rubrovaEmployeeCompanyAccess` a una empresa secundaria no equivale a recibir un rol financiero allí. El `admin` técnico sin empleado comercial tampoco debe obtener acceso implícito.

**Aceptación antes de conceder el formulario:** (1) los cinco perfiles financieros leen documentos de su empresa principal; (2) no leen pagos de otra empresa; (3) un contador de A con acceso adicional a B sigue sin leer pagos de B; (4) cajero, vendedor, encargado sin rol financiero y `admin` técnico quedan denegados; (5) se pueden consultar pagos sin sesión POS sólo en la empresa autorizada; (6) se prueba tanto el listado como la apertura del documento y cualquier acción/API directa. El filtro visual del formulario no sustituye restricciones server-side ni `securityPolicy` sobre acciones/propiedades.

**Decisión vigente:** no extender todavía un `FILTERS` global sobre `OutgoingPayment`; primero extraer canonical names/grupos/draws reales del runtime Reflection, decidir la política de visibilidad de la superficie genérica y probar las denegaciones. No tocar el vendor upstream.

## Diagnóstico de la exportación PropertyGroup — 18 de diciembre de 2026

El run #1376 (`49970237442`, HEAD `35bfa620`) devolvió 14 filas de `PropertyGroup` en `propertyGroupTree`; los runs #1378 y #1381 devolvieron sólo `navigatorTree`, por lo que el campo de grupos quedó ausente. En #1381, `ReflectionManager.synchronizeGroupProperties()` registró inicio y finalización (935 ms); la sincronización terminó sin error visible. Esto apunta a una pérdida en la exportación combinada tras REP-244, no demuestra que falten grupos en el modelo fuente.

**REP-247 + REP-248 confirmados por runtime — plataforma [#1389 / run `50303559706`](https://github.com/JavierGrecco/Rubrova/actions/runs/50303559706):** el artefacto [rubrova-native-runtime-smoke](https://github.com/JavierGrecco/Rubrova/actions/runs/50303559706/artifacts/17231242708) devolvió 14 grupos, 215 elementos de navegación, 8.533 propiedades y 29.888 acciones. El catálogo schema 6 conserva caption y parentSid; `hierarchyIncluded=true`, y todos los SID padre se resuelven dentro del conjunto. Sólo `System_root` no tiene padre. La extracción de jerarquía está aceptada en Linux x86_64.

**REP-249 — interpretación de la pantalla nativa:** `securityPolicy` muestra el árbol `PropertyGroup → ActionOrProperty` y una lista directa `pr = ActionOrProperty`. La tabla `pr` no representa una tabla de reglas distinta: es otra vista del mismo tipo para buscar/configurar entidades. Las reglas nativas están separadas en cuatro pares de propiedades de datos —`dataPermissionView`, `dataPermissionChange`, `dataPermissionEditObjects` y `dataPermissionGroupChange`— cada una sobre grupos y sobre acciones/propiedades. La regla efectiva en un grupo se hereda desde el ancestro más cercano; en una acción/propiedad se prefiere su regla directa y, si no existe, la del grupo padre más cercano. `Permission.default` no debe confundirse con `forbid`.


## Actualización runtime — 18 de diciembre de 2026

El smoke nativo Linux x86_64 #1381 (run `50287580894`, HEAD `9a54a46`) terminó success y publicó un catálogo con 215 `NavigatorElement`, 8.533 `Property`, 29.886 `Action` y **0 `PropertyGroup` con SID**. El JSON declara `hierarchyIncluded=false` y `formPropertyDrawsIncluded=false`. Por tanto, el marcador `UI_SECURITY_POLICY_RUNTIME_CATALOG_VERIFIED=true` sólo confirma navegación, listas base de propiedades/acciones y las dos firmas de membresía; **no** confirma la jerarquía PropertyGroup, herencia ni draws de formularios.

La fuente upstream `Security.securityPolicy` declara el árbol `PropertyGroup → ActionOrProperty` y, además, un objeto de tabla directa `pr = ActionOrProperty`. La ausencia de grupos en el artefacto no permite inferir si los grupos nombrados no se crearon o si la sincronización/exposición Reflection no los está entregando. El siguiente diagnóstico debe separar esas posibilidades y comprobar la tabla directa `pr` desde la interfaz nativa. No cargar políticas globales ni dar por aceptada la matriz hasta tener esa evidencia.

## Extracción runtime de canonical names y jerarquías — CI

La fixture efímera RubrovaCISalesFixture consulta Reflection, la fuente utilizada por Security.securityPolicy, y mantiene tres conjuntos de metadata:

- Navegación: canonicalName/caption de las clases concretas NavigatorAction y NavigatorFolder. Los campos de padre están temporalmente vacíos mientras se aísla un fallo de clase al resolver joins sobre la jerarquía abstracta.
- PropertyGroup: #1385 recuperó 14 SID en el endpoint independiente REP-247; el artefacto confirmó los grupos, pero no los captions ni la relación parent (`hierarchyIncluded=false`). REP-248 exporta ahora SID, caption y SID padre, con validación estricta de relaciones; pendiente de smoke de ese nuevo HEAD.
- PropertyDraw: no exportado en el último smoke (`formPropertyDrawsIncluded=false`). No hay evidencia runtime de draws por formulario ni de su grupo padre.

La inspección exige que Purchase.orders y Sales.orders permanezcan diferenciados, que existan las superficies prioritarias del POS/ERP y que la misma propiedad nativa in aparezca en Authentication.customUser y MasterData.employee. El resto de la matriz no se infiere desde esta muestra. La API debe especializar overloads con selectores de clase y declarar cada alias local una sola vez en su primera expresión. El catálogo actual es deliberadamente parcial: el último artefacto (#1385) devuelve 14 PropertyGroup con SID, pero no exportaba relaciones parent ni PropertyDraw; REP-248 aborda la primera brecha y requiere una nueva verificación runtime. No se infiere la ausencia funcional de esos elementos desde un artefacto incompleto. La sonda usa las clases concretas NavigatorAction/NavigatorFolder y el helper nativo canonicalNameActionOrProperty para evitar agregaciones directas sobre las clases abstractas.

**Artefacto de CI:** al superar todas las aserciones, el smoke guarda `security-policy-runtime-catalog.json` y lo publica explícitamente en el artefacto Linux y, cuando se ejecuta, macOS ARM64. Incluye sólo metadata Reflection; no contiene usuarios, contraseñas ni secretos.

**Estado:** en el HEAD `f131ab6`, prevalidación, validación documental #762 y compilación/empaquetado #1364: success. El smoke nativo #1364 (`49948206818`) llegó a inicializar los 729 módulos y falló durante InitStoredTask con `ClassCastException: MeanClassWheres cannot be cast to ClassExprWhere`. La primera traza disponible apunta a un join de propiedad dentro de un agregado LSF; todavía no identifica una única expresión fuente. REP-234 reduce temporalmente la sonda: separa NavigatorAction/NavigatorFolder, usa el helper nativo canonicalNameActionOrProperty y deja vacíos los tres campos parent. La próxima ejecución debe determinar si la colisión provenía de esos joins abstractos; esta salida parcial no acepta la jerarquía. El resultado, incluso cuando arranque, seguirá siendo un catálogo estructural y no una matriz de permisos aplicada ni una prueba de denegación efectiva.

## REP-260 — relación de formularios Retail con la política nativa (en validación)

La lectura directa de `vendor/platform/server/src/main/lsfusion/system/Security.lsf`, `Authentication.lsf` y `Reflection.lsf` distingue las superficies:

- `Security.securityPolicy` administra permisos sobre `NavigatorElement`, `PropertyGroup` y `ActionOrProperty`. Para las propiedades/acciones hay cuatro dimensiones independientes: `view`, `change`, `editObjects` y `groupChange`; la regla directa del elemento sustituye a la heredada del grupo padre más cercano.
- `PropertyDraw` es la instancia de presentación de un elemento dentro de un formulario. `Reflection.actionOrProperty(PropertyDraw)` la vincula con el `ActionOrProperty` al que se aplica la autorización; `canonicalNameActionOrProperty(PropertyDraw)` permite recuperar su nombre canónico y `Reflection.parent(ActionOrProperty)` su grupo padre.
- `show(PropertyDraw, CustomUser)`, `columnSort` y las demás preferencias por usuario modifican la presentación personal. No reemplazan ni conceden permisos RBAC; ocultar un draw no debe usarse como control de autorización.

Se incorporó en la fixture efímera el endpoint `rubrovaTestSecurityRetailFormDrawsApi` y en el inspector una validación adicional limitada a los formularios operativos de POS, compras/recepción, conteos, gastos, ticket, sucursales, `Employee` y `CustomUser`. El catálogo enlaza `formCanonicalName + drawSid → ActionOrProperty canonicalName + PropertyGroup SID` y registra el SID del `GroupObject` cuando Reflection lo proporciona. Un `PropertyDraw` de nivel formulario puede no pertenecer a ningún `GroupObject` (por ejemplo, una acción como `formApply()`); esas filas se conservan con `groupObjectSid: null` y se contabilizan por separado, sin inventar una relación ni invalidar el catálogo. Los draws sin vínculo a `ActionOrProperty` también se conservan aparte y se agrupan por `GroupObject` sólo cuando esa asociación existe, sin confundir presentación con permisos RBAC.

**Incidencia detectada en runtime (run #51973234755, HEAD `7eedc72`):** la compilación y el diagnóstico Docker/Linux terminaron correctamente, pero el smoke nativo Linux llegó al endpoint de draws y encontró 732 filas de los 11 formularios con cero vínculos a `ActionOrProperty`. La inspección de `ui-smoke.log` confirma que el inspector rechazó el catálogo vacío (no se degradó la aserción). El servidor, el login y los endpoints de Reflection sí respondieron.

**Causa identificada en la inicialización nativa:** `ReflectionManager.synchronizePropertyDraws()` obtiene `drawEntity.getReflectionActionOrProperty()` y carga la referencia mediante `actionOrPropertyCanonicalNameWithPostfix`. Sin embargo, el bean `syncPropertyDrawsTask` de `vendor/platform/server/src/main/resources/lsfusion.xml` dependía de `syncFormsTask` y `syncGroupObjectsTask`, pero no de `syncPropertyEntitiesTask`. En el log del run, la sincronización de draws comenzó y terminó antes de que acabaran las sincronizaciones de acciones y propiedades. El orden permitía que la clave de destino todavía no existiera al importar el vínculo.

**Corrección incorporada en el nuevo HEAD:** `syncPropertyDrawsTask` ahora declara dependencia explícita de `syncPropertyEntitiesTask`. La regresión estática comprueba tanto esa dependencia como el uso del vínculo nativo en `ReflectionManager`. El smoke siguiente debe demostrar que el mismo endpoint resuelve los elementos, no sólo que el XML compila.

**Estado del último diagnóstico Docker/Linux (run #51976905474, HEAD `b0d9a64`):** se exportaron 732 PropertyDraw: 728 con vínculo a `ActionOrProperty` y cuatro sin vínculo. Dos corresponden al control personalizado `inputFile` de carga de archivos en recepción y empleados; el fuente nativo `FileUtils.lsf` condiciona la importación a `NOT readonly(fobj)`, pero falta demostrar en runtime que un usuario sin permiso no puede cargar archivos. Los otros dos son draws genéricos del reporte de gastos; el nuevo SID de `GroupObject` permitirá ubicar su grupo exacto en el formulario.

**Nueva revisión schema 10 y fallo de integración (run #52267750800):** el build de lsFusion 6.2/GWT/MyCompany 6.2 terminó correctamente y la suite estructural pasó 87/87. Tanto Docker como Linux nativo detectaron el mismo error de carga en la fixture: `Reflection.SID[Reflection.GroupObject]` no existe. La definición upstream declara el atributo como `Reflection.sid[Reflection.GroupObject]` (minúsculas), mientras que el SID de `PropertyGroup` sí usa `SID` mayúsculas. La prueba del endpoint falló antes de ejecutar la inspección de los 732 draws; por ello no hay aún un resultado schema 10 de runtime. El job Docker figura `success` por su política `continue-on-error`; el paso de smoke terminó fallido y no se debe interpretar como aceptación Docker.

**Corrección incorporada en el HEAD posterior:** la fixture ahora consulta `Reflection.sid[Reflection.GroupObject]` y la prueba estática exige esa grafía y rechaza explícitamente el selector inexistente en mayúsculas. Falta que el siguiente build y los dos runtimes confirmen la carga y generen el catálogo. No se modifican permisos ni reglas `Permit/Forbid`, y este inventario no constituye una matriz de mínimo privilegio.


**Incidencia de GroupObject opcional (runs #52271967980 y #52272517263, HEAD `fc79259`):** los dos smokes nativos y los dos diagnósticos Docker llegaron al endpoint de Reflection y fallaron en la validación del inspector con `PropertyDraw sin GroupObject nativo: Authentication.customUser/formApply()`. El dato de Reflection era válido: esa acción de nivel formulario no tiene GroupObject propietario. El fallo estaba en nuestra asunción del parser, que exigía la asociación en todas las filas. Se cambia el contrato a schema 11: GroupObject ahora es opcional, los draws sin asociación se conservan como `groupObjectSid: null` y se contabilizan en `retailFormPropertyDrawMissingGroupObjectRows` / `formPropertyDrawsWithoutGroupObject`. Esto no modifica políticas ni permisos; la aceptación queda pendiente de repetir los smokes con este contrato.

## Lo que este inventario demuestra y lo que no

- Las declaraciones citadas prueban que los elementos existen en los fuentes indicados y muestran su namespace, carpeta y SID local.
- La navegación es sólo una superficie del control. La política nativa mantiene permisos separados de navegación, `view`, `change`, `editObjects` y `groupChange` sobre `ActionOrProperty` y `PropertyGroup`.
- Un permiso concedido a una carpeta puede heredarse a todos sus hijos; el caso `rubrovaCashControl` demuestra por qué un permiso amplio puede mezclar mantenimiento y operación.
- El nombre visible traducido no es un identificador. La configuración debe recuperar el `canonicalName` real desde `securityPolicy` después de sincronizar Reflection.
- Este inventario es dirigido, no exhaustivo: no enumera todas las declaraciones de navegación de los 868 archivos LSF ni todas las acciones/propiedades de cada formulario. No autoriza una siembra global de permisos.

## Siguiente secuencia para construir la matriz efectiva

1. Extraer desde `securityPolicy` los `canonicalName` reales y los padres/hijos de estas entradas; comprobar duplicados por namespace y nombres repetidos como `orders`.
2. Revisar en el siguiente artefacto los draws `unmapped` y los draws con `groupObjectSid: null` por separado; usar `groupObjectSid` para ubicar los genéricos del reporte cuando exista y probar denegación efectiva de carga para los controles `inputFile`.
3. Inventariar los grupos `PropertyGroup` y los `ActionOrProperty` de cada formulario; definir por separado lectura, modificación, edición de objetos y cambio de grupos.
4. Definir permisos para `default`, `admin`, `readonly` y `selfRegister` antes de cambiar el rol `default`, porque Security lo asigna automáticamente a usuarios nuevos.
5. Probar usuarios con un rol y con varios roles. El motor combina permisos con precedencia de concesión; no usar `Forbid` como excepción que deba vencer a otra membresía.
6. Verificar acciones directas/API e invariantes server-side. La matriz de navegación nunca reemplaza constraints ni predicados de negocio.
7. Sólo después de esas pruebas cargar la política en las propiedades nativas y ejecutar smokes con usuarios de cada perfil y con los perfiles combinados.

**Estado actual: no activar todavía un bloqueo global** en `default` ni asignar `Forbid` general a `System.root`/`System_root`. Antes hay que identificar y autorizar expresamente las pantallas mínimas de `readonly` y `selfRegister`, los módulos upstream que requieren otros usuarios, y el contenido de cada `PropertyGroup`.
