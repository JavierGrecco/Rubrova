# Arquitectura propuesta — comercio conversacional por WhatsApp

**Estado: investigación y diseño. No implementado.**  
**Bloqueo:** la auditoría de capacidades MyCompany 6.2 + lsFusion 6.2 de issue [#18](https://github.com/JavierGrecco/Rubrova/issues/18), especialmente su gate 9.7, debe cerrarse antes de habilitar una integración productiva. El problema de ciclo Bill/cancelación/reemisión de [#20](https://github.com/JavierGrecco/Rubrova/issues/20) sigue separado y abierto.

## 1. Decisión de arquitectura

Usar **Meta WhatsApp Cloud API oficial** como transporte y un adaptador propio de Rubrova para webhooks, catálogo, mensajes y operaciones. La conversación puede interpretar intenciones y acompañar una compra, pero no es un segundo ERP ni una autoridad comercial.

MyCompany/Rubrova sigue siendo la fuente de verdad para:

- Item/Product/ItemVariant, códigos, unidad, pack, categoría e identidad.
- Precio, descuentos, moneda, impuestos y condiciones comerciales.
- Existencia física, reservas, entradas esperadas y disponibilidad por ubicación.
- Partner/Lead, pedido, despacho, pago, factura, devolución, caja y conciliación.

No crear tablas paralelas editables de productos, precios, stock, pedidos o pagos en el bot, CRM externo o bandeja. El estado de conversación y los identificadores externos sí necesitan persistencia propia, separados del libro comercial.

No usar automatización de WhatsApp Web/Baileys como transporte transaccional de un ERP. La cuenta, tokens, plantillas, números, webhooks y consentimiento deben gestionarse con Meta y canales oficiales.

## 2. Qué puede hacer el cliente

La experiencia puede empezar con mensajes de producto y catálogo de WhatsApp, enlazados al catálogo de la cuenta comercial. El cliente podrá recorrer artículos, abrir fichas, seleccionar cantidades y enviar un carrito.

Ese carrito significa **intención de compra**, no reserva, cotización aceptada, pedido confirmado ni pago. Los contenidos pueden quedar desactualizados entre la selección y el envío. Antes de ofrecer una propuesta definitiva, Rubrova debe volver a resolver cada línea por ID nativo, variante, unidad/pack, precio, impuesto y disponibilidad actual.

Mapeo obligatorio:

| Dato externo | Autoridad/identidad Rubrova | Regla |
|---|---|---|
| `product_retailer_id` | ID de Item o ItemVariant mediante mapeo explícito | No derivar del nombre ni de `reference` sin unicidad |
| Cantidad del carrito | UOM y ratio nativo del artículo/pack | Validar conversión y precisión |
| Precio mostrado | SalesPricelist / cálculo fiscal nativo | Revalidar antes de cotizar |
| Stock mostrado | Inventory + ResLedger | Nunca inferir disponible desde `onHand` |
| Teléfono | Identificador de contacto del canal | Normalizar y asociar Partner/Lead sin duplicar |

El catálogo sincronizado hacia Meta es una **proyección de lectura**, no otra base maestra. Debe tener registro de última sincronización, fallos, artículos no publicados y correspondencia de IDs. La publicación de precio/stock debe respetar las restricciones de producto, canal, sucursal y privacidad.

## 3. Capacidades nativas de MyCompany identificadas

La revisión estática de la composición activa localizó estos puntos:

| Capacidad | Fuente nativa | Hallazgo y límite |
|---|---|---|
| Catálogo | [ItemAPI.lsf](../vendor/mycompany/src/main/lsfusion/masterdata/items/ItemAPI.lsf) · `MasterData.getItems(category, extended)` | Item activo, ID, nombre, clase, referencia, barcode, categoría, UOM y país; imagen/description opcional. No hay precio ni stock. |
| Existencia física | [InvLedgerAPI.lsf](../vendor/mycompany/src/main/lsfusion/inventory/ledgers/inv/InvLedgerAPI.lsf) · `Inventory.getInventory(category, location)` | Exporta `onHand` por artículo y ubicación; no exporta disponibilidad ni reservas. |
| Precio | [SalesPricelistAPI.lsf](../vendor/mycompany/src/main/lsfusion/sales/pricelists/SalesPricelistAPI.lsf) · `Sales.getPrices(type,time)` | Exporta ID de Item y precio para tipo/fecha; respuesta observada no contiene moneda ni detalle tributario. |
| Pedido | [SalesOrderAPI.lsf](../vendor/mycompany/src/main/lsfusion/sales/orders/SalesOrderAPI.lsf) · `Sales.newOrders(FILE json)` | Importa Order/OrderLine por JSON. Evita una cabecera existente con el mismo número, pero no se ha demostrado idempotencia de evento ni confirmación/stock/pago/facturación. |

Los módulos están presentes en la composición revisada de MyCompany. La lectura de archivos y la marca `@@api` no certifican autenticación, permisos, contrato HTTP, comportamiento runtime ni aceptación de negocio. No consumirlos desde producción hasta completar pruebas y registrar sus contratos.

### 3.1 Disponibilidad, no sólo stock físico

La existencia física (`onHand`) y la disponibilidad no son equivalentes. MyCompany separa InvLedger de ResLedger. El disponible se deriva nativamente de `onHand - planned`; `planned` incorpora reservas y esperados según `skipAvailable`, entre otras reglas.

La API actual de inventario devuelve `onHand` solamente. Antes de permitir “hay X unidades”, se requiere una API de sólo lectura que delegue en la propiedad nativa `available` / sus agregados, con ubicación, fecha y unidad. No duplicar la fórmula en un servicio externo ni restar sólo las reservas que el bot conozca.

### 3.2 Pedido borrador

El importador observado crea `Order` y `OrderLine`; recibe número, tipo, fecha/hora, empresa, cliente, nota e ítems con cantidad, precio, descuento y monto. Su comprobación por número no reemplaza una clave de idempotencia del mensaje.

La primera versión no debe invocar el importador de pedidos. La fase posterior podría usarlo solamente después de consentimiento y aceptación humana/cliente, con contrato autenticado, número controlado, clave externa persistente, deduplicación, validación de todos los IDs y prueba de transacción. El pedido debe quedar en el estado nativo acordado y visible para el operador. La confirmación, reserva, despacho, pago y factura siguen sus acciones nativas.

## 4. Flujo conversacional propuesto

1. **Entrada:** recibir mensaje, identificar número/canal, aplicar opt-out, resolver contacto y crear/continuar conversación.
2. **Descubrimiento:** mostrar catálogo o preguntar categoría, uso, marca, tamaño, presupuesto y cantidad. No inventar artículos ni resolver ambigüedades a ciegas.
3. **Selección:** aceptar texto, botones, producto/carro nativo y, más adelante, audio/imagen con confirmación de lo interpretado.
4. **Validación:** volver a consultar Item/Variant, UOM/pack, tipo de precio, impuestos y disponibilidad de la sucursal/ubicación elegida. Mostrar timestamp o aclarar que requiere confirmación.
5. **Propuesta:** devolver líneas, cantidades, precio, total, vigencia y modalidad de retiro/entrega. No reservar ni afirmar que el precio seguirá vigente fuera de la vigencia.
6. **Transferencia:** derivar al operador ante ambigüedad, falta de stock, discrepancia, reclamo, pago, devolución, excepciones, baja confianza o pedido de una persona.
7. **Pedido:** sólo en una fase posterior, crear pedido borrador nativo por el adaptador tras aprobación explícita y prueba de idempotencia. Confirmar su número/estado leyendo nuevamente MyCompany.

Nunca enviar a la vez desde el bot y un operador. Un traspaso debe pausar el bot; reactivarlo exige acción explícita y registro.

## 5. Interfaz del comercio

La pantalla del retail debe poder abrir una bandeja lateral o una vista dividida, minimizable sin interrumpir el POS:

- **Columna izquierda:** conversaciones nuevas, asignadas, pendientes, no leídas, prioridad, sucursal y canal.
- **Panel central:** historial entrante/saliente, estado de entrega, plantillas, respuestas rápidas, catálogo/productos compartidos y compositor.
- **Panel de contexto:** Partner/Lead encontrado, sucursal, artículos consultados, propuesta, estado de consentimiento, pedidos nativos relacionados y acciones pendientes.
- **Controles visibles:** `Asistente activo`, `Tomar conversación`, `Pausar asistente`, `Derivar`, `Cerrar`. La toma humana pausa cualquier envío automatizado y evita mensajes simultáneos.
- **Auditoría:** autor (bot/usuario/operador), evento externo, mensaje, plantilla, entrega/error, cambios de estado, idempotency key, herramienta consultada y resultado.

No incrustar un clon de Chatwoot/CRM con segundo catálogo dentro de Retail. Primero evaluar integración con una bandeja externa de atención humana frente a un panel propio. El POS local debe funcionar aunque Meta, IA o la bandeja no estén disponibles.

## 6. Transporte, seguridad y resiliencia

- Verificar desafío de suscripción y firma de webhook según la especificación vigente de Meta (por ejemplo, `X-Hub-Signature-256` sobre el cuerpo íntegro); secreto y token fuera de Git, rotables.
- Aceptar rápidamente el webhook sólo después de persistir de forma duradera el evento o su referencia en una cola segura. Procesar de forma asíncrona.
- Dedupe por `wamid` y por ID de evento/operación; preservar orden por conversación cuando sea posible. Reintentos idempotentes y DLQ/conciliación para fallos permanentes.
- Toda escritura externa/interna requiere idempotency key, correlación, timeout, deadline, circuit breaker y estado incierto/pendiente. Nunca reenviar a ciegas ante timeout.
- Respetar ventana de servicio, categorías/plantillas, opt-in/opt-out, bloqueos, límites y política anti-spam. Los mensajes de marketing requieren consentimiento y control más estricto.
- Minimizar datos personales y contenido retenido; controles de acceso por sucursal/rol, auditoría y borrado/retención definidos. No enviar información sensible a un modelo externo sin contrato, base legal y configuración aprobada.
- Costos de Meta dependen del país, categoría, fecha y mensajes entregados; la tarjeta de tarifas puede cambiar. No fijar tarifas históricas en código. Registrar consumo y costo con la tarifa vigente y evaluar costo por conversación/pedido.
- No almacenar credenciales/tokens en mensajes, logs, capturas ni fixtures. El ambiente de prueba debe usar números, catálogo y clientes sintéticos.

### Coexistencia con WhatsApp Business App

Meta documenta un enrolamiento Embedded Signup para algunos números que ya usan WhatsApp Business App y la posibilidad de mantener parte del uso desde la aplicación junto a Cloud API. No debe asumirse que toda cuenta/número es elegible ni que todas las funciones se sincronizan. Requiere elegibilidad del proveedor y condiciones de Meta; hay limitaciones documentadas para grupos, difusiones, llamadas, view-once, mensajes temporales y otras capacidades. Confirmar habilitación y limitaciones en una cuenta de prueba antes de decidir el alta del número comercial.

### Costos

Meta actualiza las tarifas periódicamente y factura por categorías/mensajes entregados según país del destinatario. La gratuidad de mensajes de servicio tiene un cupo y no convierte mensajes Utility/Marketing en gratuitos. Mantener tabla de tarifas versionada por país/moneda/fecha y conciliación mensual; no usar un único USD fijo como supuesto financiero. Añadir costos propios de alojamiento, proveedor y modelo cuando correspondan.

## 7. Proyectos y licencias revisados

La investigación de repositorios es una evaluación preliminar; no equivale a auditoría de dependencias, seguridad, actividad operativa ni SLA.

| Proyecto | Licencia/alcance observado | Uso recomendado |
|---|---|---|
| [Chatwoot](https://github.com/chatwoot/chatwoot) | Núcleo MIT; `enterprise/` tiene licencia separada. Incluye bandeja y canal Cloud API. | Candidato para piloto de atención humana separado; verificar qué capacidades están fuera de MIT y condiciones de despliegue. No incorporar Enterprise por inferencia. |
| [Almanac CRM](https://github.com/trulytuhin/almanac-crm) | MIT; muestra patrones de webhook, conversaciones y automatizaciones. Su documentación consultada no refleja toda la situación vigente de Meta. | Referencia de diseño; no elegido como dependencia productiva. |
| [WhatsApp PyME Bot](https://github.com/eslay07/whatsapp-pyme-bot) | MIT; catálogo y conversación, pero crea pedidos/pagos en su propia base. | Estudiar clasificación y conversación; no copiar su autoridad comercial ni su flujo de pago. |
| [SokoPilot](https://github.com/goweki/soko-pilot) | No se encontró archivo `LICENSE` en la raíz consultada. | Sólo lectura de ideas; no copiar código hasta aclarar derechos. |
| [Evolution API](https://github.com/evolution-foundation/evolution-api) | Apache 2.0 con condiciones adicionales publicadas por el proyecto; integra opciones basadas en WhatsApp Web/Baileys. | No seleccionar como transporte transaccional principal. Revisar aviso/licencia comercial si se evalúa para otro uso. |
| [Typebot](https://github.com/baptisteArno/typebot.io) | FSL-1.1-Apache-2.0, con restricción de Competing Use. | No usar como base de un producto competidor/comercial sin análisis legal específico. |

Preferencia: reutilizar protocolos/APIs oficiales y patrones, no incorporar un monolito ajeno antes de cerrar el dominio nativo. Chatwoot es el candidato de bandeja externa si el piloto necesita atención humana sin esperar una UI propia.

## 8. Secuencia y criterios de salida

| Fase | Alcance | Criterio de aceptación |
|---|---|---|
| 0. Auditoría | Cerrar issue #18 y mapa de composición/autoridad. Resolver bloqueos de estabilidad relacionados. | Gate 9.7 aceptado con evidencia; no sólo documentación o tests estáticos. |
| 1. Contratos read-only | Probar Item, variantes, precio, impuestos, UOM y disponibilidad nativa. | Contratos autenticados, filtrados por empresa/sucursal, con tests de permisos, errores y concurrencia. |
| 2. WhatsApp de consulta | Cloud API, opt-in, webhook duradero, catálogo nativo, mensajes y bandeja externa/panel de sólo lectura. | Sin escrituras comerciales ni dobles mensajes; dedupe, takeover, opt-out y conciliación verificados. |
| 3. Propuestas | Validar precio/stock en tiempo real y emitir cotización no vinculante con vigencia. | El cliente ve disponibilidad condicional; operador puede corregir/aprobar. |
| 4. Pedido borrador | Crear Order nativo tras aceptación explícita por adaptador autenticado. | Idempotencia, transacción, estado/ID y recuperación tras reinicio verificados. Confirmación, reserva, pago y factura siguen procesos nativos. |
| 5. Escala | Varias sucursales, plantillas, analítica, costos, audio/imagen y automatización avanzada. | Medir conversión, tiempo de atención, costo por pedido, error, derivación y opt-out. |

## 9. Pruebas mínimas antes de producción

- Catálogo: artículo activo/archivado, mismo nombre/referencia repetida, variantes, código de barras, pack/UOM, imagen y sincronización/retiro.
- Precio: varios tipos/listas, fecha/zona horaria, moneda, impuesto incluido/separado, descuento, cambio entre consulta y aceptación.
- Stock: onHand positivo con reserva igual/mayor, expected con/sin `skipAvailable`, multiubicación, transferencia, venta concurrente, cancelación, inventario negativo y consulta fuera de servicio.
- Conversación: evento duplicado/fuera de orden, webhook reintentado, mensaje fuera de ventana, plantilla no aprobada, usuario bloqueado/opt-out, pérdida de respuesta y takeover humano.
- Pedido: mismo evento repetido, dos eventos concurrentes, número colisionado, Item inactivo, cliente inexistente, línea inválida, fallo parcial, rollback y consulta posterior del documento.
- Seguridad: firma inválida, secreto rotado, permisos entre sucursales, PII en logs, retención/borrado, caída del proveedor y recuperación.

## 10. Fuentes oficiales para mantener vigentes

- [WhatsApp Business Platform — Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/cloud-api/).
- [WhatsApp Business App Coexistence / Embedded Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users/).
- [WhatsApp Business Platform — Pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/).
- [WhatsApp Business Platform — Webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/).
- [WhatsApp Business Platform — Product messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/product-messages/).

Volver a verificar elegibilidad, restricciones, nombres de campos, límites y tarifas antes de cada lanzamiento. Las páginas de Meta pueden cambiar sin que cambie el código versionado en Rubrova.
