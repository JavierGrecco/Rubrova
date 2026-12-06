# Requisitos del producto — Rubrova Retail operativo

**Prioridad vigente:** dejar operable un comercio minorista real y registrar su actividad interna. Esta versión no es un sistema de emisión fiscal ni de contabilidad legal.

## 1. Objetivo del MVP

Rubrova debe permitir abrir el local, vender, cobrar, controlar la caja, recibir y mover mercadería, registrar compras y gastos, hacer devoluciones, cerrar el turno y consultar cómo le fue al negocio. Los movimientos deben quedar vinculados y ser auditables; no se deben mantener planillas o ledgers paralelos a MyCompany para la misma operación.

Los documentos internos de venta conservan líneas, importes, medio de pago, usuario, fecha y efectos sobre stock/caja. No deben presentarse como facturas fiscales ni como comprobantes autorizados por ARCA. La numeración, los tickets y los reportes de esta etapa son registros de gestión del comercio.

## 2. Alcance y exclusiones

### Incluido en las primeras etapas

- Una sucursal, una caja y un depósito para el primer piloto, con el modelo preparado para más de uno.
- Catálogo: artículos, categorías, SKU, códigos de barras, variantes/presentaciones, unidades, costos y precios.
- POS: búsqueda/escaneo, carrito, descuentos permitidos, venta interna, pagos y devolución vinculada.
- Caja: apertura de turno, fondo inicial, cobros, vuelto, ingresos/retiros, gastos pagados desde caja, arqueo físico, diferencias y cierre.
- Inventario: recepción, entrada/salida, transferencias, ajustes, conteos y consulta de existencia.
- Compras y proveedores: pedidos/registros internos de compra, recepción parcial, costo de mercadería y saldos pendientes.
- Registro de gastos operativos: alquiler, servicios, fletes, comisiones, mantenimiento, insumos y otros conceptos.
- Cuentas internas: saldos a cobrar/pagar y pagos/cobros imputados a su origen, sin pretender llevar libros societarios o tributarios.
- Auditoría operativa: quién, cuándo, desde qué caja/sucursal, qué cambió y por qué.
- Informes diarios y mensuales conciliables con los documentos y ledgers fuente.

### Fuera del MVP

- Emisión de facturas/boletas fiscales, CAE/CAEA, ARCA/AFIP, puntos de venta fiscales y controlador fiscal.
- Presentaciones impositivas, libros legales, liquidación de impuestos, balance contable profesional o cumplimiento societario.
- Integración obligatoria con terminal bancaria, adquirentes o billeteras. Inicialmente se pueden registrar cobros manuales verificados por el operador; una integración física se incorpora después de probar su modelo y proveedor.
- Ecommerce, marketplace y WhatsApp como canales transaccionales de esta primera entrega.
- Pronósticos automáticos o compras automáticas antes de contar con datos históricos completos y conciliados.

La arquitectura puede reservar interfaces para integraciones fiscales o de pago futuras, pero no deben condicionar la operación retail inicial ni ser tareas bloqueantes.

## 3. Venta interna y caja

La venta interna debe seguir un recorrido simple:

1. Abrir la caja/turno y registrar el fondo inicial por medio de pago.
2. Buscar o escanear artículos y revisar cantidad, precio y total.
3. Confirmar la venta interna y registrar el cobro, incluyendo pagos mixtos y vuelto cuando corresponda.
4. Conciliar la venta con el medio de pago, la caja y el movimiento de inventario.
5. Emitir un ticket comercial interno detallado tras confirmar la venta y el pago, con reimpresión desde el historial; nunca rotularlo como comprobante fiscal.

### Ticket comercial del cliente

El ticket de cada venta confirmada debe identificar la operación y permitir verificar el contenido y el importe cobrado. Como mínimo conserva e imprime:

- Comercio y local/sucursal: nombre, dirección y contacto configurado.
- Número único de operación, fecha y hora exactas, caja, turno y operador.
- Por cada renglón: nombre y código de artículo, unidad, cantidad, precio unitario, descuento aplicado, importe de línea.
- Resumen: subtotal antes de descuentos, descuentos, subtotal neto, impuestos calculados cuando existan y total final.
- Pagos: importe realmente aplicado por cada medio (efectivo, tarjeta, QR, transferencia u otro), efectivo entregado y vuelto cuando corresponda.
- Identificación opcional del cliente cuando se haya informado; no exigir datos personales para una venta de mostrador.

El ticket es un registro comercial interno, no es factura/boleta fiscal, no reemplaza el comprobante emitido por ARCA ni el voucher del adquirente. Los datos del encabezado y de los renglones se capturan al confirmar la operación para que una reimpresión histórica no cambie al renombrar el local, la caja, el operador o el artículo. Una reimpresión se marca como copia y nunca crea otra venta, pago ni movimiento de stock.

La impresión automática es configurable por caja; debe existir reimpresión manual. Un error de impresora no revierte la venta confirmada: deja la posibilidad de reintentar y registra el incidente. El modelo exacto de impresora y el corte de papel requieren aceptación física.

El cliente es opcional para ventas de mostrador. No se debe solicitar DNI, teléfono, email ni datos personales como condición para registrar una venta de contado.

La caja debe distinguir el efectivo esperado, el efectivo contado, los medios electrónicos registrados, los ingresos/retiros/gastos y la diferencia por medio de pago.

Fórmula de referencia para efectivo esperado: fondo inicial + cobros en efectivo − vuelto − reintegros en efectivo + ingresos autorizados − retiros/gastos en efectivo. Los medios electrónicos no se suman al efectivo del cajón.

**El saldo calculado del ledger no es un arqueo físico.** El cierre debe conservar el importe declarado por el operador, el importe esperado, la diferencia, quién realizó el conteo, fecha/hora y motivo/observación cuando exista diferencia. No debe permitir cerrar silenciosamente un turno con conteo faltante o diferencia sin explicación; la política de autorización se valida en runtime.

## 4. Compras, costos e inventario

- Toda recepción física debe tener proveedor/documento interno de origen, artículo, unidad, cantidad, ubicación, fecha y usuario.
- La recepción confirma stock físico; la factura del proveedor no es requisito para registrar que la mercadería llegó.
- El costo de mercadería debe tener trazabilidad al método y documento que lo originó. Una corrección de costo no debe sobrescribir silenciosamente una venta histórica.
- El pedido, la recepción, el pago al proveedor y el costo de inventario son hechos relacionados, pero diferentes.
- Las compras parciales y recepciones parciales deben dejar pendientes visibles.
- Ajustes de stock requieren motivo, operador y cantidad; no se permite editar una existencia calculada directamente.
- La devolución comercial, el reembolso y el reingreso físico de mercadería son efectos distintos. Un producto dañado/vencido no vuelve automáticamente a stock vendible.

## 5. Gastos y resultado interno

Todo gasto operativo debe guardar, como mínimo: fecha, concepto/categoría, importe, moneda, medio/cuenta de pago, proveedor o destinatario cuando se conozca, usuario, caja/ubicación y observación/comprobante adjunto opcional.

Debe diferenciarse:
- gasto pagado;
- gasto pendiente de pago;
- compra de mercadería que forma parte del costo de inventario;
- retiro/transferencia de efectivo que no constituye gasto por sí mismo.

Un pago a proveedor de mercadería no debe contarse dos veces como gasto operativo: el costo de venta se reconoce mediante la mercadería vendida y su ledger de costo. Las categorías de gastos son para informes internos y no representan una clasificación contable/impositiva oficial.

## 6. Informes y aprovechamiento de datos

Los primeros informes deben ser operativos, reproducibles y reconciliables:

- ventas por día, turno, caja, operador, producto y categoría;
- unidades, tickets, ticket promedio, descuentos y devoluciones;
- cobros por medio, efectivo esperado, efectivo contado y diferencias;
- ingresos, retiros, gastos y saldos por cuenta/caja;
- inventario actual, movimientos, faltantes, reservas y valorización;
- compras/recepciones, pendientes y costo de reposición;
- margen bruto de mercadería y gastos operativos en columnas separadas.

**No llamar ganancia neta al margen bruto.** El margen bruto estimado de mercadería se calcula a partir de ventas netas menos costo histórico de los artículos vendidos. El resultado operativo interno resta, además, los gastos operativos registrados. Debe indicar cobertura: si hay costos faltantes, gastos no cargados o ventas sin conciliar, el informe lo advierte y no presenta una cifra como definitiva.

Las métricas predictivas, ABC avanzado, estacionalidad y sugerencias de compra se incorporan después de reunir suficiente historia, cubrir quiebres de stock y validar la calidad de los costos.

## 7. Seguridad, auditoría y recuperación

- Roles mínimos: cajero, supervisor y administrador. El cajero no administra precios, permisos ni ajustes sensibles sin autorización.
- Venta, pago, devolución, movimiento de caja y ajuste de stock tienen identificador e idempotencia o protección equivalente.
- No se borran movimientos confirmados para corregir el pasado: se registra una reversión o ajuste vinculado.
- Reinicio, corte de energía y reintento no deben duplicar ventas, pagos o movimientos.
- Backup y restauración deben preservar ventas, compras, gastos, sesiones, pagos, stock y trazabilidad.
- Los datos de pago deben evitar PAN completo, CVV, PIN y credenciales de proveedores.

## 8. Criterios de aceptación del retail inicial

1. Venta interna en efectivo exacto, con vuelto y con pago mixto registrado.
2. Dos medios de pago separados y total conciliado con el documento interno.
3. Devolución parcial vinculada, reintegro correcto y efecto físico independiente.
4. Abrir turno, registrar fondo inicial y controlar que no existan dos turnos abiertos para la misma caja.
5. Registrar depósito, retiro y gasto con concepto, importe, medio/cuenta, actor y vínculo a turno.
6. Cerrar turno con arqueo físico, diferencia calculada, explicación y autorización cuando corresponda.
7. Registrar compra y recepción parcial, consultar pendiente y conciliar existencias/costo.
8. Realizar conteo/ajuste de inventario con cero distinguido de dato ausente.
9. Consultar ventas, pagos, caja, gastos, compras y stock; cada total debe reconciliarse con su fuente.
10. Reiniciar el servidor y demostrar que registros y saldos permanecen sin duplicados.
11. Restaurar un backup en una base aislada y repetir las consultas operativas.
12. Probar permisos negativos para cajero, supervisor y administrador.

La emisión fiscal y el cumplimiento legal no forman parte de estos criterios de salida. Si un comercio necesita esos servicios en el futuro, se incorpora un adaptador separado y se valida con un profesional habilitado.
