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
