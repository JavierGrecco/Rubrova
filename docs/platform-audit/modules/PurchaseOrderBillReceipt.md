# Ficha de integración — PurchaseOrderBillReceipt

**Estado:** fuente MyCompany 6.2 revisada; bloqueo de reemisión reproducido en runtime; diseño de extensión preparado; implementación y aceptación pendientes.  
**Fecha:** 29 de noviembre de 2026.  
**Pasaporte transversal:** [SupplierBillLifecycle](SupplierBillLifecycle.md). Esta ficha es específica del módulo; no duplica el circuito de deuda y pago.

## 0. Resumen de integración

| Pregunta | Respuesta |
|---|---|
| Módulo exacto | `PurchaseOrderBillReceipt` |
| Fuente fijada | MyCompany 6.2, commit `d21ca6978717b98b6300d90267f9767db7414008`; archivo `purchase/invoicing/bills/orders/PurchaseOrderBillReceipt.lsf`, blob `0ee6b869173f72e2d8cb803c76158215388d1ad5` |
| Namespace / dominio | `Purchase` / Compras y factura de proveedor |
| Composición | Alcanzable desde `MyCompany` y `RubrovaCustom` mediante `Purchase`; no modificar fuente upstream |
| REQUIRE directo | `PurchaseOrderBill`, `PurchaseOrderReceipt`, `BillReceipt` |
| Consumidores directos | `Purchase` y `PurchaseOrderBillReceiptInitial` |
| Capacidad | Facturar cantidades recibidas bajo política `delivered` |
| Evidencia | Fuente revisada; runtime macOS ARM64 confirmó factura, cancelación y bloqueo de reemisión |
| Propietarios | Purchase: Order/OrderLine. Invoicing: Bill/BillLine. Inventory: Receipt/ReceiptLine. El enlace BillLine↔ReceiptLine es singular |
| Decisión | Extensión Rubrova nativa y estrecha, condicionada a probar orden de hooks, atomicidad y consumidores; historia tipada del match |
| Bloqueo | Al cancelar Bill, el puntero de ReceiptLine sigue enlazado a su BillLine cancelada y `toBillShipped` la excluye |
| No aceptado | Bill2, historial tras reinicio, costo diferencial, deuda/pago completo, permisos de producción, Linux/Docker y offline |

**Ruta inmediata:** leer esta ficha, [SupplierBillLifecycle](SupplierBillLifecycle.md), [ReceiptLifecycle](ReceiptLifecycle.md), [PurchaseOrder](PurchaseOrder.md), [Bill](Bill.md), los mapas de Purchase/Inventory/Cost/Invoicing y la matriz de §11. Volver a resolver el módulo exacto contra el catálogo y los source locks antes de editar. No iniciar código funcional hasta probar la frontera transaccional y el rollback de la historia.

## 1. Identidad, versión y composición

- **Declaración:** `MODULE PurchaseOrderBillReceipt;`, namespace `Purchase`.
- **Fuente:** [PurchaseOrderBillReceipt.lsf](../../../vendor/mycompany/src/main/lsfusion/purchase/invoicing/bills/orders/PurchaseOrderBillReceipt.lsf).
- **MyCompany:** `d21ca6978717b98b6300d90267f9767db7414008`. **lsFusion:** `dd4dbe5bf9b136e73e18fe25d741253929324350`.
- **REQUIRE directos:** `PurchaseOrderBill`, `PurchaseOrderReceipt`, `BillReceipt`.
- **Consumidores directos:** `Purchase` y `PurchaseOrderBillReceiptInitial`. `Purchase` es requerido por `MyCompany`; la composición de la app incluye `MyCompany` mediante `RubrovaCustom`.
- **Declaraciones:** extiende `InvoicingPolicy` con `delivered`; define `toBillShipped(Order)`; añade una condición a `toBill(Order)`; agrega implementaciones `fill(Bill,Order)` y `fill(ReceiptLine,BillLine)`.
- **No declara:** clases, formularios, APIs, ledgers o eventos WHEN propios.
- **Inicialización:** `PurchaseOrderBillReceiptInitial.loadDefaultData()` asigna `InvoicingPolicy.delivered` a los OrderType inicializados por esa rutina. Leer el valor efectivo del tipo de orden en runtime; no generalizar a todos los tipos.
- La ruta se resolvió con el catálogo de módulos generado en run #669. Ese inventario confirma REQUIRE, consumidores y alcance de composición, pero no sustituye la lectura funcional ni el runtime.

## 2. Responsabilidad y límites

**Responsabilidad:** calcular cantidad recibida facturable bajo política delivered y crear BillLines nativas ligadas al pedido, OrderLine y ReceiptLine.

**Fuera de alcance:** crear/confirmar la recepción física; ajustar stock/reservas; cancelar Bills; calcular deuda/pagos/cuentas; fijar política contable de valuación; crear factura fiscal argentina o autorizar su emisión ante ARCA.

| Dato | Módulo dueño | Responsabilidad de este módulo |
|---|---|---|
| Order / OrderLine, proveedor, moneda y política | Purchase | Leer; no redefinir el pedido |
| Bill / BillLine, estado, numerador | Invoicing / PurchaseOrderBill | Crear mediante hooks nativos; no sustituir numerador |
| Receipt / ReceiptLine y Done | Inventory / PurchaseOrderReceipt | Leer; no alterar recepción física |
| `billLine(ReceiptLine)` | BillReceipt / macro Doc | Usar el enlace vigente; su cardinalidad es singular |
| Costo de ReceiptLine | ReceiptCost y productores | No escribir ni compensar costo |
| Deuda, pago y cuenta | BillDebt, Debt, OutgoingPayment, Payment | No modificar ledgers |

La brecha demostrada es financiera/documental. Cancelar una factura debe liberar el match financiero para corregirla sin borrar el documento original ni deshacer por defecto la recepción física. La devolución física, si existe, es una operación independiente.

## 3. Casos de uso y secuencia

### 3.1 Facturación inicial

1. Operador abre una orden confirmada.
2. `Purchase.createBill(Order)` ejecuta APPLY y crea la Bill dentro de NEWSESSION.
3. `fill(Bill,Order)` se ejecuta como parte del flujo.
4. Bajo `delivered`, el código recorre ReceiptLines del pedido activas, Done y sin `billLine`; crea BillLine con OrderLine, producto, descripción, cantidad Done y precio de OrderLine, asigna `billLine(ReceiptLine)` y ejecuta `fill(BillLine,OrderLine)`.
5. Se muestra el formulario Bill docked para guardar con el control nativo.

### 3.2 Cancelación

`BillCanceled.cancel(Bill)` ejecuta APPLY y luego una NEWSESSION que marca `canceled(Bill)=TRUE`. No elimina ni reasigna el puntero `billLine(ReceiptLine)`. #654 y #669 observaron la cancelación desde UI, Receipt activa/Done y stock físico sin reversión.

### 3.3 Reemisión — diseño, no implementado

La extensión debe volver elegible sólo ReceiptLines del pedido que sigan activas/Done y estén ligadas a Bills canceladas, excluyendo recepciones inmediatas originadas por Bill. Al crear Bill2 debe generar BillLines dentro del mismo flujo nativo, reasignar el puntero vigente y registrar de forma append-only el match anterior/nuevo en una entidad Rubrova tipada. Bill1 permanece cancelada y consultable. No se alteran Receipt, stock, reserva, costo, deuda o pago mediante escrituras paralelas.

Antes de depender de `fill(Bill,Order)` hay que probar el orden real de la lista ABSTRACT LIST, transacción y rollback; si la sesión se cancela, no debe quedar Bill2, reasignación ni historia huérfana.

## 4. Modelo de datos y consumidores

### 4.1 Contratos

| Elemento | Naturaleza | Semántica |
|---|---|---|
| `toBillShipped(Order)` | Calculada | Suma Done de ReceiptLines del pedido, Receipt activa y `NOT billLine` |
| `toBill(Order)` | `ABSTRACT VALUE BOOLEAN` | PurchaseOrderBill añade ordered; este módulo añade `toBillShipped>0` |
| `fill(Bill,Order)` | `ABSTRACT LIST` | Implementaciones secuenciales para completar Bill desde Order |
| `billLine(ReceiptLine)` | Persistente, singular | Una única BillLine vigente; no es historia uno-a-muchos |
| `billed(OrderLine)` | Calculada | Suma BillLines Ready cuyo Bill no está cancelado |
| `done(ReceiptLine)` | Dato Inventory | Cantidad efectivamente recibida |
| `immediate(Receipt)` | Dato Receipt | Distingue la recepción inmediata creada desde Bill |

### 4.2 Consumidores a preservar

1. **PurchaseOrderBill:** `billed`, `toBillOrdered`, `toBill`, `createBill` y formulario Order. Añadir disponibilidad de reemisión sin alterar la política ordered.
2. **BillReceipt:** `done(BillLine)` y formularios Bill↔Receipt consultan el puntero vigente. Al reasignar a Bill2, la relación nativa mostrará Bill2, no el vínculo anterior Bill1.
3. **BillReceiptCost:** `cost(ReceiptLine)` toma precio, cantidad, tipo de cambio, coeficiente SKU y extraCost desde la BillLine vigente; la condición no filtra explícitamente Bill cancelada.
4. **BillReceiptCostService:** distribuye costos de servicio a través de la BillLine vigente.
5. **Formularios y relaciones documentales:** la historia Rubrova debe hacer consultable el match histórico sin fingir que el puntero singleton lo conserva.

### 4.3 Historia

`Doc.lsf` genera `billLine = DATA BillLine(ReceiptLine) INDEXED`: una referencia singular persistente. Sobrescribirla reemplazará el vínculo actual Bill1 por Bill2. `ObjectUtils.defineHistoryProperty` no basta: respeta `disableHistory()`, registra descripción textual y no ofrece por sí solo una relación tipada consultable.

Se requiere una entidad Rubrova append-only con ReceiptLine, BillLine anterior, BillLine nueva, tipo de transición, fecha/hora, usuario y correlación de operación. Debe quedar confirmada o revertida en la misma frontera transaccional que el puntero. Eventos de alta/cambio/eliminación, semántica PREV/DROPPED y protección contra edición/borrado ordinarios: **pendientes de probar**.

## 5. Formularios y UX

| Elemento | Entrada | Resultado |
|---|---|---|
| Orden | Formulario nativo `order` extendido por PurchaseOrderBill | Muestra `createBill` si está confirmada y `toBill(Order)` |
| Crear factura | `Purchase.createBill(Order)` | NEWSESSION y formulario Bill docked |
| Factura proveedor | Formulario nativo `bill` | Numerador, líneas y Guardar nativo |
| Bills de la orden | Relación `in(Order,Bill)` | Documentos derivados |
| Receipt relacionada | Formulario Bill/Receipt de BillReceipt | Vínculo vigente |
| Historia | Formulario Rubrova propuesto | Pendiente: cadena de matches anteriores/sustitutos |

No sustituir el formulario docked por una petición HTTP interna. Playwright aplica la sesión con el control nativo; la lectura independiente es read-only y posterior a guardar.

## 6. Contratos de integración y mecanismo

| Operación | Mecanismo | Motivo |
|---|---|---|
| Elegibilidad delivered | Propiedades lsFusion | Mismo modelo, permisos y sesión |
| Crear Bill2 | `Purchase.createBill` + `fill(Bill,Order)` | Reutilizar acción y formulario nativos |
| Reasignar match | Hook en flujo nativo | Misma transacción que Bill2 |
| Registrar historia | Entidad Rubrova append-only | Preservar Bill1 tras reasignar puntero |
| Consulta de CI | Sonda autenticada read-only | No crear ni mutar documentos |
| Aceptación | Playwright sobre UI | Aplicar SHOW/NEWSESSION con Guardar nativo |

**Hooks candidatos:**
- `toBill(Order)` es abstracta y admite `+=`; añadir cantidad reemitible positiva sin reemplazar la regla ordered.
- `fill(Bill,Order)` es ABSTRACT LIST y `createBill` invoca `fill(nb,o)`; evaluar una implementación adicional que procese ReceiptLines ligadas a Bills canceladas.
- `toBillShipped(Order)` es concreta: no ampliarla como si fuera abstracta.
- La lista ABSTRACT LIST, orden de ejecución, transacción, permisos y comportamiento en 6.2 se deben verificar antes de implementar.
- No usar HTTP, colas, otra base, SQL directo ni copiar `createBill`.

## 7. Estados, transacciones y efectos

| Estado | Acción | Resultado esperado |
|---|---|---|
| Receipt activa/Done, sin BillLine | Crear Bill1 | Bill Ready, ReceiptLine enlazada |
| Bill Ready | Cancelación nativa | Bill cancelada; Receipt activa/Done; stock intacto |
| Bill cancelada con puntero antiguo | Estado actual reproducido | `billed=0`, pero `toBillShipped=0`; reemisión ausente |
| Bill cancelada con match histórico | Crear Bill2 | Nueva identidad y puntero vigente a Bill2; historia Bill1→Bill2 |
| Formulario Bill2 cancelado/error | CANCEL/rollback | Sin Bill2, reasignación ni historia huérfana |
| Receipt inmediata desde Bill | Operar flujo Purchase | Nunca elegible para reemisión delivered |

**Ledgers e invariantes:**
- **InvLedger/stock:** la recepción Done es el único hecho físico; cancelar/reemitir factura no duplica ni revierte stock.
- **ResLedger:** la reserva del remanente sigue independiente.
- **CostLedger/ReceiptCost:** conservar productores nativos; medir antes/después, especialmente con precios diferentes.
- **Debt/Payment:** Bill1 cancelada deja de contar como deuda activa; Bill2 genera efectos nativos una sola vez.
- **Auditoría:** documentos y cadena de match sobreviven reinicio.

## 8. Seguridad y auditoría

- Roles exactos y permisos de producción sobre Order/Bill: **pendiente de verificar**.
- La reemisión debe respetar las restricciones de Purchase/Bill y no abrir una API privilegiada.
- Historia no editable/borrable por roles ordinarios; lecturas limitadas por empresa, proveedor y acceso documental.
- Guardar usuario, hora y correlación Bill1/Bill2.
- Pruebas negativas: usuario sin permiso para Bill; sin acceso a ubicación Receipt; dos operadores concurrentes; acceso cruzado entre empresas.
- Endpoints CI son exclusivos de prueba, no API pública.

## 9. Configuración y prerrequisitos

- Orden confirmada con OrderLines de producto y política delivered.
- Receipt de compra normal, activa, Done y no inmediata.
- BillType/numerador inicializados; la fixture observada usa serie `PDP`.
- Usuario autenticado con permisos Purchase, Bill, Receipt y ubicación.
- Preparación de recepción mediante acciones nativas Inventory/PurchaseOrderReceipt.
- Runtime probado: macOS ARM64, Java 21, PostgreSQL 18. Windows: validación de scripts; Linux/Docker omitidos.
- `RUBROVA_NATIVE_OFFLINE_ACCEPTANCE=not_tested`; `RUBROVA_NATIVE_EGRESS_BLOCKED=false`.
- Seguridad del historial, restauración integral y configuración productiva: pendiente.

## 10. Excepciones y límites

| Caso | Riesgo / hecho | Tratamiento |
|---|---|---|
| Bill cancelada con ReceiptLine ligada | Reproducido: puntero persiste y toBillShipped=0 | No aceptar reemisión hasta cerrar |
| Receipt inmediata BillReceipt | Puede conservar OrderLine; no basta filtrar por pedido | Excluir `immediate(receipt(rl))` |
| Bill activa vinculada | Reasignar duplicaría factura | No elegible; validar bajo concurrencia |
| Bill2 cancelada antes de guardar | Match/historia huérfanos | Probar rollback atómico |
| `disableHistory()` | Captura genérica puede apagarse | Historia tipada independiente |
| Precio Bill distinto | Costo observado actual no discrimina productores | Fixture $1.000 vs $1.250 |
| Cambio proveedor/artículo/cantidad | Eventos BillReceipt sincronizan Receipt inmediata | No afectar Receipt de compra |
| Costos de servicio | Usa puntero vigente | Medir distribución en Bill2 |
| Concurrencia | Dos sesiones compiten por misma ReceiptLine | Bloqueo/restricción y rechazo explícito |
| Reinicio | Cadena Bill1/Bill2 no aceptada | Releer documentos, match y ledgers |

## 11. Matriz previa de pruebas

Todos los importes son sintéticos en ARS, sin impuestos; tasa=1, coeficiente SKU=1 salvo indicación. Base: stock 10; pedido de 3 unidades a $1.000; Receipt Done=2; remanente reservado/Ready=1; stock físico tras recibir=12.

| ID | Precondición y acción | Mecanismo | Resultado exigido | Estado |
|---|---|---|---|---|
| RI-01 Preparar recepción | Pedido 3; recibir 2 | Acciones nativas Inventory/PurchaseOrderReceipt | Receipt Done=2 activa; reemplazo Ready=1; stock 10→12; toBillShipped=2 | Observado en ejecuciones previas |
| RI-02 Bill1 normal | Crear factura | UI `Purchase.createBill` | Bill numerada qty=2; misma OrderLine y ReceiptLine; una activa | #645/#654/#669 |
| RI-03 Cancelar Bill1 | Cancelar desde formulario | UI y lectura independiente | canceled=true; Receipt activa/Done; stock=12 | #654/#669 |
| RI-04 Diagnóstico | Releer orden tras cancelación | Sonda read-only | billed=0, puntero antiguo presente, toBillShipped=0 | #654/#669 |
| RI-05 Negativos | Bill activa y Receipt inmediata | Lectura/UI | No segunda factura para Bill activa; inmediata excluida | Pendiente |
| RI-06 Bill2 | Receipt normal activa/Done ligada a Bill1 cancelada | UI createBill + hook | Bill2 nueva, qty=2; sólo Bill2 suma billed; no tercera | Pendiente |
| RI-07 Historia/rollback | Guardar Bill2; cancelar una sesión de prueba antes de aplicar | Transacción lsFusion | Historia Bill1→Bill2 atómica; rollback no deja Bill2, reasignación ni fila huérfana | Pendiente crítico |
| RI-08 Costo diferencial | PO $1.000; BillLine $1.250; qty=2; rate=1; coef=1; extraCost=0 | Editar precio sólo desde UI; leer ledger | Distinguir $2.000 frente a $2.500; medir tras cancelar y Bill2 | Pendiente |
| RI-09 Concurrencia | Dos sesiones facturan misma ReceiptLine | Dos sesiones UI | Una única Bill activa; perdedora rechazada; sin doble deuda | Pendiente |
| RI-10 Restart | Bill1 cancelada, Bill2 activa, historia | Reiniciar y leer | Números, estados, vínculos, cantidades, costo y stock=12 persistentes | Pendiente |
| RI-11 autoCreateReceipt | Repetir con autoCreateReceipt true/false | UI BillReceipt | Receipt inmediata no elegible en Purchase; sin stock duplicado | Pendiente |

### 11.1 Evidencia observada

- **#645:** Bill nativa qty=2, precio $1.000, vínculos a OrderLine/ReceiptLine, costo leído $2.000; precios iguales no discriminan productor.
- **#654:** cancelación confirmada por lectura independiente; Receipt activa/Done, stock 12, puntero persistente y bloqueo. Falló una aserción de tipo del inspector, no la acción de cancelar.
- **#669:** preflight, Windows, build/packaging y smoke macOS ARM64 en success; el bloqueo se reconfirma como diagnóstico esperado. No crea Bill2.
- Sin evidencia: historia post-reinicio, costo diferencial, reemisión, concurrencia y permisos negativos. Linux/Docker y offline no aceptados.

## 12. Decisión reuse-first y plan

| Alternativa | Decisión | Motivo |
|---|---|---|
| Configuración nativa | Insuficiente para Bill cancelada | El filtro delivered no verifica estado de Bill asociada |
| Hooks nativos | Candidato preferido | Ampliar toBill y fill sin reemplazar createBill |
| Módulo Rubrova | Necesario para historia tipada | MyCompany conserva sólo puntero vigente singular |
| API/HTTP/cola/otra base | Rechazado para flujo interno | Operación pertenece a la misma instancia/transacción |
| Parche upstream | No elegido por ahora | Hay hooks; reconsiderar sólo si las pruebas demuestran que no alcanzan |
| Dependencia externa | No aplica | No aporta a la relación documental |

**Módulo candidato:** `RubrovaPurchaseBillReissue`, aislado e incorporado a `RubrovaCustom.lsf` sólo después de aprobar el gate previo.

**Permitido:** propiedad calculada de cantidad reemitible; contribución a `toBill(Order)`; implementación adicional `fill(Bill,Order)`; entidad histórica append-only; formularios read-only; fixture de CI y regresiones.

**Prohibido:** modificar vendor; duplicar createBill; borrar Bill1; escritura SQL sobre documentos/ledgers; stock/costo compensatorio; doble Bill activa; incluir Receipt inmediata; depender de disableHistory().

**Orden antes del código:** comprobar (1) orden ABSTRACT LIST; (2) CHANGED/PREV/DROPPED; (3) identidad/clave de historia; (4) atomicidad NEWSESSION/APPLY y rollback; (5) consumidores BillReceipt y Cost; (6) fixture Bill2; (7) concurrencia, costo y reinicio.

## 13. Relaciones y lecturas

- [PurchaseOrder](PurchaseOrder.md), [Bill](Bill.md), [Receipt](Receipt.md).
- [SupplierBillLifecycle](SupplierBillLifecycle.md), [ReceiptLifecycle](ReceiptLifecycle.md).
- [Mapa de compras](../MYCOMPANY_6_2_PURCHASE_REPLENISHMENT_MAP.md), [mapa de inventario](../MYCOMPANY_6_2_INVENTORY_LEDGER_MAP.md), [mapa de facturación/deuda/pagos](../MYCOMPANY_6_2_INVOICING_LEDGER_MAP.md).
- [Directorio por módulo](../MYCOMPANY_6_2_MODULE_INTEGRATION_DIRECTORY.md), [plantilla](../MODULE_INTEGRATION_PASSPORT_TEMPLATE.md).
- [Issue #20](https://github.com/JavierGrecco/Rubrova/issues/20), [run #654](https://github.com/JavierGrecco/Rubrova/actions/runs/46224941275), [run #669](https://github.com/JavierGrecco/Rubrova/actions/runs/46301121593).

**Definición de terminado:** Bill1 cancelada y consultable; Bill2 nueva identidad y creación nativa; una asignación activa por ReceiptLine; historia tipada preservada; stock/reservas sin duplicados; costos/deuda conciliados; concurrencia, rollback y reinicio verificados en el mismo SHA. Completar la ficha no equivale a aceptar el código.


## 14. Aclaraciones de secuencia y configuración incorporadas tras #669

**Orden del hook:** la documentación oficial de lsFusion 6.x establece que todas las implementaciones de `ABSTRACT LIST` se ejecutan secuencialmente; por defecto, una implementación agregada se añade al final (`LAST`), salvo que se utilice `FIRST`. La declaración nativa `fill ABSTRACT LIST (Bill,Order)` está en `PurchaseOrderBill.lsf`. Esto confirma que una extensión adicional `fill(Bill,Order)+` se ejecuta después de la implementación nativa. Ya no queda pendiente investigar el orden abstracto; lo que sigue pendiente es verificar con runtime 6.2 el alcance real de NEWSESSION/APPLY, el cierre del formulario docked, el descarte/cancelación de una sesión y el rollback de la fila histórica y la reasignación del puntero.

**Configuración AutoReceipt:** `BillReceipt.lsf` contiene un evento que llama `newReceipt(Bill)` cuando una Bill se vuelve Ready y `autoCreateReceipt(type(Bill))` está activo. Esa acción genera una Receipt inmediata/Done a partir de las BillLines. Como en la ruta delivered desde Purchase la recepción física ya está registrada, esta opción puede crear una segunda recepción y duplicar stock. La fixture de CI la deja en NULL. La configuración efectiva del BillType debe verificarse antes de habilitar la reemisión; no se debe alternar una bandera global durante la operación.

**Costo observado:** #669 midió `receiptCostAfterBillCancel=2000` antes y después de cancelar Bill1. El puntero a la BillLine cancelada seguía vigente, y el productor de costo la seguía utilizando. La prueba no incluye aún una Bill2 con precio distinto; por lo tanto, no acepta el comportamiento de costos tras reemisión.

Referencias upstream: [ABSTRACT operator — lsFusion 6.x](https://docs.lsfusion.org/v6/ABSTRACT_action_operator/) y [Change operators — lsFusion 6.x](https://docs.lsfusion.org/v6/Change_operators_SET_CHANGED_etc/).


## 15. Conciliación del CostLedger: revisión del productor de recepción

La revisión adicional de `ReceiptCost.lsf`, `BillReceiptCost.lsf` y `CostLedger.lsf` precisa el efecto que debe comprobar RI-08:

- `ReceiptCostLedger` es una clase `AGGR` construida desde ReceiptLines Done cuya Receipt esté activa.
- `ReceiptCostLedger.calcAmount` toma `cost(ReceiptLine)`.
- `InCostLedger.amount` materializa el valor calculado o un `dataAmount` explícito.
- `BillReceiptCost.cost(ReceiptLine)` obtiene el precio y tipo de cambio del `billLine(ReceiptLine)` vigente; `BillReceiptCostService.extraCost` también usa ese puntero.

Por lo tanto, el importe contable no debe suponerse congelado ni suponerse recalculado sólo por cambiar el puntero. La fuente conecta ambos niveles, pero el efecto materializado debe probarse en runtime 6.2 con BillLine anterior a $1.000 y sustituta a $1.250, consultando el registro `ReceiptCostLedger` y el costo agregado por ubicación/producto antes y después. Si se requiere un ajuste de valuación, debe diseñarse como operación propia del CostLedger, nunca como escritura directa a una propiedad materializada ni como movimiento compensatorio improvisado.


### RI-08 — condición adicional: costo manual y costos de servicio

`ReceiptCost.lsf` agrega primero `cost(ReceiptLine) += WHEN dataCost(line) THEN dataCost(line)`. `BillReceiptCost.cost` sólo calcula desde la BillLine si `NOT dataCost(line)`. Por lo tanto, la fixture de reemisión debe comprobar `dataCost(ReceiptLine)=NULL` para medir el efecto de cambiar `billLine(ReceiptLine)`; una sobreescritura manual de costo es un caso separado y no se debe borrar para hacer pasar el escenario. Además, `BillReceiptCostService.extraCost` distribuye costo de servicios a través de `costAllocated(billLine(ReceiptLine))`, que también debe medirse por separado si la factura contiene servicios.

## 16. Historial de la relación BillLine↔ReceiptLine

El requisito de trazabilidad de Issue #20 exige separar el historial visual nativo del registro tipado que conserva las relaciones reales.

### 16.1 Reutilización de macros nativos

- `ObjectUtils.lsf` define `defineHistoryProperty(obj, prop, capt, nameProp)`. Ante `WHEN CHANGED(prop(obj))`, si no se trata de un objeto eliminado y `NOT disableHistory()`, crea `obj##History` con fecha/hora, usuario, equipo, tipo y descripción que contiene `PREV(nameProp(obj))` y el valor nuevo. Es útil para mostrar el cambio, pero no debe ser la única prueba del vínculo porque puede desactivarse con la opción global `disableHistory()`.
- `Doc.lsf` define `defineDocHistoryLineProperty(doc, docLine, prop, capt, descrProp)`. Registra cambios de una propiedad de línea en `doc##History` cuando el documento ya no está en borrador y el historial está habilitado. La descripción incluye `PREV(prop(line))` y el valor nuevo.
- `Receipt.lsf` ya aplica `@defineDocHistory(receipt, r, product, scheduledDateTime)` y `@defineDocHistoryLineProperty(receipt, ReceiptLine, initialDemand, 'Initial demand', nameProduct)`. La ampliación visual para `billLine(ReceiptLine)` es el punto reuse-first, una vez probado el descriptor que identifique Bill y BillLine en el texto de Receipt History.

### 16.2 Relación tipada autoritativa Rubrova

Crear una entidad propia de historial de match con, como mínimo: ReceiptLine afectada; BillLine anterior (nullable para asignación inicial); BillLine nueva; tipo de operación; fecha/hora; usuario; y correlación de la operación/documento.

La transición Bill1→Bill2 debe generar exactamente una fila con ambos objetos tipados. La reasignación del puntero nativo y la inserción del historial deben compartir la misma sesión/transacción: cancelar el formulario docked o fallar antes de confirmar no puede dejar Bill2, puntero ni fila histórica huérfanos. El historial no debe ofrecer edición/borrado ordinario; verificar permisos por rol y acceso por empresa/documento. Debe consultarse desde Receipt, Bill1 y Bill2, porque al reasignar el puntero actual desaparece el vínculo derivado nativo de Bill1.

### 16.3 Semántica PREV/CHANGED y bajas

En lsFusion 6.2, `PREV(prop)` y `CHANGED(prop)` comparan contra el estado al inicio de la sesión de cambios, no contra cada asignación intermedia. Para Bill1→Bill2, realizar una única transición final en la sesión nativa de creación de Bill2 y crear una fila por cambio persistido; no encadenar liberaciones y reasignaciones temporales para obtener múltiples eventos en una sola sesión.

Los eventos `WHEN CHANGED` también pueden evaluarse para objetos eliminados. Un handler del puntero debe proteger que la línea siga siendo ReceiptLine (por ejemplo, `rl IS ReceiptLine`) y gestionar explícitamente `DROPPED`/bajas. Pruebas obligatorias: asignación inicial, Bill1→Bill2, cancelación del formulario Bill2 antes de guardar, eliminación de ReceiptLine y `disableHistory=false/true`. Con `disableHistory=true`, la entrada visual genérica puede faltar, pero la relación tipada debe seguir preservándose.

### 16.4 AutoReceipt y origen de ReceiptLine

`PurchaseOrderReceipt` crea la recepción normal del pedido como reserva Ready, sin marcar `immediate=TRUE`. `BillReceipt.newReceipt(Bill)`, en cambio, crea Receipt inmediata y Done, establece `immediate(r)=TRUE` y enlaza sus ReceiptLines a las BillLines. El hook `PurchaseOrderBillReceipt.fill(ReceiptLine,BillLine)` también copia `orderLine` a esas líneas inmediatas. Por eso **no basta con que una ReceiptLine tenga OrderLine** para ser elegible: la extensión debe exigir literalmente `NOT immediate(receipt(rl))`, además de relación al pedido, Receipt activa/Done y una Bill anterior cancelada.

Cuando `autoCreateReceipt(type(Bill))` está activo, el evento de BillReceipt crea una Receipt inmediata al pasar Bill a Ready. Otro evento, al cancelar la Bill, puede cancelar Receipt(s) derivadas que cumplan `in(Bill,Receipt)` y `countBill(Receipt)=1`. En Purchase→Receipt física→Bill esto puede duplicar la recepción y cambiar el estado de una Receipt relacionada. La ruta delivered debe verificar la configuración efectiva del BillType antes de crear la factura; no alternar el flag global en caliente. Probar NULL y FALSE como configuración desactivada y TRUE como caso negativo incompatible.

### 16.5 RI-12 — Historial, origen de Receipt y cancelación de formulario

| Caso | Acción | Resultado exigido | Estado |
|---|---|---|---|
| RI-12a | Bill1 normal; cancelar Bill1; crear Bill2 y guardar | Match tipado Bill1→Bill2, consultable desde Receipt/Bill1/Bill2 | Pendiente |
| RI-12b | Repetir con `disableHistory=true` | Historial visual genérico puede faltar; relación tipada permanece íntegra | Pendiente |
| RI-12c | Crear Bill2 y descartar/cancelar formulario antes de confirmar | Sin Bill2 persistida, reasignación ni historia huérfana | Pendiente crítico |
| RI-12d | Eliminar una ReceiptLine mientras se evalúan hooks | No crear match apuntando a línea eliminada; gestionar `DROPPED` | Pendiente |
| RI-12e | BillType `autoCreateReceipt=NULL`, `FALSE` y `TRUE` aislados | NULL/FALSE no generan Receipt inmediata; TRUE crea Receipt inmediata y se rechaza para Purchase delivered | Pendiente |

Fuentes fijadas: `ObjectUtils.lsf` SHA `53aeeb0e5d8f4e95e21814e95afe31d25da3417a`; `Doc.lsf` SHA `dbaca2bcca0ebe7ddecf018b817cefb533f99bea`; `Receipt.lsf` SHA `d7249c8de5a630d274e21c98899f2d4df4e53222`; `BillReceipt.lsf` SHA `3480d3498b7ce411f19ea5522b0db3fbee96c2fa`.


## 17. Ciclo nativo de sesión: creación, formulario y cancelación

### 17.1 Secuencia observada en la fuente MyCompany 6.2

`PurchaseOrderBill.lsf` define `createBill(Order)` en esta secuencia:

1. `APPLY` de la sesión de la orden; si el usuario cancela ese APPLY, la acción retorna.
2. Abre `NEWSESSION` para crear la Bill y sus líneas.
3. Inicializa la cabecera de Bill.
4. Crea líneas ordered mediante `toBillOrdered` y ejecuta `fill(BillLine,OrderLine)`.
5. Ejecuta `fill(Bill,Order)`: aquí se agrega el hook delivered nativo y, por orden LAST de `ABSTRACT LIST`, se añadirá la implementación Rubrova para ReceiptLines de Bills canceladas.
6. Ejecuta `executeLocalEvents()`, completa impuestos y presenta `SHOW bill OBJECTS b = nb DOCKED` dentro de esa NEWSESSION.

La extensión de reemisión no debe copiar ni sustituir `createBill`. El puntero ReceiptLine→BillLine y el match tipado se deben cambiar dentro de la misma llamada `fill(Bill,Order)`, antes de cerrar los eventos locales y mostrar el formulario. Así el documento, la línea y el historial quedan en el mismo contexto de cambios que el formulario de Bill2.

### 17.2 Qué se sabe de SAVE/CANCEL y qué falta probar

La documentación oficial de lsFusion 6.x distingue la sesión de cambios de la presentación del formulario:
- `SHOW` es síncrono por defecto (`WAIT`); `DOCKED` determina que el formulario se muestre como pestaña/acoplado, no que la acción termine antes de que el operador resuelva el formulario.
- Un formulario que se abre en una sesión sin propietario previo puede quedar como propietario de esa sesión. Sus operaciones nativas `Guardar` (`formApply`) y `Cancelar` (`formCancel`) aplican o descartan los cambios de esa sesión. `NEWSESSION` separa los cambios de Bill2 de los cambios ya aplicados de la orden.
- `APPLY` confirma los cambios y ejecuta los eventos de aplicación dentro de la transacción correspondiente. Esto respalda el diseño de que la reasignación y la fila tipada se confirmen o reviertan juntas, siempre que ambas escrituras permanezcan en esa sesión y no se lance una sesión o transacción separada.

**Límite:** fuente y documentación explican la secuencia; todavía no hay un runtime que haya creado Bill2 y descartado el formulario para comprobar que el objeto Bill2, la reasignación y el historial tipado desaparecen juntos. Tampoco se probó el botón Cerrar ni una doble sesión concurrente. Además, el APPLY implícito del botón Guardar usa el aislamiento predeterminado de la base; la secuencia createBill no solicita SERIALIZABLE. La integración se considera diseño, no implementación aceptada.

### 17.3 RI-13 — Ciclo del formulario de Bill2

| Caso | Acción | Resultado exigido | Estado |
|---|---|---|---|
| RI-13a Guardar | Crear Bill2 desde la orden por UI nativa; pulsar Guardar | Bill2, nuevo puntero y exactamente un match tipado Bill1→Bill2 persisten juntos | Pendiente |
| RI-13b Cancelar | Crear Bill2; pulsar Cancelar en el formulario antes de guardar | Bill2 no existe después; ReceiptLine sigue vinculada a Bill1; no hay match tipado huérfano | Pendiente crítico |
| RI-13c Cerrar | Crear Bill2 y usar Cerrar sin Guardar | Comprobar mensaje/decisión y estado persistido; no asumir que Cerrar equivale a Cancelar | Pendiente |
| RI-13d Eventos | Verificar los eventos locales/globales disparados en Save y Cancel | No crear dos matches; eventos y ledger corresponden sólo a la Bill persistida | Pendiente |
| RI-13e Concurrencia | Dos operadores abren createBill antes de que cualquiera guarde | Sólo una Bill2 puede consumir la ReceiptLine; el segundo operador obtiene rechazo y ninguna cantidad/deuda duplicada | Pendiente crítico |

Fuentes:
- [PurchaseOrderBill.lsf](../../../vendor/mycompany/src/main/lsfusion/purchase/invoicing/bills/orders/PurchaseOrderBill.lsf), MyCompany 6.2 fijado.
- [SHOW / DIALOG — lsFusion 6.x](https://docs.lsfusion.org/v6/Interactive_view/).
- [SHOW operator — lsFusion 6.x](https://docs.lsfusion.org/v6/SHOW_operator/).
- [NEWSESSION — lsFusion 6.x](https://docs.lsfusion.org/v6/How-to_NEWSESSION/).
- [Interactive view, session owner — lsFusion 6.x](https://docs.lsfusion.org/v6/Interactive_view/).
- [APPLY — lsFusion 6.x](https://docs.lsfusion.org/v6/Apply_changes/).


## 18. Concurrencia: el aislamiento debe pertenecer al Guardar que confirma Bill2

La fuente MyCompany 6.2 y la documentación de lsFusion distinguen la creación de la Bill, la sesión del formulario y la transacción que finalmente la guarda. `NEWSESSION` separa cambios; **no selecciona `SERIALIZABLE`**. El `APPLY` inicial de `Purchase.createBill` guarda la orden antes de abrir la sesión de Bill y no controla el aislamiento del Guardar posterior.

### 18.1 Semántica de los eventos del formulario

La documentación oficial v6 establece tres momentos distintos:

| Evento | Momento | Consecuencia para esta integración |
|---|---|---|
| `APPLY BEFORE` | Inmediatamente antes de guardar la sesión, todavía antes de iniciar la transacción | Puede servir como prevalidación; por sí solo no modifica el aislamiento del APPLY que viene después |
| `APPLY` | Dentro de la transacción, al comienzo del ciclo de guardado del formulario | Los controles y escrituras que se ejecuten aquí participan del APPLY ya iniciado; no se debe suponer que pueden elevar retroactivamente su aislamiento |
| `APPLY AFTER` | Después de que la transacción termina correctamente | Sólo sirve para efectos posteriores al commit; no puede proteger la lectura/escritura concurrente que ya se confirmó |

Fuentes: [Form events — lsFusion 6.x](https://docs.lsfusion.org/v6/Form_events/) y [Apply changes (APPLY) — lsFusion 6.x](https://docs.lsfusion.org/v6/Apply_changes_APPLY/).

La forma y las acciones de sesión del formulario están documentadas en [Interactive view — lsFusion 6.x](https://docs.lsfusion.org/v6/Interactive_view/) y [Form design — lsFusion 6.x](https://docs.lsfusion.org/v6/Form_design/). La fuente concreta del formulario es [Bill.lsf](../../../vendor/mycompany/src/main/lsfusion/invoicing/bills/Bill.lsf#L170-L205).

El nivel de aislamiento se decide al iniciar la transacción. En el snapshot lsFusion 6.2 fijado, `ApplyAction` conserva el parámetro `serializable` y lo entrega a `context.apply(...)`; `DataSession.startTransaction` lo transmite a `SQLSession.startTransaction`, que selecciona el aislamiento solicitado. El `APPLY` inicial del `createBill` upstream no pide ese modo.

**Reintentos verificados en el código 6.2, no extrapolados de v7:** `DataSession.transactApply` primero revierte la transacción fallida y después vuelve a invocarse recursivamente cuando la excepción es `SQLHandledException` y `repeatApply(...)` devuelve `true`. La acción aplicada vuelve a ejecutarse; por eso las escrituras del documento, la reasignación y el match deben pertenecer a la transacción y tolerar repetición.

- `SQLConflictException` representa `UPDATE_CONFLICT` o `DEAD_LOCK` y hereda `repeatApply=true` de `SQLHandledException`.
- `SQLTimeoutException` permite repetir los tipos `TIMEOUT` y `TRANSACTTIMEOUT`; `CANCEL` no se repite. Para un timeout transaccional, el flujo puede aplicar un límite de intentos en background o pedir confirmación al usuario, según exista interacción.
- `SQLRetryException` también permite repetir, con un límite controlado por `TooMuchRetryAttempts`.

Esto no significa que cualquier error se reintente ni que todos los timeouts sean silenciosos. El diseño debe mantener idempotentes los cambios de Bill2, puntero e historia; no introducir HTTP, correo, impresión u otros efectos externos irreversibles dentro del APPLY.

Fuentes de implementación del snapshot vendorizado: [ApplyAction.java](../../../vendor/platform/server/src/main/java/lsfusion/server/logics/action/session/action/ApplyAction.java#L28-L88), [DataSession.java](../../../vendor/platform/server/src/main/java/lsfusion/server/logics/action/session/DataSession.java#L1753-L1804), [SQLHandledException.java](../../../vendor/platform/server/src/main/java/lsfusion/server/data/sql/exception/SQLHandledException.java#L8-L26), [SQLConflictException.java](../../../vendor/platform/server/src/main/java/lsfusion/server/data/sql/exception/SQLConflictException.java#L1-L22), [SQLTimeoutException.java](../../../vendor/platform/server/src/main/java/lsfusion/server/data/sql/exception/SQLTimeoutException.java#L8-L55) y [SQLRetryException.java](../../../vendor/platform/server/src/main/java/lsfusion/server/data/sql/exception/SQLRetryException.java#L8-L40).

### 18.2 Decisión de diseño revisada

1. **No considerar `APPLY BEFORE` un interruptor de aislamiento.** Añadir un handler `APPLY BEFORE` no hace que el Guardar estándar posterior sea serializable. Si desde ese handler se dispara otro `APPLY SERIALIZABLE` y se intenta cancelar el ciclo original, se introducen dos ciclos de aplicación y posibles problemas de reentrada/propiedad de sesión. Esa variante no se selecciona sin una prueba específica que demuestre qué sesión se confirma, cómo termina el APPLY exterior y qué ocurre ante error/cancelación.
2. **Candidato para el formulario Bill:** una única acción explícita de confirmación, mostrada en el formulario Bill DOCKED y ejecutada sobre la misma sesión propietaria de Bill2, que aplique los cambios pendientes con `APPLY SERIALIZABLE`. Debe confirmar en esa transacción Bill2, sus BillLines, la reasignación de `billLine(ReceiptLine)` y el match histórico tipado.
3. **No dejar una ruta alternativa de guardado.** La confirmación propia debe retirar `System.formApply` y sus accesos alternativos; se conserva `System.formCancel`. Después del commit el formulario debe permanecer en un estado inequívoco, sin ejecutar un segundo APPLY.
4. **Condición de salida:** si no se demuestra que la acción propia opera sobre la sesión propietaria correcta, confirma exactamente una vez y mantiene Save/Cancel/Close coherentes, no se implementa la reemisión. No copiar `createBill`, no abrir una sesión de reserva separada, no usar HTTP interno ni escribir documentos/ledgers por SQL o API de prueba.

**Evidencia upstream fijada en Rubrova.** `System.lsf` declara `formApply` con atajo `Alt+Enter` y `formCancel` con atajo `Shift+Escape`. La clase `FormApplyAction` ejecuta `context.apply()` sin solicitar aislamiento serializable; `FormCancelAction` llama a `form.formCancel(context)`. `DefaultFormView.initFormButtons` coloca ambas acciones en la barra derecha del formulario. MyCompany/lsFusion usa la sintaxis `REMOVE PROPERTY(formRefresh())` en `Authentication.lsf`; la expresión candidata para Bill es `REMOVE PROPERTY(System.formApply())`. Esta lectura determina la prueba, pero no demuestra por sí sola que el atajo ni otras rutas estén desactivados: el navegador tiene que observar el resultado.

**Prueba descartable incorporada a CI.** `scripts/platform/fixtures/RubrovaCIBillSerializableSaveFixture.lsf` extiende el formulario nativo `bill`, retira `System.formApply` y agrega `rubrovaCISerializableBillSave`, que ejecuta `APPLY SERIALIZABLE`. `run-local-native-preview.py` copia ese módulo y lo agrega al `REQUIRE` únicamente en el runtime temporal de CI; no se incorpora a `extensions/lsfusion/RubrovaCustom.lsf` ni a instalaciones normales. El recorrido de navegador comprueba que no haya Guardar estándar visible, que `System.formCancel` siga disponible, que `Alt+Enter` no persista una Bill al consultar desde otra sesión y que la acción propia sí confirme la misma Bill, observada por la API independiente existente.

**Límite de aceptación.** Hasta que el nuevo smoke runtime/UI concluya verde, el patrón no se traslada a producción. El probe cubre la frontera de guardado del formulario, no la reemisión completa, el historial append-only, precio diferencial, rollback de modificaciones ni concurrencia de dos operadores. RI-13/RI-14 y el issue #20 siguen abiertos hasta sus pruebas funcionales.

### 18.3 Reintentos e idempotencia

- La acción aplicada y los handlers síncronos deben ser seguros para repetición. La historia tipada se crea dentro de la misma transacción que la reasignación; un rollback no debe dejar filas huérfanas y un reintento exitoso no debe duplicarlas.
- No ejecutar HTTP, correo, impresión, escritura de archivos ni otros efectos externos dentro del APPLY o de sus handlers síncronos. Los efectos externos, si luego fueran necesarios, se disparan sólo después de confirmar el commit y con un mecanismo idempotente.
- Dos operadores pueden abrir el formulario antes de que cualquiera guarde. El primer commit válido consume la ReceiptLine; el segundo debe obtener un conflicto/rechazo verificable y, tras cualquier reintento automático, volver a comprobar elegibilidad. Nunca debe crear una segunda Bill activa ni una segunda historia.
- Una constraint funcional sigue siendo defensa adicional, no sustituto de probar el aislamiento real. La evidencia debe identificar transacción, resultado de cada operador, estado final de Bill1/Bill2, match y ledgers.

### 18.4 RI-14 — Guardado serializable y dos operadores

| Caso | Acción | Resultado exigido | Estado |
|---|---|---|---|
| RI-14a | Guardar Bill2 con la acción de confirmación elegida | La misma transacción confirma Bill2, la reasignación y exactamente un match tipado bajo `SERIALIZABLE` | Pendiente |
| RI-14b | Dos operadores abren `createBill` para la misma ReceiptLine ligada a Bill1 cancelada y ambos confirman | Exactamente una Bill2 activa; el otro operador recibe conflicto/rechazo claro; una sola reasignación e historia | Pendiente crítico |
| RI-14c | Forzar conflicto/timeout y observar reintento de APPLY | Sin duplicación de Bill2, match, deuda, pagos ni efectos externos | Pendiente |
| RI-14d | Un operador cancela mientras el otro confirma | Si el segundo commit gana, una Bill2 y una historia; si no hay commit, no cambia el estado persistido | Pendiente |
| RI-14e | Intentar Guardar con botón, teclado y acciones estándar del formulario | Ninguna ruta puede aplicar la sesión por el aislamiento predeterminado; Cancelar sigue descartando los cambios | Pendiente |

El nivel real de aislamiento de PostgreSQL y el resultado de conflicto deben quedar en la evidencia del test. No codificar `SERIALIZABLE` como una etiqueta documental: el runtime debe demostrar que **el Guardar que confirma Bill2** usa esa ruta.
