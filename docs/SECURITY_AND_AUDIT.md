# Seguridad, permisos y auditoría

> **Estado de implementación:** este documento define requisitos y controles objetivo; no es una declaración de que todos estén implementados. Para distinguir las capacidades verificadas en CI de las diseñadas o pendientes, consultar [Postura de seguridad y confianza operacional](SECURITY_POSTURE.md). La vista previa actual es de desarrollo y no está aprobada para datos reales ni exposición a redes.

## Objetivo

Proteger dinero, inventario, datos personales, información fiscal y continuidad. El sistema debe permitir saber qué ocurrió, quién intervino y qué autorización existió.

## Identidad individual

- Cada persona opera con su propio usuario.
- Se permite PIN rápido después de identificar al usuario, sin reemplazar autenticación apropiada.
- No se comparten credenciales de caja.
- Sesiones bloqueadas por inactividad según riesgo.
- Autenticación reforzada para propietarios y administradores.
- Recuperación de cuenta controlada y auditada.

## Roles y permisos

Roles iniciales: propietario, administrador, encargado, cajero, vendedor, depósito/compras, preparación/cocina, contador y auditor.

Los roles son configurables. El permiso se evalúa por acción, negocio, sucursal, caja, importe y contexto.

Acciones sensibles:
- Cambiar precios.
- Aplicar descuentos fuera de límite.
- Anular ventas.
- Devolver dinero.
- Reabrir turnos.
- Ajustar stock.
- Dar de baja productos.
- Registrar retiros y gastos.
- Crear salidas internas.
- Exportar datos.
- Ver información financiera o fiscal.
- Consultar auditorías.

La aprobación es obligatoria para anulaciones de ventas confirmadas, devoluciones, cortesías manuales y ajustes por diferencias de stock: debe autorizarla un gerente o superior. Los límites de otras acciones sensibles se configuran por comercio. La regla debe cumplirse en servidor y respetar separación de funciones.

## Registro de auditoría

Registrar:
- Inicio/cierre de sesión e intentos fallidos.
- Cambios de roles y permisos.
- Descuentos manuales y excepciones.
- Anulaciones, devoluciones y reembolsos.
- Ajustes y salidas de inventario.
- Modificaciones de precio y costo.
- Cierres, diferencias y reaperturas de caja.
- Cambios de configuración e integración.
- Exportaciones y consultas sensibles.

Cada evento incluye id, fecha, actor, negocio, sucursal, dispositivo, turno, acción, entidad afectada, valores relevantes, motivo, autorización y resultado.

Los logs no almacenan contraseñas, tokens, PAN completo, CVV, PIN, track ni datos personales innecesarios.
- Los datos de pagador recibidos para conciliación permanecen separados del CustomerAccount y no se exponen a CRM, RFM ni campañas.
- Marca y últimos cuatro dígitos de tarjeta son referencias de conciliación, no identidad.
- CBU/CVU/alias, tokens e IDs de instrumentos no se utilizan como claves universales de persona.

## Protección de registros

- Eventos append-only desde la aplicación.
- Sin edición o borrado de auditoría desde la interfaz.
- Controles de integridad y detección de alteración.
- Acceso restringido y registrado.
- Retención definida por tipo de dato y obligación legal.
- Backups separados y restauración probada.
- Protección contra inyección de logs.
- Exportaciones con alcance, fecha y responsable.

La inmutabilidad lógica no sustituye backups ni controles de acceso.

## Cajas, turnos y arqueos

Asignar operador, caja, sucursal y período. Registrar fondo inicial, medios de pago, entradas, retiros, gastos y reembolsos. Permitir arqueo ciego, diferencia explicada y autorización para reapertura o ajuste.

Los indicadores de desempeño deben contextualizar volumen, horas, función y permisos. Una mayor cantidad de anulaciones no prueba por sí sola una conducta incorrecta.

## Anulaciones y devoluciones

La operación original se conserva. Se genera un movimiento compensatorio relacionado. Se actualizan stock, pagos, cuentas y documentación fiscal según reglas. Una devolución no implica necesariamente que el artículo vuelva a stock vendible. El reembolso es un movimiento separado y debe prevenirse la duplicación.

## Movimientos internos no comerciales

Clasificaciones:
- Consumo propio o de personal.
- Muestra o degustación.
- Compensación autorizada a cliente.
- Promoción sin cargo.
- Donación.
- Uso interno o producción.
- Rotura, pérdida o vencimiento.
- Devolución a proveedor.

Se excluyen de reportes de ventas y demanda cuando no representan venta. Sí aparecen en movimientos de stock, costo, control administrativo, auditoría y documentación fiscal que corresponda.

Puede existir un menú restringido a administración para mantener la caja simple. La restricción de visibilidad no elimina registros ni impide el acceso de auditoría autorizado. No se implementan ventas no declaradas ni mecanismos para ocultar ingresos u operaciones.

El tratamiento documental y fiscal de cada salida debe configurarse con asesoramiento contable y conforme a normativa vigente.

## Control de pérdidas y prevención de mermas en Retail

**Estado:** requisito funcional obligatorio y diseño documentado. No significa que las autorizaciones, alertas o arqueos de mercadería estén implementados o aceptados en runtime.

### Autorización obligatoria de operaciones sensibles

En el POS minorista, las siguientes operaciones requieren autorización de un usuario con rol **gerente o superior** (administrador o propietario), cualquiera sea el importe:

- **Anulación de una venta confirmada:** el cajero puede solicitarla y aportar el motivo; no puede ejecutar la anulación por sí solo.
- **Devolución:** la aprobación debe existir antes de confirmar la nota de crédito, el reintegro y cualquier efecto de inventario derivado. La aprobación cubre la venta original, artículos, cantidades, importes y medio de reintegro.
- **Cortesía o entrega sin cargo:** incluye regalar productos, bonificar una línea al 100 %, degustaciones, muestras y compensaciones a clientes. Debe quedar clasificada, justificada y aprobada; nunca debe convertirse en una venta normal con importe cero que oculte la salida física.
- **Ajuste de inventario por diferencia:** un conteo no modifica existencias. La diferencia sólo llega al ledger cuando un ajuste separado fue validado y aprobado.

El permiso debe verificarse en el servidor, dentro de la transacción que cambia el estado o genera los documentos/ledgers. Ocultar un botón o pedir una confirmación visual no constituye autorización. Un usuario de caja o depósito no puede elevar sus propios permisos. El rol de encargado/supervisor no alcanza por defecto; sólo puede actuar como gerente cuando exista una delegación explícita, vigente, acotada a negocio/sucursal y registrada.

### Flujo de aprobación y separación de funciones

1. El operador inicia una solicitud vinculada a una operación concreta y el sistema conserva su borrador, contexto y motivo.
2. El gerente se identifica con su propia cuenta; no se admiten usuarios genéricos ni un PIN de gerente compartido.
3. El servidor comprueba rol, negocio, sucursal, caja, turno, vigencia y alcance de la autorización.
4. La aprobación queda vinculada al contenido exacto: documento original, líneas, productos, cantidades, moneda, importe, medio de pago y motivo. Si alguno cambia, la autorización deja de ser válida.
5. La aprobación es de un solo uso, vence según una política configurable y se consume atómicamente junto con la operación. No puede reutilizarse para otra venta, otra devolución ni un importe distinto.
6. Se registran por separado solicitud, aprobación/rechazo y ejecución. El operador que solicita no puede aprobar su propia solicitud. Una excepción de emergencia del propietario, si alguna vez se habilita, debe ser una política explícita y auditable, desactivada por defecto.

Una aprobación no debe crear el documento dos veces ni dejar una autorización consumida cuando la operación fue cancelada antes de producir efecto. Los reintentos deben ser idempotentes. Si el servidor no puede verificar identidad, permisos o estado actual, la operación queda pendiente y no genera efectos de dinero ni stock.

### Registro obligatorio de cortesías y consumos

Cada salida sin venta debe tener una clasificación y un documento trazable, por ejemplo: cortesía a cliente, degustación/muestra, consumo de personal, uso interno, producción, donación, rotura, merma, vencimiento o devolución a proveedor. La clasificación define tratamiento de stock, costo e informes; no borra el movimiento. Una promoción automática previamente configurada se distingue de una cortesía manual, pero conserva su campaña/regla y líneas en la auditoría.

El registro conserva producto, unidad, cantidad, lote cuando aplique, costo utilizado, sucursal/ubicación, operador, aprobador, fecha, turno, motivo y documento relacionado. Los informes deben separar ventas, descuentos comerciales, cortesías, consumos internos y mermas. Una salida gratuita nunca puede desaparecer del inventario ni quedar fuera de los reportes de control.

### Arqueo físico de mercadería

El control de stock debe soportar inventarios completos y conteos cíclicos por ubicación, familia o producto. El flujo esperado es:

- **Conteo ciego:** quien cuenta ve artículo, código de barras, unidad y ubicación, pero no la existencia teórica. Se puede asignar el conteo por zonas y turnos.
- **Corte temporal:** cada conteo conserva fecha/hora y el saldo teórico al mismo corte. Los movimientos que ocurran mientras se cuenta deben conciliarse por secuencia/fecha; no se compara ingenuamente una cantidad antigua con el saldo actual.
- **Cobertura real:** incluir productos con existencia teórica cero, mercadería encontrada sin saldo, ubicaciones secundarias, unidades/embalajes, lotes y vencimientos. No asumir que una lista creada sólo desde productos con `onHand` cubre los artículos en cero.
- **Doble conteo:** una diferencia material, un producto de alto riesgo o una discrepancia repetida requiere reconteo ciego por otra persona antes de ajustar.
- **Causa y autorización:** toda diferencia debe tener motivo tipificado y comentario cuando sea necesario. El ajuste negativo o positivo requiere aprobación de gerente o superior; el contador no puede aprobar su propia diferencia.
- **Aplicación controlada:** el conteo es evidencia física, no un movimiento. Una vez aprobado, se crea/termina el documento nativo de ajuste y se concilian cantidad, ubicación, costo y ledgers. Se conserva el conteo inicial, los reconteos, la aprobación y el ajuste resultante.

El control debe calcular faltantes/sobrantes por unidades y costo, por producto, categoría, depósito, ubicación y período. No se permite borrar un conteo confirmado ni sobrescribir su resultado: una corrección genera un nuevo conteo o un movimiento compensatorio relacionado.

Para una rotisería o elaboración propia, el alcance también debe poder comparar ingredientes consumidos, producción obtenida, porciones vendidas, cortesías, desperdicio y rendimiento de cada tanda. Los consumos y mermas se registran como movimientos internos clasificados, no como ventas ficticias.

### Señales de alerta para reducir el robo hormiga

El sistema debe detectar patrones y pedir revisión, no acusar automáticamente a una persona. Entre las señales configurables:

- anulaciones después de cobrar o cerca del cierre del turno;
- devoluciones repetidas, devoluciones sin reingreso físico cuando corresponde, diferencias entre nota de crédito y pago, o múltiples devoluciones de la misma venta/línea;
- cortesías, descuentos manuales, cambios de precio o cantidades modificadas fuera de la política;
- diferencias negativas recurrentes por producto/ubicación, ajustes manuales repetidos, stock negativo y movimientos fuera del horario/turno asignado;
- salidas de caja, apertura de cajón sin venta cuando el hardware permita registrar el evento, y diferencias reiteradas entre saldo esperado y efectivo contado;
- desvíos de consumo/rendimiento en producción, mermas y cortesías por encima de parámetros configurados.

Los indicadores se normalizan por cantidad de tickets, horas/turnos trabajados, volumen, función y permisos; un número bruto de anulaciones o devoluciones no basta para concluir mala conducta. Las alertas requieren revisión humana y quedan registradas con su resolución.

### Reutilización nativa y brechas comprobadas en la fuente

- `InvoiceCanceled` contiene la acción nativa de cancelar una factura confirmada; en la fuente revisada no se observó una aprobación de gerente integrada en esa acción.
- `CreditNote`, `PosDashboardReturn` y `PosDashboardReturnPayment` proporcionan el circuito nativo de devolución y reintegro. `RubrovaRetailReturns` limita la cantidad acumulada devuelta y `RubrovaRetailRefundLimits` limita el reintegro por medio al importe efectivamente cobrado; esos límites no sustituyen una aprobación de gerente.
- `Adjustment` registra el ajuste y la cantidad teórica; `AdjustmentList` permite capturar cantidades físicas; `AdjustmentDone` calcula la diferencia y materializa las líneas de ajuste. Ésta es la base a reutilizar para afectar el inventario, no un segundo ledger Rubrova.
- La carga automática nativa de `Adjustment` se basa en productos con `onHand`; por eso la integración debe probar expresamente productos en cero y productos encontrados sin saldo teórico.
- `RubrovaRetailCashReconciliation` es un conteo de efectivo por denominación. No es un arqueo de mercadería y no debe reutilizarse como tal.

Estas observaciones son lectura de fuente, no aceptación runtime de permisos, concurrencia, persistencia ni conciliación. Antes de modificar los módulos se debe ejecutar el CLI obligatorio de integración para cada `MODULE` exacto, revisar `REQUIRE` y consumidores, y comprobar el modelo de identidad/permisos nativo de MyCompany/lsFusion.

### Pruebas mínimas de aceptación

| ID | Escenario | Resultado exigido |
|---|---|---|
| LP-01 | Cajero intenta anular una venta confirmada sin aprobación | Rechazo del servidor; factura, pago, caja y stock sin cambios |
| LP-02 | Gerente aprueba una anulación concreta | Se anula una sola vez; autorización, motivo y documentos relacionados quedan auditados |
| LP-03 | Operador intenta autoaprobar, reutilizar, usar una aprobación vencida o cambiar líneas/importes después de aprobar | Rechazo; la autorización no se consume para otra operación |
| LP-04 | Devolución sin gerente, con cantidad excedida o reintegro por encima de lo cobrado por el medio | Rechazo sin nota confirmada, reembolso ni movimiento de stock indebido |
| LP-05 | Devolución parcial aprobada y repetida | Cantidades, crédito, medio de pago, reintegro, sesión, recepción y ledgers concilian sin duplicados |
| LP-06 | Cortesía/manual free item sin aprobación y luego con aprobación | Primer caso bloqueado; segundo deja salida física, costo, clasificación y autorización auditables |
| LP-07 | Conteo ciego con existencia cero, sobrante, faltante, lote y unidad de medida | El contador no ve el saldo teórico; todos los artículos físicos/esperados quedan representados |
| LP-08 | Diferencia material y reconteo por otro usuario | Se preservan ambos resultados; sólo el ajuste autorizado afecta el ledger nativo una vez |
| LP-09 | Movimiento de stock concurrente durante el conteo | El conteo queda obsoleto o se concilia al corte correcto; nunca ajusta sobre una base inconsistente |
| LP-10 | Usuario sin alcance intenta aprobar en otra sucursal/negocio | Rechazo de servidor; no hay fuga ni efecto cruzado |
| LP-11 | Reinicio después de solicitud, aprobación, rechazo y ajuste | Estados, identidades, vínculos, cantidades, importes y auditoría persisten |
| LP-12 | Revisión de alertas de riesgo | Señales explicables, normalizadas y revisables; ninguna sanción o acusación automática |

**Gate de liberación:** no considerar esta capacidad terminada hasta probar controles negativos por rol, autorización de servidor, separación de funciones, un solo efecto por operación, conciliación de inventario/costo/dinero, concurrencia y persistencia tras reinicio. La compilación o la presencia del formulario no bastan.

## Privacidad y aislamiento

- Separación estricta por negocio.
- Acceso mínimo necesario.
- Cifrado en tránsito y protección de secretos.
- Cifrado de datos almacenados cuando corresponda.
- Minimización y retención definida.
- Consentimiento y preferencias de comunicación.
- Acceso a datos sensibles auditado.
- Datos sintéticos para pruebas.
- No mostrar datos comerciales de un negocio a otro sin base legal, anonimización robusta y controles aprobados.

## Estándares

Usar OWASP ASVS 5.0 como catálogo verificable de controles. La adopción se registra con requisitos, pruebas y evidencias; no se declara certificación por el solo hecho de consultar el estándar.

Para pagos con tarjeta se priorizan terminales, tokenización y formularios hospedados por proveedores, minimizando el alcance de datos de tarjeta. Rubrova no almacena PAN completo, CVV/CVC, PIN/PIN block ni datos de banda/track. El alcance PCI aplicable debe ser revisado por especialistas antes de procesar o almacenar datos.

La identidad de comprador, pagador y titular del instrumento son conceptos distintos. Los datos de pagador limitados por el proveedor a conciliación no pueden usarse para identificar o perfilar clientes.


## Referencias y normativa a validar

- OWASP ASVS 5.0: catálogo de requisitos verificables para controles de aplicación. Se seleccionará el nivel de requisitos según riesgo y se mantendrá evidencia de pruebas: https://asvs.owasp.org/.
- NIST SSDF SP 800-218 v1.1 es la referencia final publicada. NIST SP 800-218 Rev. 1 / v1.2 seguía figurando como borrador en la consulta del 19/11/2026; no se tratará como versión final hasta su publicación: https://csrc.nist.gov/Projects/ssdf/publications.
- PCI DSS v4.0.1: revisar el alcance aplicable con un especialista y el adquirente. La primera estrategia es no almacenar ni procesar datos completos de tarjeta y delegar el pago a terminales/proveedores: https://www.pcisecuritystandards.org/es/document_library/.
- Ley argentina 25.326 y normativa complementaria: definir finalidad, minimización, acceso, retención, derechos del titular y seguridad de datos personales: https://www.argentina.gob.ar/normativa/nacional/ley-25326-64790/actualizacion.
- RG 1415 actualizada: el texto vigente incluye modificaciones posteriores, entre ellas RG 5678/2025 y RG 5866/2026. El artículo 27 contempla documentación del traslado y entrega aun cuando no sea una compraventa, con el detalle y excepciones que establezca la norma: https://www.argentina.gob.ar/normativa/nacional/resoluci%C3%B3n-1415-2003-81316/actualizacion.

La aplicación concreta de normas fiscales y de privacidad debe revisarse con profesionales responsables antes de producción. Esta documentación no reemplaza asesoramiento legal o contable.
