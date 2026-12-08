# Checkout, caja y terminales de pago

**Revisión:** 24 de noviembre de 2026  
**Estado:** requerimiento y arquitectura definidos; modelo inicial de configuración y trazabilidad incorporado. Los adaptadores reales y la homologación física siguen pendientes.

La explicación completa de los flujos autónomo, local y cloud-to-cloud, los diagramas, entidades, estados, seguridad, conciliación y criterios de aceptación está en [Arquitectura de terminales de pago y conciliación](PAYMENT_TERMINAL_INTEGRATION_ARCHITECTURE.md).

## Objetivo

El cajero debe poder escanear artículos, ver el total actualizado, corregir el carrito antes del cobro, cobrar en efectivo con vuelto exacto o enviar el importe a una terminal integrada. El resultado confirmado vuelve a Rubrova y queda vinculado a la venta.

## Flujo de venta

1. El cajero inicia sesión y toma una caja/turno abierto y autorizado.
2. Escanea un código o busca un producto. El artículo se agrega o incrementa en el carrito con variante, unidad, precio y cantidad.
3. Cada escaneo recalcula subtotal, descuentos, impuestos aplicables y total.
4. Antes de iniciar el cobro, puede editar cantidades o quitar una línea. El sistema recalcula promociones, descuentos, impuestos y total; libera reservas temporales.
5. El producto quitado no forma parte de la venta confirmada ni genera salida de stock, pago o comprobante.
6. El cliente paga con uno o varios medios. Se conserva el importe y estado de cada medio.
7. No se finaliza el pago hasta que la suma cubra el total o exista una modalidad de saldo/fiado autorizada. El fiado no es un medio de pago ordinario: requiere cliente identificado, permiso/autorización de encargado, límite disponible, política de precio y registro del saldo pendiente. La especificación está en [Fiado, consignación y ventas mayoristas](RETAIL_CREDIT_CONSIGNMENT_WHOLESALE.md); el POS actual aún no lo tiene habilitado.
8. Rubrova confirma la venta una sola vez y registra los movimientos vinculados de pago, caja e inventario.
9. Se entrega el ticket de venta y, cuando corresponda, se obtiene o vincula el comprobante fiscal.

Una vez enviada una orden a la terminal, el carrito queda congelado. Para cambiarlo, primero se cancela la orden pendiente y se espera confirmación. Si el pago ya fue aprobado, cualquier cambio es devolución/reembolso o nueva operación vinculada, nunca edición silenciosa.

## Efectivo y vuelto exacto

La pantalla muestra total asignado a efectivo, campo grande para ingresar el importe recibido, vuelto calculado automáticamente y faltante cuando no alcanza.

- Vuelto = efectivo recibido − importe asignado a efectivo, si la diferencia es positiva.
- Si el efectivo no alcanza, se muestra cuánto falta; se puede completar con otro medio o ajustar el importe.
- Efectivo neto en caja = efectivo recibido − vuelto.
- Los cálculos se realizan en unidades monetarias menores enteras (centavos), no con coma flotante binaria.
- En pagos mixtos, no se registra el total de la venta como efectivo si parte se cobró por otro medio.

## Terminal bancaria integrada

Hay tres modalidades y no se deben mezclar:

- **Autónoma/manual:** el cajero cobra en el postnet y después registra el resultado en Rubrova. No hay una confirmación técnica entre terminal y POS; el registro queda atribuido al operador y requiere conciliación.
- **Integrada local:** Rubrova envía importe y referencia mediante un adaptador/SDK/puente del fabricante. El postnet captura tarjeta/PIN/QR y procesa el cobro.
- **Cloud-to-cloud:** Rubrova crea una orden en la API del proveedor; el equipo la recibe desde el proveedor y Rubrova recupera el resultado por consulta HTTPS o notificación firmada a un relay. Un proveedor externo no puede enviar un webhook directamente a `127.0.0.1`.

En los tres casos, la tarjeta, el PIN, el CVV y la autorización financiera permanecen bajo el control de la terminal y del proveedor. Rubrova no implementa un procesador de tarjetas. La documentación completa está en [Arquitectura de terminales de pago y conciliación](PAYMENT_TERMINAL_INTEGRATION_ARCHITECTURE.md).


Rubrova necesita un adaptador por adquirente/proveedor y modelo de terminal. No todos los dispositivos soportan la misma API, impresión, cancelación o modo desconectado.

1. Rubrova congela el checkout y crea un PaymentIntent interno con ID único.
2. El adaptador selecciona la terminal vinculada a la caja/sucursal y transmite importe, moneda y referencia externa única.
3. El cliente opera sobre la terminal; Rubrova no captura ni almacena número completo de tarjeta, banda, PIN ni CVV.
4. El proveedor comunica el resultado por respuesta, consulta y/o webhook autenticado.
5. Rubrova valida firma, referencia, importe, moneda, terminal y estado final. Los webhooks repetidos son idempotentes.
6. Solo un estado final aprobado/confirmado permite marcar ese pago como cobrado. La orden creada o enviada a terminal no es pago aprobado.
7. Si se rechaza o cancela, se vuelve al selector de medios sin cerrar la venta.
8. Si hay timeout o estado desconocido, el pago queda pendiente; se consulta/reconcilia antes de crear otro intento.
9. Una cancelación asíncrona no es final hasta que el proveedor confirme que la terminal no cobró.
10. Los reembolsos se vinculan al pago original.

## Proveedores investigados

| Proveedor | Capacidad documentada | Límites y requisitos | Estado |
|---|---|---|---|
| Mercado Pago Point | Orders API, asignación de terminal, estados, consulta, cancelación, reembolso y webhooks | Access Token en backend; referencia/idempotencia. La terminal Smart puede imprimir acciones personalizadas según versión y configuración. | Primer adaptador a evaluar |
| Getnet Get POS Integrado | Importe enviado desde sistema y resultado devuelto a la caja | API cloud-to-cloud o SDK local USB/Wi-Fi según solución/partner; requiere habilitación y terminal integrada. | Segundo adaptador a evaluar |
| Fiserv / Posnet | POS Integrado “Trx a Trx”: conecta sistema de facturación con medio de captura y transmite transacciones al sistema del comercio en línea | El reglamento Fiserv describe programa y cable; el uso de sistemas/equipos propios está sujeto a certificación y homologación. Se debe solicitar protocolo y modelos compatibles. | Investigar en prioridad |
| Payway / Prisma PayStore Terminals | El portal oficial publica APIs de Terminal Payments, Terminal Refunds, Terminal Reversals y Terminal Settlements; también ofrece terminales integradas y PINpad conectados al sistema de gestión | Requiere revisar catálogo técnico, credenciales, modelo, certificación y disponibilidad para el comercio. Los comprobantes pueden ser digitales y no siempre imprimirse en papel. | Candidato prioritario para prueba técnica |
| Mobbex Smart POS | Plataforma comercial multi-adquirente con API de integración de terminal y conciliación; anuncia compatibilidad con Ingenico, Urovo, Verifone, NexGo y Newland | No es código abierto ni un componente para incorporar sin costo: requiere revisar alta, tarifas, adquirentes, contrato, API y hardware. Puede reducir el número de integraciones directas. | Alternativa comercial a cotizar y comparar |

### Mercado Pago Point: estados relevantes

- created: la orden existe, pero la terminal todavía no la obtuvo.
- at_terminal: la terminal obtuvo la orden; aún no significa cobrado.
- action_required: se requiere revisar/confirmar el resultado en la terminal; aún no se acredita.
- processed con el detalle de transacción acreditada: pago completado y acreditado.
- failed, canceled o expired: pago no completado.
- refunded o partially_refunded: reembolso total o parcial.
- at_terminal con status_detail cancellation_requested: la solicitud de cancelación fue aceptada, pero es asíncrona. Una respuesta HTTP 202 no confirma que la terminal haya cancelado; hay que esperar el webhook final y conciliar.

Las notificaciones incluyen procesamiento, cancelación, reembolso, acción requerida, error y expiración. Rubrova valida la firma, registra el evento de forma idempotente y consulta el estado cuando necesita recuperarse.

Para nuevas integraciones se sigue Orders API, no la API heredada Payment Intents si la documentación vigente indica migración.

## Documentos y política de impresión

Rubrova distingue tres documentos:

1. **Ticket comercial:** detalle de artículos, cantidades, precios, descuentos, impuestos, total y medios de pago.
2. **Voucher de pago:** comprobante de la operación de tarjeta/QR emitido por el adquirente o proveedor.
3. **Comprobante fiscal:** factura, ticket fiscal o nota emitida por ARCA o emisor autorizado.

La impresión depende del medio y del hardware:

| Medio | Dispositivo principal para el ticket comercial | Comprobante adicional |
|---|---|---|
| Efectivo | Impresora térmica conectada a la caja | No requiere voucher bancario |
| Transferencia bancaria convencional | Impresora térmica de caja, una vez verificado el ingreso | Referencia/constancia; no inventar confirmación |
| QR integrado | Terminal inteligente si imprime el ticket completo generado por Rubrova; impresora de caja como respaldo | Voucher/constancia del proveedor según configuración |
| Débito/crédito integrado | Terminal inteligente si imprime el ticket completo generado por Rubrova; impresora de caja como respaldo | Voucher de tarjeta según reglas del adquirente |

**Preferencia de producto:** para QR y tarjeta queremos que la terminal inteligente vinculada a Rubrova imprima el ticket comercial completo generado por el sistema, además del voucher cuando corresponda. La impresión personalizada desde Rubrova será una puerta de selección del modelo principal, no una capacidad que se presuma en todos los equipos.

Si un modelo solo imprime un voucher bancario reducido, Rubrova no lo considera equivalente al ticket comercial. En ese caso la impresora térmica de caja imprime el ticket detallado y la terminal emite su voucher. No se duplica el ticket completo en ambos dispositivos salvo que se soliciten copias.

Para efectivo y transferencia, el flujo universal es la impresora térmica conectada a la caja (USB, red o Bluetooth según compatibilidad). La terminal bancaria no participa. En transferencias convencionales, el ticket se imprime cuando el pago está verificado o la operación queda claramente identificada como pendiente, sin presentarla como cobrada.

La impresión fiscal es independiente: el ticket comercial no reemplaza la factura ni el ticket fiscal.

### Reglas de impresión y recuperación

- Política configurable por caja, sucursal, medio de pago y tipo de documento.
- Impresión automática después de confirmar venta y pago, según el estado de confirmación requerido.
- Reimpresión sin crear otra venta, pago ni comprobante fiscal.
- Registro de dispositivo, plantilla, fecha, resultado y copias.
- Detección de impresora desconectada, falta de papel, error y cola pendiente cuando el dispositivo lo permita.
- Ticket digital por QR, correo o WhatsApp como alternativa complementaria.
- Copias diferenciadas para cliente y comercio.
- Devoluciones y notas vinculadas a la operación original.
- Evitar duplicar el ticket comercial cuando terminal y caja estén disponibles.
- Probar acentos, QR, largos de ticket, logos y corte de papel.
- Un fallo de impresión no revierte una venta o pago confirmado: la impresión queda pendiente y recuperable.

### Contenido obligatorio del ticket comercial Rubrova

La venta minorista confirmada genera un ticket interno en papel térmico de 80 mm, con posibilidad de reimpresión. Debe mantener una foto histórica, no consultar valores actuales del catálogo al imprimir.

**Encabezado:** nombre del comercio, local/sucursal y código estable del local, dirección y teléfono/email configurados, número de venta, fecha y hora, nombre/código de caja, número de turno y operador. El cliente se imprime sólo cuando se informó.

**Detalle:** cada artículo muestra descripción, código interno y EAN/barcode cuando existan, cantidad y unidad, precio unitario, descuento porcentual o fijo, impuesto por renglón cuando corresponda e importe final. No se debe limitar el detalle a un total por categoría ni ocultar cantidades.

**Cierre:** subtotal bruto, descuentos, subtotal sin impuestos, componente tributario y total final. El subtotal sin impuestos más los impuestos debe coincidir exactamente con el total, tanto cuando los precios incluyen impuestos como cuando se agregan. Los pagos se separan por medio y muestran el importe aplicado; para efectivo, se distingue efectivo entregado de vuelto. El total de los medios aplicados debe conciliar con el total de la venta. El ticket también congela el **importe pagado al emitir** y el **saldo pendiente al emitir**; los cobros posteriores generan recibos independientes y no reescriben el ticket histórico.

El número, fecha/hora, encabezado, líneas y pagos se capturan al confirmar la operación y permanecen iguales en una copia posterior. Una copia debe identificarse como tal; no puede crear otra venta ni repetir el cargo. La solicitud de impresión se registra con operador y fecha/hora.

El error de impresión no revierte la venta ni el pago: se informa al operador y la reimpresión queda disponible. La impresión automática depende de una configuración explícita por caja; deshabilitarla no elimina la posibilidad de imprimir desde el historial.

**Estado de implementación:** `RubrovaCustomerTicket.lsf` y `Retail_printRubrovaCustomerTicket.jrxml` están incorporados a la fuente, composición, lock y rutas de despliegue. Todavía falta compilar la lógica con Jasper, arrancar el runtime, probar dos o más medios de pago, reimpresión después de modificar datos maestros y aceptar una impresora térmica real. No se declara aún aceptado en runtime.

### Puerta de aceptación de la terminal principal

El modelo/firmware elegido para QR y tarjeta debe demostrar que recibe desde Rubrova e imprime el ticket comercial detallado. Se valida contenido, formato, estado de impresión y recuperación de fallos. Si el modelo no lo permite, debe quedar explícito que el ticket lo imprime la impresora de caja; no se declara cumplida la preferencia de impresión desde terminal.

## Desconexión y fallos

- Sin terminal conectada, la venta no se marca como cobrada con tarjeta.
- Se puede ofrecer otro medio habilitado, dejar el carrito pendiente o abandonar la operación.
- Si la terminal acepta pero la respuesta se pierde, el estado queda pendiente; consultar al proveedor antes de repetir.
- Si existe modo autónomo/desconectado, registrar como pago externo pendiente de conciliación con evidencia; nunca inventar autorización.
- No reutilizar la misma orden para otro cliente ni duplicar pagos por reintentos.

## Compatibilidad por sistema operativo

La lógica de checkout y pagos vive en contratos neutrales. La comunicación física se implementa mediante adaptadores:

- USB/serie/red local/SDK nativo: puente local para Windows, Linux y macOS según soporte real del fabricante.
- API cloud-to-cloud y webhooks: adaptador de servidor, independiente del OS del puesto si hay conexión.
- Impresoras ESC/POS, cajón, scanner y balanza: capacidades distintas del terminal bancario.
- Si un SDK solo existe para Windows o Android, se puede integrar detrás del contrato y desarrollar otro adaptador más adelante.
- La matriz registra proveedor, modelo, firmware, OS del puente, conexión, API y pruebas.

## Pruebas de aceptación

- Escanear uno o varios artículos y ver total actualizado.
- Quitar una línea antes de pagar; recalcular descuentos/impuestos y no registrar stock para el artículo retirado.
- Ingresar efectivo exacto, mayor y menor; vuelto/faltante correctos al centavo.
- Pagar en efectivo más tarjeta y conciliar caja.
- Simular aprobación, rechazo, cancelación, expiración, acción requerida, webhook repetido y timeout.
- Impedir cambios silenciosos del carrito mientras la terminal procesa.
- Reconciliar un pago posiblemente aprobado sin crear otro.
- Comprobar por separado voucher terminal, ticket de venta y comprobante fiscal.
- En el modelo terminal seleccionado, imprimir desde el dispositivo el ticket detallado de Rubrova después de confirmar el pago y verificar el estado de la acción de impresión.
- Reembolsar total/parcial y comprobar efectos.
- Probar cada terminal/modelo/OS, no solo un emulador.

## Fuentes primarias

- Mercado Pago Point — procesamiento: https://www.mercadopago.com.ar/developers/es/docs/mp-point/payment-processing
- Mercado Pago Point — webhooks: https://www.mercadopago.com.ar/developers/es/docs/mp-point/notifications
- Mercado Pago Point — estados: https://www.mercadopago.com.ar/developers/es/docs/mp-point/resources/status-order-transaction
- Mercado Pago Point — impresión: https://www.mercadopago.com.ar/developers/es/docs/mp-point/configure-printings
- Getnet — POS Integrado: https://www.getnet.net/ar/ayuda/terminales-getpos/get-pos-integrado
- Getnet — solución: https://www.getnet.net/ar/nuestras-soluciones/cobros-presenciales/pos-integrado
- Fiserv — Reglamento de Comerciantes 13/04/2026: https://www.fiserv.com.ar/content/dam/firstdata/ar/es/pdf/Reglamento_de_Comerciantes_13-04-26.pdf
- Payway — catálogo de APIs: https://developers.payway.com.ar/catalog?category=Pagos
- Payway — terminales/PINpad: https://www.payway.com.ar/terminales-punto-venta
- Mobbex — Smart POS multi-adquirente: https://www.mobbex.com/smart-pos/

La habilitación comercial, modelos, firmware y certificación deben confirmarse con cada adquirente antes de producción.
