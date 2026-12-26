# Ficha de integración — RubrovaCustomerTicket

**Módulo:** `RubrovaCustomerTicket` · **Namespace:** `Retail`  
**Fuentes propias:** [RubrovaCustomerTicket.lsf](../../../extensions/lsfusion/RubrovaCustomerTicket.lsf) y [Retail_printRubrovaCustomerTicket.jrxml](../../../extensions/lsfusion/Retail_printRubrovaCustomerTicket.jrxml)  
**Dependencias:** `MyCompany`, `RubrovaAuditTrail`  
**Autoridad comercial:** MyCompany `Invoice` / `InvoiceLine`; no crea un segundo documento de venta ni un ledger alternativo.  
**Estado:** fuente, composición, lock y despliegues incorporados. El smoke ya valida la captura y conciliación del snapshot de venta; la rama agrega una prueba UI de impresión y reimpresión desde Ventas del turno, con contador, marca COPIA, auditoría y ausencia de efectos en ventas/pagos/stock. El primer intento actualizado (#50510252832) llegó a la respuesta PDF, pero falló al leer el cuerpo después de una navegación de pestaña; el smoke nativo fue cancelado mientras ejecutaba el flujo de cierre, sin reportar una excepción funcional. La lectura ahora se captura dentro del evento `response` (`ab16104`) y una regresión fija el orden (`4de2d39`); la nueva ejecución debe aceptar ambos recorridos. La impresora térmica física también requiere aceptación en equipo real.

## 1. Problema que resuelve

El cliente necesita una constancia legible de lo comprado y pagado, y el comercio necesita identificar inequívocamente dónde y cuándo ocurrió la venta. El detalle de los artículos, los importes y el pago deben seguir siendo correctos cuando se reimprime días después.

La impresión comercial es diferente de una factura/boleta fiscal y del voucher de una tarjeta/QR. Este módulo no emite documentos de ARCA ni genera pagos.

## 2. Qué reutiliza de MyCompany y qué agrega Rubrova

MyCompany ya aporta:

- `Invoice` y `InvoiceLine`: número, fecha/hora, cliente, líneas, cantidad, unidad, precio, descuentos, impuestos e importe.
- `Pos` y `Session`: caja, empresa y turno.
- `SessionInvoice`: asociación entre venta y turno.
- `SessionPayment`: importes realmente aplicados por cada medio.
- `InvoicePrint`: datos de empresa/cliente y plantilla nativa de impresión.
- JasperReports y la acción nativa `PRINT`.

Rubrova agrega:

- `RubrovaRetailStore`: entidad de local/sucursal orientada al cliente, separada de `Inventory.Location`. Una sucursal puede tener varias cajas.
- `rubrovaStore(Pos)`: asignación explícita de cada caja a un local. Se crea un local principal para empresas sin locales configurados y se vincula automáticamente si la empresa tiene exactamente uno. Con varias sucursales, la caja debe asignarse manualmente.
- Snapshot de encabezado por factura: número, fecha/hora de captura, comercio, local, direcciones, teléfono, caja/código, turno, operador, cliente y moneda. Incluye el código estable del local para distinguir sucursales con nombres similares.
- `RubrovaCustomerTicketLine`: copia histórica de cada artículo, código, barcode, unidad, cantidad, precio, descuento, impuestos e importe.
- Snapshot de pagos por medio, efectivo entregado, vuelto, subtotal bruto/neto, descuentos, impuestos y total.
- Plantilla Jasper `Retail_printRubrovaCustomerTicket.jrxml` de 80 mm, acción de impresión/reimpresión y configuración para impresión automática optativa por caja.

## 3. Punto de captura y consistencia

El snapshot se captura al cambiar `Invoicing.ready(Invoice)` a verdadero para una venta POS (`session(Invoice)`). El evento y los renglones se escriben en la misma transacción que confirma la venta y el pago nativo.

El ticket usa `paid(Invoice, PaymentMethod)` para mostrar el importe aplicado por medio, no el monto que se introdujo inicialmente en el formulario. Para efectivo, efectivo entregado = importe efectivamente aplicado en efectivo + vuelto. Así el ticket distingue, por ejemplo, un pago mixto en que la tarjeta cubre parte de la venta y el cajero entrega más efectivo del necesario para completar el saldo.

Los valores que cambian en los datos maestros —nombre de producto, precio, código, sucursal, dirección, nombre de caja u operador— no se vuelven a consultar para una reimpresión. La copia se alimenta de los snapshots capturados.

## 4. Experiencia y operación

| Paso | Comportamiento |
|---|---|
| Configurar sucursal | Crear/editar locales, con dirección y contacto |
| Configurar caja | Asignar una sucursal a cada POS; obligatorio cuando hay varias |
| Cobrar | MyCompany confirma venta y pagos; Rubrova captura encabezado, líneas y pagos |
| Imprimir | Si la opción de caja está habilitada, intenta imprimir después del commit; si no, la impresión manual sigue disponible |
| Reimprimir | Desde la factura o el listado de ventas del turno se solicita la misma foto histórica, identificada como COPIA |
| Error de impresión | No revierte venta ni pagos; muestra una indicación para reintentar |

La impresión automática es opt-in y queda inicialmente desactivada hasta configurar/verificar la impresora. La aceptación de la impresora debe comprobar tamaño, caracteres con acentos, longitud variable, corte, desconexión y reintento.

## 5. Contenido del ticket

**Comercio/sucursal:** nombre, dirección y contacto configurados.  
**Operación:** número, fecha y hora, caja/código de caja, turno y operador.  
**Cliente:** nombre sólo cuando la venta tenga un cliente identificado; no se exige para ventas de mostrador.  
**Detalle:** artículo, código interno, barcode/EAN cuando exista, cantidad, unidad, precio unitario, precio con descuento, descuento e impuesto del renglón cuando corresponda y total del renglón.  
**Totales:** subtotal bruto, descuentos, subtotal sin impuestos, impuestos y **total de la compra**. El ticket separa **pagado al emitir** y **saldo pendiente al emitir**, congelados en el snapshot de esa venta. El subtotal sin impuestos se calcula como total menos componente tributario; por eso subtotal sin impuestos + impuestos = total con precios que incluyen tributos y con tributos adicionales.  
**Pago:** medios e importes aplicados, efectivo entregado y vuelto. Los pagos posteriores del fiado generan recibos independientes y no modifican la foto original del ticket.  
**Leyenda:** “Registro comercial interno. No es comprobante fiscal ni voucher del medio de pago”.

El precio/importe tiene que mostrar dos decimales monetarios y hasta tres decimales de cantidad. Si el comercio está configurado para precios con impuestos incluidos, la etiqueta lo indicará; si son adicionales, el ticket lo explicitará.

## 6. Seguridad y trazabilidad

- Los snapshots por renglón no se pueden eliminar ni modificar desde la lógica comercial. Una corrección posterior debe quedar vinculada a la venta original, no reescribir el ticket histórico.
- Reimprimir no altera ventas, stock, pagos, turno ni deuda.
- La acción registra primero la solicitud, el contador, el tipo previsto ORIGINAL/COPIA, la fecha/hora y el usuario, y confirma esa auditoría antes de generar el PDF. Así un error de impresora no borra el intento ni revierte la venta. El PDF conserva el rótulo correcto aunque el contador ya se haya incrementado.
- La opción de impresión automática por caja sólo se muestra a gerente, administrador de negocio o propietario con acceso efectivo al POS y autoridad en la empresa principal. `RubrovaRetailRoles` la protege además con `CONSTRAINT CHANGED` en servidor y registra `CUSTOMER_TICKET_AUTO_PRINT_CHANGED`. Esto gobierna el toggle de impresión automática; no equivale a un RBAC general de todos los ajustes de impresoras.
- No se almacena ningún dato completo de tarjeta, CVV, PIN o credenciales del adquirente.


La restricción se incorporó en la rama de integración. Su fuente y regresión estática están presentes; todavía falta probar en runtime tanto los intentos denegados de cajero/vendedor como los cambios válidos de gerente/administrador de negocio/propietario, además de la persistencia del evento tras reinicio. No declarar este control validado hasta completar esos casos.

El smoke de runtime debe verificar dos resultados distintos: que la solicitud y su evento queden persistidos, y que el servidor entregue un PDF válido (HTTP 200 y firma `%PDF-`). Esto demuestra generación/entrega del documento, no que el papel haya salido físicamente de una impresora. La respuesta se observa a nivel de contexto Playwright porque la acción nativa `PRINT` puede abrir el archivo temporal en una pestaña separada de la pantalla POS.
Las restricciones de la aplicación no protegen contra un administrador con acceso SQL directo a PostgreSQL. La bitácora del pedido de impresión y la evidencia final de impresora deben probarse por separado.

## 7. Criterios de aceptación

| ID | Escenario | Resultado requerido |
|---|---|---|
| TKT-01 | Venta de dos artículos, cantidades y precios distintos | Cada renglón muestra artículo, cantidad, unidad, precio e importe correctos |
| TKT-02 | Venta con descuento porcentual y descuento fijo | El descuento de cada línea aparece en monto y, cuando existe, porcentaje |
| TKT-03 | Venta con impuestos incluidos y venta con impuestos adicionales | Subtotal sin impuestos + componente tributario = total en ambos modos; el ticket etiqueta impuestos incluidos/adicionales y no los duplica |
| TKT-04 | Pago mixto efectivo + tarjeta/QR | Los medios muestran lo aplicado y concilian exactamente con el total |
| TKT-05 | Pago en efectivo superior al total | Muestra efectivo entregado y vuelto por separado |
| TKT-06 | Venta en dos cajas/sucursales distintas | Cada ticket identifica correctamente local y caja |
| TKT-13 | Local con código y artículos con EAN/impuesto | El código del local, EAN e impuesto por renglón aparecen cuando existen, sin truncar el ticket de 80 mm |
| TKT-07 | Cambio posterior de nombre/precio del producto, sucursal, caja u operador | La reimpresión conserva los valores originales |
| TKT-08 | Dos o más reimpresiones | Se marca COPIA, aumenta contador y no se duplican documentos ni movimientos | La prueba UI/fixture de esta rama lo ejecuta dos veces sobre la venta POS del smoke y compara los documentos y ledgers antes/después; falta runtime pass en el HEAD actual.
| TKT-09 | Impresora desconectada o sin papel | La venta sigue confirmada; operador recibe aviso y puede reintentar |
| TKT-10 | Impresión automática deshabilitada/habilitada por caja | Deshabilitada: no imprime automáticamente pero permite manual; habilitada: intenta imprimir tras el commit |
| TKT-11 | Factura sin sucursal asignada | Bloquea la confirmación del POS hasta asignar el local |
| TKT-12 | Reinicio y restauración | El mismo ticket histórico puede reimprimirse con encabezado, líneas y pagos idénticos |
| TKT-14 | Venta con pago parcial/fiado | El ticket muestra total de compra, pagado y saldo pendiente al emitir; un cobro posterior no modifica la reimpresión del ticket original |

**Evidencia pendiente:** la fuente y el esquema Jasper están incorporados al repositorio. Los casos anteriores siguen siendo criterios de aceptación hasta que CI compile, arranque una base aislada, ejecute ventas reales de prueba y se valide una impresora térmica.

## 8. Límites expresos

- No reemplaza factura/boleta fiscal, ticket fiscal ni documento oficial de ARCA.
- No reemplaza el voucher del adquirente ni certifica un cobro bancario.
- No controla por sí solo el estado físico de papel, corte o conectividad de cada impresora.
- El soporte de terminales inteligentes que impriman el ticket Rubrova requiere integración y homologación separadas; la primera ruta es la impresora de la caja.
- El cliente es opcional en ventas de mostrador y no se le deben pedir datos personales para imprimir el ticket.

## 9. Incidencia de arranque — 9 de diciembre de 2026

El smoke nativo Linux del workflow [#1066](https://github.com/JavierGrecco/Rubrova/actions/runs/48312530078) alcanzó la inicialización de los módulos de la aplicación, pero la instancia se detuvo al resolver `PRINT printRubrovaCustomerTicket`: el formulario no estaba declarado todavía en ese punto de lectura del módulo. El error subsiguiente de la fixture CI al resolver `Retail.RubrovaCustomerTicketLine` no demuestra que la clase falte en el archivo; sí existe en este módulo y debe volver a comprobarse tras resolver el primer error.

La corrección mueve `FORM printRubrovaCustomerTicket` antes de la acción que lo utiliza y protege ese orden mediante el test `RubrovaCustomerTicket conserva una foto histórica detallada...`. **Pendiente:** compilar y ejecutar el smoke nativo; luego comprobar persistencia, reimpresión, tickets con saldo parcial y TKT-01…TKT-14. Esta corrección no equivale a aceptación funcional ni a validación física de impresora.

## 10. Dependencia directa de la fixture CI — 9 de diciembre de 2026

En el workflow [#1067](https://github.com/JavierGrecco/Rubrova/actions/runs/48329263065), después de mover `FORM printRubrovaCustomerTicket` delante de su acción `PRINT`, desapareció el error de formulario ausente. El arranque continuó fallando en `RubrovaCISalesFixture:646:84` porque no resolvía `Retail.RubrovaCustomerTicketLine`.

La clase existe en este módulo. La causa estaba en el consumidor: `scripts/platform/fixtures/RubrovaCISalesFixture.lsf` pertenece al namespace `Sales` y usa tipos/propiedades de `RubrovaCustomerTicket`, pero su declaración `REQUIRE` sólo incluía `MyCompany`, `RubrovaPOSLocalization` y `RubrovaCIRetailFixture`. La dependencia de un módulo no debe quedar implícita por compartir un módulo raíz; el consumidor debe declarar directamente el módulo que aporta los símbolos usados.

La plantilla compartida ahora declara `RubrovaCustomerTicket` como dependencia directa. La usa tanto el runtime nativo (`ensure_ci_sales_fixture()`) como el diagnóstico Docker. Las pruebas Python y JavaScript de staging fijan esa relación para evitar que una futura edición elimine el vínculo.

**Pendiente:** repetir prevalidación y arranque nativo; comprobar que se carguen la clase y las propiedades del snapshot, que la fixture comercial finalice y que los casos TKT-01…TKT-14 pasen. La ejecución Docker anterior reportó la misma clase ausente aunque su job terminara `success` por ser no bloqueante; no se considera aceptación.

## 11. Identificación del cajero en el snapshot — 9 de diciembre de 2026

El workflow [#1068](https://github.com/JavierGrecco/Rubrova/actions/runs/48331601607) confirmó que, tras declarar la dependencia directa `RubrovaCustomerTicket` en la fixture CI, el servidor nativo llegó a inicializar toda la lógica, la clase de detalle del ticket se resolvió y el snapshot devolvió la venta, la sucursal, la caja, el turno, una línea, la cantidad y los importes. El smoke de interfaz se detuvo al faltar `ticketCashierName` en el JSON.

La fuente capturaba sólo `name(currentUser())`. En la autenticación nativa 6.2 también está disponible `currentUserLogin()`; el ticket ahora prefiere el nombre del usuario cuando existe y utiliza el login como respaldo. Así el ticket sigue identificando al empleado por su nombre si está cargado, pero no queda sin operador para cuentas técnicas o de prueba sin nombre de contacto.

La regresión estática exige la expresión completa y el smoke de interfaz exige que `ticketCashierName` sea no vacío. **Pendiente:** repetir el workflow, comprobar el valor real en el snapshot, persistencia/reimpresión tras reinicio y TKT-01…TKT-14. La ejecución #1068 no constituye todavía aceptación del ticket ni validación de impresora física.

## 12. Saldo explícito en el snapshot y rechazo de campos ausentes — 9 de diciembre de 2026

El workflow [#1069](https://github.com/JavierGrecco/Rubrova/actions/runs/48335604508) confirmó que el fallback del cajero funciona: el JSON devolvió `ticketCashierName="admin"` tanto en nativo como en Docker y la venta, la línea, la cantidad, el total y el pago conciliaron. Sin embargo, `ticketBalanceAtSale` no apareció en el JSON. La prueba de UI había usado `float(payload.get(field) or 0)`, convirtiendo un campo ausente en el mismo resultado que un cero real; por ello no detectó la omisión.

La captura histórica ahora normaliza explícitamente a cero descuento, subtotal neto, impuesto, pagado y saldo cuando la propiedad nativa correspondiente viene vacía. La prueba exige que cada campo numérico esté presente y no sea `null` antes de convertirlo. Esto es especialmente importante para ventas saldadas y, más adelante, para tickets de fiado con saldo positivo.

**Pendiente:** repetir el smoke, comprobar que el JSON incluya `ticketBalanceAtSale=0` para una venta saldada y un saldo positivo para una factura pendiente, además de reimpresión, persistencia tras reinicio y TKT-01…TKT-14. No declarar aceptado el ticket ni su impresión física todavía.


## 12. Captura del cuerpo PDF antes de navegar — 19 de diciembre de 2026

- En el diagnóstico Docker/Linux del run de plataforma [#1487](https://github.com/JavierGrecco/Rubrova/actions/runs/50510252832), la acción nativa entregó una URL temporal bajo `/file/temp/`, pero el inspector recibió `Response.body: Protocol error (Network.getResponseBody): No resource with given identifier found`. Playwright indicó que el cuerpo ya no estaba disponible para una respuesta cuya página había navegado.
- El problema estaba en el inspector: esperaba el evento de contexto y sólo después llamaba a `response.body()`. No es evidencia de un error en el PDF Jasper ni en la persistencia de la auditoría de impresión.
- Commit `ab16104`: el listener del contexto captura estado y bytes dentro del callback `response`, espera `response.finished()` y retira el listener en `finally`. Así no se depende de leer el cuerpo después de que `PRINT` abra/navegue otra pestaña.
- Commit `4de2d39`: regresión estática para exigir captura del cuerpo dentro del evento, el límite de espera, la eliminación del listener y la firma PDF. La validación runtime de ORIGINAL y REPRINT permanece pendiente hasta que el smoke del nuevo HEAD emita ambos marcadores `PDF_DELIVERED=true`.
- El smoke nativo [#50513203127](https://github.com/JavierGrecco/Rubrova/actions/runs/50513203127) ejecutó la compilación y llegó a la impresión original. La respuesta expuso una URL PDF, pero el callback no almacenó body; el inspector terminó con KeyError: 'body'. El diagnóstico Docker/Linux mostró el mismo límite y, por su política no bloqueante, el job pudo quedar verde a pesar de que el escenario funcional interno falló.
- La revisión siguiente no debe confundir URL generada con entrega validada: sólo se acepta el PDF después de comprobar HTTP 200, bytes no vacíos y firma %PDF-. La reimpresión ORIGINAL/COPIA continúa pendiente de runtime.


## 13. Recuperación autenticada del cuerpo PDF — 20 de diciembre de 2026

- El run #50513203127 compiló lsFusion/GWT/MyCompany correctamente y ejecutó el smoke nativo Linux. La venta, el snapshot y la acción Jasper PRINT llegaron a generar una URL temporal; la falla fue del inspector (KeyError: 'body'), porque el callback había registrado URL/HTTP pero no bytes.
- El callback anterior llamaba a response.finished() antes de intentar response.body(). Si ese paso devolvía un error o el navegador invalidaba el identificador de red durante la navegación, la excepción no quedaba siempre normalizada como body_error. El flujo acababa indexando una clave inexistente.
- Commit 2e67d07: se elimina la espera explícita a response.finished(), se intenta capturar el cuerpo directamente en el evento y se captura cualquier excepción para conservar evidencia sin interrumpir el callback.
- Si Chromium no permite recuperar esos bytes, el inspector repite el GET de la URL temporal mediante context.request, cliente API autenticado que comparte las cookies del mismo BrowserContext. La respuesta alternativa también debe ser HTTP 200 y comenzar con %PDF-; si ninguna vía entrega bytes, el error ahora incluye ambos diagnósticos y nunca se convierte en un KeyError.
- Commit 31e65f5: la regresión estática verifica el orden del listener, el intento de lectura temprana, la captura general de errores y la recuperación por context.request.
- Estado de aceptación: fuente y pruebas estáticas actualizadas; la compilación y smoke del nuevo HEAD todavía deben confirmar ORIGINAL y REPRINT con PDF válido. La aceptación de impresora física sigue siendo una prueba separada.

## ORIGINAL y COPIA aceptados en runtime Linux — workflow #50782639107, 21 de diciembre de 2026

El smoke [#50782639107](https://github.com/JavierGrecco/Rubrova/actions/runs/50782639107), SHA `97276545f261addb8bde3cbcce111b530959bce3`, completó impresión y reimpresión desde la UI autenticada del POS:

- **ORIGINAL:** el PDF se recuperó por `context.request` autenticado; HTTP 200, 40.025 bytes y firma `%PDF-`.
- **REIMPRESIÓN:** HTTP 200, 39.896 bytes y firma PDF válida.
- La segunda salida se marcó `COPIA`; quedó registro de auditoría de impresión.
- La conciliación posterior mantuvo una venta, un pago y un movimiento de stock; la reimpresión no agregó pagos, ventas ni movimientos de inventario.
- La prueba continuó después de ambos PDF y completó devolución, caja y reinicio.

**Estado:** generación, recuperación de bytes, reimpresión COPIA, auditoría y ausencia de efecto contable aceptados en runtime Linux nativo. El mecanismo alternativo es un GET a la URL temporal del documento usando las cookies del mismo BrowserContext cuando Chromium no conserva el cuerpo de la respuesta PRINT.

**Pendiente separado:** impresora térmica física de 80 mm (ancho útil, escala, márgenes, corte, avance, caracteres, desconexión/reintento y configuración por caja). El PDF validado no acredita todavía papel impreso ni autoimpresión de todos los perfiles.
