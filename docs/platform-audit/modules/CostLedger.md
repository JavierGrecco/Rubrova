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

**Estado de aceptación:** CI #861 (run [#47163784921](https://github.com/JavierGrecco/Rubrova/actions/runs/47163784921), SHA `2b209b7ad192dd36ca7e7fa32126b9014aae797b`) aceptó en Linux el diagnóstico de faltante histórico y el control FIFO con stock suficiente. El caso normal usó 5 unidades de la capa antigua, 0 de la posterior y costeó ARS 500; la fixture se canceló sin residuos de ledgers. El diagnóstico de faltante conserva la observación de uso de la capa posterior (5 antiguas + 5 posteriores, ARS 1.500), sin convertirla en una decisión contable. AVCO entra ahora como prueba aislada; su resultado queda pendiente de CI.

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

### Control FIFO con stock histórico suficiente — incorporado, runtime pendiente

REP-143 agrega un segundo producto y tres ajustes independientes a la misma CostLocation. La entrada antigua es de 10 unidades a $100, la salida intermedia es de 5 y la entrada posterior es de 10 unidades a $200. El esperado del test es: stock histórico +5, asignación de 5 unidades antiguas y 0 posteriores, salida costeada 5 y costo $500. El run #861 confirmó el resultado: stock histórico +5, asignación de 5 unidades antiguas y 0 posteriores, salida costeada 5 y costo ARS 500. La limpieza de ambos productos dejó existencia, cantidad e importe de costo en cero.

Ambos escenarios leen la asignación real `quantity(OutCostLedger, InCostLedger)`; no crean filas de ledger manualmente. La limpieza cancela los seis ajustes y exige cero ledgers activos, cero existencia física y cero cantidad/importe de costo para cada producto.

## 9. Próximos casos obligatorios antes de aceptar toda la valuación

1. Recalcular desde la fecha de la primera entrada, desde la salida y desde la entrada posterior; comparar asignaciones e importes.
2. Ingresar/cancelar movimientos retroactivos y comprobar que el recálculo no deje importes huérfanos.
3. Confirmar la conciliación entre CostLedger, InventoryValuation y SalesLedger para ventas y devoluciones.
4. Completar pruebas de standardPrice y ampliar AVCO con recepción/despacho parcial, movimientos retroactivos y conciliación del recálculo.

**Resultado parcial:** FIFO normal con stock histórico suficiente queda cubierto por runtime #860. FIFO con faltante histórico está reproducido y documentado, pero queda pendiente definir y aceptar su política contable antes de cerrar R3 o publicar métricas de rentabilidad.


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

**Estado:** diseño y fixture incorporados; compilación, ejecución y limpieza de runtime pendientes. La aserción del costo de salida usa la fecha del egreso y excluye la capa de -1 día; no se usa una media de existencias actuales.
