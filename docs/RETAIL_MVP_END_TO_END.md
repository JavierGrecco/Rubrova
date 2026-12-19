# Rubrova Retail — criterio de salida punta a punta

**Actualizado:** 19 de diciembre de 2026  
**Producto objetivo:** primera versión operativa para kioscos, minimercados y autoservicios. La extensión de rotisería/panadería se apoya sobre este núcleo y tiene criterios propios.  
**Estado:** ingeniería y validación; todavía no es una versión lista para instalar en un comercio.

## 1. Qué significa “Retail utilizable”

No alcanza con que el POS abra, que una venta se guarde o que cada módulo tenga un test aislado. La primera versión debe poder sostener una jornada comercial sin perder trazabilidad ni desordenar los saldos.

El criterio es recorrer una operación coherente desde la preparación del comercio hasta el cierre y la recuperación:

1. Configurar empresa, local, caja, cuenta de efectivo, moneda, impuestos, medios de pago, empleados y productos.
2. Abrir un turno, registrar el fondo inicial y validar que el saldo inicial coincida con el ledger nativo.
3. Recibir mercadería de proveedor, completar recepción/ubicación y costo con los documentos nativos de MyCompany.
4. Escanear o buscar productos, formar el carrito, aplicar precios/descuentos e impuestos, cobrar con uno o varios medios y emitir el ticket comercial.
5. Comprobar que la venta disminuya el inventario y concilie factura, pagos, stock y costo.
6. Resolver una devolución parcial contra la venta original, con límites por cantidad y medio de pago; los casos que requieren aprobación no deben quedar autorizados sólo por el cajero.
7. Registrar gastos, depósitos y retiros como operaciones distintas, sin duplicar los ledgers.
8. Contar efectivo por denominación, revisar y confirmar diferencias con una segunda identidad y cerrar sólo cuando el conteo siga vigente.
9. Consultar ventas, caja, gastos e inventario del turno; reiniciar/restaurar y comprobar que los documentos históricos sigan iguales.

Cada paso debe tener evidencia desde la UI nativa y una lectura independiente de los documentos/ledgers. Una llamada de fixture por sí sola no reemplaza el recorrido de la persona que opera.

## 2. Gates del MVP

| Gate | Resultado necesario para salir | Estado comprobado / brecha |
|---|---|---|
| G0 — configuración inicial | Empresa, local, POS, caja, monedas, medios, impuestos, usuarios, productos y códigos; aislamiento por empresa y sucursal | Existe configuración base y asignación Local/POS. Falta un recorrido limpio de instalación/configuración completo, con todos los permisos de operador validados. |
| G1 — turno y fondo | Abrir/cerrar sesión nativa, fondo inicial conciliado y bloqueo por operaciones pendientes | Apertura y cierre nativos de MyCompany reutilizados. Gastos borrador ya bloquean cierre en RCE-01; el nuevo gate de conteo vigente se está validando en la rama actual. |
| G2 — venta y cobro | Venta desde la UI POS, efectivo y medios mixtos, precio/impuesto/descuento, factura y pagos conciliados | Hay smoke de venta/cobro e inventario con fixtures sintéticos. Debe ampliarse la cobertura de pagos mixtos y precios/impuestos de la experiencia Retail que se entregará. |
| G3 — ticket comercial | Snapshot inmutable al confirmar; imprimir y reimprimir desde Ventas del turno; copia auditada; ningún efecto sobre venta, pagos o stock | El snapshot se captura y concilia en smoke. Se agregó ahora la prueba UI de impresión/reimpresión y su auditoría; pendiente de build/smoke en el HEAD actual. La impresora térmica física requiere aceptación en equipo real. |
| G4 — inventario y compras | Orden/recepción, put-away, existencias, costos, ventas que descuentan stock, devoluciones que reingresan cantidades, ajustes y mermas | Existen pruebas específicas de ReceiptDone, put-away, costo, stock, Adjustment y Scrap, además de conciliación de venta. Falta un único escenario UI continuo desde compra hasta venta/devolución y margen. |
| G5 — devoluciones y reintegros | Devolución parcial contra factura original, cupos acumulados por renglón y medio, autorización independiente, movimientos y stock conciliados | Límites y concurrencia tienen pruebas; el smoke recorre devolución nativa y reintegros. La autorización gerencial integral y la aceptación E2E completa de todos los casos siguen pendientes. |
| G6 — caja y cierre | Gastos, depósitos/retiros, conteo completo, revisión por otra identidad, detección STALE, cierre nativo y ledger sin ajustes implícitos | Gastos y transferencias tienen escenarios. El conteo base tiene aceptación sintética previa; el nuevo gate obligatorio y los casos NULL/cero/sin conteo/STALE están en validación. |
| G7 — control y reportes | Historial por usuario/turno, consulta autorizada de ventas/caja/gastos/stock, conciliación de totales y alertas operativas | Hay módulos y reportes parciales. No hay todavía auditoría universal ni matriz general de mínimo privilegio aceptada. |
| G8 — continuidad | Reinicio, backup/restore, instalación documentada y operación con lector de barras/impresora real | Hay pruebas de persistencia y backup/restore en escenarios. Falta una instalación limpia y validación física de periféricos en un entorno representativo. |

## 3. Qué debe contener la aceptación integrada

La aceptación no se divide solamente por módulo. Debe tener un escenario de jornada con identificadores y saldos que puedan seguirse de extremo a extremo.

### Escenario Retail base

- Preparar un local, una caja, una cuenta de efectivo, un turno y un pequeño catálogo con códigos de barras.
- Registrar una compra y recibir dos artículos; comprobar ubicación principal, sububicación si aplica, cantidad disponible y costo.
- Vender una unidad de un artículo; validar factura, detalle, pago, caja, sesión, ticket y disminución de stock.
- Reimprimir el ticket; comprobar que se marca COPIA y que no aparecen una nueva factura, un nuevo pago o un movimiento de stock.
- Devolver una parte de la venta; comprobar cupo restante, importe reintegrado por el medio original, stock reingresado y costo conciliado.
- Registrar un gasto operativo, un depósito y un retiro; comprobar que cada tipo de operación utiliza el documento nativo correcto.
- Contar denominaciones, documentar una diferencia y obtener revisión/confirmación de un gerente distinto del cajero.
- Intentar cerrar sin conteo y con conteo obsoleto; ambos deben ser rechazados. Confirmar el conteo final vigente y cerrar por la acción nativa.
- Consultar el resumen del turno y comparar venta neta, devoluciones, pagos, gastos, transferencias, saldo teórico y efectivo contado.
- Reiniciar y verificar persistencia sin documentos duplicados ni cambios en snapshots.

### Criterios invariantes

- MyCompany conserva la autoridad de `Invoice`, `Bill/CreditNote`, `IncomingPayment`, `OutgoingPayment`, `Payment`, `Session`, `Adjustment`, `Receipt`, `Shipment`, `Scrap`, `InvLedger` y `CostLedger`.
- Rubrova no crea un segundo POS, segundo ledger de caja ni segundo ledger de stock.
- Una impresión, consulta o reimpresión no modifica facturas, cobros, stock ni saldos.
- Una devolución no puede superar cantidades vendidas ni el importe cobrado por cada medio. Una anulación de documento no debe liberar cupos si el movimiento de dinero no fue revertido también.
- Una cantidad de denominación vacía (`NULL`) significa “no contada”; `0` significa “contada y sin unidades”.
- Ninguna diferencia de arqueo se transforma automáticamente en ingreso/gasto para forzar la conciliación.
- Las acciones sensibles registran actor, motivo y contexto; la autorización se valida en servidor, no sólo ocultando botones.
- Los números y resultados de CI con datos sintéticos no se presentan como aceptación de un comercio real.

## 4. Alcance por perfil comercial

### Retail Core — primera salida

Kiosco, minimercado y autoservicio: catálogo, precios, códigos de barras, POS, cobros, ticket comercial, compras/recepciones, stock, devolución/reintegro, gastos y caja, arqueo, reportes básicos, permisos y backup/restore.

### Perfil Rotisería / panadería — siguiente gate sectorial

Sobre el mismo núcleo: recetas/BOM, producción por tanda, consumo de ingredientes, rendimiento, porciones, lotes/fechas, merma, cortesías, transferencias a mostrador y costo real de lo elaborado. No se habilita como “listo” sólo por disponer de BOM/Manufacturing nativo: requiere su flujo Rubrova y conciliación de ingredientes/costo.

### Capacidades comerciales posteriores

Fiado/cuenta corriente con autorización y precio vigente al momento del cobro, mayoristas, consignación y promociones. Deben integrarse sobre cliente, precios, pagos y stock nativos, con pasaportes y aceptación propios. No se deben mezclar con la primera aceptación básica del checkout.

## 5. Fuera de la primera salida

No bloquear el Retail Core por funcionalidades que necesitan proveedores o marcos separados: emisión fiscal/ARCA, adquirentes bancarios homologados, marketplaces, WhatsApp, operación offline multi-caja y terminales inteligentes. Deben quedar explícitamente deshabilitadas o marcadas como no disponibles hasta contar con integración y pruebas propias.

## 6. Condiciones de liberación

Rubrova Retail no se declara utilizable para un comercio hasta que:

- Los gates G0–G8 tengan evidencia aceptada en un mismo SHA o en una cadena de cambios claramente compatible.
- El smoke integrado pase en runtime nativo Linux sin depender de Internet/Docker para ejecutar la aceptación principal.
- Los flujos críticos tengan al menos una lectura independiente que concilie documentos, pagos, cantidades, ledgers y estados.
- La matriz de permisos de cajero, vendedor, encargado, gerente y propietario esté definida y probada en servidor para las acciones sensibles.
- Se prueben en una instalación limpia un lector de códigos de barras y una impresora térmica de 80 mm; la emisión fiscal queda fuera del ticket interno.
- Existan instrucciones de instalación, configuración, apertura/cierre, respaldo y recuperación que pueda seguir un comercio sin intervenir código.

**Decisión vigente:** seguimos en ingeniería. Las pruebas existentes validan piezas importantes, pero todavía no demuestran una jornada completa de Retail con hardware y operación real. La prioridad es cerrar los gates G1–G6 y encadenarlos, luego G7–G8; no sumar módulos periféricos antes de completar ese recorrido.
