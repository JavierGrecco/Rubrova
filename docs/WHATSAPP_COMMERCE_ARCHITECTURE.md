# Arquitectura propuesta — comercio conversacional por WhatsApp

**Estado: investigación y diseño. No implementado.**  
**Bloqueo:** la auditoría de capacidades MyCompany 6.2 + lsFusion 6.2 de issue [#18](https://github.com/JavierGrecco/Rubrova/issues/18), especialmente su gate 9.7, debe cerrarse antes de habilitar una integración productiva. El problema de ciclo Bill/cancelación/reemisión de [#20](https://github.com/JavierGrecco/Rubrova/issues/20) sigue separado y abierto.

## 1. Decisión de arquitectura

**Prioridad obligatoria: cero costos incrementales.** No contratar BSP/proveedor, CRM, bandeja alojada, motor de chatbot, modelo de IA por consumo, hosting nuevo ni suscripción. La automatización sólo se habilita cuando el costo medido y los límites técnicos permitan mantener el gasto de Meta en cero.

Hay dos modalidades compatibles con esa regla:

1. **WhatsApp Business App gratuito como base:** usar el catálogo y las funciones manuales de la aplicación, con respuestas rápidas, etiquetas y atención por operador. No necesita API, proveedor ni tarifa por mensaje. La contrapartida es explícita: no ofrece a Rubrova un webhook programático para leer/escribir conversaciones, ni un bot totalmente automático ni sincronización automática con el ERP. Es el modo de respaldo y el primero que puede utilizarse.
2. **Automatización acotada mediante Cloud API directa, sólo si se cumplen todas las condiciones de costo cero:** cuenta del propio comercio, sin BSP ni proveedor con cargo; conversación iniciada por el cliente; respuestas clasificadas como servicio dentro de la ventana de atención; como máximo los primeros 1.000 mensajes de servicio entregados por número empresarial y mes calendario, que Meta publica como gratuitos desde el 1/10/2026; contador propio y corte preventivo antes de superar el cupo. No enviar plantillas de Marketing, Utility ni Authentication, ni utilizar Meta Business Agent: tienen tarifas propias. La API directa no tiene un cargo adicional de acceso, pero los mensajes por encima del cupo sí se cobran. Si no puede garantizarse el corte, el modo automático se deshabilita y queda la atención manual.

La Cloud API directa sólo puede usarse si ya existe infraestructura pública segura para recibir webhooks sin contratar ni ampliar servicios pagos. No asumir que un servidor local detrás de una red doméstica es accesible desde Meta. La coexistencia con WhatsApp Business App se habilita únicamente si Meta la ofrece para la cuenta/número sin contratar un proveedor; si no, no cambiar ni migrar el número comercial para forzar la integración.

La conversación puede interpretar intenciones con reglas y búsqueda determinística local. No usar modelos externos facturados por tokens ni funciones de Meta Business Agent. Cualquier alternativa que no pueda garantizar costo total cero queda fuera del alcance.

El adaptador propio, cuando pase las condiciones anteriores, sólo administra transporte, estado conversacional e integración. No es un segundo ERP ni una autoridad comercial.

MyCompany/Rubrova sigue siendo la fuente de verdad para:

- Item/Product/ItemVariant, códigos, unidad, pack, categoría e identidad.
- Precio, descuentos, moneda, impuestos y condiciones comerciales.
- Existencia física, reservas, entradas esperadas y disponibilidad por ubicación.
- Partner/Lead, pedido, despacho, pago, factura, devolución, caja y conciliación.

No crear tablas paralelas editables de productos, precios, stock, pedidos o pagos en el bot, CRM externo o bandeja. El estado de conversación y los identificadores externos sí necesitan persistencia propia, separados del libro comercial.

No usar automatización de WhatsApp Web/Baileys como transporte transaccional de un ERP. La cuenta, tokens, plantillas, números, webhooks y consentimiento deben gestionarse con Meta y canales oficiales.

## 2. Qué puede hacer el cliente

En el modo sin API, el comercio mantiene el catálogo manualmente en WhatsApp Business App y atiende mensajes de manera humana. Rubrova puede ofrecer un enlace `wa.me` con texto precargado y copiar una propuesta desde el POS; el operador abre WhatsApp en la aplicación/dispositivo vinculado. Esa modalidad no promete leer la conversación desde un panel de Rubrova ni sincronizar cambios automáticamente.

En el modo Cloud API de costo cero (sólo con el cupo protegido), el cliente inicia la conversación y puede recorrer catálogo/carrito compatibles con WhatsApp. El bot usa menús, botones y búsqueda local determinística; si el cliente pregunta algo que no puede resolver, deriva al operador. No hay mensajes salientes iniciados por la empresa ni plantillas pagas.

En ambos casos, el carrito significa **intención de compra**, no reserva, cotización aceptada, pedido confirmado ni pago. Los contenidos pueden quedar desactualizados entre la selección y el envío. Antes de ofrecer una propuesta definitiva, Rubrova debe volver a resolver cada línea por ID nativo, variante, unidad/pack, precio, impuesto y disponibilidad actual.

Mapeo obligatorio:

| Dato externo | Autoridad/identidad Rubrova | Regla |
|---|---|---|
| `product_retailer_id` | ID de Item o ItemVariant mediante mapeo explícito | No derivar del nombre ni de `reference` sin unicidad |
| Cantidad del carrito | UOM y ratio nativo del artículo/pack | Validar conversión y precisión |
| Precio mostrado | SalesPricelist / cálculo fiscal nativo | Revalidar antes de cotizar |
| Stock mostrado | Inventory + ResLedger | Nunca inferir disponible desde `onHand` |
| Teléfono | Identificador de contacto del canal | Normalizar y asociar Partner/Lead sin duplicar |

Si se utiliza Cloud API, el catálogo sincronizado hacia Meta es una **proyección de lectura**, no otra base maestra. Debe tener registro de última sincronización, fallos, artículos no publicados y correspondencia de IDs. Si la modalidad gratuita no permite mantener esa sincronización sin servicios pagos, utilizar el catálogo manual de Business App y no construir un sincronizador que implique un costo oculto.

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

1. **Entrada:** el cliente inicia el contacto mediante QR/enlace o escribe al número comercial. Aplicar opt-out y reglas de consentimiento.
2. **Descubrimiento:** usar catálogo manual de Business App o catálogo nativo de WhatsApp sólo si está disponible sin costo. Preguntar categoría, uso, marca, tamaño y cantidad con reglas locales.
3. **Selección:** aceptar texto, botones y carrito sólo en el modo API con cupo gratuito protegido. No añadir audio, imagen ni un modelo pago como dependencia.
4. **Validación:** consultar Item/Variant, UOM/pack, tipo de precio, impuestos y disponibilidad de la ubicación. Si no hay endpoint seguro ya validado, el operador confirma manualmente.
5. **Propuesta:** generar una propuesta desde datos nativos, sin reservar stock ni prometer vigencia indefinida.
6. **Transferencia:** pasar al operador ante ambigüedad, falta de stock, discrepancia, reclamo, pago, devolución, excepción o cuando el cupo gratuito se agote.
7. **Pedido:** sólo en una fase posterior, crear pedido borrador nativo después de una aceptación explícita y pruebas de idempotencia.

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
- Respetar ventana de servicio, categorías/plantillas, opt-in/opt-out, bloqueos, límites y política anti-spam.
- **Corte de gasto obligatorio:** mantener contador mensual por número empresarial y sólo habilitar respuestas de servicio gratuitas. Ante 900 mensajes de servicio entregados, pasar a modo de aviso/atención manual; bloquear nuevos envíos de Cloud API antes del mensaje 1.001. El cupo y período deben recalibrarse cuando Meta cambie su política. No enviar plantillas Marketing, Utility o Authentication ni activar Meta Business Agent.
- La restricción de costo se aplica también a hosting, base de datos, almacenamiento, monitoreo, modelos, proveedores y soporte. Reutilizar infraestructura ya existente; si exige contratar recursos, la integración se pausa.
- Minimizar datos personales y contenido retenido; controles de acceso por sucursal/rol, auditoría y borrado/retención definidos. La interpretación se realiza con reglas locales; no enviar conversaciones a un modelo externo facturado.
- No almacenar credenciales/tokens en mensajes, logs, capturas ni fixtures. El ambiente de prueba usa números, catálogo y clientes sintéticos.

### Coexistencia con WhatsApp Business App

Meta documenta un enrolamiento Embedded Signup para algunos números que ya usan WhatsApp Business App y la posibilidad de mantener parte del uso desde la aplicación junto a Cloud API. No debe asumirse que toda cuenta/número es elegible ni que todas las funciones se sincronizan. Requiere elegibilidad del proveedor y condiciones de Meta; hay limitaciones documentadas para grupos, difusiones, llamadas, view-once, mensajes temporales y otras capacidades. Confirmar habilitación y limitaciones en una cuenta de prueba antes de decidir el alta del número comercial.

### Costos

**Política de costo cero (vigente para el alcance inicial):** la aplicación WhatsApp Business es gratuita; la plataforma Cloud API tiene mensajes facturables. Desde el 1/10/2026, Meta publica los primeros 1.000 mensajes de servicio gratuitos por número empresarial y mes; el mensaje de servicio 1.001 tiene cargo. Marketing, Utility y Authentication tienen precio por mensaje entregado desde el inicio; Meta Business Agent se cobra por tokens. La tarifa publicada para Argentina a partir del 1/10/2026 es USD 0,026 por mensaje Service/Utility/Authentication y USD 0,0618 por Marketing, antes de impuestos. No se presupuestará ni enviará ninguno de esos mensajes facturables.

Para sostener costo cero, el sistema contará los mensajes de servicio y detendrá envíos programáticos antes del límite; la contingencia será atención manual en Business App o pausa, nunca continuar y generar un cargo. No usar BSP, suscripción, bandeja SaaS, modelo por tokens ni hosting nuevo. Si Meta modifica el cupo o la tarifa, el adaptador se mantiene deshabilitado hasta revisar la política.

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

Preferencia de costo cero: no incorporar Chatwoot ni otro CRM/bandeja externa en producción inicial, aunque el núcleo de un proyecto tenga licencia libre; sigue teniendo costo de hosting, operación y recursos. Los repositorios de la tabla quedan como referencias de diseño. La bandeja inicial será la atención manual gratuita de Business App; un panel nativo de Rubrova podrá mostrar estado comercial, pero no fingirá que recibe mensajes que WhatsApp no expone sin API.

## 8. Secuencia y criterios de salida

| Fase | Alcance | Criterio de aceptación |
|---|---|---|
| 0. Auditoría | Cerrar issue #18 y mapa de composición/autoridad. Resolver bloqueos de estabilidad relacionados. | Gate 9.7 aceptado con evidencia; no sólo documentación o tests estáticos. |
| 1. Contratos read-only | Probar Item, variantes, precio, impuestos, UOM y disponibilidad nativa. | Contratos autenticados, filtrados por empresa/sucursal, con tests de permisos, errores y concurrencia. |
| 2. WhatsApp gratuito | Business App manual y catálogo gratuito; opcionalmente Cloud API directa sólo con customer-initiated service replies y hard cap bajo 1.000/mes. | Cero gasto real de Meta/proveedor/hosting/modelo; si no se puede garantizar, seguir sólo con App manual. |
| 3. Propuestas | Validar precio/stock en tiempo real y emitir cotización no vinculante con vigencia. | El cliente ve disponibilidad condicional; operador puede corregir/aprobar. |
| 4. Pedido borrador | Crear Order nativo tras aceptación explícita por adaptador autenticado. | Idempotencia, transacción, estado/ID y recuperación tras reinicio verificados. Confirmación, reserva, pago y factura siguen procesos nativos. |
| 5. Escala | Más sucursales y funciones locales; plantillas/marketing sólo si el dueño cambia expresamente el requisito de costo cero. | Sin costos recurrentes no aprobados; toda nueva capacidad vuelve a pasar por el control de costos. |

## 9. Pruebas mínimas antes de producción

- Catálogo: artículo activo/archivado, mismo nombre/referencia repetida, variantes, código de barras, pack/UOM, imagen y sincronización/retiro.
- Precio: varios tipos/listas, fecha/zona horaria, moneda, impuesto incluido/separado, descuento, cambio entre consulta y aceptación.
- Stock: onHand positivo con reserva igual/mayor, expected con/sin `skipAvailable`, multiubicación, transferencia, venta concurrente, cancelación, inventario negativo y consulta fuera de servicio.
- Conversación: evento duplicado/fuera de orden, webhook reintentado, mensaje fuera de ventana, plantilla no aprobada, usuario bloqueado/opt-out, pérdida de respuesta y takeover humano.
- Pedido: mismo evento repetido, dos eventos concurrentes, número colisionado, Item inactivo, cliente inexistente, línea inválida, fallo parcial, rollback y consulta posterior del documento.
- Seguridad: firma inválida, secreto rotado, permisos entre sucursales, PII en logs, retención/borrado, caída del proveedor y recuperación.

## 10. Mercado Libre: integración y ventas con costo cero

La API de desarrolladores de Mercado Libre se documenta como gratuita para integrar una cuenta y gestionar su propio contenido. No contratar gestores de publicaciones, integradores SaaS ni aplicaciones del App Store con suscripción. Las condiciones oficiales permiten limitar llamadas y reservan a Mercado Libre la facultad de cobrar o suspender accesos que excedan los límites asignados; implementar rate limiting y respetar cuotas. No usar scraping ni automatización del sitio.

La API gratuita **no elimina los cargos por vender**. La documentación oficial para vendedores indica que publicar es gratuito y que se paga un cargo por la venta realizada. El calculador `/sites/MLA/listing_prices` informa `listing_fee_amount`, `sale_fee_amount`, `fixed_fee`, `percentage_fee`, costos de financiación y otros detalles según precio, categoría, publicación y logística. Para Argentina deben incluirse los parámetros logísticos requeridos (por ejemplo, `logistic_type`, `shipping_mode` y `billable_weight`) para evitar una cotización incorrecta.

El tipo de publicación `free` existe, con exposición más baja que las opciones comerciales. Sólo se puede elegir cuando la cuenta, categoría y producto lo permitan y el calculador vigente devuelva **cero en todos los cargos aplicables**. No inferirlo por el nombre `free`, por una respuesta histórica o por el ejemplo de otra categoría. Antes de publicar y antes de cada cambio de precio/logística, Rubrova debe consultar y registrar el costo real. Si el cálculo arroja un monto distinto de cero o exige una modalidad de envío que genere costo al vendedor, no publicar en Mercado Libre bajo la política de costo cero.

No asumir que una venta por Mercado Libre puede ser universalmente gratuita: las publicaciones Clásica/Premium y otros servicios generan cargos y/o costos logísticos. El modo sin costo es condicional a la elegibilidad de la publicación gratuita y a que el costo real total para el vendedor sea cero. Si no se cumple, utilizar canales directos sin comisión de marketplace en lugar de ocultar o trasladar un costo al precio.

### Reglas del conector sin suscripciones

- Acceso directo del vendedor a su propia API, sin proveedor intermediario.
- Sincronizar catálogo/precio/stock sólo cuando la llamada y la infraestructura estén dentro de límites gratuitos y existentes.
- Calcular costo por item/categoría/logística y bloquear la creación o actualización cuando haya cargos.
- No prometer envío gratuito al comprador si el costo lo absorbe el vendedor.
- No scrape, no reutilizar datos de otros vendedores y no distribuir contenido de Mercado Libre fuera de los usos permitidos por sus términos.
- La API y el calculador son lectura/administración de plataforma; la comisión de venta y la logística siguen siendo costos independientes.

Fuentes oficiales:
- [API de Mercado Libre — quiénes somos y gratuidad de la API](https://developers.mercadolibre.com.ar/es_ar/como-empezar/quienes-somos).
- [Términos y condiciones del programa de desarrolladores](https://developers.mercadolibre.com.ar/es_ar/es-ar-terminos-y-condiciones).
- [Costo por vender y calculador de listing prices](https://developers.mercadolibre.com.ar/es_ar/comision-por-vender).
- [Publicar por primera vez: publicación gratuita y cargo por venta](https://vendedores.mercadolibre.com.ar/nota/como-publicar-en-mercado-libre-por-primera-vez).
- [Tipos de publicación](https://developers.mercadolibre.com.ar/es_ar/envios-fulfillment/tipos-de-publicacion-y-actualizaciones-de-articulos).

## 11. Fuentes oficiales de WhatsApp para mantener vigentes

- [WhatsApp Business App y Platform — FAQ oficial y tarifas](https://whatsappbusiness.com/resources/faq/).
- [WhatsApp Business App — información oficial de catálogo](https://faq.whatsapp.com/es/26000275/).
- [WhatsApp Business Platform — Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/cloud-api/).
- [WhatsApp Business App Coexistence / Embedded Signup](https://developers.facebook.com/documentation/business-messaging/whatsapp/embedded-signup/onboarding-business-app-users/).
- [WhatsApp Business Platform — Pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/).
- [WhatsApp Business Platform — Webhooks](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/).
- [WhatsApp Business Platform — Product messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/product-messages/).

Volver a verificar elegibilidad, restricciones, nombres de campos, límites y tarifas antes de cada lanzamiento. Las páginas de Meta y Mercado Libre pueden cambiar sin que cambie el código versionado en Rubrova.

**Criterio de aceptación económica:** el modo de producción inicial debe demostrar costo incremental de plataforma = 0, costo de proveedor = 0, costo de IA = 0 y costo de hosting nuevo = 0. El incumplimiento de cualquiera de esas condiciones bloquea el canal automatizado; no se permite pasar un gasto inadvertido al comercio.
