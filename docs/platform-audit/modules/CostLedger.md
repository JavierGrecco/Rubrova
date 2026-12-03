# Ficha de integración — CostLedger


**Fuente fijada:** MyCompany 6.2 · commit d21ca6978717b98b6300d90267f9767db7414008  
**Composición:** dentro del cierre actual de RubrovaCustom, según el catálogo estructural.  
**Evidencia:** lectura de fuente estática; no equivale a runtime, conciliación ni aceptación.

**Identificador real:** MODULE CostLedger · **Namespace:** Inventory  
**Fuente:** [CostLedger.lsf](../../../vendor/mycompany/src/main/lsfusion/inventory/ledgers/cost/CostLedger.lsf#L1-L200)  
**Dossier:** [Inventario, reservas y costos](../MYCOMPANY_6_2_INVENTORY_LEDGER_MAP.md) §1.3 y apartados de recepción, despacho, ajuste y pruebas.

## 1. Resumen de 2 minutos

CostLedger es la autoridad de valoración/costo por producto y ubicación. Separa entradas y salidas de costo, calcula cantidades/importes firmados y soporta costo planificado/estándar, AVCO y FIFO. No es el ledger de existencia física.

**REQUIRE directos:** Location, Product, Utils, CostProduct, ItemCost.

**Consumidores directos:** Inventory, AdjustmentCost, ReceiptCost, CostLedgerReport, InventoryValuation, ScrapCost, ShipmentCost, ManufacturingOrderCost y SalesPricelist.

## 2. Modelo de datos

Clases declaradas: CostLedger, InCostLedger y OutCostLedger.

- InCostLedger representa entradas: fecha/hora, ubicación, producto, cantidad e importe informado/calculado.
- OutCostLedger representa salidas: fecha/hora, ubicación, producto, cantidad e importe.
- CostLedger unifica ambas familias mediante propiedades MULTI.
- signedQuantity/signedAmount asignan signo positivo a entradas y negativo a salidas.
- costQuantity, costAmount y costPrice agregan cantidades, importes y costo unitario.
- Cantidad: NUMERIC[16,3]. Importes: NUMERIC[14,2].

## 3. Casos de uso y comunicación

| Caso | Módulo productor/consumidor | Qué verificar |
|---|---|---|
| Recepción | ReceiptCost | Entrada de costo asociada a cantidad recibida y recepción activa |
| Despacho | ShipmentCost | Consumo de costo por ubicación/producto y cantidad efectiva |
| Ajuste | AdjustmentCost | Diferencias y valorización |
| Merma | ScrapCost | Baja física y de costo coherentes |
| Fabricación | ManufacturingOrderCost | Consumo, producto terminado y costo |
| Consulta | CostLedgerReport, InventoryValuation | Conciliación y costo unitario histórico |
| Precio de venta | SalesPricelist | Costo de referencia no equivale a precio ni margen |

El costo planificado de ItemCost y el método de valuación de CostLedger son conceptos relacionados, pero no equivalentes. Seguir CostProduct, categoría y configuración del producto antes de modificar cómo se obtiene un precio.

## 4. Algoritmos y configuración

El cálculo distingue:
- **standardPrice:** valúa entradas/salidas desde el costo del artículo vigente a la fecha.
- **avco:** calcula monto de salida a partir del costo promedio.
- **fifo:** distribuye la cantidad de salida contra capas de entradas y suma cantidad consumida × precio de cada entrada.

La fuente agrupa movimientos por producto y los procesa ordenados por fecha/hora. En las dos ramas de asignación FIFO aparece comentada la condición dateTime(il) <= dateTime(ol). El dossier registra el riesgo de que una salida histórica consuma una entrada posterior. **Es una observación de código que requiere reproducción; no se declara aquí un defecto confirmado.**

El recálculo puede partir de una fecha y limitarse por ubicación/producto. Utiliza NEWSESSION NESTED, marca registros a recalcular, ejecuta calculateCost() y termina con APPLY.

## 5. Riesgos y límites

- No modificar importes de costo para “corregir” un saldo físico.
- No asumir que todas las salidas usan el mismo método.
- No recalcular sin definir fecha inicial, alcance de ubicaciones/productos y efecto histórico.
- No confundir costo del artículo, costo promedio, FIFO, precio de venta o margen.
- Orden de movimientos fuera de secuencia y concurrencia requieren pruebas.
- Permisos efectivos de recálculo deben comprobarse en runtime.

## 6. Pruebas mínimas

1. Costo estándar con cambio de costo planificado.
2. AVCO con varias entradas y salidas parciales.
3. FIFO: entrada 10/04, salida 12/04 y entrada posterior 15/04; la salida del 12/04 no debería consumir la entrada del 15/04.
4. Movimientos fuera de orden y recálculo desde distintas fechas.
5. Varias ubicaciones físicas con una ubicación de costo común.
6. Recepción parcial, despacho parcial, ajuste, merma y fabricación.
7. Conciliación entre cantidad/importe de ledger y valuación/reportes.

**Estado de aceptación:** CI #862 (run [#47168696273](https://github.com/JavierGrecco/Rubrova/actions/runs/47168696273), SHA `3f4a7eab0180d1390e8adecab873d765e0885a7e`) aceptó en Linux los escenarios FIFO y AVCO. FIFO normal usó 5 unidades de la capa antigua, 0 de la posterior y costeó ARS 500; el diagnóstico de faltante usó 5+5 unidades y ARS 1.500. AVCO confirmó costo histórico de salida ARS 750 (5 u. × ARS 150), saldo final 25 u. e importe neto ARS 5.250. Las fixtures cancelaron todos sus ajustes y terminaron con cero existencia y costo residual. El diagnóstico Docker/Linux #862 también completó su recorrido funcional, incluida la aceptación de InventoryReport/Pivot. macOS ARM64 fue omitido.

**Cruce `SalesLedger`/COGS — venta Retail FIFO y devolución medidas en #864/#872:** en #864 la UI generó una venta de 1 unidad con `ItemCost` de ARS 70/u. y costo físico FIFO de ARS 400/u.; `ShipmentOutCostLedger` y `SalesLedger.costAmount` quedaron en ARS 400 después del reinicio. En #872 ([run](https://github.com/JavierGrecco/Rubrova/actions/runs/47180334948), SHA `cca09457610e1552313d8e214cc6297d559c2fcc`), la devolución de esa unidad desde UI produjo `BillSalesLedger` con cantidad -1/costo -ARS 400 y `costLedger(ReceiptLine)` +ARS 400, con ambos importes conservados después de reiniciar PostgreSQL. La fórmula `SalesLedgerBillReceipt.lsf` resta el ledger de costo de la ReceiptLine al `costAmount` de BillSalesLedger. Esto acepta la reversión física en una ruta Retail FIFO con despacho automático, no la política completa de costo de ventas/devoluciones.

**Pendiente de runtime:** fallback sin `OutCostLedger`; devoluciones AVCO y `standardPrice`; varias líneas, ubicaciones, monedas e impuestos; recálculos, movimientos retroactivos y conciliación completa con `InventoryValuation`. La fuente sugiere que el agregado vacío de `SalesLedgerInvoiceShipment` permite volver a la implementación base por `ItemCost` de `SalesLedger`, pero ese fallback no se ha medido. El job Docker/Linux de #872 no emitió la aceptación de devolución y macOS ARM64 fue omitido. No se modifica `CostLedger.lsf` ni se declara completo R3/R4.

## 7. Lecturas siguientes

- [InvLedger](InvLedger.md) para movimiento físico y [ResLedger](ResLedger.md) para reservas/disponible.
- [Datos maestros](../MYCOMPANY_6_2_MASTERDATA_RELATIONSHIPS_MAP.md) §§4–7.
- [Compras](../MYCOMPANY_6_2_PURCHASE_REPLENISHMENT_MAP.md), [ventas](../MYCOMPANY_6_2_SALES_PRICING_LEDGER_MAP.md) y [facturación](../MYCOMPANY_6_2_INVOICING_LEDGER_MAP.md).
- [Seguridad](../../SECURITY_AND_AUDIT.md) y [continuidad operativa](../../OPERATIONAL_RESILIENCE_AND_RECOVERY.md).

**Definición de terminado:** margen, rentabilidad, valuación y recomendaciones no sustituyen este costo transaccional ni escriben sobre el ledger desde analítica.


## 8. Evidencia runtime R3 — diagnóstico de faltante histórico

**CI #860** ([run](https://github.com/JavierGrecco/Rubrova/actions/runs/47156924339), SHA `8740ef329a752edfc43dae341ffadd4f593a7cde`) ejecutó el escenario con faltante histórico y registró:

| Stock al momento de la salida | Capas consumidas | Costo de salida | Resultado |
|---:|---|---:|---|
| -5 | 5 unidades antiguas a $100 + 5 unidades posteriores a $200 | $1.500 | Diagnóstico de cobertura retroactiva |

La salida histórica fue de 10 unidades, con una capa antigua de 5 unidades a $100 y una entrada posterior de 10 unidades a $200. El saldo físico actual terminó en +5. MyCompany asignó cinco unidades de la recepción posterior a la salida pasada. Esto coincide con la ausencia de la barrera temporal activa en la fuente, pero **no se declara defecto**: el faltante histórico puede requerir una política de valuación retroactiva para que el inventario actual conserve su costo. La decisión de negocio sigue pendiente.

### Control FIFO con stock histórico suficiente — runtime aceptado en #861 y repetido en #862

REP-143 agrega un segundo producto y tres ajustes independientes a la misma CostLocation. La entrada antigua es de 10 unidades a $100, la salida intermedia es de 5 y la entrada posterior es de 10 unidades a $200. El esperado del test es: stock histórico +5, asignación de 5 unidades antiguas y 0 posteriores, salida costeada 5 y costo $500. El run #861 confirmó el resultado y #862 lo repitió: stock histórico +5, asignación de 5 unidades antiguas y 0 posteriores, salida costeada 5 y costo ARS 500. La limpieza de ambos productos dejó existencia, cantidad e importe de costo en cero.

Ambos escenarios leen la asignación real `quantity(OutCostLedger, InCostLedger)`; no crean filas de ledger manualmente. La limpieza cancela los seis ajustes y exige cero ledgers activos, cero existencia física y cero cantidad/importe de costo para cada producto.

## 9. Próximos casos obligatorios antes de aceptar toda la valuación

1. Recalcular desde la fecha de la primera entrada, desde la salida y desde la entrada posterior; comparar asignaciones e importes.
2. Ingresar/cancelar movimientos retroactivos y comprobar que el recálculo no deje importes huérfanos.
3. Confirmar la conciliación entre CostLedger, InventoryValuation y SalesLedger para ventas y devoluciones.
4. Probar standardPrice; ampliar AVCO con recepción/despacho parcial y movimientos retroactivos; conciliar el costo de venta/devolución con InventoryValuation, SalesLedger y ReceiptCost.

**Resultado parcial:** FIFO normal, diagnóstico de faltante histórico y una secuencia AVCO están aceptados como comportamiento de MyCompany en Linux. El tratamiento de faltantes históricos sigue siendo una decisión contable pendiente. La procedencia del costo de una venta Retail FIFO con despacho se midió en #864; R3/R4 aún no cierran: faltan standardPrice, recálculo por fecha, retroactividad, costo de devoluciones, fallback sin despacho y conciliación completa con InventoryValuation.


## 10. Matriz previa — AVCO con dos entradas, una salida y una recepción posterior

**Decisión de reutilización:** no se crea un algoritmo Rubrova ni un ledger paralelo. La prueba configura una categoría nativa con `MasterData.dataCostingMethod = CostingMethod.avco`, crea documentos `Inventory.Adjustment` y deja que `AdjustmentCost` y `CostLedger` produzcan/valúen los movimientos.

| Etapa | Preparación y acción | Resultado esperado |
|---|---|---|
| Preparar maestro | Categoría aislada hija de la categoría raíz, método AVCO; producto dedicado y CostLocation aislada de CI | El producto resuelve AVCO por herencia de categoría y la ubicación de costo no comparte movimientos con otras fixtures |
| Capas previas | Entrada -6 días: 10 u. × ARS 100; entrada -4 días: 10 u. × ARS 200 | Dos entradas nativas de costo: ARS 1.000 y ARS 2.000 |
| Salida | Ajuste -3 días: egreso de 5 u. | Existencia histórica al corte: 15 u.; costo promedio previo: ARS 150/u.; importe del egreso: ARS 750 |
| Capa posterior | Entrada -1 día: 10 u. × ARS 300 | La capa posterior no altera el costo histórico de la salida; saldo físico actual 25 u. |
| Conciliar | Leer `InCostLedger`, `OutCostLedger`, `onHandA`, `costQuantity` y `costAmount` producidos por MyCompany | Cantidad final 25 u.; importe neto del ledger ARS 5.250; salida 5 u. por ARS 750 |
| Limpiar | Cancelar nativamente los cuatro ajustes AVCO y volver a consultar ledgers/saldo | Cero ajustes activos, cero existencia y cero cantidad/importe de costo para el producto AVCO |

**Estado:** runtime aceptado en #862. El probe confirmó categoría AVCO heredada, capas previas de ARS 1.000 y ARS 2.000, salida de 5 unidades por ARS 750 y entrada posterior de ARS 3.000 sin alterar el costo histórico. El saldo final fue 25 unidades por ARS 5.250. Los cuatro ajustes se cancelaron y el saldo/costo residual quedó en cero. La aceptación cubre esta secuencia en Linux x86_64; no reemplaza pruebas de recálculo, movimientos retroactivos y devolución.
