# Manual técnico canónico de Rubrova
## Arquitectura, reutilización, contratos, evidencia y roadmap

**Fuente única de verdad técnica.** Este manual centraliza el conocimiento para mantener y evolucionar Rubrova POS+ERP: qué incorporamos, qué reutilizamos, cómo se conectan los módulos, quién es dueño de cada dato, qué contratos protegen los procesos, qué se ha probado y qué falta demostrar.

**Corte de estado:** 30 de noviembre de 2026  
**Base de main antes de consolidar este manual:** [84121794b9570a4418970272349331bed4cc1711](https://github.com/JavierGrecco/Rubrova/commit/84121794b9570a4418970272349331bed4cc1711)  
**Commit que consolidó los anexos:** [1c3bf7a8235f4128eea2b5f0b0c4b34f8822b67b](https://github.com/JavierGrecco/Rubrova/commit/1c3bf7a8235f4128eea2b5f0b0c4b34f8822b67b)  
**Corrección posterior de enlaces internos:** [57118291eaedffe3aa85a90bcc167cd5fee4d69f](https://github.com/JavierGrecco/Rubrova/commit/57118291eaedffe3aa85a90bcc167cd5fee4d69f)  
**Última revisión de código funcional:** [d9791ff1c7894346d31ea5e0d240077940ba788c](https://github.com/JavierGrecco/Rubrova/commit/d9791ff1c7894346d31ea5e0d240077940ba788c)  
**Fuentes fijadas:** lsFusion 6.2, commit dd4dbe5bf9b136e73e18fe25d741253929324350; MyCompany 6.2, commit d21ca6978717b98b6300d90267f9767db7414008.

> **Precedencia:** las secciones 1–11 representan el estado vigente. Los anexos preservan íntegramente las investigaciones, contratos, decisiones y planes anteriores, pero son históricos. Si un anexo contradice las secciones vigentes, prevalece el estado actual y la discrepancia debe corregirse aquí; no se crea otro documento competidor.

---

<a id="cómo-usar-y-mantener-este-manual"></a>

## 1. Cómo usar y mantener este manual

### 1.1 Fuente única

Este manual es la autoridad para estado, evidencia, contratos, propiedad de datos, decisiones y roadmap. Los dossiers ya existentes de `docs/platform-audit/` profundizan la lectura de fuentes por dominio; no son una segunda fuente de decisiones. Su índice obligatorio (`docs/platform-audit/README.md`) sólo organiza la cobertura y enlaza los dossiers. Toda conclusión que afecte arquitectura, contratos, aceptación o roadmap se refleja aquí. No crear mapas o trackers paralelos.

Se mantienen en el repositorio los documentos de producto que definen requisitos funcionales específicos (POS, fiscalidad, mayorista, servicios, datos analíticos, etc.). Pueden detallar necesidades del negocio, pero no mantener contratos técnicos diferentes de los aquí definidos.

Los archivos ROADMAP.md, PROJECT_STATUS.md, MASTER_IMPLEMENTATION_PLAN.md y QUALITY_AND_TESTING.md se retiraron como documentos independientes. Su contenido histórico está preservado en los anexos H–K; el estado actual y el roadmap vigente sólo se actualizan en las secciones 2 y 9 de este manual.

### 1.2 Clasificación del conocimiento

| Clasificación | Significado | Cómo se comunica |
|---|---|---|
| Hecho de fuente | La revisión fijada contiene el código descrito | «La fuente declara/calcula…»; no implica que funcione en runtime |
| Hecho de test | Un test identificado ejecutó y observó ese resultado | Indicar SHA, run/job, plataforma, versión y escenario |
| Interpretación | Explicación consistente con fuentes y observaciones | Exponer el razonamiento |
| Hipótesis | Posible causa aún no reproducida | Mantenerla abierta; no tratarla como causa raíz |
| Decisión | Regla adoptada por Rubrova | Registrar motivo, alcance y consecuencias |
| Pendiente | Falta una prueba o información | Definir criterio de cierre verificable |

No son equivalentes: archivo incorporado, módulo incluido en REQUIRE, módulo inicializado, acción ejecutada, transacción confirmada, respuesta HTTP válida, flujo conciliado E2E, prueba en equipo físico y operación productiva.

Un HTTP 200 con cuerpo vacío o mal formado es un fallo de contrato. Una compilación no demuestra carga de módulos. Un job verde con una prueba omitida o no bloqueante no es aceptación. Una fixture sintética no demuestra que los datos de una tienda real estén conciliados.

### 1.3 Regla de actualización obligatoria

Cada investigación o cambio que produzca conocimiento actualiza este mismo archivo en el mismo cambio de código/documentación:

1. Estado y nivel de evidencia.
2. Contrato: productor, consumidor, tipos, unidad, moneda, estado, null/zero/empty, clave e invariantes.
3. Relaciones y ledgers afectados.
4. Decisión, si cambió una regla.
5. Registro cronológico: pregunta, fuentes, revisión, hechos, hipótesis, resultado y pendientes.
6. Roadmap y criterio de salida.
7. Tests automatizados que protejan el aprendizaje.

Toda afirmación de aceptación debe identificar SHA, URL de run, job, plataforma/arquitectura, runtime, fixture o datos utilizados y qué quedó sin probar. No copiar credenciales, tokens, PII ni dumps comerciales al manual.

### 1.4 Procedimiento para incorporar a un desarrollador nuevo

Antes de tocar código:
1. Leer las secciones 2–11 de este manual.
2. Revisar los locks y la composición activa de módulos.
3. Localizar aquí el contrato y el propietario del dato que se va a cambiar.
4. Seguir la fuente desde acción/pantalla hasta documento, líneas, estados, pagos, ledgers y reportes.
5. Confirmar que el comportamiento se puede extender con un hook nativo y no crear un equivalente.
6. Leer evidencia y riesgos del flujo; ejecutar primero la prueba más pequeña que discrimine las hipótesis.

Al cerrar el trabajo, actualizar este manual. No depender de conversaciones, memoria de una persona ni ramas históricas para comprender por qué se tomó una decisión.

---

<a id="estado-actual-de-main"></a>

### 1.5 Puerta obligatoria de mapeo reuse-first

Antes de cualquier diseño o implementación que afecte MyCompany 6.2 o lsFusion 6.2, consultar el [índice obligatorio de mapeo](platform-audit/README.md). No depender de conversaciones, memoria de trabajo ni búsquedas superficiales.

La revisión debe localizar las capacidades nativas, módulos, dependencias `REQUIRE`, extensiones, clases, propiedades, acciones, formularios, restricciones, eventos, APIs, permisos, recursos y documentación relacionada. Debe seguir el flujo completo hasta estados, documentos, líneas, ledgers, reportes y efectos externos. También debe considerar módulos no incluidos actualmente en `RubrovaCustom` y las regionalizaciones cuando sean relevantes.

Cada avance registra una decisión explícita —reutilizar, extender, adaptar, crear módulo propio, parchear upstream o incorporar dependencia— con fuentes y motivo. El dossier del dominio, el índice de cobertura cuando corresponda, este manual y sus pruebas se actualizan en el mismo cambio. Si sólo existe evidencia estática, no se afirma aceptación de runtime. Las instrucciones para agentes están en `AGENTS.md`; el procedimiento común, en `docs/WORKFLOW.md`.

## 2. Estado actual de main

La matriz vigente de gates, plataformas y límites de aceptación está documentada en [Política de validación del runtime](platform-audit/RUNTIME_VALIDATION_POLICY.md).

### 2.1 Identidad de la revisión

- La auditoría de fuentes y contratos conserva como referencia `d9791ff1c7894346d31ea5e0d240077940ba788c`; describe el código de MyCompany/lsFusion examinado y no implica que cada capacidad esté aceptada en runtime.
- El PR #15 integró las devoluciones parciales por squash en `main`, commit `04249dc983c3af066a386f1e1b022da2d9587ec0`.
- El PR #14 integró el conteo nativo por barcode por squash en `main`, commit `c38fad581f669bd7e1a2795123cc8ecca242e010`, desde el HEAD validado `12f29a47e7b89f6f162c85a7e3684e24f9fe793b`.
- El PR #16 integró el tope acumulado de reintegros por método por squash en `main`, commit `4f166410d9ca9c02e570b8b9159167064380bc89`; el run #509 validó su HEAD `c214e1d1f8ca17a62286aa9e0056d871b69f53bd` antes del merge.
- La corrección REP-041 fue reparada y aceptada inicialmente en `91b8e85` por el run [#519](https://github.com/JavierGrecco/Rubrova/actions/runs/46031893977). El refinamiento posterior que restringe la limpieza al `Bill` actual, `paymentMethod(b, p)`, quedó integrado en `3c0d49e` y revalidado por el run [#522](https://github.com/JavierGrecco/Rubrova/actions/runs/46040538593), `success`, incluido el smoke nativo macOS ARM64.
- El workflow de incorporación de fuentes fijadas creó el commit `7d9e5bb80e866df87b51baad852c1e6256270dd1`; incorporó al árbol vendorizado la corrección de `AdjustmentList.lsf` probada por #462.
- Tras PR #16, `a13dcc2` dejó vendorizado el parche del diálogo nativo. El commit `3c0d49e` restringió la limpieza del rechazo al comprobante actual y agregó una prueba de migración desde la versión anterior de limpieza amplia. El run #522 compiló y volvió a ejecutar el smoke nativo sobre ese SHA.
- El run [#523](https://github.com/JavierGrecco/Rubrova/actions/runs/46044560960), SHA `da3eb82`, pasó prevalidación, sintaxis Windows, compilación completa y smoke nativo macOS ARM64. Su log permitió identificar el botón nativo `Devolver`; el selector inicial del inspector contenía un espacio que el DOM de lsFusion no serializa. El arreglo y su aserción obligatoria se incorporan en REP-042; su validación de runtime queda pendiente del siguiente run.
- El run [#516](https://github.com/JavierGrecco/Rubrova/actions/runs/46050676363), sobre `9b6459c`, pasó prevalidación, validación sintáctica Windows y build completo, pero el smoke macOS ARM64 falló en la aserción inmediata de filas de `GRID(si)`. La API del turno reportó una venta y el snapshot posterior mostró una fila y el botón `Devolver` disponible; no fue evidencia de una segunda venta ni de una diferencia de caja/stock. La lectura repetida de una grilla que aún podía actualizarse es la hipótesis principal, no una causa raíz demostrada.
- La revisión `847cdcd090ac3356bb7a0634fe96e88cc1c2031b` introduce una espera explícita hasta que la grilla tenga exactamente una fila y una fila seleccionada; `fb1ba3032108ccf71a81e1d8c840b71150520de5` agrega las regresiones estáticas correspondientes. El [run #527](https://github.com/JavierGrecco/Rubrova/actions/runs/46090558222) pasó prevalidación, sintaxis Windows, compilación y empaquetado. El servidor nativo inició y la UI abrió la nota de crédito en borrador; falló después al buscar la etiqueta española de la acción de descarte, aunque el botón renderizado era `New receipt (shift F12)`. El problema ya no es la espera de la grilla.
- En `f932b9d` y `051506f` el smoke pasó a localizar el descarte por la propiedad nativa estable `PROPERTY(newReceipt(s))` y admitir las etiquetas española e inglesa. El [run #529](https://github.com/JavierGrecco/Rubrova/actions/runs/46091863880), SHA `051506f6f25aa08692a331e0e002b1b6a4ea11ee`, terminó en failure durante la prevalidación: la nueva aserción estática sobreescapaba los paréntesis de la propiedad. Windows pasó; compilación y smoke quedaron omitidos. No fue una falla del servidor ni una aceptación funcional.
- El [run #530](https://github.com/JavierGrecco/Rubrova/actions/runs/46092959665), SHA `1321c2d`, volvió a detenerse en prevalidación porque una aserción todavía esperaba la expresión genérica anterior de alias, que ya había sido reemplazada por la condición `require_spanish`. Windows pasó; build y smoke fueron omitidos.
- El [run #531](https://github.com/JavierGrecco/Rubrova/actions/runs/46093271575), SHA `1cc6479`, falló en prevalidación por dos regex que no coincidían con la nueva firma keyword-only del inspector. Windows pasó; build y smoke fueron omitidos.
- En `bedaecec` se reemplazaron esas dos regex por una comprobación literal de la firma. El [run #532](https://github.com/JavierGrecco/Rubrova/actions/runs/46093329781) pasó prevalidación y Windows; la compilación lsFusion/MyCompany estaba en ejecución al último corte. El smoke nativo aún no se acepta.
- La especificación funcional de [elaboración y trazabilidad alimentaria](FOOD_PRODUCTION_AND_TRACEABILITY.md) documenta el perfil de rotisería sobre fabricación, BOM, inventario y lotes nativos. Es diseño funcional; aún no hay un módulo Rubrova de metadatos alimentarios/vencimiento/FEFO ni una aceptación runtime del ciclo alimentario.
- Los resultados históricos permanecen en los reportes numerados. Las secciones 2–10 describen el estado operativo actual y distinguen validación pre-merge de validación del SHA integrado.
- **Última validación integrada con conclusión exitosa del smoke funcional completo:** [run #600](https://github.com/JavierGrecco/Rubrova/actions/runs/46108699011), SHA `664aef83fd89a2dd404b3e35ac43e1f2400e825c`, terminó `success` el 28/11/2026. Prevalidación, validación sintáctica Windows, build completo y smoke nativo macOS ARM64 pasaron. El inspector pulsó `Devolver`, abrió y descartó la nota en borrador mediante `Nueva venta`, esperó la restauración visible de `GRID(l)` y verificó que el descarte no alteró el turno, la caja ni el inventario. Los escenarios sintéticos de devoluciones, reintegros mixtos/acumulados, stocktake y persistencia tras reinicio también pasaron.
- **Última ejecución focalizada de factura de proveedor:** [run #634](https://github.com/JavierGrecco/Rubrova/actions/runs/46188537719), SHA `67769ff4645e4db46816450d5ad5c7ad9337411f`, terminó `failure`. Prevalidación, validación Windows, compilación/empaquetado completos y preparación/arranque nativo macOS ARM64 pasaron; autenticación y escenarios de exportación/recepción previos a Bill también pasaron. La fixture confirmó PO `ZKP/000004`, Receipt `PIC/000001` Done=2, reemplazo `PIC/000008` Ready=1, `toBillShipped=2` y stock 10→12. Playwright abrió Bill desde `Purchase.createBill`; la captura muestra estado `A pagar`, qty=2, price=1000, vínculo a la orden y el control genérico `Guardar` del pie. El test abortó **antes del clic** porque los selectores role-button/input-submit no reconocieron ese control como visible. No hubo lectura independiente posterior a guardar, cancelación, medición de costo, reemisión ni verificación Bill tras reinicio. No es fallo de compilación ni defecto demostrado de MyCompany; la corrección siguiente agrega búsqueda por texto exacto visible con diagnóstico DOM. `Registration failed - permission denied` apareció como pageerror sin requests fallidos ni HTTP errors; no hay causa asociada probada.
- **Última ejecución focalizada de factura de proveedor:** [run #645](https://github.com/JavierGrecco/Rubrova/actions/runs/46197696231), SHA `839dde0adccbc7923f2ee47a250b8def114b1180`, terminó `failure` en la comprobación funcional de cancelación; prevalidación, Windows, build completo y arranque nativo macOS ARM64 pasaron, con 723 módulos cargados y UI autenticada. #645 superó el bloqueo de Guardar: la lectura independiente confirmó exactamente una Bill `PDP/000001`, qty=2, price=$1.000, vínculo al pedido y a ReceiptLine, y costo leído $2.000. Luego pulsó Cancelar factura y el control desapareció, pero la sonda post-cancel devolvió únicamente datos de pedido/Receipt y no confirmó `canceled(Bill)`; el test detuvo correctamente el flujo sin aceptar cancelación. El costo de $2.000 no discrimina productores porque orden y factura tenían ambos precio $1.000. Reemisión, costo diferencial y persistencia de Bill siguen pendientes.
- **Último intento técnico de Supplier Bill:** [run #647](https://github.com/JavierGrecco/Rubrova/actions/runs/46199159915), SHA `8414d8760990785027c6dfa19eb7d93076c7d01f`, terminó `failure` durante el arranque de la lógica; prevalidación compartida, Windows y compilación/empaquetado completos pasaron. El runtime identificó `RubrovaCIReplenishmentFixture:768:86 use NULL instead of FALSE`: la nueva lectura booleana de existencia usó `FALSE`, literal no válido en esta versión de lsFusion. No llegó a iniciar servidor/UI ni a repetir el escenario de cancelación. Se corrige a `NULL` y se agrega una regresión estática; esto no modifica documentos ni lógica upstream.
- **Revalidación de la sonda post-cancelación:** el [run #648](https://github.com/JavierGrecco/Rubrova/actions/runs/46200723855), sobre SHA `f76338e7bb8c639625f489e45e33f7f924e7421f`, terminó `failure`. Prevalidación, Windows, compilación y empaquetado pasaron; el servidor nativo macOS ARM64 inició, cargó 723 módulos y autenticó UI. La Bill `PDP/000001` se creó y leyó correctamente con qty=2, price=$1.000 y vínculos a OrderLine/ReceiptLine. Después del clic nativo en Cancelar, 26 lecturas HTTP 200 no recuperaron las referencias/flags Bill de la fixture; sólo devolvieron datos de orden/Receipt. El smoke no pudo confirmar `canceled(Bill)=true`; no se acepta cancelación. La revisión estática identificó que el endpoint preparatorio no ejecutaba `APPLY` para confirmar las referencias de diagnóstico entre peticiones. Se corrige en la revisión siguiente, sólo en la fixture CI, y se agrega una regresión; falta repetir runtime.
- **Empaquetado secundario del runtime (run [#46202846306](https://github.com/JavierGrecco/Rubrova/actions/runs/46202846306)):** prevalidación compartida y Windows pasaron; la compilación principal de lsFusion 6.2, GWT y MyCompany 6.2 terminó correctamente. El paso 7, “Empaquetar servidor y cliente reutilizando GWT”, agotó su límite explícito de 8 minutos y terminó con exit code 124; por ello se omitieron la verificación/publicación de artefactos y el smoke macOS ARM64. El log no muestra un error de clases o lógica: `maven-shade-plugin` 3.2.1 tenía `createSourcesJar=true` en los POM de `assemble` y `platform-assemble` y, al sombrear, intentó recuperar clasificadores `-sources` para dependencias. Los metadatos de repositorio remoto no coincidían con el contexto actual y los intentos tardaron aproximadamente 30 segundos cada uno. El parche estrecho incorporado ahora desactiva sólo esos JAR auxiliares en ambos POM antes de ambas pasadas Maven; los binarios, las dependencias runtime y GWT permanecen incluidos. La siguiente ejecución debe confirmar build, artefactos y arranque nativo.
- **Revalidación del empaquetado (run [#46204941590](https://github.com/JavierGrecco/Rubrova/actions/runs/46204941590)):** prevalidación compartida, Windows y compilación principal terminaron correctamente. El job `build-fork` tenía `timeout-minutes: 25`; comenzó el paso de reempaquetado a las 00:33:45 UTC y GitHub canceló el job a las 00:34:03 UTC al agotarse ese presupuesto global. El paso sólo alcanzó unos 18 segundos: no llegó a su límite individual de 8 minutos ni produjo evidencia sobre el parche de `createSourcesJar`. Artefactos runtime y smoke macOS quedaron omitidos. La cancelación es atribuible al presupuesto global insuficiente del job, no a un error de compilación o a un resultado negativo del reempaquetado. Este commit amplía `build-fork` a 45 minutos y conserva el límite individual de 8 minutos; la siguiente ejecución debe demostrar empaquetado, publicación de artefactos y arranque nativo antes de retomar la aceptación funcional de Supplier Bill.
- **Build, runtime y cancelación Supplier Bill (run [#654](https://github.com/JavierGrecco/Rubrova/actions/runs/46224941275), SHA `79cf8547a1a6f9aa726a11db92f16dcd570c44a1`):** prevalidación, Windows, build principal, reempaquetado dentro de ocho minutos, verificación y publicación de `server.jar`, `logics.jar` y `client.war` pasaron. El runtime nativo macOS ARM64 inició y cargó 723 módulos. La UI creó `PDP/000001` y la lectura independiente posterior confirmó `canceled(Bill)=true`, Receipt activa/Done, stock 12 sin reversión y vínculo ReceiptLine↔BillLine persistido. El run terminó `failure` porque el inspector comparó el conteo numérico `Purchase.in(Order, Bill)=1` con booleano `true`; el endpoint post-cancel se normaliza con `>0` y la prueba acepta NULL como false para `active(Bill)` sólo cuando `canceled(Bill)=true` está confirmado. El mismo resultado observó `toBillShipped=0` después de cancelar, por el filtro nativo `NOT billLine(ReceiptLine)`: **la reemisión delivered está bloqueada aunque la factura cancelada ya no sume en billed(OrderLine)**. No borrar el vínculo; diseñar un match histórico cancelado y una nueva asignación trazable. Reemisión real, costo diferencial y persistencia tras reinicio pendientes.
- **Prevalidación del procedimiento reuse-first (run #635):** validación Windows pasó; preflight compartido y validación documental #106 fallaron sólo porque el test `test-platform-map-entry.mjs` exige el texto estable `Puerta obligatoria de mapeo`, que había desaparecido al cambiar el título de `docs/WORKFLOW.md`. No fallaron los tests del selector Bill, el build ni el runtime: quedaron omitidos por la detención temprana. El título se restauró en `d8e6d21` conservando el nuevo procedimiento; el siguiente commit agrega una regresión explícita para que el encabezado y los siete pasos convivan.
- **Sonda histórica de cancelación de recepción Ready (run #608):** sobre SHA `6e79783dc0ec4364d88722e0c4afbf2fbf0bb77f`, el runtime reprodujo la reserva residual `expected=3`, `planned=-1`, `available=11`; al regenerar una recepción distinta de 4 unidades, observó `expected=7`, `planned=-5`, `available=15`. El workflow falló después en la fase Demo por invocar una API exclusiva de CI. El defecto funcional de reserva se corrigió mediante el patcher estrecho de `ReceiptRes` en REP-054 y quedó aceptado en [run #609](https://github.com/JavierGrecco/Rubrova/actions/runs/46113654320): luego de cancelar se midió `expected=0`, `planned=2`, `available=8`; al crear una nueva recepción de 4 unidades, `4/-2/12`; los mismos resultados persistieron tras reinicio. No permanece como prioridad P0; queda el reporte histórico para rastrear su causa y corrección.
- **Alcance no cubierto por #600/#645/#647/#648/#46202846306/#46204941590/#654:** Linux y Docker/Linux fueron omitidos; Windows sólo tuvo validación de sintaxis; `RUBROVA_NATIVE_OFFLINE_ACCEPTANCE=not_tested`; `RUBROVA_NATIVE_EGRESS_BLOCKED=false` en macOS ARM64. El backup/restauración de PostgreSQL sigue cubriendo una base aislada, no adjuntos ni recuperación integral en otra PC. #654 inició runtime y confirmó cancelación de Bill, pero terminó por una aserción de tipo en el inspector. Confirmó además el bloqueo de reemisión delivered por la referencia ReceiptLine→BillLine persistente; no se creó una factura sustituta. Costo diferencial y persistencia tras reinicio de Bill siguen pendientes; pagos a proveedores siguen pendientes. Los runs #46202846306 y #46204941590 no alcanzaron el smoke por límites de empaquetado/job; #654 superó ambos y publicó artefactos. Sigue sin existir aceptación productiva.
- **Bloqueos vigentes al corte:** issues #17 y #19 están cerrados. Permanecen abiertos el issue #18 (relevamiento funcional integral de MyCompany/lsFusion) y el issue #9 (warnings del build). El circuito Supplier Bill sigue en desarrollo y no debe tomarse como aceptación de pagos a proveedores.

### 2.2 Evidencia de aceptación vigente

| Área | Evidencia | Resultado exacto |
|---|---|---|
| Prevalidación, Windows y compilación del conteo por barcode | [Run #462](https://github.com/JavierGrecco/Rubrova/actions/runs/45909363575), SHA `12f29a4` | Éxito: prevalidación compartida, validación PowerShell, compilación completa de lsFusion + MyCompany 6.2, cliente GWT y artefactos de runtime |
| Runtime nativo macOS ARM64 del PR #14 | Run #462, job `140215704940` | Éxito: servidor y RMI nativos, PostgreSQL ARM64, UI autenticada y ejecución funcional sobre MyCompany 6.2 |
| Conteo por barcode | Run #462 | Cero preservado en hoja y AdjustmentLine; NULL elimina la fila de lista y deja la línea principal sin cantidad; positivo 2 reconciliado en ambas líneas; el conteo pendiente no modifica `onHand=10` |
| Persistencia del conteo | Run #462 | Tras reiniciar el servidor permanecen la hoja, ambas líneas y cantidad 2; `onHand=10` sigue intacto |
| Devoluciones parciales y caja | Runs [#458](https://github.com/JavierGrecco/Rubrova/actions/runs/45906455407) y #462 | 0,4 + 0,6 unidades; rechazo de 0,7; dos reintegros en efectivo por ARS 1.250; stock reingresado; caja neta cero; persistencia tras reinicio |
| Límite acumulado de reintegros por método | [Run #522](https://github.com/JavierGrecco/Rubrova/actions/runs/46040538593), SHA `3c0d49e` | Éxito: preflight, PowerShell, build/paquete completo y smoke macOS ARM64; exceso acumulado rechazado, carrera serializable, cancelación separada de nota/egresos, conciliación mixta y persistencia tras reinicio |
| Limpieza del diálogo POS cuando el APPLY del reintegro se cancela | [Run #522](https://github.com/JavierGrecco/Rubrova/actions/runs/46040538593), job `140649594800` | Aceptado en runtime mediante fixture autenticada: `UI_CUMULATIVE_REFUNDS_REJECTED_APPLY_CLEANED_UP=true`. La limpieza ya está limitada a los egresos vinculados al `Bill` actual mediante `paymentMethod(b, p)`; el click literal de `return(s,si)` + `posPayment(s,b)` sigue pendiente |
| Inspección DOM de ventas del turno y acción nativa `Devolver` | [Run #524](https://github.com/JavierGrecco/Rubrova/actions/runs/46047336284), SHA `3bdb371` | Aceptado: una grilla, una venta, una fila seleccionada y una acción nativa encontrada, visible y habilitada. El run confirmó el selector corregido en macOS ARM64; todavía no pulsó la acción |
| Clic nativo de devolución, descarte del borrador y restauración de venta | [Run #600](https://github.com/JavierGrecco/Rubrova/actions/runs/46108699011), SHA `664aef8` | Aceptado en runtime macOS ARM64: pulsó `PROPERTY(return(s,si))`, verificó `GRID(bl)` y `PROPERTY(posPayment(s,b))`, aceptó la confirmación española de `Nueva venta`, esperó `GRID(l)` visible y comprobó turno OPEN sin devolución/egreso, caja ARS 1.250 y stock `onHand=9`. Marcadores `UI_RETURN_DRAFT_DISCARDED=true` y `UI_RETURN_DRAFT_NO_LEDGER_EFFECT=true` |
| Espera estable de grilla, apertura de nota y acción de cobro en devolución | [Run #527](https://github.com/JavierGrecco/Rubrova/actions/runs/46090558222), SHA `fb1ba303` | Prevalidación, sintaxis Windows, build/paquete y arranque del servidor nativo aprobados; se abrió la nota de crédito con una línea. Falló al descartar porque el test buscaba `Nueva venta` pero el botón visible era `New receipt (shift F12)`; sin evidencia de descarte ni de ausencia de efectos en ledger |
| Identidad estable de la acción de descarte y regresión estática | [Run #529](https://github.com/JavierGrecco/Rubrova/actions/runs/46091863880), SHA `051506f` | Windows pasó; prevalidación falló por una regex sobreescapada. Build y smoke fueron omitidos. No hay aceptación funcional de clic, descarte o conciliación |
| Sincronización de regresión de localización y firma del inspector | [Run #530](https://github.com/JavierGrecco/Rubrova/actions/runs/46092959665), SHA `1321c2d`; [run #531](https://github.com/JavierGrecco/Rubrova/actions/runs/46093271575), SHA `1cc6479` | Ambos pasaron Windows; prevalidación detectó respectivamente una expectativa de alias antigua y dos regex de firma mal escapadas. Build y smoke se omitieron |
| Puerta española POS y regresiones estáticas corregidas | [Run #532](https://github.com/JavierGrecco/Rubrova/actions/runs/46093329781), SHA `bedaece` | Prevalidación compartida y Windows aprobados; compilación lsFusion/MyCompany en curso al último corte. La UI todavía debe demostrar Nueva venta y el descarte sin efectos en ledger |
| Build y smoke nativo integrado de Rubrova | [Run #600](https://github.com/JavierGrecco/Rubrova/actions/runs/46108699011), SHA `664aef8` | `success`: prevalidación compartida, PowerShell, compilación completa y smoke nativo macOS ARM64. Incluyó venta sintética ARS 1.250, devolución abierta y descartada desde UI, restauración comprobada de `GRID(l)`, devoluciones parciales, reintegros mixtos/acumulados, stocktake, conciliación y persistencia tras reinicio |
| Sonda focalizada Supplier Bill delivered | [Run #623](https://github.com/JavierGrecco/Rubrova/actions/runs/46165889909), SHA `4e8bb3e` | Prevalidación, Windows, compilación y empaquetado correctos; runtime servidor iniciado y HTTP 200. Falló antes de crear Bill porque el endpoint de preparación devolvió `receiptQuantity=null` en vez de 2. No hay todavía medición de BillLine, cancelación, costo ni reemisión |
| Supplier Bill delivered: creación y vínculo nativo | [Run #645](https://github.com/JavierGrecco/Rubrova/actions/runs/46197696231), SHA `839dde0` | SB-02 comprobado: Bill `PDP/000001`, una coincidencia por Order y referencia, BillLine qty=2 / price=$1.000, relación OrderLine y ReceiptLine, costo observado $2.000. El smoke falló tras pulsar Cancelar: la lectura independiente no confirmó `canceled(Bill)`; SB-04 sigue pendiente |
| Sonda nativa post-cancelación de Supplier Bill | [Run #647](https://github.com/JavierGrecco/Rubrova/actions/runs/46199159915), SHA `8414d87` | Preflight, Windows y build/paquete completos pasaron; el runtime no inició por el literal `FALSE` inválido. La corrección a `NULL` quedó en `f76338e`; #647 no prueba cancelación |
| Revalidación de la sonda corregida | [Run #648](https://github.com/JavierGrecco/Rubrova/actions/runs/46200723855), SHA `f76338e` | Prevalidación, Windows y build/paquete pasaron; servidor macOS ARM64 y UI iniciaron. Bill creada y vinculada; tras clic Cancelar, 26 lecturas no recuperaron referencias/flags Bill de la fixture. No se confirma `canceled(Bill)`; se detectó ausencia de `APPLY` en el endpoint preparatorio y se corrige para repetir |
| Reempaquetado para repetir Supplier Bill | [Run #46202846306](https://github.com/JavierGrecco/Rubrova/actions/runs/46202846306), SHA `69dbe98`; [run #46204941590](https://github.com/JavierGrecco/Rubrova/actions/runs/46204941590), SHA `68e0bf7` | #462028 agotó el timeout específico de 8 minutos mientras resolvía JAR de fuentes opcionales. El patcher los desactiva de forma acotada en los dos POM. #462049 pasó preflight, Windows y compilación principal, pero el job agotó el timeout global de 25 minutos 18 segundos después de iniciar el empaquetado; no valida ni refuta el parche. Este commit eleva el presupuesto global a 45 minutos y conserva el límite del paso de 8 minutos; artefactos y smoke siguen pendientes |
| Runtime y cancelación Supplier Bill | [Run #654](https://github.com/JavierGrecco/Rubrova/actions/runs/46224941275), SHA `79cf854` | Build, empaquetado de 8 minutos y publicación de los tres artefactos aprobados; runtime macOS ARM64 inició 723 módulos. Bill `PDP/000001` creada y cancelada desde UI; lectura independiente confirma canceled=true, Receipt activa/Done y stock sin cambio. Smoke falla por comparación entero/booleano en la relación Order-Bill. Se confirma que billLine(ReceiptLine) queda vinculado y toBillShipped=0: reemisión delivered bloqueada. Corregir sonda y diseñar reemisión sin borrar historia; costo diferencial y persistencia pendientes |
| Revalidación de cancelación y diagnóstico de reemisión Supplier Bill | [Run #669](https://github.com/JavierGrecco/Rubrova/actions/runs/46301121593), SHA `bf0ba29` | `success`: prevalidación, Windows, build/packaging y smoke nativo macOS ARM64. Reconfirma `canceled(Bill)=true`, Receipt activa/Done, stock 12 y enlace ReceiptLine→BillLine persistente; `toBillShipped=0` tras cancelar. El bloqueo se captura como diagnóstico esperado; no se crea Bill2. Linux/Docker omitidos. SB-04 confirmado; reemisión, costo diferencial e historia tras reinicio pendientes |
| Revalidación integral y diagnóstico Supplier Bill | [Run #670](https://github.com/JavierGrecco/Rubrova/actions/runs/46304407048), SHA `5ac7d99` | `success`: prevalidación, Windows, build/packaging y smoke nativo macOS ARM64. UI crea y cancela `PDP/000001`; lectura independiente confirma `canceled=true`, Receipt activa/Done, stock 10→12 sin reversión, puntero ReceiptLine→BillLine conservado, `billed=0` y `toBillShipped=0`. El reissue sigue explícitamente bloqueado; no crea Bill2. Costo leído ARS 2.000 con precios Order/Bill iguales; no discrimina productor. UI, runtime y persistencia general tras restart pasaron; la persistencia específica Bill1/Bill2+historial no se probó. Linux/Docker omitidos; offline no probado; egreso no bloqueado |

| Localización MyCompany es_AR | Bundle base 6.2 frente al bundle Rubrova | Cotejo estático: 1.559 claves base; 122 presentes en es_AR (121 con valor distinto del inglés, una idéntica), 1.437 sin entrada local y 59 claves propias. No equivale a cobertura visual |
| Regresiones del patcher y compilación de snapshots fijados | [Run #522](https://github.com/JavierGrecco/Rubrova/actions/runs/46040538593) y [run #27](https://github.com/JavierGrecco/Rubrova/actions/runs/46040538788), SHA `3c0d49e` | 7/7 pruebas unitarias del patcher; prevalidación compartida, build y empaquetado MyCompany/lsFusion aprobados; incorporación de fuentes fijadas aprobada |
| Demostración local persistente | Run #519, job nativo macOS ARM64 | Aceptación limitada: abrió la sesión de la caja demo y la búsqueda devolvió exactamente un producto de demostración. La ruta `demo_mode` termina tras validar catálogo; no agrega la línea al recibo ni cobra. No presentar el marcador demo como aceptación de una venta |
| Backup PostgreSQL | Run #458 | Backup, verificación y restauración en una DB aislada pasaron dentro del smoke nativo |
| Exportación de reposición | Run #458 y fixtures | API autenticada de sólo lectura sobre datos sintéticos; falta conciliar con una base comercial real |
| Verificación histórica post-merge del conteo | [Run #463](https://github.com/JavierGrecco/Rubrova/actions/runs/45911383909), SHA `c38fad5` | Prevalidación y Windows pasaron; el build seguía en curso al corte. No es evidencia de aceptación del snapshot de fuentes posterior |
| Incorporación histórica de fuentes | [Run #24](https://github.com/JavierGrecco/Rubrova/actions/runs/45911383784), commit `7d9e5bb` | Registró la corrección de `AdjustmentList.lsf` en el árbol vendorizado; consultar la evidencia posterior específica de cada snapshot antes de inferir su aceptación |
| Offline macOS | `RUBROVA_NATIVE_OFFLINE_ACCEPTANCE=not_tested` | Pendiente; runtime local no equivale a aceptación offline |
| Egreso de red | `RUBROVA_NATIVE_EGRESS_BLOCKED=false` | La prueba no bloqueó egress; no afirmar aislamiento de red |
| Linux/Docker | Jobs omitidos en #458, #462, #509, #519 y #522 | No aprobado por omisión |
| Windows | Validación de sintaxis PowerShell | No equivale a instalación ni smoke funcional nativo |
| Producción | Sin homologación integral con datos reales | No autorizado |

El run #462 validó el HEAD del PR #14 y el conteo por barcode; PR #14 quedó integrado mediante `c38fad5`. El run #463 sólo dejó una verificación parcial de ese merge, y el run #24 creó el commit de incorporación de fuentes `7d9e5bb`; esos resultados son históricos. PR #16 quedó integrado como `4f16641`; la aceptación inicial del guard acumulado ocurrió en #509 y la corrección de limpieza del `APPLY` rechazado en #519. El refinamiento del alcance de esa limpieza quedó probado en #522 sobre `3c0d49e`, junto con prevalidación, compilación y smoke macOS ARM64. El run #27 confirmó además la incorporación y compilación de las fuentes fijadas sobre el mismo commit. #523 sobre `da3eb82` volvió a aprobar compilación y smoke macOS; REP-042 corrigió el selector, y #524 sobre `3bdb371` confirmó en runtime la grilla, la fila seleccionada y el botón nativo `Devolver` visible/habilitado. REP-043 agrega el clic de la acción, la apertura de la nota borrador, la acción de cobro presente y el descarte seguro; #516 no aceptó el nuevo smoke porque la grilla se consultó durante su actualización. REP-044 añade una espera por estado estable y una regresión para evitar el falso negativo; el run #527 falló al intentar descartar el borrador porque la acción se mostró con otro caption. La corrección de localización/inspector se aceptó finalmente en el [run #600](https://github.com/JavierGrecco/Rubrova/actions/runs/46108699011): la acción española se pulsó, se aceptó la confirmación, apareció de nuevo `GRID(l)` y se concilió que no hubo efectos de devolución, pagos ni stock. El issue #19 quedó cerrado con esa evidencia. Linux nativo y Docker/Linux fueron omitidos en #600, Windows sólo tuvo validación sintáctica y las fixtures no sustituyen una prueba del comercio.

### 2.3 Devoluciones parciales: integradas y probadas en `main`

PR [#15](https://github.com/JavierGrecco/Rubrova/pull/15) fue integrado por squash en `main`, commit [04249dc](https://github.com/JavierGrecco/Rubrova/commit/04249dc983c3af066a386f1e1b022da2d9587ec0). PR #13 quedó cerrado como reemplazado; su historial de fallos se conserva como evidencia histórica.

- `RubrovaRetailReturns` está incluido en `RubrovaCustom` y en `platform/mycompany-6.2.lock.json`.
- La extensión reutiliza `CreditNote.fill(BillLine, InvoiceLine)` para completar sólo la cantidad no devuelta. Mantiene la protección de `checkReturnedQuantity` de MyCompany y reutiliza documentos, pagos, recibos y ledgers nativos.
- El fixture ejecuta los eventos locales después de crear la nota de crédito y después de ajustar la cantidad, antes de calcular y asignar el importe del reintegro.
- [Run #458](https://github.com/JavierGrecco/Rubrova/actions/runs/45906455407), SHA `04249dc`, pasó en `main`: prevalidación, Windows, compilación, smoke nativo macOS ARM64, cierre, backup/restore PostgreSQL, reinicio y demo.
- El escenario verificó venta de ARS 1.250, devolución 0,4, rechazo de 0,7 cuando quedaban 0,6, segunda devolución de 0,6, dos notas y dos reintegros en efectivo por ARS 1.250, stock físico final 10, caja neta cero y persistencia tras reinicio.
- El run #462 volvió a ejecutar la conciliación de devoluciones mientras probaba stocktake y confirmó cierre de turno, caja conciliada y persistencia.
- Linux x86_64 y Docker/Linux se omitieron en la aceptación original. Esa fixture de PR #15 era de efectivo sintético; posteriormente el run #509 probó una factura sintética mixta efectivo/tarjeta y el límite acumulado de ambos medios (ver 2.5). Siguen pendientes terminales/Postnet y reembolsos externos reales, QR real, conciliación de adquirentes y operación con proveedores de pago.

No trasladar esta aceptación a medios de pago o entornos no cubiertos por el escenario.

### 2.4 Estado de ramas

Inventario remoto consultado el 28 de noviembre de 2026, después de integrar el diagnóstico Supplier Bill:

- **HEAD de `main`:** `d564c3617004edff416a3bbc6ce1228ab4224559`. PR abiertos: **0**.
- **PR #16:** cerrado e integrado por squash mediante `4f166410d9ca9c02e570b8b9159167064380bc89`. La comparación de GitHub confirma que el commit de squash es ancestro de `main` (main está 262 commits por delante y 0 por detrás).
- **Auditoría de la rama fuente:** `work/pos-refund-cumulative-method-guard`, HEAD `c214e1d1f8ca17a62286aa9e0056d871b69f53bd`. Se revisaron los 64 commits exclusivos respecto de la base común y los 21 archivos que aparecían en la comparación. El código funcional no está pendiente de recuperar: el módulo `RubrovaRetailRefundLimits`, localización, entrada `RubrovaCustom`, lock, parche del diálogo POS con `APPLY SERIALIZABLE`, fixtures de reintegros, pruebas de concurrencia/persistencia, staging de runtime y despliegue están presentes en `main`. La prueba del run [#509 / 46022322287](https://github.com/JavierGrecco/Rubrova/actions/runs/46022322287) aceptó el flujo sobre el HEAD de la rama antes del squash; el estado actual de main conserva esa implementación y añade evolución posterior.
- **Estado de limpieza:** la rama remota anterior quedó obsoleta y no contiene cambios funcionales que deban rescatarse. El PR está cerrado y no hay PR abiertos. La referencia Git remota todavía existe; debe eliminarse para cumplir el esquema de una sola rama. No se registra como trabajo activo ni se debe volver a usar.
- **Política:** una sola rama persistente, `main`. No crear ramas nuevas para correcciones; integrar cambios mediante commits pequeños en main y validar cada push.
- GitHub devuelve `protected=false` para las ramas visibles. La protección de `main`, checks obligatorios y bloqueo de force-push siguen pendientes de configuración administrativa; no afirmar que están activos.

### 2.5 Reintegros acumulados por medio de pago: guard integrado y aceptado en main

La inspección de fuentes nativas identificó que el formulario de MyCompany sólo comparaba cada reintegro con el importe original del método. Rubrova amplía ese control mediante el módulo `RubrovaRetailRefundLimits` y un parche acotado del diálogo POS nativo, sin crear pagos ni ledgers paralelos. La implementación quedó integrada en `main` por PR #16 y su alcance probado se detalla al cierre de esta sección:

- `PosDashboardReturnPayment.lsf` calcula `invoicePaid(Bill, PaymentMethod)` sin filtrar explícitamente cobros cancelados. El parche Rubrova calcula el cobro original por método sumando `paid(IncomingPayment, Invoice)` sólo para ingresos activos, y cambia `invalidAmount` para comparar el importe actual con `rubrovaRefundRemaining`, que descuenta egresos activos anteriores enlazados a la misma factura. Se usa la porción aplicada al documento, no el `amount` completo de un cobro que pudiera repartirse entre facturas.
- `SessionPayment.lsf` conserva `paymentMethod(Bill, OutgoingPayment)` y su resumen `paid(Bill, PaymentMethod)`; el guard suma el importe contable normalizado `amount[Debt](OutgoingPayment)` de cada egreso activo, comparable con los cobros aplicados a la factura y válido cuando la moneda origen del pago difiere de la moneda funcional. La macro `defineDocLineRelation` de `utils/Doc.lsf` permite seguir las notas hasta la factura original.
- `OutgoingPaymentCanceled.lsf` define la actividad del egreso como listo o hecho y no cancelado. **El cupo se calcula por egresos activos, no por notas activas.** Cancelar una nota no cancela por sí mismo su pago, así que el dinero que ya salió sigue consumiendo cupo. El cupo sólo se libera cuando el egreso nativo correspondiente también deja de estar activo.
- La regla global `rubrovaRefundedByMethod` suma los pagos de salida activos relacionados con cada factura original y método, y rechaza el exceso dentro del `APPLY`. La pantalla muestra el importe original, el remanente y el límite del valor ingresado.
- El parche de preparación cambia el `APPLY` del diálogo POS nativo a `APPLY SERIALIZABLE`. La documentación de lsFusion 6.x admite ese nivel de aislamiento para una aplicación concreta. La restricción global sigue siendo la regla de integridad; el aislamiento serializable hace que dos confirmaciones que compiten por el mismo cupo no puedan confirmar ambas sobre la misma lectura anterior.

**Historial de integración anterior a la aceptación final (runs #486–#488):** en #486, la prevalidación, Windows y compilación pasaron, pero macOS ARM64 se detuvo por un caption antiguo `invoicePaid(b,pm)` en `RubrovaPOSLocalization`. La corrección quedó en `c865d88`: localización, dependencia, lock y clave española pasaron a usar `rubrovaOriginalPaidForReturn` y `rubrovaRefundRemaining`. El #487 pasó Windows y registró 35/36 pruebas por una expectativa estática obsoleta; se alineó al código vigente en `fd111a1`. El #488 aprobó 36/36 pruebas de extensión, 34/34 pruebas adicionales, Windows y compilación completa. Su smoke ARM64 cargó el módulo del guard, la pantalla de reintegros y la localización; se detuvo al inicializar `RubrovaCISalesFixture:189:26` por `Retail.session` ambiguo entre las variantes de Invoice, Bill y pagos. No se alcanzaron las APIs E2E, las operaciones concurrentes ni la persistencia. La siguiente revisión tipa explícitamente el `Bill` en los dos agregados de egresos de la fixture y agrega regresiones estáticas.

**Evidencia del run #489 (PR head `a7f63b2`; checkout de integración `bf4dbde98e17a0cad2be09ba886b166e86494ee9`):** la prevalidación aprobó 36/36 pruebas, Windows pasó y la compilación completa lsFusion/MyCompany terminó correctamente. El smoke macOS ARM64 detuvo la inicialización antes de ejecutar las APIs E2E. La causa exacta fue `RubrovaCISalesFixture:443:51 use NULL instead of FALSE`: la fixture intentaba asignar `FALSE` a un `DATA BOOLEAN` persistente. El log de lsFusion ya contenía la ubicación, pero el mensaje principal del smoke sólo decía que el supervisor había terminado; durante la limpieza aparecía además un mensaje secundario de cierre que ocultaba el código de salida original. No se alcanzaron login, reintegros, concurrencia, conciliación ni persistencia.

**Cobertura de runtime implementada y ejecutada en el smoke nativo:**

1. Factura original de ARS 1.250: efectivo ARS 500 y tarjeta ARS 750.
2. Primera nota: 0,4 unidades, efectivo ARS 200 y tarjeta ARS 300.
3. Rechazar una segunda devolución de 0,6 unidades que solicita ARS 600 de tarjeta: cada devolución está por debajo de ARS 750, pero el acumulado sería ARS 900.
4. Dos confirmaciones concurrentes de tarjeta por ARS 300: una debe confirmar y la otra rechazarse, porque el cupo antes de la carrera es ARS 450.
5. Completar el remanente con efectivo y tarjeta; los totales confirmados deben cerrar en ARS 500 y ARS 750 respectivamente.
6. Cancelar sólo la nota original no debe liberar cupo mientras sus dos egresos permanezcan activos. Cancelar después los egresos nativos debe liberar exactamente esos importes, permitiendo una nueva devolución dentro del remanente.
7. Conciliar cantidad devuelta, notas activas, estado de egresos, caja/medios y persistencia después del reinicio.

**Resultado intermedio (#495, 27 de noviembre de 2026; [workflow](https://github.com/JavierGrecco/Rubrova/actions/runs/45939652935), HEAD `ca5ff7e`):** preflight 37/37 Node y 34/34 validaciones adicionales, Windows y compilación completa pasaron. El smoke macOS ARM64 volvió a iniciar el servidor y la UI autenticada. El escenario de reintegros mixtos superó exceso acumulado, carrera concurrente, cancelación sólo de la nota (sin liberar cupo), cancelación de los dos egresos (liberando el cupo), conciliación completa y saldos finales: efectivo ARS 1.000, banco ARS 1.000, tres notas/ARS 1.250, cantidad 1 y stock 10. Sin embargo, al continuar con el smoke POS general, el cierre del turno encontró `cashBalance=1000` cuando esperaba cero, aunque ventas y devoluciones del turno conciliaban en ARS 1.250 cada una. **Causa confirmada en fuentes:** `RubrovaCIRetailFixture.lsf` asignaba las mismas `CashAccount` y `BankAccount` a `rubrova-ci` y `rubrova-ci-refund`; MyCompany calcula `Retail.cashBalance(Pos)` desde la cuenta asociada al medio efectivo. El movimiento inicial de ARS 1.000 del escenario de reintegros se reflejó así en el cajón del turno general. No es un fallo del guard ni de la devolución; es contaminación entre fixtures por compartir cuentas. El run terminó antes de reiniciar y comprobar persistencia. La siguiente revisión crea cuentas central, efectivo y banco independientes para la caja de reintegros, y agrega una regresión estática que prohíbe volver a compartirlas. Aún no hay aceptación E2E final.

No extender esta aceptación a terminales reales, adquirentes, pagos mixtos productivos ni QR externo: esta fixture es local y sintética.

**Aceptación e integración final — 2026-11-27:**

- **Commit probado:** `c214e1d1f8ca17a62286aa9e0056d871b69f53bd`.
- **Workflow:** [run #509 / 46022322287](https://github.com/JavierGrecco/Rubrova/actions/runs/46022322287), conclusión `success`.
- **Prevalidación compartida:** success; incluyó regresiones estáticas del guard, contratos de módulos, instalación y pruebas de concurrencia.
- **Windows:** validación de sintaxis PowerShell, success; no equivale a una instalación funcional de Windows.
- **Build:** compilación completa de lsFusion 6.2, cliente GWT y MyCompany 6.2 fijado, success.
- **Runtime:** smoke nativo macOS ARM64 con Java 21, PostgreSQL 18, Tomcat y Chromium, success; inició la instancia, autenticó al administrador y navegó el POS.
- **Aceptaciones funcionales obligatorias:** exceso acumulado por medio rechazado; dos sesiones autenticadas concurrentes con exactamente una confirmación aceptada; cancelar sólo la nota conserva el consumo del cupo mientras los egresos sigan activos; cancelar los egresos nativos libera el cupo; conciliación de factura, notas, pagos, métodos, cuentas, cantidad devuelta y stock; persistencia de esos datos después del reinicio.
- **Fixture ejecutada:** factura ARS 1.250 (efectivo ARS 500 + tarjeta ARS 750); primera devolución ARS 200 efectivo + ARS 300 tarjeta; intento posterior de ARS 600 en tarjeta rechazado porque el acumulado excedería ARS 750; dos solicitudes simultáneas de ARS 300 con ARS 450 disponibles, exactamente una aceptada; devolución válida final que cierra los acumulados en ARS 500 efectivo y ARS 750 tarjeta. Total devuelto ARS 1.250, una unidad, stock final 10.
- **Diferencia con el criterio exploratorio REP-029:** el ejemplo inicial de diseño proponía ARS 300 efectivo + ARS 250 tarjeta en la primera nota. La fixture final utilizó ARS 200 + ARS 300 y luego cerró exactamente los mismos límites originales de ARS 500/750. La aceptación se atribuye a los importes realmente ejecutados y observados en el log, no al ejemplo anterior.
- **Marcadores registrados:** `UI_CUMULATIVE_REFUNDS_OVER_LIMIT_REJECTED`, `UI_CUMULATIVE_REFUNDS_CONCURRENT_SERIALIZED`, `UI_CUMULATIVE_REFUNDS_BILL_CANCEL_DOES_NOT_RELEASE_CAP`, `UI_CUMULATIVE_REFUNDS_PAYMENT_CANCEL_RELEASES_CAP`, `UI_CUMULATIVE_REFUNDS_RECONCILED` y `UI_RESTART_PERSISTENCE_CUMULATIVE_REFUNDS`.
- **Integración:** PR [#16](https://github.com/JavierGrecco/Rubrova/pull/16) se fusionó mediante squash en `main`, commit [`4f16641`](https://github.com/JavierGrecco/Rubrova/commit/4f166410d9ca9c02e570b8b9159167064380bc89). El archivo `RubrovaRetailRefundLimits.lsf` en `main` coincide con el blob probado en la rama del PR. El commit posterior `a13dcc2` dejó vendorizada la transformación de `PosDashboardReturnPayment.lsf` que el run #509 había aplicado y compilado mediante el patcher; el log del build confirma que la transformación se ejecutó y terminó correctamente.
- **Límites de esta aceptación inicial (#509):** Linux x86_64 y Docker/Linux fueron omitidos; Windows sólo tuvo validación sintáctica; el smoke usa cobros y egresos sintéticos en efectivo/tarjeta. La ampliación y corrección de limpieza se validó después en #519. Ninguno de esos runs valida terminal/Postnet real, QR externo, conciliación de adquirentes, ARCA, modo offline ni una jornada productiva. Tampoco sustituyen una prueba local supervisada con datos del comercio.


**Seguimiento REP-041 — limpieza de egresos tras un APPLY rechazado (reparado en #519 y refinado/revalidado en #522):**

- **Hecho nativo:** `PosDashboardReturnPayment.lsf` crea objetos `OutgoingPayment` dentro de `posPayment(Session, Bill)`, confirma la nota y ejecuta `APPLY SERIALIZABLE`. En la rama `IF canceled()` del snapshot anterior, ejecutaba `DELETE IncomingPayment`, una limpieza copiada del flujo de cobro de ventas y de la clase equivocada para el reintegro.
- **Semántica confirmada de lsFusion 6.2:** si una restricción cancela `APPLY`, la transacción se revierte en la base de datos, pero la sesión de cambios se conserva. Los objetos y propiedades pendientes permanecen en el búfer hasta que se limpien o se descarte la sesión. Referencia oficial: [Apply changes (APPLY)](https://docs.lsfusion.org/Apply_changes_APPLY/); [DIALOG y NOMANAGESESSION](https://docs.lsfusion.org/DIALOG_operator/).
- **Riesgo que motivó REP-041:** el diálogo usa `DIALOG ... NOMANAGESESSION`; por tanto, el `APPLY` cancelado conserva los cambios del contexto de la pantalla. Borrar sólo `IncomingPayment` no elimina los `OutgoingPayment` recién creados. Si después se vuelve a aplicar el contexto, esos egresos podrían quedar contabilizados aun cuando la nota se haya devuelto a borrador. El run #509 no cubrió este subcaso; la regresión añadida después reprodujo la limpieza dentro del mismo contexto de trabajo.
- **Auditoría comparativa de los flujos vecinos:** el cobro de ventas en `PosDashboardPayment.lsf` crea `IncomingPayment` y elimina esa misma clase si su APPLY es rechazado; allí el tipo eliminado es correcto. Los depósitos y retiros del cajón en `PosDashboardCash.lsf` aíslan cada operación dentro de `NEWSESSION`, por lo que el contexto fallido se descarta al cerrar esa sesión. El desajuste específico estaba en el diálogo de devolución, que crea `OutgoingPayment` sin aislarlo en un `NEWSESSION` y eliminaba la clase de cobro.

- **Corrección incorporada en main:** el primer arreglo cambió `IncomingPayment` por `OutgoingPayment` y quedó aceptado en #519. La revisión `3c0d49e` afinó el `DELETE` a `DELETE OutgoingPayment p WHERE SET(p IS OutgoingPayment) AND paymentMethod(b, p);`, limitando el alcance al comprobante que se intentaba confirmar. El patcher reconoce de forma explícita el upstream original y el estado Rubrova previo con eliminación amplia; sólo migra esos dos estados exactos y falla cerrado ante estados parciales o ambiguos. La fuente vendorizada y la fixture de runtime quedaron sincronizadas.
- **Regresión funcional ejecutada en #519:** la fixture intenta devolver otros ARS 600 de tarjeta después de haber reintegrado ARS 300; el `APPLY SERIALIZABLE` es rechazado por la restricción acumulada (ARS 900 > ARS 750). La prueba comprueba que, tras la rama de limpieza y el nuevo `APPLY` de la nota como borrador, los únicos egresos activos continúan siendo uno de efectivo por ARS 200 y uno de tarjeta por ARS 300. El inspector registra `UI_CUMULATIVE_REFUNDS_REJECTED_APPLY_CLEANED_UP=true`; el smoke nativo exige ese marcador.
- **Regresión del refinamiento (#522):** se agregó `test_legacy_broad_cleanup_is_narrowed_to_the_current_refund_bill`; el patcher quedó protegido por 7/7 pruebas unitarias. El run #522 reejecutó la prevalidación compartida, el build completo, el smoke nativo macOS ARM64 y el flujo de incorporación de fuentes fijadas sobre `3c0d49e`.
- **Límite de cobertura todavía abierto:** la fixture llama APIs autenticadas del runtime para producir/conciliar el rechazo y no equivale al clic literal en la grilla de ventas `si`, la acción `return(s,si)` y el diálogo `posPayment(s,b)`. #523 inspeccionó la grilla y el botón visible; la primera búsqueda de selector dio cero porque el inspector incluyó un espacio inexistente en el atributo DOM. REP-042 corrige ese falso negativo y exige una fila seleccionada junto a la acción visible/habilitada. No se ejecuta todavía el clic: el escenario llega a esta pantalla después de que la fixture API ya devolvió por completo esa factura.
- **Aceptación #519:** run [46031893977](https://github.com/JavierGrecco/Rubrova/actions/runs/46031893977), `success`, sobre `91b8e85f1c5d88ca99de1e4e79b8f007c990a0c0`. Jobs aprobados: prevalidación compartida, validación PowerShell, build/paquete de `server.jar`, `logics.jar` y `client.war`, y smoke nativo macOS ARM64. La prevalidación informó 37/37 y 34/34 pruebas Node, más suites Python de 10, 6, 20 y 9 pruebas; validaciones de loopback y scripts pasaron. La compilación Maven finalizó `BUILD SUCCESS`.
- **Resultado del rechazo:** `UI_CUMULATIVE_REFUNDS_OVER_LIMIT_REJECTED=true` y `UI_CUMULATIVE_REFUNDS_REJECTED_APPLY_CLEANED_UP=true`. La API devolvió `activeCashRefundCount=1`, `activeCashRefundAmount=200`, `activeCardRefundCount=1`, `activeCardRefundAmount=300`; el intento de ARS 600 fue rechazado con el mensaje de la restricción global, no por saldo insuficiente.
- **Concurrencia y cancelaciones:** `UI_CUMULATIVE_REFUNDS_CONCURRENT_SERIALIZED=true` (una de dos solicitudes de ARS 300 aceptada y la otra rechazada); `UI_CUMULATIVE_REFUNDS_BILL_CANCEL_DOES_NOT_RELEASE_CAP=true`; `UI_CUMULATIVE_REFUNDS_PAYMENT_CANCEL_RELEASES_CAP=true`.
- **Conciliación final antes y después del reinicio:** `activeReturnCount=3`, `activeReturnAmount=1250`, `returnedQuantity=1`, efectivo reintegrado ARS 500, tarjeta ARS 750, `onHand=10` y saldos finales de las cuentas sintéticas ARS 1.000 cada una. Los mismos valores se comprobaron mediante `UI_RESTART_PERSISTENCE_CUMULATIVE_REFUNDS=true` después de reiniciar el servidor.
- **Smoke e interfaz:** `RUBROVA_NATIVE_UI_SMOKE=passed`, `RUBROVA_NATIVE_DEMO_ACCEPTANCE=passed`, `RUBROVA_NATIVE_SMOKE=passed` y cierre limpio del supervisor. La comprobación de demostración sólo acepta sesión de caja abierta y un único resultado de catálogo; no agrega producto al recibo ni ejecuta cobro.
- **Alcance exacto del E2E de reintegros:** `verify_cumulative_refunds()` invoca endpoints autenticados de la fixture LSF (`rubrovaTestCumulativeRefundsApi`, carrera, cancelaciones y finalización). El runtime es real y carga la fuente nativa compilada, pero el escenario de rechazo/limpieza no pulsa literalmente las acciones de pantalla `return(s,si)` y `posPayment(s,b)`. La fixture reproduce la secuencia de creación de egresos, `APPLY SERIALIZABLE`, rechazo, limpieza y reaplicación. La prueba de botón a botón del diálogo nativo queda como el siguiente endurecimiento de interfaz; no confundir el marcador de fixture con una homologación visual del diálogo.
- **Límites de aceptación:** Linux x86_64 y Docker/Linux se omitieron; Windows sólo pasó sintaxis PowerShell, no instalación funcional. Las devoluciones usan fixtures sintéticas con efectivo/tarjeta y documentos/ledgers nativos. No validan terminal/Postnet real, QR externo, conciliación de adquirentes, ARCA, modo offline, ni una jornada productiva.

### 2026-11-27 — REP-042 — Falso negativo al localizar la acción nativa «Devolver»

- **Evidencia original:** run [#523](https://github.com/JavierGrecco/Rubrova/actions/runs/46044560960), commit `da3eb820426ab510a90494d906d331323ff4147d`. Prevalidación, validación Windows, compilación lsFusion/MyCompany y smoke nativo macOS ARM64 pasaron.
- **Hecho observado en runtime:** la pantalla `Ventas del turno` mostró una grilla `GRID(si)` visible con una fila `HRD/000001`, importe ARS 1.250. La inspección completa de botones encontró una acción visible `Devolver` con el contenedor exacto `PROPERTY(return(s,si))`, clase visual `btn-warning`.
- **Causa del falso negativo:** el inspector consultaba `PROPERTY(return(s, si))`, agregando un espacio después de la coma. La cadena de atributo `lsfusion-container` generada por el cliente GWT no contiene ese espacio. El conteo cero era un defecto del selector de prueba; no era evidencia de que MyCompany omitiera la acción.
- **Corrección en el inspector:** usar el atributo exacto observado `PROPERTY(return(s,si))`; exigir una única grilla visible, una fila de venta y una fila seleccionada; exigir que la acción nativa exista, esté visible, esté habilitada y no tenga clase `is-readonly`. La lista de diagnóstico queda limitada a botones con `lsfusion-container` para que la salida sea accionable y no reproduzca los 201 controles genéricos.
- **Regresión y contrato CI:** el test estático exige el selector sin espacio y sus validaciones de visibilidad/habilitación. El smoke nativo requiere `UI_SESSION_RETURN_ACTION_FOUND=true`, `UI_SESSION_RETURN_ACTION_VISIBLE=true` y `UI_SESSION_RETURN_ACTION_ENABLED=true`; el marcador genérico de inspección ya no basta por sí solo.
- **Límite importante:** #523 llegó a la grilla después de completar por API las devoluciones parciales que consumen toda la cantidad de la factura. Por eso no se pulsó `Devolver` sobre esa fila ni se creó una nota vacía/duplicada. Este cambio corrige y fortalece la detección de interfaz; no representa todavía un test de clic en la acción, apertura de `posPayment(s,b)`, selección de medio ni confirmación del reintegro.
- **Estado del arreglo:** el código, la regresión y el manual se actualizan en este commit. La aprobación de runtime del selector corregido queda pendiente del siguiente workflow; hasta entonces, la acción está observada en #523, pero no se declara cerrada la cobertura UI de devolución.

### 2026-11-27 — REP-043 — Clic UI de devolución y descarte seguro del borrador

- **Base aceptada:** run [#524](https://github.com/JavierGrecco/Rubrova/actions/runs/46047336284), SHA `3bdb3710c5fd13f58b3206c4995687acc1fc3681`. Confirmó en macOS ARM64 una grilla de ventas, una fila seleccionada y la acción nativa `PROPERTY(return(s,si))` única, visible y habilitada.
- **Cobertura añadida al inspector:** antes de ejecutar las fixtures API que devuelven por completo la factura, el smoke pulsa realmente `Devolver`, espera `GRID(bl)`, exige una línea correspondiente al producto de prueba y comprueba que `PROPERTY(posPayment(s,b))` esté presente, visible y habilitada.
- **Descarte controlado:** no se confirma el reintegro en este paso. Se usa el botón nativo `Nueva venta`, alias upstream de `newReceipt(s)`, que empieza con `CANCEL`; luego se exige que reaparezca `GRID(l)`.
- **Conciliación antes/después:** la API nativa de turno debe conservar sesión abierta, una venta ARS 1.250, cero devoluciones y saldo de efectivo ARS 1.250. El ledger de inventario debe conservar entrada 10, salida 1 y existencia 9. Cualquier Bill contabilizado o cambio de caja/stock hace fallar el smoke.
- **Marcadores nuevos obligatorios:** `UI_RETURN_ACTION_CLICKED=true`, `UI_RETURN_DRAFT_GRID_RENDERED=true`, `UI_RETURN_DRAFT_PAYMENT_ACTION_PRESENT=true`, `UI_RETURN_DRAFT_DISCARDED=true` y `UI_RETURN_DRAFT_NO_LEDGER_EFFECT=true`.
- **Límite:** esta iteración valida el clic de la acción y el ciclo de vida del borrador sin confirmar reintegro. El formulario `posPaymentReturn`, los importes por efectivo/tarjeta y el APPLY/conciliación del egreso real siguen pendientes de prueba UI.

## 3. Qué incorporamos: versiones, alcance y composición

### 3.1 Versiones y procedencia

| Componente | Versión | Commit fijado | Licencia | Carpeta |
|---|---|---|---|---|
| lsFusion | 6.2 | dd4dbe5bf9b136e73e18fe25d741253929324350 | LGPL-3.0 | vendor/platform |
| MyCompany | 6.2 | d21ca6978717b98b6300d90267f9767db7414008 | Apache-2.0 | vendor/mycompany |

Los locks registran 1.335 archivos MyCompany, incluidos 800 módulos LSF, y 4.887 archivos lsFusion, incluidos 3.330 Java sources. Es inventario de snapshots, no prueba individual de cada módulo/fuente. El runtime smoke ha cargado 722 módulos en una composición; no se deben presentar como probados todos los 800 módulos por ese hecho.

build/rubrova/pom.xml compila desde el código versionado en Rubrova. El reactor lsFusion contiene build, api, desktop-client, server y web-client.

### 3.2 Composición funcional principal

MyCompany.lsf incluye servicios transversales y dominios: Eval, ProcessMonitor, Backup, Chat, Documentation, MasterDataP, Inventory, Invoicing, InvoicingInventory, Purchase, Sales, Retail, Manufacturing, ProjectManagement, HumanResources, CRM, Fleet, BillReceiptCost y BillReceiptCostService.

RubrovaCustom.lsf en main requiere:
- MyCompany
- RubrovaPOSLocalization
- RubrovaIntegrationResilience
- RubrovaPaymentTerminals
- RubrovaReplenishmentExport

RubrovaRetailReturns y RubrovaRetailRefundLimits están requeridos por RubrovaCustom. El primero extiende el hook nativo CreditNote.fill y aporta la normalización del importe del egreso; el segundo implementa el tope acumulado por factura y método y la regla global. Los módulos regionales RU/PL/BG están en el snapshot pero no se cargan automáticamente en el core argentino.

### 3.3 Regla reuse-first

Antes de construir un módulo, clase, ledger o API:
1. Encontrar el propietario nativo.
2. Seguir el circuito desde la UI/acción al documento y líneas.
3. Seguir estados, constraints, pagos, movimientos físicos/financieros, costos y reportes.
4. Identificar el punto de extensión correcto.
5. Reutilizar el comportamiento nativo, agregar únicamente lo que falta.
6. Probar el circuito completo.
7. Sólo justificar una entidad propia si posee un concepto, dueño y ciclo de vida diferentes.

No crear ledgers paralelos de stock, caja, cuentas por cobrar/pagar, facturación, devoluciones ni costos.

### 3.4 Decisión de composición: dominios compartidos y perfiles sectoriales

**Decisión vigente:** Rubrova se construye con dominios funcionales compartidos y perfiles sectoriales compuestos. Retail, Supermercado, Rotisería y Panadería no son ERP separados: usan los mismos propietarios de catálogo, socios, unidades, precios, ventas, pagos, caja, inventario, compras, costos, fiscalidad y analítica. Producción alimentaria es una capacidad especializada reutilizable por Rotisería y Panadería; cada perfil aporta sus procesos, reglas y experiencia, no una copia del motor.

La regla operativa es distinguir:
- **Fundaciones:** identidad, organización, permisos, configuración, auditoría y contexto de sucursal/caja/dispositivo.
- **Dominios compartidos:** cada uno posee sus hechos y estados. POS coordina la interacción; no es propietario de ventas, pagos ni stock.
- **Capacidades sectoriales:** producción, trazabilidad alimentaria y servicio gastronómico se activan cuando el perfil las necesita.
- **Perfiles:** combinan capacidades y políticas. No son equivalentes a BusinessUnit, Branch ni SalesChannel.
- **Analítica e inteligencia:** consumen hechos y proyecciones conciliables; nunca se convierten en una segunda autoridad transaccional.
- **Adaptadores:** aíslan ARCA, adquirentes, hardware, canales y transportistas detrás de contratos reemplazables.

La dirección, matriz de propiedad, reglas de dependencia y composición por perfil se mantienen en [Arquitectura modular distribuida](DISTRIBUTED_MODULAR_ARCHITECTURE.md) y se resumen en el [Mapa de capacidades](PRODUCT_CAPABILITY_MAP.md). Es una decisión lógica; no obliga a dividir MyCompany/lsFusion en microservicios. La composición nativa integrada sigue siendo válida mientras conserve autoridad única, contratos soportados, integridad y recuperación.

**Reglas de diseño obligatorias:**
1. Un hecho y su ledger tienen un único propietario; los demás módulos consultan o solicitan cambios al dueño mediante capacidades nativas y contratos.
2. Un perfil puede activar políticas, formularios y flujos, pero nunca escribir directamente en el ledger de otro dominio.
3. La reutilización exige el mismo concepto y las mismas invariantes. No se crea una abstracción genérica sólo porque dos pantallas sean parecidas.
4. Las fundaciones no se convierten en un módulo gigante; los dominios especializados conservan sus reglas.
5. Los informes, modelos y componentes de IA son de lectura frente a ventas, pagos, caja, inventario, costos y fiscalidad. Las recomendaciones requieren explicación, permiso y confirmación.
6. La captura histórica y las dimensiones de organización, entidad legal, unidad de negocio, sucursal, depósito, caja, usuario, dispositivo y canal se contemplan desde el primer flujo, aunque el MVP opere en una sola sucursal/caja/depósito.

---

## 4. Cómo interactúan los módulos y cómo se extienden

### 4.1 Módulos LSF dentro de la misma instancia

Los módulos de MyCompany/lsFusion no son microservicios separados. Se cargan en una instancia lógica y cooperan mediante REQUIRE, CLASS, propiedades, acciones, eventos, constraints y extensiones abstractas. No deben comunicarse por HTTP entre sí cuando ya participan de la misma instancia.

HTTP/API, webhooks, archivos y procesos independientes se reservan para dispositivos, integraciones externas o consumidores fuera del runtime.

### 4.2 Contratos de módulo

- MODULE identifica la unidad lógica.
- REQUIRE declara dependencia y orden de inicialización; no crea un servicio remoto.
- CLASS identifica el tipo de agregado/objeto.
- DATA crea una propiedad almacenada; DATA LOCAL es temporal y su duración depende de la sesión.
- Propiedades calculadas expresan relaciones/cálculos; no duplicar sus resultados en la UI.
- ABSTRACT define un contrato extensible.
- Acción abstracta se extiende con + / ACTION+ y una firma compatible.
- Propiedad abstracta se extiende con +=.
- Acción concreta no se convierte automáticamente en hook por pertenecer a un módulo requerido.
- EXTEND FORM cambia la interfaz, no sustituye las reglas server-side.
- CONSTRAINT protege invariantes y puede cancelar APPLY.

Para cada hook documentar firma, parámetros, tipo de acción (LIST/MULTI/CASE), selección, multiplicidad, orden, condición, sesión/transacción y efectos en documentos/ledgers.

### 4.3 APPLY, CANCEL, NEWSESSION y NESTEDSESSION

- APPLY valida restricciones y trata de confirmar los cambios del ciclo de sesión.
- Si una constraint cancela APPLY, se revierten los cambios persistentes de esa transacción.
- CANCEL no equivale a anular un documento ya contabilizado; elimina cambios no confirmados del contexto correspondiente.
- NEWSESSION abre un nuevo ciclo; las propiedades locales normales pueden reiniciarse.
- NESTEDSESSION permite trabajar con cambios/locales anidados que pueden volver al contexto padre.
- DATA LOCAL NESTED es útil para pasar una marca transitoria al padre luego de un APPLY cancelado dentro de NEWSESSION.

**Lección de PR #13:** no guardar la evidencia durable del rechazo dentro de la misma transacción que esperamos que se revierta. Detectar canceled(), transportar el resultado al padre con LOCAL NESTED y persistir la evidencia en una transacción limpia posterior si hace falta consultarla después.

**Efectos externos:** las acciones dentro de una transacción pueden repetirse por conflictos/reintentos. No colocar cobros externos, emisión fiscal irreversible, impresión no repetible o publicación de webhook dentro de un APPLY susceptible de retry. Guardar intención/idempotency key, ejecutar el efecto externo fuera de ese bloque y reconciliar su resultado.

---

## 5. Contratos de datos y flujos de negocio

### 5.1 Catálogo, producto y socio

**Propietario:** MyCompany MasterData. El catálogo nativo contiene Item/Product/Service, categorías jerárquicas, variantes, SKU, barcode, atributos, UOM, imágenes, Partner, clientes/proveedores, contactos, empresas, empleados, ubicaciones, moneda y tipos de cambio.

Un ID de un marketplace o integración es una referencia externa, no una identidad duplicada. Extender objetos nativos; no crear otra tabla de productos/clientes/proveedores salvo que represente un concepto realmente distinto.

### 5.2 Venta, pago y sesión POS

**Propietarios:** Retail + Invoicing.

Flujo:
1. Pos es una caja lógica.
2. Session es el turno de esa caja; openedSession/openSession evitan dos sesiones abiertas simultáneamente para el mismo POS.
3. Una venta crea Invoice e InvoiceLine.
4. El cobro genera IncomingPayment asociado a la factura y PaymentMethod.
5. SessionPayment agrega los ingresos por medio y descuenta los egresos asociados a devoluciones.
6. Los movimientos de depósito/retiro son hechos financieros separados.
7. El cierre de sesión no equivale a arqueo físico.

Efectivo recibido, vuelto y pago neto son magnitudes diferentes. Los pagos mixtos se conservan separados por medio. No modificar el pago original para representar el arqueo o una diferencia.

### 5.3 Devolución, reintegro y reingreso físico

**Propietarios nativos:** CreditNote/Bill, OutgoingPayment, BillReceipt/Receipt e Inventory ledgers.

Flujo:
1. La nota de crédito es Bill y mantiene relación con Invoice.
2. BillLine conserva relación con InvoiceLine.
3. CreditNote.returned(InvoiceLine) suma cantidades de devoluciones de Bills activos.
4. checkReturnedQuantity en InvoiceType protege la cantidad acumulada y puede cancelar APPLY.
5. OutgoingPayment registra el reintegro, vinculado al Bill y PaymentMethod.
6. La recepción física es otro documento. BillReceipt puede crear Receipt automáticamente según autoCreateReceipt.
7. ReceiptInvLedger materializa la cantidad efectivamente recibida en el inventario físico.

No confundir nota de crédito (compensación comercial/fiscal), reintegro (salida de dinero) y recepción física (entrada de mercadería).

**Tipos:** CreditNoteReceiptInitial asigna receiptType='return' tanto a creditnote como a retailreturn, pero activa autoCreateReceipt sólo para retailreturn. Por tanto no asumir que toda nota de crédito repone stock.

**Reintegro por medio:** el control upstream de MyCompany compara el reintegro individual con el pago original por método. Rubrova agrega `RubrovaRetailRefundLimits`: calcula los cobros aplicados y activos por método, resta los egresos nativos activos de notas anteriores vinculadas a la misma factura y aplica un `CONSTRAINT` global al acumulado. El diálogo POS muestra cobrado original y saldo reintegrable; la confirmación se parchea a `APPLY SERIALIZABLE`. La aceptación E2E de efectivo/tarjeta sintéticos, exceso acumulado, dos confirmaciones concurrentes, cancelaciones y persistencia quedó registrada en REP-030 y run #509. Esto no acredita reembolsos externos reales ni QR.

**Anomalía a investigar:** el bloque de cancelación de PosDashboardReturnPayment elimina IncomingPayment, mientras que el bloque de confirmación crea OutgoingPayment. No parchear upstream hasta demostrar si la cancelación de sesión revierte automáticamente el egreso o deja residuos.

### 5.4 Inventario físico, reservas y disponible

**Propietarios:** Inventory.InvLedger y Inventory.ResLedger.

InvLedger:
- inQuantity suma movimientos activos, aceptados, cuya ubicación destino y producto coinciden;
- outQuantity suma movimientos activos con ubicación origen coincidente;
- onHand = inQuantity − outQuantity;
- onHandB/prevOnHandB dan magnitudes históricas.

ResLedger:
- expected representa reservas entrantes negativas como magnitud positiva;
- reserved agrega reservas positivas;
- planned suma reservas firmadas que no tienen skipAvailable;
- available = onHand − planned.

No confundir onHand físico, available, reserved bruto, expected entrada esperada y planned reserva neta. Una transferencia no aceptada sigue excluida de la existencia del destino. increaseAvailableStock determina si determinadas recepciones esperadas afectan el disponible.

### 5.5 Stocktake/ajuste de mercadería

**Dueño nativo:** Adjustment, AdjustmentLine, AdjustmentList, AdjustmentListLine, InvAdjustment y luego InvLedger.

Circuito:
1. Crear Adjustment para ubicación/tipo/categoría.
2. Cargar theoreticalQuantity usando prevOnHandB(location, product, dateTime(adjustment)).
3. Marcar inProgress con markAsToDo.
4. Cargar realQuantity directamente o por hojas separadas.
5. difference = realQuantity − theoreticalQuantity.
6. Validar; InvAdjustment transforma la diferencia en movimiento de Inventory.InvLedger.

No desarrollar otro motor de stocktake. Extender el existente con conteo ciego, zona/operador, reconteo, tolerancias, aprobación, evidencia y auditoría.

**Semántica comprobada por fuente y documentación del lenguaje:**

1. `AdjustmentListSearch.setRealQuantity(a,p,loc,q)` recibe una cantidad `NUMERIC[16,3]` y usa `IF q THEN` en las ramas de actualización/creación; el `ELSE` elimina la línea. En lsFusion, una condición se cumple cuando su valor no es `NULL`, no cuando el número es distinto de cero. Por eso `q=0` es un valor presente y entra en la rama de guardar; el borrado corresponde a `q=NULL`. Ver la documentación v6 de [IF ... THEN](https://docs.lsfusion.org/v6/IF_..._THEN_action_operator/) y [operadores de selección](https://docs.lsfusion.org/v6/Selection_CASE_IF_MULTI_OVERRIDE_EXCLUSIVE/).
2. `AdjustmentList.listRealQuantity` agrega las filas de las hojas por (Adjustment, Product, Location). Una fila existente cuya cantidad sea cero mantiene una fila para ese agregado; una colección sin filas puede, en cambio, producir un agregado `NULL`. `Adjustment` crea/actualiza la línea principal desde ese agregado; `AdjustmentDone` calcula `difference = realQuantity - theoreticalQuantity` y genera `InvAdjustment` cuando corresponde.
3. `Adjustment.fill` filtra con `level(...) AND onHand(location, product)`. Esa condición de lsFusion prueba que `onHand` no sea `NULL`; no es un filtro `onHand > 0`. Un saldo numérico cero no se excluye por ser cero. Los productos cuyo `onHand` resulte `NULL` sí pueden quedar fuera del autollenado; probar especialmente productos sin movimientos y decidir cómo incorporarlos a un conteo amplio.
4. **Corrección de auditoría:** la hipótesis anterior de que `IF q THEN` trataba `0` como falso era incorrecta y se retira. No se debe parchear `AdjustmentListSearch` con `IS NOT NULL` ni crear lógica paralela. El fuente vendorizado se restauró byte por byte al original fijado; queda pendiente una prueba de runtime de `q=0`, `q=NULL`, agregado en hojas y `Fill` para convertir la semántica documentada en evidencia de instalación.

**Pruebas imprescindibles:** capturar por barcode cero en una hoja sin línea y con línea existente; probar `NULL` como borrado; verificar que una fila cero se conserva y propaga a la línea principal y `difference=-teórico`; probar el efecto de validación/InvLedger en una ubicación aislada; probar `onHand=0` no nulo frente a `onHand=NULL`/sin movimientos; además varias hojas, dos ubicaciones, cambios de stock tras la fecha teórica, reconteo, cancelación, doble validación, permisos, lotes, costo y persistencia.

### 5.6 Compras, recepciones y costo de inventario

PurchaseOrder es el compromiso de compra. Receipt es la recepción, ReceiptResLedger puede representar entrada esperada y ReceiptInvLedger representa cantidad física efectivamente completada. Bill es factura proveedor y BillReceipt enlaza factura con recepción y costo.

Cantidades pedidas, reservadas, esperadas, aceptadas, recibidas y facturadas son hechos distintos. Conservar los vínculos a las líneas originales; no usar cantidad pedida como si fuera recibida.

### 5.7 Costos, valoración y margen

Separar siempre:
- ItemCost: costo planificado/histórico por producto/fecha.
- CostLedger: costo real de movimientos físicos; métodos standardPrice, AVCO y FIFO.
- SalesLedger: hechos comerciales para ingresos, impuestos, costo y markup/margen.

Reutilizar ReceiptCost, ShipmentCost, AdjustmentCost, BillReceiptCost, BillReceiptCostService y ManufacturingOrderCost. El costo de flete/servicio puede distribuirse por importe, costo planificado, precio de venta, peso, volumen o cantidad.

SalesLedgerInvoiceShipment aporta costo de ShipmentLine; SalesLedgerBillReceipt aporta el costo real de ReceiptLine para devoluciones. No usar sólo costo planificado cuando exista costo real vinculado.

**Riesgo FIFO prioritario:** CostLedger.calculateCost() ordena los movimientos de salida marcados para recalcular por fecha y producto. Para cada salida busca capas InCostLedger de igual ubicación/producto y reparte cantidades no costeadas, pero en las dos ramas de asignación FIFO aparece comentado dateTime(il) <= dateTime(ol). Por lo tanto, al recalcular un conjunto que contiene una salida anterior y una entrada posterior, la consulta de capas no impide estáticamente consumir esa entrada futura. Es un riesgo reproducible en principio, no un bug runtime confirmado; hay que establecer la política de inventario negativo/backdating antes de corregir.

Test FIFO: misma ubicación/producto; salida anterior a entrada; entrada anterior a salida; capas con costos distintos; inventario negativo transitorio; transferencias; backdating; recalcular desde fecha; comparar consumo por capa, amount(OutCostLedger), precio unitario y margen de SalesLedger. Definir qué debe suceder ante salida anterior a recepción antes de corregir fuente upstream.

SalesLedger.costAmount es ABSTRACT VALUE con implementación planificada y extensiones de costo real. No suponer suma o selección de valores sin probar lsFusion 6.2. Cubrir factura no despachada, parcialmente despachada, completamente despachada y devoluciones sin/con Receipt.

### 5.8 APIs nativas

| API nativa | Aporta | Límite |
|---|---|---|
| MasterData.getItems | Catálogo, barcode, categoría, UOM, país, imagen/desc opcional | Filtros y volumen por probar |
| MasterData.getCategories | Categorías y jerarquía | Identidad y vigencia por versionar |
| MasterData.getItemAttributes | Atributos por producto | Esquema dinámico/opcional |
| Sales.getPrices | Precio por tipo/lista/fecha | Moneda, impuestos, UOM y vigencia |
| Inventory.getInventory | onHand por producto/ubicación | No es available; el filtro `onHand(...)` excluye valores NULL, no saldos numéricos cero |
| Sales.newOrders | Crear pedido desde JSON | Create-only por número; si existe lo ignora, no upsert |
| Sales.deleteOrders | Borrar pedido | Sólo borrador |
| ProjectManagement.getTasks/addTasks | Consultar/crear/actualizar tareas | IDs y relaciones; idempotencia externa no garantizada |

Empezar por API nativa; wrapper sólo cuando falte schemaVersion, idempotency key, cursor/paginación, correlación, upsert, reconciliación, permisos o proyección. No usar @@noauth ni EVAL para integraciones ordinarias.

### 5.9 Seguridad, permisos y acceso a ubicaciones

Security implementa usuarios, roles y permisos de navegación, formularios, propiedades y acciones. LocationEmployee.hasAccess usa jerarquía de ubicaciones.

**Regla importante observada:** si el empleado no tiene ninguna fila explícita de hasAccess, countLocationAccess=0 y las expresiones conceden acceso a todas las ubicaciones. defineDocLocationAccess sólo se aplica a documentos donde el macro está invocado; no es autorización universal de filas ni protege automáticamente todas las APIs.

Probar usuarios sin filas, permisos de padre/hijo, denegaciones, varias compañías, cada documento y cada API desde el servidor. Ocultar botones no protege datos.

Eval es un intérprete privilegiado; no exponer a usuarios o integraciones ordinarias.

### 5.10 Scheduler, monitor y backups nativos

Scheduler permite periodicidad, ventanas, timeout y logging; no es una cola durable. Si la PC está apagada no se ejecuta. ProcessMonitor aporta SQL, procesos, locks y stack. Backup nativo necesita scheduler activo y rutas/binaries correctos; comprobarlos por instalación.

El análisis de PostgreDataAdapter.customRestoreDB detectó riesgo: un IOException durante pg_restore puede devolver el nombre de una DB temporal como si existiera resultado. La importación selectiva posterior escribe por tabla con APPLY repetidos. Un restore parcial no debe tratarse como éxito. Falta reproducir el fallo y proteger atomicidad/limpieza.

El backup Rubrova de PostgreSQL usa manifest/checksum y restaura en DB nueva sin sobrescribir la activa. Es sólo DB: adjuntos, documentos externos, imágenes, binarios, secretos, certificados, instaladores y configuración runtime deben cubrirse aparte. La recuperación completa necesita copia off-device y prueba en PC nueva.

### 5.11 Integraciones regionales

El snapshot incluye raíces RU/PL/BG pero no una raíz ARCA argentina. ATOL, Wazzup, EnterpriseData, KSeF, CRPT, WMS y telefonía son patrones de arquitectura, no integraciones argentinas listas. WazzupWebhook usa @@noauth y registra body; no copiar ese patrón sin firma, deduplicación durable y política de PII. El driver ATOL no es un adapter fiscal argentino.

---

## 6. Contratos externos comunes

Toda API define endpoint/método, versión, autenticación/autorización, productor/propietario, claves, correlación, esquema, tipos, ausencia/NULL/cero/empty, moneda, unidad, precisión, zona horaria, fechas de ocurrencia/registro, límites, timeouts, errores, idempotencia y reconciliación.

Una respuesta HTTP 200 es sólo transporte. Validar Content-Type, cuerpo, estructura, tipos y semántica de cada campo.

Un evento representa un hecho ocurrido. Debe incluir eventId, tipo, versión, emisor, occurredAt, agregado origen y correlationId. Asumir entrega al menos una vez y deduplicar durablemente. Manejar mensajes duplicados, tardíos y fuera de orden; permitir replay/reconciliación.

Un timeout puede ocurrir después de que el proveedor aceptó el cobro. No repetir a ciegas. Persistir PaymentIntent/Attempt y la clave de idempotencia antes del llamado externo; consultar estado/reconciliar antes de reintentar.

Estado actual:
- RubrovaIntegrationResilience clasifica incidencias HTTP y tiene helper GET con timeout; no es cliente POST genérico ni cola de reintentos.
- RubrovaPaymentTerminals guarda cuentas, terminales, asignaciones, intenciones, intentos, eventos, reintegros y liquidaciones; no efectúa cobros reales ni tiene bridge/webhook completo.
- RubrovaReplenishmentExport es autenticado y de sólo lectura.
- RubrovaPOSLocalization amplía UI/captions sin sustituir lógica nativa.
- RubrovaRetailReturns ya está integrado en `main` mediante PR #15. RubrovaRetailRefundLimits es una extensión distinta y sigue en revisión dentro del PR #16.

---

## 7. Mapa de propiedad de datos

| Dato | Dueño | Consumidores | Regla |
|---|---|---|---|
| Producto, categoría, barcode, UOM | MasterData | POS, ventas, compra, BI | Identidad maestra única |
| Venta/lineas | Invoice/InvoiceLine + Retail | pago, despacho, reportes | Venta no es pago ni despacho |
| Caja/turno | Pos/Session | POS, pago, cierre | Turno no es caja física |
| Cobro | IncomingPayment | factura, SessionPayment, conciliación | Un registro por medio/operación |
| Devolución | CreditNote/Bill y líneas | reintegro, recepción, ventas | Respetar cantidad original |
| Reintegro | OutgoingPayment | Bill, PaymentMethod, caja | No reescribir cobro original |
| Stock físico | InvLedger | available, reportes, reposición | Sólo movimientos activos/aceptados |
| Reservas | ResLedger | available y reposición | Conservar signo y skipAvailable |
| Stocktake | Adjustment/InvAdjustment | InvLedger y costos | real − teórico |
| Costo físico | CostLedger | SalesLedger/valuación | Método/capa/fecha explícitos |
| Costo planificado | ItemCost | estimación/fallback | Nunca presentarlo como real |
| Margen | SalesLedger | BI/reportes | Preservar fuente de costo |
| Snapshot de reposición | Adaptador Rubrova | Planificador | Proyección derivada; no escribe al ERP |

Las claves de intercambio del export de reposición no son necesariamente PK: inventario por productId+locationId; línea de venta por número+índice; recepción por número+índice; múltiples ShipmentLine se agrupan por Sales.OrderLine. No asumir unicidad global fuera del documento/serie/compañía probados.

---

## 8. Registro de riesgos y prioridades vigentes

### P0 — primero, antes de ampliar el circuito comercial

1. **Devolución parcial:** diagnosticar cuerpo 5-byte y Content-Type; investigar Bill.amount y OutgoingPayment.amount; probar dos credit notes, rechazo real, egresos correctos, Receipt, InvLedger, neto por método, acumulado de reintegros, cancelación y reinicio.
2. **Stocktake: aceptación runtime de NULL/cero y selección Fill:** probar que q=0 se crea/actualiza, q=NULL limpia y una hoja con cantidad cero se agrega al Adjustment padre; comprobar `difference`, InvAdjustment e InvLedger en ubicación aislada. Diferenciar `onHand=0` (valor presente) de `onHand=NULL` (sin balance derivado) en el autollenado y definir cómo agregar productos sin movimientos.
3. **FIFO temporal:** reproducir salida anterior a entrada; definir semántica; sólo entonces cambiar algoritmo y test.
4. **SalesLedger costo real:** probar sin/partial/full shipment y devoluciones sin/con receipt; confirmar selección/semántica de ABSTRACT VALUE.
5. **Restore selectivo:** fallo pg_restore, fallo por tabla, import parcial y cleanup; error inequívoco, sin DB temporal huérfana ni aplicación parcial.
6. **Permisos por ubicación:** probar APIs y documentos con usuarios sin filas, scope padre/hijo/denegación y varias compañías.

### P1 — operación local

- Prueba en Mac físico Apple Silicon.
- Instalación limpia, doctor, login, venta, devolución, cierre, reinicio, backup y restore.
- Offline con egress bloqueado.
- Arqueo físico efectivo (teórico vs contado, diferencia/motivo/cajero/supervisor) separado de SessionPayment.
- Vuelto, pagos mixtos, depósitos y retiros, cancelación y persistencia.

### P2 — integración y continuidad

- Conciliar reposición con base local MyCompany real y evidencia anonimizada.
- Wrapper sólo donde falten versionado, idempotencia, cursor, permisos, correlación o reconciliación.
- Adquirente/terminal con sandbox, bridge local, firma de webhook, consulta de estado y conciliación.
- Backup portátil integral con adjuntos/documentos/configuración y recuperación en otra PC.

### P3 — fiscalidad/canales (no bloquea el MVP)

- Adaptador fiscal argentino (ARCA/AFIP), numeración, puntos de venta, CAE/CAEA, contingencia, reintento y conciliación, sólo cuando el producto aborde cumplimiento legal con asesoramiento adecuado.
- Marketplace/ecommerce/WhatsApp; evitar doble registración o facturación cuando un tercero ya sea dueño de la operación legal.
- Servicios B2B, mayorista/distribución y logística avanzada sin cambiar la autoridad del POS/ERP local.

---

<a id="roadmap-técnico-único-y-definición-de-terminado"></a>

## 9. Roadmap técnico único y definición de terminado

La estrategia de producto es entrar por **Rubrova Retail para kioscos, almacenes y minimercados**, cerrar una operación comercial diaria completa y después ampliar el mismo núcleo hacia rotiserías, panaderías y negocios de mayor complejidad. No se construyen productos sectoriales independientes ni se intenta lanzar todos los rubros en paralelo.

### Hito A — conocimiento, mapeo y contratos
**Consolidado como procedimiento obligatorio.** El manual y los dossiers de `docs/platform-audit/` son la fuente de verdad técnica. Antes de cada cambio se verifica si MyCompany/lsFusion ya ofrece la capacidad; la decisión debe ser reutilizar, extender, adaptar, crear módulo propio o parchear upstream con motivo y evidencia.

### Hito B — dejar operativo el retail interno (prioridad activa)
Completar y aceptar los recorridos reales que necesita un comercio para trabajar todos los días, sin convertir la emisión fiscal en una dependencia:
- venta interna → líneas → cobros por medio → caja/turno → movimientos de inventario;
- devolución parcial/total → reintegro vinculado al cobro original → decisión de reingreso físico → conciliación;
- apertura de caja con fondo inicial, depósitos, retiros y gastos identificados;
- arqueo físico de efectivo y otros medios, diferencia explicada y cierre de turno auditable;
- compra interna → recepción parcial/total → costo de mercadería → saldo/pendiente al proveedor;
- persistencia después de reinicio y recuperación de errores sin duplicar movimientos.

Los documentos de venta de MyCompany se usan como registros internos de gestión y no se anuncian como comprobantes fiscales. La reemisión de Supplier Bill, el reemplazo del Guardar de ese formulario y el historial Bill1/Bill2 quedan fuera del camino bloqueante del Retail MVP; sólo se retoman si un caso posterior de compras/costos demuestra que son necesarios.

### Hito C — inventario, abastecimiento y costos confiables
Aceptar stock físico/disponible/reservado, conteos y ajustes, ubicaciones, recepciones y despachos, costo de mercadería y trazabilidad histórica. El ledger nativo mantiene la autoridad. La valuación debe ser reproducible desde sus documentos y capas; precios y costos actuales del catálogo no sustituyen la fotografía histórica de una operación.

### Hito D — preparación operativa local
Validar instalación limpia, actualización, backup y restauración completa en un equipo controlado; incluir base de datos, adjuntos, documentos y configuración necesaria, sin sobrescribir una instalación existente por accidente. Probar continuidad de la aplicación local cuando Internet no está disponible. ARCA, adquirentes y otros proveedores externos deben mostrar estados pendientes/confirmados y mecanismos de reintento e idempotencia: la continuidad local no significa que esos servicios funcionen sin conexión.

La aceptación de este hito requiere prueba en hardware físico además del runner CI, restauración en otro equipo y conciliación de los saldos restaurados.

### Hito E — Rubrova Retail MVP: kiosco / almacén / minimercado
Primer producto comercial con alcance deliberadamente acotado: una composición **Retail básico** de los dominios compartidos, una sucursal, una caja y un depósito para el piloto inicial. El perfil configura la experiencia y las políticas; no crea catálogo, venta, caja, pago, stock, compra ni costo propios. Debe permitir:
- importar y mantener productos, categorías, presentaciones, unidades, SKU y códigos de barras;
- vender rápido por lector, teclado o búsqueda, con precios, descuentos y permisos;
- registrar cobros en efectivo, transferencias y otros medios manualmente verificados, y conciliar caja/turnos;
- realizar arqueo físico, explicar diferencias y registrar gastos, depósitos y retiros;
- gestionar compras internas, proveedores, recepciones parciales, costos y saldos pendientes;
- controlar entradas, salidas, ajustes, conteos y existencias;
- cancelar y devolver con vínculo a la operación original;
- consultar ventas diarias, medios de pago, caja, gastos, compras, movimientos de stock y alertas de reposición básicas.

Los registros de venta son internos y no requieren ARCA/AFIP, boleta, CAE, controlador fiscal ni libros legales para aceptar el MVP. La organización, sucursal, depósito, caja, usuario y dispositivo se capturan desde el principio, aunque el primer despliegue utilice una sola sucursal. No se habilita uso real sin validar instalación, restauración, permisos, arqueo y conciliación de ledgers.

### Hito F — piloto comercial y mejora operativa
Instalar Rubrova en un comercio piloto bajo alcance y soporte controlados. Importar un catálogo representativo; capacitar a cajero y administrador; ejecutar apertura, ventas, cobros, compras, recepción, devoluciones y cierre durante jornadas reales. Medir tiempo de venta, diferencias de caja, diferencias de inventario, fallos de comprobantes, operaciones duplicadas, errores de catálogo y recuperación ante corte/reinicio.

La salida no depende de una fecha fija: exige que las operaciones habituales puedan completarse, que las diferencias sean explicables, que no se pierdan ni dupliquen movimientos y que el personal pueda operar sin intervención del desarrollador en el trabajo normal.

### Hito G — inteligencia comercial sobre datos reales
La captura histórica comienza en el Hito E; no se pospone hasta que exista BI. Seguir `DATA_CAPTURE_AND_ANALYTICAL_FOUNDATION.md`:
- conservar producto/presentación, precio y costo históricos, descuentos, impuestos, promociones, proveedor, unidad, cantidad, sucursal, canal, caja, operador, medio de pago, documentos y relaciones;
- separar fecha ocurrida, registrada, efectiva y fecha comercial; versionar dimensiones y reglas;
- registrar explícitamente disponibilidad y faltantes observados. Cero ventas durante un quiebre no equivale a demanda cero;
- mantener documentos y ledgers operativos como autoridad; la capa analítica es de lectura y conciliada contra el ERP.

Primero se entregan informes simples y reproducibles: venta por día/hora/producto/categoría, ticket y unidades, medios de pago, rotación, stock, compras, costos y margen con cobertura visible. Después se incorporan ABC, estacionalidad, pronósticos y sugerencias de compra explicables. Los hechos, las estimaciones y las hipótesis se muestran por separado. DuckDB + Parquet/CSV/XLSX y SQL versionado son candidatos de laboratorio, no dependencias ya aprobadas. Ninguna recomendación crea una compra automáticamente.

### Hito H — Rubrova Food: rotisería y luego panadería
Extender el mismo catálogo, POS, inventario, compras, caja y analítica mediante una capacidad compartida de Producción alimentaria. Rotisería y Panadería serán perfiles de ese motor, no motores de fabricación independientes. Empezar por rotisería con recetas versionadas, ingredientes, unidades/conversiones, rendimientos, tandas, consumos reales, producto terminado, mermas, costos y pedidos preparados. Reutilizar `Inventory.Lot`, `ReceiptLot`, `ManufacturingOrderLot`, `InvoiceLot`, `PosDashboardLot`, `ShipmentLot` e `InvLedgerLot`; no crear otro POS ni ledger.

La seguridad alimentaria requiere metadata y estados de retención, vencimiento y elegibilidad; trazabilidad hacia atrás/adelante; control de devoluciones; y cantidades reales al cerrar la producción. FEFO sólo se habilita después de demostrar reservas y asignación por lote seguras ante concurrencia. Las condiciones de conservación deben configurarse y validarse con el establecimiento y un responsable competente, no inventarse como valores sanitarios universales.

Una vez aceptado el ciclo de rotisería, reutilizar el mismo motor de producción para panadería: preparación de masas, tandas/hornadas, rendimiento, planificación diaria, venta por unidad/peso, pedidos anticipados y desperdicio. Las diferencias se expresan en recetas, rutas, calendarios, controles y políticas del perfil. La especificación de base es [FOOD_PRODUCTION_AND_TRACEABILITY.md](FOOD_PRODUCTION_AND_TRACEABILITY.md).

### Hito I — escala y canales adicionales
Ampliar a varias sucursales/depósitos con transferencias y permisos; supermercado con promociones y fidelización; ecommerce, WhatsApp, marketplaces, mayorista, distribución, transporte y servicios B2B. Cada canal se integra mediante contratos idempotentes y conciliación; no duplica venta, pago, comprobante ni stock.

**Definition of done transversal:** código en `main`; mapeo reuse-first consultado; contrato y propietario del dato documentados; pruebas pertinentes aprobadas sobre el mismo SHA; plataforma/runtime nombrados; ledgers y estados conciliados; persistencia/reinicio probados; logs diagnósticos; rollback/restore definido; y limitaciones no probadas declaradas. Jobs omitidos o no bloqueantes no cuentan como aceptación.

---

## 10. Registro de trabajo futuro

Cada nueva entrada se añade en orden cronológico aquí:
- ID y fecha.
- Pregunta/síntoma y objetivo.
- SHA de Rubrova y commits de los vendors.
- Archivos/propiedades/acciones inspeccionados.
- Propietario del dato, flujo y contrato afectados.
- Hechos de fuente y hechos de test por separado.
- Hipótesis/alternativas y cómo se discriminaron.
- Decisión/cambio realizado.
- Run/job, SHA, ambiente y resultados.
- Pendientes y criterio de cierre.
- Hito de roadmap.

No llamar “solucionado” a un error sin reproducir la solución en la prueba que fallaba.

### 2026-11-26 — REP-021 — Corrección de semántica NULL/cero en stocktake

- La hipótesis inicial de que `IF q THEN` borraba la cantidad `0` se basó en interpretar la condición como truthiness numérica. Esa interpretación era incorrecta para lsFusion: la condición se considera cumplida cuando el valor no es `NULL`; `NUMERIC 0` es un valor no nulo.
- La misma precisión aplica a `Adjustment.fill` y `InvLedgerAPI`: usar `onHand(...)` como condición comprueba presencia, no `onHand > 0`. Un valor numérico cero puede pasar; un resultado `NULL` puede quedar fuera.
- Se retiró el parche temporal de `IS NOT NULL`, se eliminó la prueba estática derivada de la hipótesis y se restauró `AdjustmentListSearch.lsf` exactamente al blob original fijado (`557ab54dc51c14a06b45d952295db58c33ca9d66`). El script de parches Rubrova ya no contiene esa transformación.
- **Estado:** fuente y semántica documental corregidas; runtime de conteo por barcode y política de `Fill` siguen pendientes. No afirmar que el circuito se validó en ejecución.


---


### 2026-11-26 — REP-022 — Aceptación runtime de captura por barcode (en validación)

- Se añade a la fixture descartable de CI un Adjustment en progreso con una AdjustmentList nativa, enlazada al mismo producto/ubicación sintéticos de POS.
- La prueba invoca el helper upstream `Inventory.setRealQuantity`, que es el utilizado por `@defineBarCodeSearch`: primero ingresa `0`, verifica que exista una fila y que `listRealQuantity` se agregue a `AdjustmentLine`; luego ingresa `NULL` y verifica que la fila se elimine; finalmente reingresa `2` y concilia ambas cantidades.
- El Adjustment queda sin validar. No crea InvAdjustment ni modifica InvLedger/onHand, por lo que no contamina la venta POS ni su conciliación.
- La misma cantidad positiva se consulta después del reinicio del runtime para verificar persistencia de la hoja y del Adjustment padre.
- **Límite explícito:** esto no acepta todavía `Adjustment.fill` para la distinción entre `onHand=0` y `onHand=NULL`, ni prueba conteo ciego, reconteo, tolerancias, permisos o doble validación. Tampoco equivale a una prueba física con lector barcode real; la ruta de backend se ejercita invocando el helper que usa la pantalla.
- **Evidencia inicial (run #454, SHA `38805f47cc3697034e73c1b7837e5dab8d26ddea`):** preflight, Windows y compilación pasaron; el smoke nativo arrancó, pero falló porque `AdjustmentListLine` tenía una fila con `0` y no existía la `AdjustmentLine` agregada (`listLineCount=1`, `adjustmentLineCount=0`). El cero quedó almacenado en la hoja, pero no se propagó al documento padre. La corrección se valida en el registro REP-024; aún no se acepta el circuito.


### 2026-11-26 — REP-023 — Cálculo de importe en devolución parcial y eventos locales

- **Hecho observado:** en el run 45876903441, el endpoint de CI para devoluciones devolvió HTTP 200 con un cuerpo de 5 bytes; el inspector falló al parsearlo como JSON. En `adjust.log` quedó el mensaje `Property Importe(Invoicing.amount[Invoicing.OutgoingPayment] ...) is not set` para el egreso `OVN/000001`. El contenido exacto de los cinco bytes no se capturó en esa ejecución.
- **Hechos de fuente:** el POS de MyCompany usa `PosDashboardReturnPayment.posPayment`: limita cada importe por medio al cobrado originalmente, registra `OutgoingPayment` por cada método, asigna `amount(p)` desde el importe ingresado para ese medio y sólo después marca la nota lista y ejecuta `APPLY`. Además, `BillPayment.registerPayment` usa `fill(OutgoingPayment, Bill)`, llama `executeLocalEvents()` y luego calcula `sourceLeft(b)` antes de completar el egreso.
- **Diferencia detectada en el fixture anterior:** tras `Invoicing.create(b, i)` y el ajuste de cantidad, el fixture creaba `OutgoingPayment` y asignaba `amount(p) <- amount(b)` sin ejecutar explícitamente los eventos locales de la nota. El hook nativo `CreditNote.fill(BillLine, InvoiceLine)` y los eventos que completan precio/impuestos dependen de ese ciclo local.
- **Hipótesis prioritaria, todavía no causa raíz confirmada:** la lectura de `amount(b)` precedía a la ejecución de eventos locales que materializan precio/impuestos de las líneas, por lo que el valor transferido a la propiedad no nula `OutgoingPayment.amount` quedaba ausente. La secuencia nativa de `BillPayment.registerPayment` respalda la necesidad de ejecutar esos eventos antes de consultar el saldo.
- **Cambio preparado desde main:** se portó el módulo `RubrovaRetailReturns` y su cableado de despliegue/lock/CI sobre la base vigente. El fixture ahora llama `executeLocalEvents()` después de crear la nota y otra vez después de cambiar la cantidad. El inspector registra Content-Type y cuerpo textual cuando el endpoint no devuelve JSON válido.
- **Criterio de aceptación:** compilación del fork, prevalidación y scripts Windows, smoke nativo macOS ARM64, dos devoluciones (0,4 y remanente 0,6), rechazo de 0,7, dos reintegros por efectivo, reingreso físico de una unidad, caja neta cero y persistencia tras reinicio. Comprobar también que ninguna devolución por medio supera lo abonado originalmente con ese medio.
- **Límite:** el fixture actual es de efectivo sintético. El circuito mixto tarjeta/efectivo y la experiencia del operador se deberán probar con el mismo contrato de distribución por medio antes de aceptar operación real.
- **Resultado:** run 45901168467, SHA e7c1fc1be1463dc726065f2ac16508943b156f53, completó correctamente prevalidación, Windows, compilación completa y smoke nativo macOS ARM64. Verificó dos devoluciones (0,4 + 0,6), rechazo de 0,7, dos reintegros en efectivo por ARS 1.250, stock 9→10, caja neta cero y persistencia tras reinicio. Linux y Docker/Linux se omitieron.
- **Integración:** PR #15 fue integrado por squash en main, commit 04249dc983c3af066a386f1e1b022da2d9587ec0.
- **Límites:** aceptado para fixture sintética de efectivo. Pagos mixtos, reintegros tarjeta/QR y terminales/adquirentes reales siguen pendientes. La ejecución posterior del SHA integrado de main se registra por separado.

### 2026-11-26 — REP-024 — Diagnóstico del cero en el agregado de hojas de conteo

- **Revisión observada:** PR #14, SHA `38805f47cc3697034e73c1b7837e5dab8d26ddea`, ejecución #454, job macOS ARM64 nativo.
- **Hecho del runtime:** al ingresar la primera cantidad `0`, la API devolvió HTTP 200 y `listLineCount=1`, pero `adjustmentLineCount=0`. El servidor nativo y la compilación del fork pasaron; el fallo se produjo en el flujo de aceptación funcional.
- **Causa identificada en la semántica del lenguaje:** `AdjustmentList.listRealQuantity` era un `GROUP SUM` directo. En lsFusion, una suma cuyo resultado es cero devuelve `NULL`. Por eso el agregado no distinguía una fila contada en cero de un grupo sin filas, y el `WHEN SETCHANGED(listRealQuantity(...))` nativo no podía materializar el padre al pasar de grupo vacío a suma cero. La documentación de lsFusion también confirma que los agregados `GROUP MAX` pueden conservar un cero no nulo y que `OVERRIDE` permite usar un valor de respaldo.
- **Decisión:** preservar el `GROUP SUM` nativo y agregar una segunda agregación que produce `0.000` sólo cuando existe al menos una línea con cantidad no nula. `OVERRIDE` usa la suma original cuando no es cero y ese respaldo cuando la suma devuelve `NULL`; si no queda ninguna línea, ambas agregaciones son `NULL`. Así el evento upstream conserva su función original, el cero llega al padre y `NULL` sigue significando grupo vacío.
- **Implementación reproducible:** `scripts/platform/apply-rubrova-source-patches.py` aplica el cambio al módulo propietario `AdjustmentList.lsf`, con ancla exacta, marcadores, detección de drift e idempotencia. No se crean clases ni ledgers paralelos.
- **Fallos intermedios:** run #455 falló sólo por una aserción estática sensible a mayúsculas (`el` frente a `El`); run #456 compiló los artefactos Java del fork, pero el runtime abortó al parsear `IS NULL` en la fixture, sintaxis que no existe en lsFusion. Para comprobar ausencia se usa `NOT propiedad(...)`, conforme a la semántica del lenguaje.
- **Cobertura:** la prueba exige fila padre/cantidad cero, borrado de la hoja con línea padre retenida y cantidad NULL, cantidad positiva 2, stock físico sin cambios mientras el Adjustment sigue pendiente y persistencia después del reinicio.
- **Estado:** corrección del agregado y sintaxis de fixture en nueva revisión de PR #14; pendiente de compilación de lógica y smoke ARM64. Ningún resultado funcional se considera aprobado todavía.

### 2026-11-26 — REP-025 — Fallo del runtime #456 y corrección de sintaxis de ausencia

- **Ejecución:** #456, SHA `0b314ed5a24036f2022c150d5594b1d0e65a0784`; prevalidación Node/Python, Windows y build Java/Maven pasaron.
- **Fallo exacto:** el servidor abortó durante el parseo de módulos con `RubrovaCISalesFixture:190:98 no viable alternative at input 'NULL'`. La causa fue usar `IS NULL`, operador de SQL que no forma parte del lenguaje lsFusion. El smoke funcional no comenzó.
- **Corrección:** la sonda ahora usa `NOT Inventory.realQuantity(...)`, que devuelve TRUE cuando la propiedad no tiene valor y distingue cero (no nulo) de ausencia. El test estático prohíbe reintroducir `IS NULL` en la fixture.
- **Estado:** nueva revisión pendiente de ejecución. El fallo de #456 no invalida el build Java completado, pero tampoco aporta evidencia del flujo de conteo.

### 2026-11-26 — REP-026 — Corrección de lectura del conteo cero en la sonda

- **Ejecución:** run 45905585216, job macOS ARM64 140202817953, SHA 689e0101c881ee640514e8ec9db5b7c4f7589687.
- **Resultado observado:** prevalidación, validación Windows y compilación pasaron. El servidor nativo inició y la API respondió HTTP 200. La sonda informó listLineCount=1, adjustmentLineCount=1, adjustmentQuantityIsZero=true y onHand=10, pero no exportó zeroQuantityPreserved; el inspector falló al exigirlo.
- **Interpretación:** la prueba consultaba una propiedad agregada de la lista, no la cantidad almacenada en la fila individual AdjustmentListLine. Esa lectura no es una prueba fiable del cero de la línea. El log confirma que el cero llegó a la línea principal del Adjustment y que el conteo pendiente no alteró onHand.
- **Corrección preparada:** resolver la AdjustmentListLine sintética por lista/producto/ubicación y leer directamente Inventory.realQuantity(AdjustmentListLine). La API positiva y la comprobación tras reinicio usan el mismo acceso por fila. Se añade una regresión estática para impedir volver a consultar el agregado equivocado.
- **Estado:** corrección preparada para revalidación sobre el main vigente. No se acepta todavía el circuito barcode.

### 2026-11-26 — REP-027 — Expectativa de inventario tras venta y devolución completa

- **Ejecución:** run 45907277530 (#459), job macOS ARM64 `140208799219`, SHA `92786b7258378b063bed9ce3a5b71fdf3d2b505a`.
- **Checks previos:** prevalidación compartida, Windows y compilación completa del fork pasaron.
- **Hechos del smoke:** los endpoints de stocktake devolvieron HTTP 200. El caso cero confirmó `listLineCount=1`, `adjustmentLineCount=1`, `zeroQuantityPreserved=true`, `adjustmentQuantityIsZero=true`, `onHand=10`. El caso NULL dejó cero filas en AdjustmentList, conservó la AdjustmentLine con cantidad NULL y mantuvo `onHand=10`. El caso positivo guardó 2 tanto en la fila de lista como en AdjustmentLine, sin alterar `onHand=10`.
- **Fallo real:** después del reinicio, la hoja y sus cantidades 2 persistieron. El único error fue que el inspector esperaba `onHand=9`, pero el endpoint devolvió 10.
- **Causa:** el flujo E2E no termina sólo con la venta de una unidad. Después de vender 1 (stock 10→9), ejecuta la devolución completa en dos partes (0,4 + 0,6), que reingresa la unidad (stock 9→10). El valor persistido correcto al final del escenario es 10, y coincide con `UI_PARTIAL_RETURNS_INVENTORY` y la sonda de reinicio del POS. No es evidencia de que el Adjustment pendiente haya alterado stock.
- **Corrección:** la sonda de persistencia espera 10 y el mensaje explica que se compara después de venta y devoluciones. La regresión estática exige ese contrato para impedir una expectativa desfasada.
- **Límite:** cero, NULL, positivo y persistencia de fila pasan en la ejecución #459; el run global quedó rojo únicamente por la expectativa de stock. El circuito no se declara aceptado hasta que un nuevo smoke completo termine verde con la expectativa corregida.

### 2026-11-26 — REP-028 — Aceptación nativa del conteo por barcode e integración en main

- **Ejecución:** run #462, ID `45909363575`; job nativo macOS ARM64 `140215704940`; HEAD probado `12f29a47e7b89f6f162c85a7e3684e24f9fe793b`.
- **Checks:** prevalidación compartida, validación Windows, compilación completa del fork lsFusion + MyCompany 6.2, cliente GWT y smoke funcional nativo finalizaron correctamente.
- **Cero:** `AdjustmentListLine` y `AdjustmentLine` permanecieron presentes; la cantidad cero se conservó y el stock físico siguió en 10.
- **NULL:** la fila de la hoja se eliminó, la línea principal del ajuste permaneció sin cantidad y el stock físico siguió en 10.
- **Positivo:** la cantidad 2 se reconcilió entre la fila de hoja y la línea principal; el stock físico siguió en 10.
- **Reinicio:** tras reiniciar servidor, hoja, líneas y cantidad 2 persistieron; el stock físico permaneció en 10.
- **Escenario POS simultáneo:** el smoke confirmó rechazo del exceso de devolución, cantidades remanentes, dos reintegros en efectivo, cierre de turno, caja conciliada y persistencia de devoluciones.
- **Resultado:** todos los marcadores obligatorios de conteo y persistencia se emitieron; el run #462 terminó `success`. El run #459, documentado en REP-027, había quedado rojo por una expectativa incorrecta de stock final (9 en vez de 10); la expectativa corregida pasó en #462.
- **Integración:** PR [#14](https://github.com/JavierGrecco/Rubrova/pull/14) se fusionó por squash en `main`, commit [c38fad5](https://github.com/JavierGrecco/Rubrova/commit/c38fad581f669bd7e1a2795123cc8ecca242e010).
- **Fuentes vendorizadas:** run [#24](https://github.com/JavierGrecco/Rubrova/actions/runs/45911383784) creó el commit `7d9e5bb80e866df87b51baad852c1e6256270dd1`, aplicando a `vendor/mycompany/.../AdjustmentList.lsf` la corrección de agregación validada; su compilación de fuentes estaba en curso al redactar este informe.
- **Verificación del merge:** run #463, ID `45911383909`, se lanzó sobre `c38fad5`; prevalidación y Windows pasaron, build pendiente al corte. No incluye el commit de fuentes `7d9e5bb`.
- **Límites:** Linux x86_64 y Docker/Linux fueron omitidos; aceptación offline no probada; egress de red no bloqueado. El Adjustment de conteo permaneció sin validar y no generó movimiento de inventario. Esto prueba semántica de captura y persistencia, no un proceso productivo completo de inventario físico.

### 2026-11-26 — REP-029 — Límite acumulado de reintegros por método de pago

- **Fuente nativa examinada:** `retail/pos/dashboard/return/PosDashboardReturnPayment.lsf`, `retail/sessions/SessionPayment.lsf`, `invoicing/invoices/creditnotes/CreditNote.lsf`, `invoicing/bills/BillCanceled.lsf` y la macro `defineDocLineRelation` de `utils/Doc.lsf`.
- **Hecho observado:** `invalidAmount(Bill, PaymentMethod)` compara el reintegro actual con `invoicePaid(Bill, PaymentMethod)`, suma original de la factura para ese medio. No resta los pagos de reintegros anteriores.
- **Relaciones disponibles:** `SessionPayment` define el método de cada `OutgoingPayment` por nota y agrega `paid(Bill, PaymentMethod)`. La relación nativa `in(Invoice, Bill)` enlaza cada nota a su factura original mediante las líneas. `active(Bill)` excluye notas no listas o canceladas.
- **Riesgo:** dos devoluciones sucesivas podrían ser cada una menor al total originalmente pagado por el medio y, aun así, excederlo al sumarlas. El smoke actual es sólo de efectivo y reembolsa exactamente ARS 1.250; no cubre una sobredevolución acumulada con tarjeta/QR ni múltiples medios.
- **Diseño por validar:** agregar la suma de egresos de notas anteriores activas ligadas a la misma factura y método, excluyendo la nota actual, restarla al monto originalmente pagado y aplicar el límite tanto en la UI nativa como en una validación de servidor que resista concurrencia y replay.
- **Estado:** diagnóstico de fuente confirmado; implementación y pruebas de runtime pendientes. No hay aceptación de reintegros mixtos, tarjetas o QR por esta inspección.
- **Criterio de aceptación:** factura sintética de efectivo ARS 500 + tarjeta ARS 750; primera nota reembolsa ARS 300 + ARS 250; segunda nota por tarjeta ARS 600 se rechaza (acumulado 850); importe válido de ARS 500 se acepta (acumulado 750); cancelar una nota libera su importe sólo si la nota deja de estar activa; dos confirmaciones concurrentes no pueden superar el límite; conciliación de los ledgers nativos y persistencia post-reinicio.

### 2026-11-27 — REP-030 — Implementación del límite acumulado de reintegros integrada y aceptada

- **Rama:** `work/pos-refund-cumulative-method-guard`, creada desde `main` `a994c271e5bdf2fce73a525d1083ac22c99a4e56`.
- **Cambio en extensión:** `RubrovaRetailRefundLimits.lsf` agrega el agregado de egresos activos por factura/método, el cálculo del cupo remanente y la restricción global que impide superar lo cobrado originalmente. `RubrovaRetailReturns.lsf` conserva la extensión de cantidades de devolución y el helper monetario normalizado de egresos nativos.
- **Cambio de runtime:** `apply-rubrova-source-patches.py` modifica el diálogo nativo `PosDashboardReturnPayment` para mostrar el remanente y realizar la confirmación con `APPLY SERIALIZABLE`. El parche usa anclas exactas e idempotencia; cualquier drift o aplicación parcial debe detener la compilación.
- **Dependencia del módulo POS:** el parche agrega `RubrovaRetailRefundLimits` a la declaración `REQUIRE` de `PosDashboardReturnPayment`; declarar las propiedades en el módulo superior no las hace visibles automáticamente al diálogo nativo.
- **Semántica de cancelación corregida:** la suma del cupo filtra `Invoicing.active(OutgoingPayment)`, no `active(Bill)`. Cancelar la nota no cancela automáticamente los egresos relacionados; el saldo de salida continúa consumiendo cupo hasta cancelar cada pago nativo.
- **Fixture añadida:** segundo POS sintético y turno abierto mediante los hooks nativos `beforeOpen` / `afterOpen`, con factura pagada ARS 500 en efectivo + ARS 750 en tarjeta; exceso acumulado, dos reintegros concurrentes, cancelación aislada de nota y cancelación de los dos egresos.
- **Aserciones añadidas:** prevalidación estática de la regla global, parche nativo, semántica de cancelación, llamadas concurrentes y marcadores obligatorios del smoke/reinicio.
- **Evidencia del run #481 (SHA `caf5a834`):** la prevalidación y la compilación completa de lsFusion/MyCompany terminaron correctamente; el smoke macOS ARM64 detuvo el servidor al inicializar la lógica: `PosDashboardReturnPayment:8:85 property or action 'rubrovaRefundRemaining[Invoicing.Bill,Retail.PaymentMethod]' is not found`. La causa inmediata es la falta de una dependencia explícita del módulo POS hacia el módulo que declara el guard.
- **Corrección en esta revisión:** `RubrovaRetailRefundLimits` depende de `CreditNote`, `SessionPayment`, `IncomingPaymentDebt` y `RubrovaRetailReturns`; esta última depende de `CreditNote` y `OutgoingPaymentDebt`. Se elimina el requisito del agregado `MyCompany` de ambas extensiones para evitar el ciclo `MyCompany → Retail → PosDashboardReturnPayment → RubrovaRetailRefundLimits → MyCompany`. El patcher declara ahora la dependencia directa del diálogo POS y comprueba su ancla exacta e idempotencia.
- **Evidencia del run #482 (SHA `3fe5fd5`):** Windows pasó; la prevalidación falló antes de compilar. El test de arquitectura contenía una aserción del texto `source.replace` con escape incorrecto y el test de devoluciones parciales aún esperaba las declaraciones `REQUIRE` anteriores a la refactorización. No es evidencia de un fallo en runtime ni valida todavía el nuevo grafo. Se actualizan las aserciones para comprobar el texto real y los nuevos requisitos hoja; el workflow nativo quedó omitido por dependencia del preflight.
- **Evidencia del run #483 (SHA `b91001b`):** la prevalidación encontró un falso positivo en la aserción de ausencia de `MyCompany`: la segunda línea de `RubrovaRetailReturns.lsf` contiene un comentario que menciona el agregado, aunque la declaración `REQUIRE` no lo incluye. El resto de pruebas estáticas superó sus comprobaciones; se ajusta la aserción para excluir el comentario y evaluar sólo la declaración. El build y el smoke nativo quedaron omitidos por dependencia del preflight.
- **Evidencia del run #484 (SHA `d6e39a8`):** prevalidación, validación Windows y compilación completa del fork lsFusion/MyCompany pasaron. El smoke macOS ARM64 llegó al arranque, pero el servidor se detuvo con `PosDashboardReturnPayment:38:52 property 'invoicePaid(b,pm)' is not found`. El formulario ya reemplazaba `invoicePaid` por los dos importes Rubrova, pero el bloque `DESIGN` conservaba `PROPERTY(invoicePaid(b, pm))`; se identificó la referencia de diseño obsoleta como causa inmediata.
- **Corrección en esta revisión:** el patcher reemplaza también la celda del diseño por `rubrovaOriginalPaidForReturn` y `rubrovaRefundRemaining`. El lock `platform/mycompany-6.2.lock.json` se sincroniza con las dependencias hoja reales: `RubrovaRetailReturns` requiere `CreditNote` y `OutgoingPaymentDebt`; `RubrovaRetailRefundLimits` requiere `CreditNote`, `SessionPayment`, `IncomingPaymentDebt` y `RubrovaRetailReturns`. La prevalidación exige el mapeo para impedir que el diseño quede fuera del parche.
- **Evidencia del run #485 (SHA `7b5f6b5`):** Windows pasó; la prevalidación detectó que el lock reproducible había cambiado a las dependencias hoja nuevas, pero la aserción de contrato seguía esperando `MyCompany` en ambas extensiones. El build y el runtime quedaron omitidos. Se alinearon las expectativas del lock. En la misma revisión se endurece la comprobación idempotente contra un diseño que conserve `invoicePaid`, y el texto del reemplazo visual se construye con `chr(10).join` para evitar ambigüedades de escape al generar el parche Python.
- **Evidencia del run #486 (SHA `045c022`):** prevalidación, Windows y compilación completa pasaron. El servidor nativo macOS ARM64 llegó al inicializador de lógica y falló en `RubrovaPOSLocalization:92:32` porque el caption seguía referenciando `invoicePaid(b,pm)`. La referencia pertenecía al diseño localizado del diálogo; el formulario nativo ya mostraba las nuevas propiedades Rubrova, por lo que esa referencia antigua no estaba disponible desde el módulo de localización. No llegaron a ejecutarse la fixture de reintegros, la carrera concurrente ni la prueba de persistencia.
- **Corrección aplicada después del #486:** `RubrovaPOSLocalization` pasa a requerir directamente `RubrovaRetailRefundLimits` y sus captions apuntan a `rubrovaOriginalPaidForReturn` y `rubrovaRefundRemaining`. Se incorpora la clave `rubrova.pos.refund_remaining`, se sincroniza el lock y se añade una regresión estática que prohíbe volver a referenciar `invoicePaid` desde localización.
- **Evidencia del run #487 (SHA `c865d88`):** Windows pasó. La prevalidación ejecutó 36 pruebas: 35 pasaron y una falló por una expectativa de test obsoleta en la línea 679, que todavía exigía `PROPERTY(invoicePaid(b, pm))` dentro de `RubrovaPOSLocalization`; el propio log mostró que los nuevos captions estaban presentes. Build y smoke quedaron omitidos. No fue un fallo de compilación ni runtime. La expectativa se sustituyó por comprobaciones de los dos campos Rubrova y ausencia del identificador antiguo.
- **Evidencia del run #488 (SHA `fd111a1`):** prevalidación (36 + 34 pruebas), Windows y compilación completa pasaron. El servidor nativo ARM64 llegó a inicializar `RubrovaRetailRefundLimits`, `PosDashboardReturnPayment`, `RubrovaPOSLocalization` y 721 de 723 módulos; el fallo se produjo al compilar la fixture de ventas, en la línea 189:26, por la referencia no tipada `Retail.session(b)` dentro de un agregado de egresos. lsFusion informó que coexistían las variantes de `SessionInvoice` para `Invoice`/`Bill` y las variantes de `PosDashboardCash` para pagos entrantes/salientes. El motor se detuvo antes de llamar a las APIs de prueba. No hay todavía evidencia E2E de reintegros.
- **Corrección después del #488:** los dos agregados de importes de egresos (`rubrovaCIReturnCashPaymentAmount` y `rubrovaCIMixedActivePaymentAmount`) declaran ahora `Retail.session(Invoicing.Bill b)` explícitamente. Se añaden aserciones para impedir que esos filtros vuelvan a introducir una referencia ambigua. Se conserva el uso de la relación nativa de sesión/egreso de MyCompany; no se agrega un campo ni una relación paralela.
- **Evidencia del run #489 (PR head `a7f63b2`; checkout de integración `bf4dbde`):** prevalidación 36/36, Windows y compilación completa pasaron. El smoke macOS ARM64 alcanzó la carga de `RubrovaRetailRefundLimits`, `PosDashboardReturnPayment`, `RubrovaPOSLocalization` y la fixture de ventas, pero lsFusion rechazó `RubrovaCISalesFixture:443:51` con `use NULL instead of FALSE`. El fallo ocurrió antes de login y antes de cualquier llamada E2E; no demuestra ni refuta el comportamiento del límite de reintegros.
- **Causa inmediata del #489:** `rubrovaCIMixedOverLimitRejected` es un `DATA BOOLEAN` persistente. Su reinicio estaba escrito con `FALSE`; lsFusion exigió limpiar el valor con `NULL`. En ese momento se asumió erróneamente que la regla no aplicaba a `DATA LOCAL NESTED BOOLEAN`.
- **Evidencia del run #490 (SHA `5a62862`):** preflight 37/37 pruebas Node y 34/34 pruebas adicionales, Windows y compilación completa pasaron. El smoke macOS ARM64 falló al inicializar la fixture con `RubrovaCISalesFixture:459:56 use NULL instead of FALSE`. El diagnóstico nuevo identificó el stage, la clase de fallo y el código de salida del supervisor. La ubicación correspondió a `rubrovaCIMixedOverLimitRejectedLocal() <- FALSE`, que es `DATA LOCAL NESTED BOOLEAN`: la misma regla aplica tanto a los valores booleanos persistentes como a los booleanos locales de esta fixture. No se ejecutaron login ni APIs E2E.
- **Evidencia del run #491 (HEAD `e57f2e6`, [workflow](https://github.com/JavierGrecco/Rubrova/actions/runs/45933719063)):** preflight 37/37 Node y 34/34 pruebas adicionales, validación Windows y compilación completa lsFusion 6.2 + cliente GWT + MyCompany 6.2 pasaron. El smoke nativo macOS ARM64 alcanzó PostgreSQL/RMI/Tomcat, abrió la interfaz y autenticó al usuario administrador. Se abrieron el POS y el turno, se completó una venta en efectivo de ARS 1.250 y pasó la reconciliación de inventario; también pasaron la devolución parcial con rechazo de exceso y el conteo por barcode (cero frente a NULL y agregación). El smoke se detuvo antes de probar el guard acumulado: la API de preparación devolvió `sourceInvoiceFound=0`.
- **Causa del #491 identificada en las fuentes fijadas de MyCompany 6.2:** el método de pago `card` se enlaza a `customerbank`, cuyo tipo permite `BankAccount` y rechaza `CashAccount`; el tipo `customercash` permite `CashAccount`. Las constraints de `IncomingPayment.lsf` y `OutgoingPayment.lsf` lo expresan por tipo. Las dos fixtures propias habían configurado la cuenta de tarjeta como `CashAccount`. La transacción de factura mixta se cancelaba con `For this type of payment, company cash registers are not allowed`, por lo que no existía factura al consultar la API.
- **Corrección aplicada en esta revisión:** cambiar la cuenta asociada a tarjeta a una `BankAccount` real, vinculada a un banco sintético y con número de cuenta, tanto en la fixture CI como en la demostración local. La demostración también migra la cuenta del POS ya existente, en lugar de aplicar el cambio sólo en instalaciones nuevas. Se mantiene la asociación de efectivo a `CashAccount` y se conserva el uso nativo de `companyAccount` del POS; no se elimina el vínculo financiero ni se modifica el flujo estándar de cobro. Las regresiones estáticas exigen esta correspondencia de tipos.
- **Límites de la evidencia #491:** no se ejecutaron ni aceptaron aún el exceso acumulado por método, la carrera SERIALIZABLE, la cancelación separada de nota y egresos, la liberación de cupo ni la persistencia post-reinicio del escenario mixto. La corrección de cuenta bancaria necesita un nuevo build y smoke ARM64; no se debe inferir su éxito antes del runtime.
- **Evidencia del run #492 (SHA `7d08b88`, [workflow](https://github.com/JavierGrecco/Rubrova/actions/runs/45935917035)):** preflight 37/37 Node y 34/34 pruebas adicionales, Windows y compilación completa pasaron. El smoke nativo ARM64 inició PostgreSQL/RMI/Tomcat, abrió la interfaz, autenticó al administrador y completó venta, devolución parcial en efectivo y stocktake. La fixture de medios mixtos ya encontró la factura y registró correctamente el pago original de ARS 500 en efectivo + ARS 750 en tarjeta; la primera devolución registró ARS 200 en efectivo + ARS 300 en tarjeta.
- **Fallo funcional real en #492:** el intento de devolver otros ARS 600 de tarjeta (acumulado 300 + 600 > 750) fue bloqueado por `Account / cash balance cannot be negative`, no por la restricción `El total reintegrado por medio de pago supera el importe cobrado originalmente`. El saldo bancario de prueba contenía sólo el cobro original de ARS 750; tras devolver ARS 300 quedaban ARS 450, por lo que el egreso de ARS 600 habría dejado la cuenta en -ARS 150. El mensaje de rechazo no prueba la regla acumulativa, y el smoke falló correctamente. No se ejecutaron la carrera concurrente ni la persistencia del escenario mixto.
- **Corrección preparada tras #492:** agregar movimientos nativos independientes de saldo inicial (`IncomingPayment`, tipo `initial`) por ARS 1.000 a cada cuenta sintética (efectivo y banco), sin asociarlos a la factura minorista. Esto mantiene intactos los cobros originales aplicados de ARS 500/750 y permite que las operaciones de reintegro pasen el control legítimo de saldo de cuenta para que la restricción global se evalúe de manera independiente. Los saldos de cuenta quedan expuestos en las APIs de fixture y se concilian en cada etapa y después del reinicio.
- **Endurecimiento del inspector:** la respuesta perdedora de la carrera puede exportar `NULL` como `null`, no necesariamente `false`. El inspector ahora acepta cualquier valor distinto de `true` sólo si `applyMessage` contiene la causa exacta del límite acumulado; así no convierte un error de saldo, una caída o una serialización genérica en éxito.
- **Límite:** los saldos iniciales y el contrato de mensaje de concurrencia necesitan validación nativa en una nueva ejecución. No afirmar todavía que el guard acumulativo o la carrera fueron aceptados.
- **Corrección posterior al #490:** las cuatro inicializaciones restantes de booleanos locales (`rubrovaCIMixedOverLimitRejectedLocal`, `rubrovaCIMixedRaceAAccepted`, `rubrovaCIMixedRaceBAccepted` y `rubrovaCIMixedBillCancelRejectedLocal`) pasan de `FALSE` a `NULL`. El preflight exige explícitamente esos reinicios y prohíbe cualquier asignación `<- FALSE;` en la fixture para evitar que el motor encuentre el siguiente caso de a uno.
- **Ajuste adicional del diagnóstico:** el #490 mostró que el extractor podía confundir la hora `01:44:15` del log con una ubicación `Módulo:línea:columna`, porque aceptaba que el identificador comenzara con un dígito. El patrón ahora exige que el nombre de módulo comience con una letra o guion bajo, y la regresión estática protege esta condición.
- **Estado al commit `5a62862`:** las correcciones de inicialización de los dos errores detectados y la mejora de diagnóstico están en la rama/PR; el #490 no pasó el smoke por el segundo booleano inicializado con FALSE. Esta nueva revisión amplía la corrección a todos los reinicios booleanos de la fixture y corrige la extracción de ubicación. Pendientes nueva prevalidación, compilación y smoke ARM64.
- **Estado histórico al terminar el run #492:** no integrar ni declarar aceptado hasta ejecutar el flujo autenticado, confirmar la regla acumulada, concurrencia, cancelaciones, conciliación y persistencia. Esta condición quedó resuelta después, en el run #509 descrito a continuación.
- **Aceptación final:** el run [#509 / 46022322287](https://github.com/JavierGrecco/Rubrova/actions/runs/46022322287), sobre el commit `c214e1d1f8ca17a62286aa9e0056d871b69f53bd`, pasó prevalidación, sintaxis PowerShell, build completo lsFusion/MyCompany 6.2 y smoke nativo macOS ARM64. El smoke emitió los seis marcadores obligatorios de límite acumulado, carrera serializable, cancelación de nota sin liberar cupo, cancelación de egresos que libera cupo, conciliación final y persistencia posterior al reinicio.
- **Resultado funcional medido:** factura original ARS 500 efectivo + ARS 750 tarjeta; primera nota ARS 200 efectivo + ARS 300 tarjeta; exceso adicional de ARS 600 tarjeta rechazado; carrera de dos solicitudes de ARS 300 con ARS 450 disponibles en la que exactamente una se confirma; devolución final de los remanentes hasta ARS 500/750; total devuelto ARS 1.250, una unidad y stock 10.
- **Integración:** PR [#16](https://github.com/JavierGrecco/Rubrova/pull/16) cerrado e integrado por squash. El commit resultante de `main` es [`4f166410d9ca9c02e570b8b9159167064380bc89`](https://github.com/JavierGrecco/Rubrova/commit/4f166410d9ca9c02e570b8b9159167064380bc89). El blob de `RubrovaRetailRefundLimits.lsf` en `main` coincide con el evaluado en el PR.
- **Alcance no probado:** Linux/Docker, instalación funcional Windows, terminal/Postnet y reembolsos externos reales, QR, ARCA, offline y producción. La prueba usa fixtures sintéticas y no se debe ampliar su conclusión más allá de lo ejecutado.

### 2026-11-27 — REP-031 — Cuenta de tarjeta modelada con tipo incorrecto en fixtures POS

- **Evidencia:** workflow #491, SHA `e57f2e6`, smoke nativo macOS ARM64. Servidor, login, venta cash, devolución parcial y stocktake pasaron; la preparación mixta no encontró factura después de cancelarse el APPLY.
- **Causa confirmada en MyCompany 6.2:** `PaymentMethodInitial` mapea `card` a `customerbank`. Los tipos de pago bancario aceptan `BankAccount` y prohíben `CashAccount`; los tipos de efectivo aceptan `CashAccount`. La cuenta POS asociada a tarjeta se había creado erróneamente como `CashAccount` en las fixtures CI y de demostración.
- **Decisión:** modelar la cuenta de tarjeta como `BankAccount`, con banco y número de cuenta, conservando `CashAccount` para efectivo y la asignación financiera nativa del POS. La demostración repara además una cuenta POS ya creada.
- **Protección:** el test de extensión verifica la asignación a tipos de pago, las constraints nativas, ambos fixtures y los atributos de BankAccount. Falta ejecutar nuevamente el runtime real para confirmar que la factura mixta y los pagos bancarios se crean antes de evaluar el guard acumulado.

### 2026-11-27 — REP-040 — La demo persistente invocaba una API exclusiva del fixture CI

- **Evidencia:** workflow #508, SHA `0f6192a`, [ejecución](https://github.com/JavierGrecco/Rubrova/actions/runs/46017910206). Prevalidación, Windows, compilación completa, empaquetado y publicación de artefactos pasaron. El smoke comercial principal de macOS ARM64 completó venta/cobro, descuento de stock, devoluciones parciales, límites acumulados, concurrencia, cierre, persistencia y pruebas de resiliencia.
- **Resultado de la segunda etapa:** la demostración persistente también inició PostgreSQL, lsFusion y Tomcat, autenticó al usuario, abrió el POS, reconoció exactamente una caja `Caja de demostración Rubrova`, pulsó `Abrir turno` y confirmó el estado nativo mediante la aparición estable de `Cerrar turno`.
- **Causa exacta:** después de abrir el turno, `inspect-mycompany-ui.py` llamaba incondicionalmente a `Sales.rubrovaTestPosSessionSelectionApi`. Esa acción está definida en `RubrovaCISalesFixture.lsf`, que se instala sólo en la base efímera del smoke comercial. La demostración persistente carga deliberadamente `RubrovaLocalDemoRetail` y `RubrovaLocalDemoInventory`, no instala APIs de prueba y lo declara en su propio log. Por eso el servidor respondió HTTP 404 `Action Sales.rubrovaTestPosSessionSelectionApi was not found`. No fue un fallo de servidor, PostgreSQL, selector ni apertura del turno.
- **Separación correcta de responsabilidades:** para el smoke CI con dos cajas, se conserva obligatoria la consulta server-side que exige una sesión abierta en `rubrova-ci` y cero en `rubrova-ci-refund`. Para la demo local de caja única, la comprobación se basa en el valor exacto y único del selector nativo más la confirmación de apertura del turno en la UI. No se incorpora el fixture ni el endpoint CI a los módulos de producción o a la base persistente de demo.
- **Corrección aplicada en esta revisión:** condicionar la API de dos cajas a `not demo_mode`; en modo demo registrar explícitamente que la API no aplica y que la validación de sesión se confirmó por UI. La misma variable `demo_mode` gobierna luego la búsqueda del artículo demo.
- **Regresión añadida:** el test de extensiones comprueba que la invocación del endpoint CI queda detrás del guard `demo_mode` y que la rama de demo emite sus marcadores UI-only. La verificación server-side original sigue exigida para el fixture comercial CI.
- **Pendiente:** ejecutar nuevamente prevalidación, Windows, compilación y smoke ARM64. La demo no se considera aceptada hasta emitir `UI_LOCAL_DEMO_SESSION_OPEN=true`, localizar el artículo `Producto de demostración Rubrova` y verificar las 10 unidades iniciales. `main` no se modifica; PR #16 permanece sin integrar.

### 2026-11-27 — REP-039 — Selector POS de una sola caja renderizado como campo de valor

- **Evidencia:** workflow #507, SHA `0ad7724`, [ejecución](https://github.com/JavierGrecco/Rubrova/actions/runs/46014270864). Prevalidación, Windows y compilación completa pasaron. El smoke nativo macOS ARM64 también completó el flujo comercial principal, el cierre, el reinicio y las conciliaciones persistidas de venta, devoluciones, reintegros, inventario e incidencias.
- **Resultado de la demostración:** el segundo runtime inició PostgreSQL, lsFusion y Tomcat. La UI confirmó `UI_POS_SCREEN_AVAILABLE=true`, `UI_POS_REGISTER_FOUND=true`, `UI_POS_SCREEN_OPEN_SESSION_ACTION_FOUND=true` y el campo visible del selector contenía exactamente `Caja de demostración Rubrova`. El botón nativo `Abrir turno` estaba visible.
- **Causa del fallo:** `wait_until_form_loaded` ya reconocía el valor del campo porque incluye `input.value` en su instantánea. Sin embargo, `select_pos_register` sólo buscaba un nodo de texto con `get_by_text(...)` y después un `label[for]` asociado a un radio. MyCompany renderiza el `name SELECTOR` como un campo de texto cuando el runtime dispone de una sola caja; su nombre seleccionado está en `input.value`, no en un nodo de texto. El timeout de Playwright era, por lo tanto, una incompatibilidad del inspector con la segunda representación nativa del selector, no una caja ausente ni un fallo de carga de MyCompany.
- **Separación frente a REP-038:** #505 sí mostró `Invoicing.bank(BankAccount)` sin asignar en la cuenta bancaria local. La corrección anidada de banco → cuenta → POS se aplicó en `b3f5264`; #507 inició la demostración y no volvió a registrar esa propiedad faltante. La corrección bancaria y el fallo de detección del selector son dos causas distintas.
- **Corrección aplicada en esta revisión:** antes de buscar labels/radios, el inspector consulta los campos de texto visibles y acepta sólo una coincidencia exacta y única del valor solicitado. Registra `UI_POS_REGISTER_VALUE_FIELD_MATCH_COUNT` y el HTML/atributos del campo para auditoría. Si encuentra ese valor, lo considera ya seleccionado y no interactúa con él. Cuando hay varios POS, conserva el camino anterior: localizar el label, leer el radio nativo, cambiarlo sólo cuando sea necesario y verificar `checked`.
- **Regresión añadida:** el test de extensiones comprueba tanto el camino de campo de valor de una sola caja como el camino de radio multi-POS. No se relaja la aserción server-side que verifica a qué caja pertenece el turno.
- **Pendiente:** volver a ejecutar prevalidación, Windows, compilación y smoke macOS ARM64. La demo no se considera aceptada hasta abrir su turno, localizar el producto de muestra y verificar las 10 unidades iniciales. `main` continúa intacta; PR #16 permanece sin integrar.

### 2026-11-27 — REP-038 — Fixture de demostración: referencia obligatoria de cuenta bancaria

- **Evidencia:** workflow #505, SHA `de9b054`, [ejecución](https://github.com/JavierGrecco/Rubrova/actions/runs/46010217216). La prevalidación (37/37), Windows y compilación de lsFusion + cliente GWT + MyCompany 6.2 pasaron. El smoke macOS ARM64 completó la aceptación comercial principal: apertura de turno, venta y cobro, conciliación de stock, devoluciones parciales, guard acumulado por método, competencia serializable, cancelaciones, cierre y conciliación del turno.
- **Fallo aislado restante:** la etapa posterior de demostración persistente no encontró la caja `Caja de demostración Rubrova`; el POS nativo no mostró su selector y el smoke terminó en `UI_POS_SCREEN`. El servidor sí cargó los módulos `RubrovaLocalDemoRetail` y `RubrovaLocalDemoInventory`; no fue un error de sintaxis LSF ni un fallo de arranque del servidor.
- **Causa técnica observada en los logs:** durante `onStarted`, MyCompany registró que la propiedad obligatoria `Invoicing.bank(BankAccount)` no estaba asignada para la cuenta bancaria de demostración `000000000099`. El contrato de MyCompany 6.2 declara esa propiedad como `DATA Bank (BankAccount) NONULL`. La fixture local creaba el banco y la cuenta en bloques separados y volvía a resolver el banco mediante `GROUP MAX` dentro de la misma inicialización; en cambio, la fixture CI que funciona crea `Bank`, `BankAccount` y `Pos` en una cadena anidada y asigna directamente la variable `bankDemo`.
- **Corrección aplicada en esta revisión:** alinear la fixture local con el patrón nativo ya probado en CI: los tres objetos quedan anidados en una misma cadena `NEW`, y `bank(cardAccountDemo) <- bankDemo` asigna la relación sin una búsqueda intermedia. Se conserva una reparación no destructiva para cuentas demo previamente creadas que puedan localizarse. No se borra la base de demostración.
- **Regresión añadida:** `test_runtime_native_preview.py` verifica el orden de creación banco → cuenta bancaria → POS, la asignación directa de `bankDemo` y que la ruta nueva no utilice el getter agrupado para inicializar esa relación.
- **Pendiente:** repetir prevalidación, compilación y smoke macOS ARM64. La aceptación comercial principal de #505 queda documentada como aprobada para ese SHA; la demostración local todavía no está aceptada hasta que el mismo flujo vuelva a mostrar la caja, permita abrir su turno y confirme el producto y las 10 unidades iniciales. `main` permanece intacto y PR #16 no se integra.
- **Prevalidación #506:** se detuvo antes de build/runtime por una aserción del test Node que aún esperaba la referencia indirecta anterior `bank(cardAccountDemo) <- rubrovaDemoCardBank()`. El nuevo fixture usa correctamente la variable directa `bankDemo`; se actualizó la regresión para exigir la asignación y el orden anidado, no para relajar el comportamiento. No fue un error de compilación LSF ni invalida la evidencia de #505.


### 2026-11-27 — REP-037 — Auditoría de integración contra las fuentes nativas MyCompany 6.2

- **Fuente fijada y verificada:** el snapshot de MyCompany incluido en Rubrova corresponde al commit oficial `d21ca6978717b98b6300d90267f9767db7414008` (release 6.2, 18/05/2026); `vendor/mycompany/.rubrova-source.json` y `platform/mycompany-6.2.lock.json` coinciden. La auditoría leyó los contratos originales, no sólo las pruebas Rubrova.
- **POS/sesión — integración correcta en el dominio:** MyCompany ya define `posDashboard` como `LOCALASYNC`, selecciona `Pos` mediante `name SELECTOR` y filtra la sesión con `openedSession(p)`. El inicio/cierre de turno, las facturas, las líneas y los pagos pertenecen a Retail/Invoicing. Rubrova no debe sustituir ese selector ni crear una sesión paralela.
- **Diagnóstico exacto de #502:** prevalidación compartida, Windows y compilación completa de lsFusion + cliente GWT + MyCompany 6.2 pasaron. El runtime nativo macOS ARM64 inició PostgreSQL/servidor, cargó los 723 módulos, autenticó la UI y pasó inventario, reposición y controles de stocktake (cero/NULL/positivo). Se detuvo antes de abrir el turno: Playwright clicó el `label` del POS principal aunque podía estar ya seleccionado; un tooltip de fuente `PosDashboard(201:13)` interceptó el clic. No hay evidencia de fallo en el motor, en el turno ni en la venta para este run; la asignación de sesión tampoco quedó validada porque el endpoint de comprobación no llegó a ejecutarse.
- **Corrección del inspector:** consultar el radio asociado al label y su estado `checked`; si ya está seleccionado, no hacer clic. Si no lo está, cerrar el tooltip y operar sobre el radio nativo; después exigir que quede marcado y mantener la comprobación server-side `mainOpenSessions=1, refundOpenSessions=0` antes de vender. Los diagnósticos ahora registran id y estado checked de los selectores.
- **Responsabilidades y namespaces LSF:** `RubrovaRetailReturns` extiende el hook abstracto `CreditNote.fill(BillLine, InvoiceLine)` y contiene el helper monetario `amount[Debt](OutgoingPayment)` dentro de su único `NAMESPACE Invoicing`; por eso declara la dependencia `OutgoingPaymentDebt`. `RubrovaRetailRefundLimits` conserva un único `NAMESPACE Retail` y requiere `RubrovaRetailReturns` para consultar ese importe, junto con los contratos nativos de sesión y cobros. No se cambia de namespace dentro de un archivo LSF: el #504 demostró que esa construcción no es válida y ahora existe una regresión estática específica.
- **Límite monetario:** se conserva `amount[Debt](OutgoingPayment)` para medir el egreso real, normalizado a la moneda del ledger. No se sustituye por `paid(Bill, OutgoingPayment)`, que representa la imputación al documento. En el flujo de devolución POS nativo MyCompany asigna ambos por el mismo importe; mantener el total del egreso en el cupo es deliberado y evita ocultar dinero efectivamente reintegrado.
- **Terminales y resiliencia — alcance real:** `RubrovaPaymentTerminals` es hoy un modelo de configuración/trazabilidad (intenciones, intentos, eventos, reintegros y liquidaciones), no controla un dispositivo ni ejecuta cobros HTTP. `RubrovaIntegrationResilience` tiene registro durable de incidencias y un helper GET con timeout; no es una cola ni implementa POST/reintentos automáticos. Se quita la dependencia directa terminal→resiliencia hasta que exista un adaptador que realmente la invoque; ambos módulos continúan cargados por `RubrovaCustom`.
- **Reposición — integración nativa:** `RubrovaReplenishmentExport` sólo lee `Inventory`, `Sales` y `Purchase` (stock físico/disponible, compromisos de despacho, reservas de ShipmentLine y recepciones previstas); no crea ledger ni modifica documentos. Los escenarios sintéticos del runtime cubrieron datos positivos; falta reconciliar el contrato en una base comercial real y con colecciones vacías/NULL.
- **Corrección documental:** el estado anterior decía que `RubrovaRetailReturns` seguía fuera de `main`, contradiciendo la aceptación de PR #15. Ahora se distingue esa integración ya aceptada del guard monetario de PR #16.
- **Validación actualizada:** #504 falló por dos declaraciones `NAMESPACE` en un mismo módulo; #505 superó preflight, Windows, compilación e inicialización/aceptación del flujo comercial principal. #507 volvió a superar preflight, Windows y compilación; el flujo comercial principal, el reinicio y las conciliaciones persistidas pasaron. En #508 también quedaron confirmadas la corrección bancaria y la detección del selector: la caja exacta se reconoció y el turno se abrió. El nuevo bloqueo corresponde a una API de prueba CI invocada indebidamente desde la demo persistente, documentado en REP-040.

### 2026-11-27 — REP-036 — Evitar regex doblemente escapadas en regresión de cuentas

- **Evidencia:** workflow #496, HEAD `710cc6d`, [run](https://github.com/JavierGrecco/Rubrova/actions/runs/45941019832). Windows pasó. La prevalidación falló una prueba Node de las 37; las restantes 36 pasaron. Build y smoke quedaron omitidos por la dependencia correcta del preflight.
- **Causa:** la nueva regresión escribía expresiones regulares con doble escape y esperaba barras invertidas literales alrededor de paréntesis del código LSF. El texto fuente era correcto; la expectativa de test no coincidía.
- **Corrección:** reemplazar esos patrones por `String.includes` exactos para la expresión `cashBalance` y las asignaciones de cuenta de ambas cajas, además de comprobar que el puesto de reintegros no referencia las cuentas del POS principal.
- **Alcance:** no es evidencia de un error de compilación o runtime ni invalida el diagnóstico de contaminación entre fixtures de REP-035. Se requiere repetir el preflight y después build/runtime con el nuevo commit.

### 2026-11-27 — REP-035 — Aislar las cuentas sintéticas del POS de reintegros

- **Evidencia:** workflow #495, HEAD `ca5ff7e`, [run](https://github.com/JavierGrecco/Rubrova/actions/runs/45939652935). Preflight 37/37 Node y 34/34 validaciones adicionales, Windows y compilación completa pasaron.
- **Cobertura funcional observada:** macOS ARM64 completó autenticación, fixture de venta mixta, rechazo del exceso por método, carrera concurrente (una aceptación y un rechazo por el guard), cancelación de la nota sin liberar el cupo, cancelación de los dos egresos, liberación del cupo y conciliación: 3 notas, ARS 1.250, unidad devuelta, stock 10 y saldos finales ARS 1.000/1.000.
- **Fallo posterior:** el smoke general cerró el turno POS y devolvió ventas ARS 1.250, devoluciones ARS 1.250, pero `cashBalance=1000` en lugar de cero. La aserción de caja no se relaja.
- **Causa confirmada:** la fixture de dos puestos asignaba `cashAccountCI` y `cardAccountCI` tanto a `rubrova-ci` como a `rubrova-ci-refund`. MyCompany define `cashBalance(Pos)` como el saldo de `account(Pos, cashPaymentMethod())`; por tanto, el ingreso inicial independiente del segundo escenario impactaba el cajón del primero. El comportamiento detectado es una fuga de aislamiento entre datos sintéticos, no un problema del guard acumulado.
- **Corrección en esta revisión:** crear para el POS de reintegros su propia cuenta central, su propia `CashAccount` y su propia `BankAccount`; mantener las cuentas originales exclusivamente en el POS principal. Agregar test estático de tipo y asignación para ambas cajas, y prohibir que la caja secundaria vuelva a referenciar las cuentas del POS principal.
- **Pendiente:** preflight, compilación y smoke macOS ARM64; verificar que el cierre principal vuelve a caja neta cero, y luego completar reinicio/persistencia del escenario de reintegros. No integrar a `main` hasta pasar todas esas etapas.

- **Runs #496–#499:** [#496](https://github.com/JavierGrecco/Rubrova/actions/runs/45941019832), HEAD `710cc6d`, pasó Windows pero la prevalidación se detuvo por una aserción estática obsoleta. [#497](https://github.com/JavierGrecco/Rubrova/actions/runs/45941124530), HEAD `04e5e5f`, [#498](https://github.com/JavierGrecco/Rubrova/actions/runs/45942147865), HEAD `625fe33`, y [#499](https://github.com/JavierGrecco/Rubrova/actions/runs/45942880679), HEAD `12faa2e`, pasaron prevalidación, Windows y compilación completa, pero el smoke macOS ARM64 se detuvo antes del login por el parámetro `refundCentralAccountCI` no encontrado. En #499, la ubicación exacta fue `RubrovaCIRetailFixture:74:80`.
- **Diagnóstico confirmado tras #499:** las variables introducidas por `NEW alias = Clase { ... }` sólo están disponibles dentro del cuerpo de ese bloque y en los bloques descendientes, nunca desde bloques hermanos. Las dos correcciones anteriores movieron declaraciones sin anidar la inicialización que consumía sus parámetros.
- **Corrección de alcance:** encadenar las dependencias de forma explícita: `refundCentralAccountCI` contiene `refundCashAccountCI`; ésta contiene `refundCardAccountCI`; y ésta contiene `refundCashRegisterCI`. El test estático verifica orden y profundidad para cada parámetro.
- **Run #500:** [ejecución](https://github.com/JavierGrecco/Rubrova/actions/runs/45943975659), SHA `96f5351`. Pasaron prevalidación, Windows y compilación; el servidor nativo macOS ARM64 inicializó los 723 módulos, autenticó al administrador y abrió el POS. El smoke no pudo conciliar la venta con la caja principal: el turno había quedado abierto en `Caja de prueba de reintegros mixtos`, mientras la API filtraba por `rubrova-ci` (`Caja de prueba Rubrova`). La captura de sesión mostraba el puesto secundario como seleccionado y el snapshot posterior reflejó disponibilidad de stock 7 en lugar de 8. La causa fue que `wait_until_form_loaded` comprobaba la presencia del nombre esperado, pero no seleccionaba ese puesto; el orden de creación de objetos `NEW` había cambiado la selección predeterminada.
- **Corrección aplicada ahora:** crear primero `cashRegisterCI` y después la cadena aislada de reintegros; el inspector hace clic explícito sobre el nombre exacto del puesto solicitado. Se añade `rubrovaTestPosSessionSelectionApi`, que comprueba en el servidor que haya exactamente una sesión abierta en `rubrova-ci` y ninguna en `rubrova-ci-refund` antes de agregar/cobrar productos. La regresión estática protege la selección explícita, la conciliación de sesión y el orden de creación.
- **Validación pendiente:** prevalidación, compilación y smoke macOS ARM64 sobre el nuevo commit. Criterio inmediato: verificar que la sesión pertenece al POS principal antes de vender; después pasar conciliación de venta, caja neta cero, guard por medio, concurrencia, cancelación de nota/egresos y persistencia. No integrar a `main` hasta completar esa aceptación.

### 2026-11-27 — REP-034 — Verificar cancelación de nota con estado nativo explícito

- **Evidencia:** workflow #494, HEAD `33e69893`, [run](https://github.com/JavierGrecco/Rubrova/actions/runs/45937795996). Preflight 37/37 Node, 34/34 validaciones adicionales, Windows y compilación completa pasaron. El smoke macOS ARM64 inició el servidor y completó la venta mixta, el exceso acumulado y la carrera concurrente.
- **Resultado de runtime:** exactamente una de las dos devoluciones concurrentes se aceptó; la perdedora informó el mensaje del límite acumulado. La cancelación de la primera nota conservó dos egresos activos, los importes reintegrados de ARS 500/750, los saldos de efectivo/banco de ARS 1.000/1.000 y rechazó otro reintegro por el guard.
- **Causa del fallo del smoke:** el inspector exigía `originalBillActive is False`. MyCompany define `active(Bill)` como `ready(Bill) AND NOT canceled(Bill)`; el resultado derivado inactivo no llegó como booleano `false` explícito en el JSON exportado. La aserción confundía la omisión de ese valor derivado con una nota activa, a pesar de las restantes evidencias. La cancelación aún debe verificarse con el estado persistido explícito; no se considera completada la cobertura de cancelación/persistencia.
- **Corrección en la rama:** exportar `canceled`, `ready` y una proyección textual `active/inactive` de la nota; comprobar esos campos al cancelar sólo la nota, después de cancelar sus egresos y tras reiniciar. La prueba estática también prohíbe volver a depender de la serialización del booleano derivado.
- **Pendiente de aceptación:** nuevo preflight, build y smoke macOS ARM64 para comprobar la corrección y ejecutar cancelación de egresos, conciliación y persistencia post-reinicio. No integrar a `main` mientras esas etapas sigan sin evidencia.

### 2026-11-27 — REP-033 — Acotar regresión estática del saldo inicial

- **Evidencia:** workflow #493, SHA `48c61d2`. Windows pasó. El preflight informó 36/37 pruebas Node aprobadas y una regresión fallida por una aserción demasiado amplia; por dependencia quedaron omitidos build y smoke nativo.
- **Causa:** el test prohibía toda aparición de `Retail.paymentMethod` en el bloque de saldos iniciales. La selección de la cuenta bancaria de tarjeta necesita consultar `Retail.paymentMethod('card')`, aunque el movimiento de apertura no se asocia a factura ni pago minorista aplicado.
- **Corrección:** prohibir únicamente `Invoicing.paid` y la relación `Retail.paymentMethod(openingCash|openingCard, ...)`. La selección de la cuenta por método permanece permitida.
- **Pendiente:** repetir preflight, build y smoke ARM64 para validar el uso real del tipo nativo `initial`, los saldos de ARS 1.000 y el mensaje del guard.

- **Prevalidación del run #493 (SHA `48c61d2`, [workflow](https://github.com/JavierGrecco/Rubrova/actions/runs/45937691881)):** Windows pasó. La prevalidación ejecutó 37 pruebas Node y encontró un único fallo en el test nuevo: la aserción que debía impedir asociar el saldo inicial a una factura también prohibía la referencia al método de pago necesaria para seleccionar la cuenta bancaria. El código de la fixture no había asociado el saldo inicial a ninguna factura; fue una expectativa estática demasiado amplia. Build y runtime quedaron omitidos por la dependencia del preflight. Se acota la aserción para prohibir sólo `Retail.paymentMethod(openingCash|openingCard, ...)` e `Invoicing.paid`, manteniendo permitido seleccionar la cuenta con `Retail.paymentMethod('card')`. No es evidencia de un fallo del motor ni del guard acumulado.

### 2026-11-27 — REP-032 — Separar saldo de tesorería del límite de reintegro

- **Evidencia:** workflow #492, SHA `7d08b88`. La factura mixta y el primer reintegro se guardaron correctamente: ARS 500 efectivo + ARS 750 tarjeta; reintegro de ARS 200 efectivo + ARS 300 tarjeta.
- **Causa del rechazo enmascarado:** el pago de salida de ARS 600 por tarjeta fue rechazado por el constraint nativo de saldo de cuenta porque el saldo bancario disponible quedaba en -ARS 150. El mensaje no correspondía al límite acumulado Rubrova. La prueba detectó correctamente esa diferencia y falló.
- **Decisión de test:** mantener activo el constraint nativo de saldo negativo. Aportar ARS 1.000 de saldo inicial independiente mediante pagos nativos `IncomingPayment` de tipo `initial` en las cuentas sintéticas de efectivo y banco. No asociarlos a la factura de venta; el cobro aplicado a esa factura sigue siendo exactamente ARS 500/750.
- **Conciliación adicional:** verificar saldo de cada cuenta en la preparación (ARS 1.300/1.450 después del primer reintegro), al completar el total (ARS 1.000/1.000), después de cancelar sólo la nota, después de cancelar los egresos y tras el reinicio.
- **Concurrencia:** un resultado `accepted=null` es un rechazo válido sólo cuando `applyMessage` informa explícitamente la restricción de límite acumulado. Un mensaje de saldo negativo o un error genérico no pasa.
- **Pendiente:** compilar y repetir el smoke ARM64. El guard aún no tiene aceptación E2E.

### 2026-11-28 — REP-077 — Estado post-cancelación observable y semántica NULL de lsFusion

- **Evidencia previa:** el run [#645](https://github.com/JavierGrecco/Rubrova/actions/runs/46197696231) comprobó la creación nativa de Bill `PDP/000001`, relación con pedido/ReceiptLine, qty=2, price=$1.000 y costo observado $2.000. La cancelación se pulsó desde UI, pero la lectura posterior no confirmó `canceled(Bill)`.
- **Cambio de diagnóstico:** la fixture CI exporta siempre el estado actual nativo de Bill, vínculo, cantidades, costo y Receipt aun cuando no se haya completado la captura consolidada post-cancelación. El inspector consulta el endpoint independientemente hasta 25 segundos; la desaparición del botón no se usa como prueba de persistencia.
- **Fallo de runtime #647:** preflight, Windows y compilación completa pasaron; el servidor rechazó `RubrovaCIReplenishmentFixture:768:86` porque lsFusion 6.2 exige `NULL` en ausencia y no admite el literal `FALSE` en esa expresión. No hubo UI ni repetición del ciclo.
- **Corrección:** sustituir `ELSE FALSE` por `ELSE NULL` y añadir una regresión estática que impida reintroducir ese literal. El cambio se limita a la fixture y al test; no modifica MyCompany upstream ni ledgers.
- **Próximo criterio:** repetir el smoke; confirmar `canceled(Bill)=true`, `active(Bill)=false`, Receipt Done/activa, stock y costo observados. La persistencia tras reinicio, reemisión y costo diferencial siguen pendientes.

## 11. Anexos históricos preservados

Los anexos siguientes contienen el texto completo de las auditorías, contratos, relaciones, decisiones, iteraciones y hojas de trabajo anteriores. Los estados y referencias de sus cabeceras son históricos. Las secciones vigentes 1–10 prevalecen y se actualizan cuando exista evidencia nueva.



<a id="a-reuse-first"></a>

## Anexo A — Auditoría reuse-first de MyCompany y lsFusion

> **Archivo histórico consolidado.** El contenido original se preserva; su estado está subordinado a las secciones vigentes de este manual.

**Estado:** auditoría de fuentes y contratos; lo observado en código se distingue de lo que aún requiere prueba de runtime.  
**Revisión Rubrova:** 475ca9224520d296b23990071b1c79f00d6dced9.  
**Plataforma fijada:** lsFusion 6.2, commit dd4dbe5bf9b136e73e18fe25d741253929324350.  
**ERP/POS fijado:** MyCompany 6.2, commit d21ca6978717b98b6300d90267f9767db7414008.

> La regla para el producto es aprovechar primero el comportamiento nativo completo. No crear un documento, ledger, API o proceso Rubrova equivalente hasta haber seguido su implementación base desde la pantalla/acción hasta el documento, los estados, los pagos, los ledgers y los informes.

## 1. Resultado ejecutivo

El inventario fijado por el repositorio declara 1.335 archivos MyCompany, incluidos 800 módulos LSF, y 4.887 archivos de lsFusion, incluidos 3.330 fuentes Java. Los metadatos exactos están en platform/source-lock.json y platform/mycompany-6.2.lock.json. Son snapshots completos, versionados dentro de Rubrova.

La composición principal MyCompany.lsf requiere:
- servicios de plataforma: Eval, ProcessMonitor, Backup, Chat y Documentation;
- datos maestros: MasterDataP;
- Inventory, Invoicing, InvoicingInventory, Purchase, Sales y Retail;
- Manufacturing, ProjectManagement, HumanResources, CRM y Fleet;
- BillReceiptCost y BillReceiptCostService.

La base incorporada es sustancialmente más amplia que lo que Rubrova había comenzado a utilizar. Esta auditoría encontró capacidades adicionales que ya podemos aprovechar:

1. Stocktake de mercadería con teórico, conteo real, hojas separadas, búsqueda por barcode y contabilización de diferencias en el ledger.
2. Transferencias, aceptación, picking por ubicación, put-away, lotes/series y mermas.
3. Costeo FIFO, AVCO/promedio y precio estándar; valoración histórica; costo real de recepciones, despachos, ajustes y fabricación; asignación de fletes/servicios.
4. APIs nativas de catálogo, categorías, atributos, precios, inventario, pedidos y tareas.
5. Autenticación, roles/permisos, acceso por depósito, backups, scheduler, monitor de procesos y visor de documentación.
6. CRM a pedido, órdenes de compra vinculadas a ventas, fabricación a compras, calendario de deudas y caja.
7. Adaptadores regionales opcionales que contienen patrones útiles, pero no están activos ni listos para Argentina.

La conclusión no es cargar todo sin criterio. Es consumir la lógica base, mantener sus ledgers como autoridad, y sumar en Rubrova las diferencias que realmente necesitemos.

## 2. Qué está incorporado y qué está activo

### 2.1 Composición principal

MyCompany.lsf carga la mayoría de los dominios de ERP/POS y los módulos transversales señalados arriba. Que un dominio esté incluido no garantiza que toda función esté activada: dependen de tipos de documento, default data, parámetros, permisos y configuración de compañía.

El código bajo vendor/mycompany/src/main/lsfusion/region/ también está incorporado al snapshot, pero no forma parte de MyCompany.lsf. En el árbol revisado hay raíces regionales BG, PL y RU; no hay raíz Argentina/ARCA.

### 2.2 Integraciones regionales

| Raíz opcional | Ejemplos de capacidad | Decisión para Rubrova |
|---|---|---|
| MyCompanyRu | driver fiscal ATOL, Wazzup, EnterpriseData, CRPT, DaData, FusionWMS, telefonía | no activar indiscriminadamente; adaptar proveedor, seguridad y país |
| MyCompanyPl | KSeF, certificados/tokens, consulta y envío de facturas, REGON | no activar en Argentina |
| BG | telefonía Zadarma y módulos asociados | estudiar el patrón, no la configuración |

MyCompanyRu.lsf y MyCompanyPl.lsf declaran explícitamente las dependencias regionales. No deben agregarse a RubrovaCustom sólo porque sus fuentes estén presentes.

El modelo genérico Tax/TaxGroup/TaxItem permite calcular impuestos y precios con/sin impuestos. No hay una raíz Argentina/ARCA en el snapshot revisado. La facturación fiscal argentina requiere un adaptador propio con CAE/CAEA, comprobantes, puntos de venta, contingencia, reintentos y reconciliación.

## 3. Capacidades nativas que Rubrova debe reutilizar

### 3.1 Datos maestros

MyCompany ya tiene:
- Item/Product/Service, categorías jerárquicas, variantes, atributos, UOM, imágenes y códigos de barra;
- Partner, Individual, LegalEntity, clientes/proveedores, contactos, bancos, historial, etiquetas y atributos;
- Employee, Company, Department, Location, Currency, Country y ExchangeRate;
- ItemCost con costo planificado por fecha.

Rutas principales: masterdata/items/, masterdata/partners/, masterdata/partners/employees/, masterdata/company/, masterdata/locations/ y masterdata/currency/.

**Regla:** no crear clases paralelas de producto, cliente, proveedor, sucursal o marca cuando corresponda extender el objeto nativo. Una integración no debe fabricar una segunda identidad del mismo artículo.

### 3.2 POS, turnos, pagos y caja

MyCompany implementa:
- Pos como caja lógica y Session como turno;
- openedSession(Pos) y openSession para evitar dos turnos abiertos en una caja;
- beforeOpen/afterOpen y beforeClose/afterClose como puntos abstractos;
- factura minorista, líneas, búsqueda, barcode, touch, descuentos y totalización;
- pagos divididos por PaymentMethod, creando IncomingPayment por cada medio;
- devolución Bill y egresos OutgoingPayment por medio;
- depósito y retiro de efectivo como movimientos financieros separados;
- saldos teóricos por cuenta y netos del turno por medio.

Fuentes: retail/pos/, retail/sessions/Session.lsf, SessionInvoice.lsf, SessionPayment.lsf, PosDashboardPayment.lsf y PosDashboardCash.lsf.

Los medios iniciales son efectivo y tarjeta. QR, transferencia y otros métodos se configuran con PaymentMethod, tipos financieros y cuentas; no justifican crear otro ledger.

**Distinción crítica:** Session/POS conserva pagos, depósitos, retiros y saldo teórico. En el modelo POS central inspeccionado no encontré conteo físico de billetes/monedas. El arqueo de efectivo es una capacidad Rubrova pendiente, distinta del stocktake de mercadería descrito abajo. No ajustar el saldo financiero sobrescribiendo Payment.

### 3.3 Compras, ventas, facturas y deuda

MyCompany ya soporta:
- pedidos de compra/venta confirmados;
- recepciones y despachos parciales;
- reservas antes del movimiento físico;
- políticas de facturación por cantidad pedida o por cantidad recibida/despachada;
- Bills/Invoices, notas de crédito, cobros, pagos y conciliación de deuda;
- descuentos por producto, atributos, tags de socio y ubicación;
- listas de precios y precios históricos;
- impuestos genéricos y tax-inclusive price.

Los documentos mantienen relaciones a sus líneas originales. Pedido, recepción/despacho, factura/nota de crédito y pago son etapas diferentes; sus estados y cantidades no son intercambiables.

Módulos representativos: PurchaseOrderReceipt, PurchaseOrderBill, PurchaseOrderBillReceipt, SalesOrderShipment, SalesOrderInvoice, SalesOrderInvoiceShipment, BillDebt, BillPayment, InvoiceDebt, SessionPayment y Payment.

### 3.4 Inventario físico: el stocktake ya existe

Esta fue una omisión importante de la investigación anterior. MyCompany ya implementa un circuito de conteo físico con diferencias contabilizadas en el ledger.

Fuentes:
- inventory/adjustments/Adjustment.lsf
- AdjustmentInProgress.lsf
- AdjustmentDone.lsf
- AdjustmentCreate.lsf
- inventory/adjustments/lists/AdjustmentList.lsf
- AdjustmentListSearch.lsf
- AdjustmentCost.lsf

Flujo observado:
1. Se crea Adjustment para ubicación, tipo y opcionalmente categoría.
2. Fill crea las líneas de productos/ubicaciones elegibles y calcula theoreticalQuantity desde prevOnHandB(location, product, dateTime(ajuste)); es teórico histórico a la fecha del conteo.
3. En borrador, realQuantity se inicia con theoreticalQuantity si no se usa la agregación de hojas.
4. Mark as ToDo pasa el ajuste a inProgress; el operador carga cantidades reales y puede filtrar mismatch, surplus y missing.
5. Con useList se crean AdjustmentList separadas; se agregan cantidades por producto/ubicación al ajuste padre. AdjustmentListSearch incorpora captura por barcode.
6. Validate marca done y genera InvAdjustment con realQuantity menos theoreticalQuantity.
7. InvAdjustment se incorpora al InvLedger; AdjustmentCost contempla su costo.

**Uso Rubrova:** extender el proceso nativo con conteo ciego, asignación por zona/operador, reconteo, tolerancias, autorización de diferencias, evidencias y auditoría si hacen falta. No crear una segunda tabla de stock ni otro motor de diferencias.

**Pruebas pendientes:** producto omitido, conteo cero, líneas duplicadas en hojas, producto en varias ubicaciones, cambio de stock entre fecha teórica y conteo, reconteo, cancelación, doble validación, permisos y costo de ajuste. Verificar Fill para productos con onHand cero y el mecanismo para agregar artículos no incluidos automáticamente.

### 3.5 Operación logística, lotes y mermas

MyCompany también incluye:
- TransferBulkCreate y TransferMobile;
- ShipmentAcceptance con confirmación de recepción por depósito;
- LocationProduct para ubicar productos;
- ShipmentPicking por ubicación y PickingTaskMobile;
- ReceiptPutAway para distribuir mercadería recibida en ubicaciones hijas;
- Scrap/ScrapInv para registrar merma y salida física;
- Lot, ReceiptLot, ShipmentLot, AdjustmentLot, ScrapLot, InvoiceLot, CreditNoteLot y POS lotes/series.

Los módulos de lotes manejan barcode, asignación de cantidad por lote y validación de que la suma de lotes coincida con la cantidad de línea. La cantidad física sigue contabilizándose a través de sus ledgers, no mediante un stock Rubrova duplicado.

### 3.6 Costos y rentabilidad

Hay tres conceptos diferentes:

1. ItemCost: costo planificado/histórico del producto por fecha.
2. CostLedger: costo real de movimientos de inventario, con métodos standardPrice, avco y fifo, heredados/configurados por categoría/producto.
3. SalesLedger: hechos comerciales de facturas y devoluciones con cantidad, importe, impuestos, costo y margen.

Módulos:
- inventory/ledgers/cost/CostProduct.lsf
- masterdata/items/ItemCost.lsf
- inventory/ledgers/cost/CostLedger.lsf
- inventory/receipts/ReceiptCost.lsf
- inventory/shipments/ShipmentCost.lsf
- inventory/adjustments/AdjustmentCost.lsf
- invoicing/inventory/receipts/BillReceiptCost.lsf
- BillReceiptCostService.lsf
- manufacturing/orders/ManufacturingOrderCost.lsf
- sales/ledgers/SalesLedger.lsf
- SalesLedgerInvoiceShipment.lsf
- SalesLedgerBillReceipt.lsf

BillReceiptCost y BillReceiptCostService asignan costo de la factura de proveedor y gastos de servicios a las recepciones. ManufacturingOrderCost separa materiales, extra, mano de obra y servicios. SalesLedgerInvoiceShipment añade costos reales de ShipmentLine a las facturas vinculadas; SalesLedgerBillReceipt añade costos reales de ReceiptLine a las devoluciones vinculadas.

**Regla para los márgenes:** usar el ledger comercial y preservar si el costo viene de ItemCost planificado o del movimiento real. Probar facturas con/sin ShipmentLine, devoluciones con/sin ReceiptLine, descuentos, costos de servicio, moneda y ajustes retroactivos.

**Riesgo FIFO que requiere regresión:** CostLedger.lsf tiene comentados filtros temporales dateTime(InCostLedger) <= dateTime(OutCostLedger) en dos bloques de asignación FIFO. No concluyo que sea un bug; sí significa que no debemos afirmar que el costo FIFO histórico está validado hasta probar una salida fechada antes de una entrada, varias capas y recálculo desde fecha.

### 3.7 Fabricación y compras por demanda

BOM, operaciones, centros de trabajo, ManufacturingOrder, WorkOrder y costos ya están implementados. Consumos y productos terminados alimentan InvLedger; reservas de materiales y producción planificada afectan ResLedger/available según la opción increaseAvailableStock. PurchaseOrderManufacturingAuto calcula demanda de materiales por consumos/periodos y MyCompany 6.2 permite crear pedidos de compra desde órdenes de fabricación seleccionadas.

No reconstruir BOM, cálculo de consumo, reservas de fabricación o costo de producción como servicios Rubrova paralelos.

### 3.8 CRM, proyectos, RR. HH. y flota

- CRM: leads, actividades/llamadas, campaña/medio/fuente, artículos y acción de creación de Sales.Order desde un Lead.
- Proyectos: Project/Task, asignación, equipos, kanban, horas, timesheets, asistencia, turnos y relaciones a ventas, compras, facturas, fabricación y logística.
- HR: empleados, postulaciones, asistencia, nómina/payslips, tipos y numeración, tarifas históricas.
- Fleet: vehículos, conductores, contratos, mantenimiento y servicios.

Estos dominios ya existen. Sólo debemos activarlos y extenderlos cuando haya un caso de uso real.

### 3.9 Cuentas, deuda, bancos y calendario

Además de IncomingPayment/OutgoingPayment, MyCompany trae:
- Payment/Account y saldos históricos;
- IncomingDebt/OutgoingDebt, matching y saldos pendientes;
- importación/exportación bancaria;
- PaymentCalendar para proyectar cambios de deuda y saldo esperado;
- Tax/TaxGroup/TaxItem y cálculos genéricos;
- documentos aduaneros y otros flujos financieros.

El saldo proyectado no equivale a extracto bancario conciliado ni a efectivo contado.

## 4. APIs existentes que no debemos ignorar

Los módulos siguientes están en los árboles de dominio requeridos y aportan acciones marcadas @@api:

| API nativa | Función | Límite observado |
|---|---|---|
| MasterData.getItems | catálogo, barcode, categoría, UOM, país; imagen/descripción opcional | probar filtros, volumen y esquema |
| MasterData.getCategories | jerarquía de categorías | versionado y claves |
| MasterData.getItemAttributes | valores de atributos por artículo | atributos opcionales/dinámicos |
| Sales.getPrices | precio por tipo/lista y fecha | moneda, impuestos y vigencia |
| Inventory.getInventory | onHand por producto/ubicación | no devuelve available/reservas; condiciona por presencia de onHand, no por saldo positivo |
| Sales.newOrders | importar pedidos y líneas desde JSON | sólo alta; número existente hace que se ignore la fila |
| Sales.deleteOrders | borrar pedidos por número | sólo estado draft; no cancela confirmados |
| ProjectManagement.getTasks/addTasks | consultar/importar tareas | mapear relaciones, IDs y asignados |

### SalesOrderAPI: contrato observado

newOrders importa JSON, crea Sales.Order si el número no existe y copia cabecera y líneas; luego aplica el cambio y eleva applyMessage si la transacción no se pudo confirmar. No es un upsert: un número ya existente no actualiza sus líneas/campos. No hay idempotencyKey ni schemaVersion explícitos en la implementación inspeccionada. deleteOrders borra sólo drafts por número. El ejemplo de exportación está comentado.

**Decisión:** comenzar por API nativa. Si la integración necesita upsert, eventos, idempotencia remota, paginación, versión, correlación, permisos o reconciliación, agregar un wrapper/adapter versionado sobre el dueño nativo. No exponer la API suponiendo que es un contrato bidireccional completo.

## 5. Plataforma: seguridad, scheduler, monitor y backup

### 5.1 Seguridad y permisos

Authentication y Security implementan usuarios, roles múltiples, rol principal y permisos permit/forbid/default por navegación, grupos, propiedades y acciones. MyCompany LocationEmployee agrega acceso a ubicaciones por empleado; macros documentales insertan filtros y constraints en documentos según el depósito.

Reutilizar esos mecanismos. Rubrova sí debe agregar auditoría de negocio y matriz de permisos por función sensible, pero no otro login ni una autorización basada solamente en ocultar botones.

### 5.2 Scheduler y operación

Scheduler permite periodicidad, fecha/hora, días, orden de acciones, timeout, ignoreExceptions y logs. Se activa desde onStarted; las tareas deben existir y estar activas. ProcessMonitor aporta diagnóstico de procesos, stack y SQL. Documentation brinda visor Markdown; Eval es el intérprete administrativo y no debe exponerse a integraciones.

Que exista una tarea configurada no garantiza que corra cuando la PC está apagada.

### 5.3 Backup nativo vs backup Rubrova

Backup.lsf aporta backup completo/parcial, exclusión de datos, logs, retención y restauración selectiva. El valor por defecto crea una tarea diaria a las 01:00 con makeBackup y decimateBackups desde loadDefaultData; hay que verificar configuración/actividad del scheduler y dumpDir/binPath en cada instalación.

PostgreDataAdapter usa pg_dump en custom format o directory multithreaded. La restauración selectiva usa pg_restore en una base temporal, para leer tablas/columnas y reintroducir datos al modelo lógico; no es sustituto de restaurar toda la base.

**Riesgo upstream concreto:** customRestoreDB devuelve el nombre de la DB temporal desde el catch de IOException de pg_restore y no hace dropDB en ese catch. Por tanto, un retorno no nulo no demuestra una restauración correcta y puede dejar una DB parcial. No usar restauración selectiva para recuperar datos críticos hasta agregar/regresar esa condición y validar limpieza.

La rutina Rubrova native-postgres-backup.py ya crea un paquete con manifiesto/SHA-256 y restaura sólo en una DB nueva, protegiendo la original. Mantenerla como complemento; sumar copia fuera del equipo y cobertura de archivos/adjuntos/configuración/secretos.

## 6. Integraciones regionales: patrones sí, activación no

### ATOL / driver fiscal local

CashRegister.lsf define CashDriver por POS. CashRegisterAtol extiende esa clase con bridge local HTTP, autenticación Basic y hooks openShift/closeShift/cashIn/cashOut/sell/sellReturn. Es un patrón valioso para futura impresora/driver fiscal argentino. El payload ATOL, los tipos de impuestos y el protocolo corresponden a Rusia; no se pueden reutilizar tal cual para ARCA.

### Wazzup / WhatsApp CRM

Wazzup sincroniza Leads por POST y recibe eventos de contactos/deals. El handler revisado lleva @@api @@noauth, registra el body completo y no muestra verificación de firma. No copiar ese comportamiento: Rubrova requiere verificar origen/firma, deduplicar durablemente, no loguear PII innecesaria y guardar credenciales en un secreto seguro.

### EnterpriseData, KSeF, WMS y telefonía

EnterpriseData importa/exporta estructura de pagos y cuentas estilo 1C; KSeF gestiona certificado/token, sesión, envío y consulta de documentos polacos; FusionWMS integra almacén; CRPT/trazabilidad, DaData y Mango/Zadarma son regionales. Son ejemplos para estudiar la arquitectura del adapter, no integraciones listas para Argentina.

## 7. Qué utiliza Rubrova hoy y qué no

| Módulo Rubrova | Estado real |
|---|---|
| RubrovaPOSLocalization | extensión visual/configuración de MyCompany; no sustituye venta/pagos nativos |
| RubrovaReplenishmentExport | exportación de sólo lectura de hechos nativos y semántica versionada |
| RubrovaIntegrationResilience | incidencias, clasificación HTTP y helper GET con timeout; no es cliente POST genérico ni motor de reintentos |
| RubrovaPaymentTerminals | modelo de cuentas/terminales/intenciones/intentos/eventos/reintegros/liquidaciones; no ejecuta cobros reales ni bridge/webhook |
| RubrovaRetailReturns | extensión de CreditNote.fill para cantidades remanentes, en PR #13; todavía requiere aceptación funcional y merge |
| RubrovaCISalesFixture | datos y escenarios sintéticos de CI; no son operaciones comerciales reales |

No se debe interpretar “modelo de datos”, “módulo requerido” o “compila” como “integración operativa”.

## 8. Matriz de reutilización prioritaria

| Prioridad | Capacidad Rubrova | Base que se debe reutilizar | Extensión propia justificada |
|---|---|---|---|
| P0 | POS/ventas/devoluciones | Invoice, Bill, Payment, Session, ledgers | brechas de devolución acumulada, auditoría y UX |
| P0 | Inventario físico | Adjustment/AdjustmentList/InvAdjustment | conteo ciego, reconteo, asignación y autorización |
| P0 | Caja | Session/Payment/depósitos/retiros | arqueo físico de efectivo y diferencias |
| P0 | Permisos | Security/LocationEmployee | matriz específica de operaciones y trazabilidad |
| P1 | Rentabilidad | CostLedger/InventoryValuation/SalesLedger | análisis por área/canal y verificación de coste real |
| P1 | Compras/ventas mayoristas | PurchaseOrder/SalesOrder, recepciones/despachos parciales | compra sugerida, condiciones, logística y canales |
| P1 | E-commerce/marketplaces | Item/Category/Price/Order/Inventory APIs | wrapper versionado, stock disponible, idempotencia y reconciliación |
| P1 | Lotes/vencimientos | Lot/ReceiptLot/ShipmentLot/POS lot | FEFO, alertas y políticas locales |
| P1 | Fabricación | BOM/ManufacturingOrder/WorkOrder/costos | planificación de capacidad y análisis de demanda |
| P2 | CRM/proyectos/HR/flota | dominios completos existentes | activar módulos según necesidad del negocio |
| P2 | ARCA | Tax genérico y documentos base | adapter fiscal argentino homologado |
| P2 | Terminales | CashDriver y patrón ATOL como referencia | driver argentino, bridge, webhook, idempotencia y hardware E2E |

## 9. Método obligatorio antes de implementar

1. Localizar el módulo dueño y el módulo raíz que lo carga.
2. Leer documento, líneas, estados, constraints, hooks y datos iniciales.
3. Seguir la relación hasta el ledger y los informes que consumen el hecho.
4. Comprobar cancelación, devolución, edición, duplicados y concurrencia.
5. Consumir el proceso/API nativa cuando cubra el caso.
6. Crear wrapper o hook Rubrova sólo para lo que falta y documentar su contrato.
7. Añadir pruebas de vacío/NULL, parcial, duplicado, límite, permiso, cancelación, concurrencia, reinicio y datos históricos.
8. Ejecutar preflight, compilación, carga real, API autenticada y E2E con DB controlada.
9. Mantener la diferencia entre inspección de código, aceptación CI, datos reales y producción.

## 10. Riesgos que deben convertirse en tests

| Riesgo | Prueba requerida |
|---|---|
| FIFO con fechas retroactivas | salida antes de entrada, varias capas, transferencia y recálculo |
| SalesLedger | factura con/sin ShipmentLine; devolución con/sin ReceiptLine; prioridad planificado vs real |
| Stocktake | cero, omitido, duplicado entre hojas, reconteo, cambio de stock después de fecha teórica y doble confirmación |
| Efectivo físico | contado vs esperado, diferencias, permisos, motivos y ajuste sin tocar Payment.balance |
| SalesOrderAPI | número duplicado con payload distinto, draft vs confirmado, cliente/empresa/ubicación inválidos, timeout tras APPLY |
| Inventory API | onHand vs available, reservas, múltiples ubicaciones y colección vacía |
| Webhook | firma inválida, replay, duplicado, evento tardío, PII y secreto |
| Bridge fiscal | timeout después de aceptar, UUID idempotente, polling, reinicio, cancelación y reimpresión |
| Backup | fallo de pg_restore, DB temporal parcial, tareas inactivas, retención y restauración real |
| Permisos | rol, depósito, compañía y acción administrativa |

## 11. Referencias de código

- platform/source-lock.json
- platform/mycompany-6.2.lock.json
- vendor/UPSTREAM_SOURCES.md
- vendor/mycompany/CHANGELOG.md
- vendor/mycompany/src/main/lsfusion/MyCompany.lsf
- vendor/mycompany/src/main/lsfusion/inventory/adjustments/
- vendor/mycompany/src/main/lsfusion/inventory/ledgers/
- vendor/mycompany/src/main/lsfusion/inventory/reporting/
- vendor/mycompany/src/main/lsfusion/sales/ledgers/
- vendor/mycompany/src/main/lsfusion/sales/orders/SalesOrderAPI.lsf
- vendor/mycompany/src/main/lsfusion/retail/
- vendor/mycompany/src/main/lsfusion/region/
- vendor/platform/server/src/main/lsfusion/system/Security.lsf
- vendor/platform/server/src/main/lsfusion/utils/Backup.lsf
- vendor/platform/server/src/main/lsfusion/system/Scheduler.lsf
- vendor/platform/server/src/main/java/lsfusion/server/data/sql/adapter/PostgreDataAdapter.java

Documentación pública de apoyo:
- lsFusion 6.x Modules: https://docs.lsfusion.org/v6/Modules/
- lsFusion 6.x Extensions: https://docs.lsfusion.org/v6/Extensions/
- lsFusion 6.x Action extension: https://docs.lsfusion.org/v6/How-to_Action_extension/
- lsFusion 6.x Security policy: https://docs.lsfusion.org/v6/Security_policy/
- lsFusion 6.x Scheduler: https://docs.lsfusion.org/v6/Scheduler/
- lsFusion 6.x EXTERNAL: https://docs.lsfusion.org/v6/Access_to_an_external_system_EXTERNAL/
- MyCompany portal v6: https://mycompany-docs.lsfusion.org/v6/

**Límite documental:** el portal MyCompany /v6/ se identifica como documentación 6.0. Para afirmar comportamiento exacto de 6.2 prevalecen CHANGELOG.md y las fuentes vendorizadas fijadas por Rubrova.


<a id="b-integration"></a>

## Anexo B — Guía de integración lsFusion 6.2 y MyCompany 6.2

> **Archivo histórico consolidado.** El contenido original se preserva; su estado está subordinado a las secciones vigentes de este manual.

**Estado:** investigación de fuentes fijadas; mapa inicial contrastado con el código incluido en Rubrova.  
**Corte de código:** Rubrova main d9791ff1c7894346d31ea5e0d240077940ba788c.  
**Fuentes upstream:** lsFusion 6.2 dd4dbe5bf9b136e73e18fe25d741253929324350; MyCompany 6.2 d21ca6978717b98b6300d90267f9767db7414008.  
**Alcance:** arquitectura, contratos de módulos, extensión, transacciones, integración externa y circuitos POS/ventas, devoluciones, pagos, caja e inventario. No constituye aceptación productiva.

Para el inventario más amplio de funciones ya incorporadas, las APIs existentes y las capacidades que debemos reutilizar antes de programar equivalentes, consultar la [Auditoría de reutilización de la base incorporada](#a-reuse-first).

> Regla de precedencia: para saber qué hace la instalación Rubrova, prevalecen las fuentes 6.2 vendorizadas, sus parches explícitos y los tests sobre esa misma revisión. La documentación pública explica conceptos y escenarios, pero no sustituye la inspección del código exacto. El portal MyCompany v6 identifica su manual como 6.0 y parte de la documentación actual está en 7.0; se usa como apoyo conceptual, no para asumir compatibilidad sin verificar.

## 1. Conclusión arquitectónica

Rubrova parte de una aplicación ERP/POS integrada construida sobre lsFusion. Sus módulos LSF no son microservicios independientes: se cargan en una misma instancia lógica, participan de un mismo modelo de clases/propiedades/acciones y trabajan sobre la persistencia configurada para esa instancia.

La composición actual es:

- **vendor/platform/**: motor, servidor, API y clientes lsFusion 6.2.
- **vendor/mycompany/**: módulos de negocio MyCompany 6.2.
- **extensions/lsfusion/**: módulos Rubrova que dependen del modelo nativo.
- **patches/lsfusion/**: cambios puntuales al motor, sólo si una extensión LSF no alcanza.
- **build/rubrova/pom.xml**: reactor de compilación propio.

El módulo de entrada es **RubrovaCustom** (extensions/lsfusion/RubrovaCustom.lsf). Este requiere **MyCompany** y las extensiones Rubrova. A su vez, MyCompany declara el agregado de módulos de Inventario, Invoicing, Purchase, Sales, Retail, Manufacturing, Project Management, CRM, RR. HH., Fleet y otros.

Esto define dos clases de comunicación que no deben confundirse:

1. **Dentro de la aplicación lsFusion:** dependencia de módulos, propiedades tipadas, acciones, eventos, restricciones y puntos de extensión. No corresponde llamar por HTTP a un módulo vecino que ya reside en la misma instancia.
2. **Fuera de esa instancia:** Action API HTTP, exportaciones de datos, llamadas EXTERNAL, webhooks, dispositivos o procesos independientes. Aquí sí hacen falta esquemas versionados, autenticación, timeouts, idempotencia y conciliación.

Una función sólo debe convertirse en servicio separado si tiene una frontera útil y demostrable: dueño de datos, almacenamiento, contrato, ciclo de despliegue, migraciones, backup/restauración, observabilidad y pruebas independientes. Separar módulos LSF por carpetas no los convierte en microservicios.

## 2. Versiones, procedencia y reproducibilidad

La fuente de verdad está en:

- platform/source-lock.json
- platform/mycompany-6.2.lock.json
- vendor/platform/.rubrova-source.json
- vendor/mycompany/.rubrova-source.json
- vendor/UPSTREAM_SOURCES.md

| Componente | Tag fijado | Commit | Licencia | Ruta |
|---|---|---|---|---|
| lsFusion platform | 6.2 | dd4dbe5bf9b136e73e18fe25d741253929324350 | LGPL-3.0 | vendor/platform/ |
| MyCompany | 6.2 | d21ca6978717b98b6300d90267f9767db7414008 | Apache-2.0 | vendor/mycompany/ |

Estas carpetas son snapshots completos versionados dentro del repo, no submódulos ni referencias flotantes. No deben reemplazarse por latest, una rama remota o un JAR que oculte el origen. Las actualizaciones se preparan en un área temporal, se comparan archivo por archivo, se revisan licencias/dependencias, se registra el nuevo commit y se ejecuta la matriz completa antes de adoptarlas.

## 3. Cómo funciona la composición de módulos

### 3.1 El contrato del encabezado

Un módulo LSF se declara, por ejemplo:

~~~text
MODULE RubrovaFeature;
REQUIRE MyCompany, AnotherBaseModule;
NAMESPACE Rubrova;
~~~

- **MODULE** identifica una unidad lógica de código; su nombre debe ser único.
- **REQUIRE** declara dependencias y fija el orden de inicialización: los módulos requeridos se inicializan antes. No se permiten ciclos.
- **NAMESPACE** determina dónde se crean/resuelven los elementos declarados. Los módulos existentes usan namespaces como Retail, Invoicing, Inventory y Sales.

Por tanto, REQUIRE MyCompany no significa que Rubrova se conecte a un servicio remoto. Significa que el módulo consume los elementos de MyCompany dentro de la misma composición.

La cadena de dependencias debe ser intencional. Una extensión no debe depender de módulos de presentación sólo para alcanzar una entidad de dominio; siempre que sea posible debe depender del módulo que declara el contrato de negocio.

### 3.2 Elementos que forman el contrato

| Elemento | Significado operativo | Uso recomendado |
|---|---|---|
| CLASS | Tipo de objeto del dominio | Crear una clase propia sólo cuando no exista una clase nativa equivalente |
| DATA | Propiedad asociada a clases/objetos, persistente salvo variantes locales | Guardar datos propios o relaciones |
| Propiedad calculada | Expresión declarativa sobre objetos/propiedades | Consultas, saldos, derivaciones y reglas |
| ABSTRACT de propiedad | Contrato para añadir implementaciones | Desacoplar una fórmula base de módulos consumidores |
| Acción | Cambio de estado / ejecución imperativa | Casos de uso y comandos |
| ABSTRACT LIST | Punto de extensión donde pueden agregarse acciones compatibles | Enriquecer un flujo upstream sin modificar su acción concreta |
| WHEN / eventos | Reacción a cambios conforme a los operadores de sesión | Automatismos con momento y orden conocidos |
| CONSTRAINT | Invariante que debe respetarse al validar/aplicar | Proteger dinero, cantidad, relaciones y estados |
| EXTEND FORM / DESIGN | Extensión de interfaz | Presentar comportamiento de dominio, no alojar la regla crítica |

### 3.3 Cómo extender correctamente

Patrones observados en MyCompany 6.2:

**Propiedad abstracta:** se declara el contrato en el módulo base y se añaden fórmulas compatibles desde módulos dependientes mediante +=. Las clases y parámetros de las implementaciones deben coincidir con el contrato. No sobrescribir silenciosamente una propiedad concreta esperando que el comportamiento se acumule.

**Acción abstracta:** el módulo base declara un punto extensible, por ejemplo:

~~~text
fill ABSTRACT LIST (BillLine, InvoiceLine);
~~~

Un módulo dependiente agrega una implementación compatible:

~~~text
fill (BillLine line, InvoiceLine sourceLine) + {
    // completar sólo los datos que pertenecen a esta extensión
}
~~~

Para una acción abstracta el operador es ACTION+ / +, no += (que es la forma usada para extender propiedades).

**Acción concreta:** una acción con cuerpo, como CreditNote.create(Bill, Invoice), no se convierte automáticamente en un punto de extensión. No intentar create(...) + si el código upstream no la declaró abstracta. Buscar en orden: punto abstracto existente; evento o propiedad soportados; extensión pública de clase; y sólo como último recurso un parche aislado y versionado al código upstream.

**Extensión de formularios:** EXTEND FORM y DESIGN permiten sumar objetos, propiedades, eventos visuales y disposición. Son contratos sensibles a la estructura de la pantalla base: si upstream renombra o reubica objetos, filtros o grupos, la extensión puede dejar de compilar o comportarse distinto. Toda extensión de interfaz debe acompañarse de una prueba de carga y navegación en la pantalla real.

Ejemplos nativos para estudiar:

- CreditNote.lsf: fill(BillLine, InvoiceLine) y fill(Bill, Invoice).
- CreditNoteContract.lsf: copia la relación contractual en fill(Bill, Invoice).
- CreditNoteReceipt.lsf: copia la ubicación en el mismo punto de extensión.
- InvoiceShipment.lsf: expone puntos fill para Shipment/Invoice y líneas.
- Session.lsf: beforeOpen, afterOpen, beforeClose, afterClose.
- PosDashboard.lsf: afterCreateInvoice y processBarCode.
- PosDashboardPayment.lsf: afterPosPayment(Invoice).
- PosDashboardReturnPayment.lsf: afterPosPayment(Bill).

No todo punto abstracto es un hook de ejecución equivalente: revisar el tipo (LIST, MULTI, CASE, etc.), firma, orden y condiciones de selección antes de implementarlo.

## 4. Modelo de ejecución y transacciones

### 4.1 Separación entre consulta y comando

La lógica de lsFusion combina propiedades declarativas (valores consultables/derivados) con acciones imperativas (cambios de estado). Para mantener reglas consistentes:

- usar propiedades para expresar cálculos y relaciones;
- usar acciones para coordinar comandos y cambios;
- usar constraints para invariantes que deban bloquear el APPLY;
- evitar recalcular en la interfaz algo que ya tiene una propiedad de dominio autoritativa.

Una propiedad DATA LOCAL no es un registro durable. Es temporal y pertenece al contexto/sesión de ejecución. Los operadores de manejo de sesión pueden resetear propiedades locales; si deben sobrevivir a una sesión anidada o a un APPLY, hay que declarar/solicitar la semántica de anidamiento correspondiente.

### 4.2 APPLY, CANCEL, NEWSESSION y NESTEDSESSION

- **APPLY** intenta aplicar los cambios como una transacción atómica: valida constraints, procesa eventos globales síncronos, actualiza materializaciones y persiste. Si falla la validación o la base de datos, se revierte.
- **CANCEL** cancela los cambios del ciclo correspondiente; no debe confundirse con cancelar un documento ya contabilizado.
- **NEWSESSION** crea un ciclo/sesión de cambios separado; las propiedades locales normalmente se reinician.
- **NESTEDSESSION** permite trabajar sobre cambios locales anidados y devolverlos a la sesión padre. Un APPLY dentro de esa sesión puede copiar cambios al padre sin persistir todavía en la base.

El patrón común de MyCompany es APPLY, comprobar canceled(), y después entrar a NEWSESSION para completar otra etapa. No copiarlo mecánicamente: entender qué se ha confirmado y qué sigue siendo reversible en cada punto.

**Cómo conservar evidencia de un APPLY rechazado en una fixture/API:**

- Una constraint cancela el APPLY y revierte sus cambios persistentes. Cualquier marca escrita en una propiedad DATA normal dentro de esa misma sesión fallida puede perderse al cerrar NEWSESSION; no sirve como evidencia durable del rechazo.
- Para transportar el resultado fuera de una NEWSESSION, declarar una propiedad transitoria como DATA LOCAL NESTED BOOLEAN. Después de APPLY, si canceled(), establecer la marca local. Al cerrar NEWSESSION, el valor local nested vuelve a la sesión exterior.
- Sólo después de que la sesión exterior haya recibido esa marca, persistir el resultado en una transacción limpia y exitosa si la API/fixture debe demostrarlo después de un reinicio.
- No usar esa marca como fuente de verdad de negocio ni cambiar la constraint para facilitar la prueba. La evidencia debe reflejar la cancelación real de MyCompany.

Este patrón se apoya en la semántica v6 de [Session management](https://docs.lsfusion.org/v6/Session_management/), [APPLY](https://docs.lsfusion.org/v6/Apply_changes_APPLY/) y [NEWSESSION/NESTEDSESSION](https://docs.lsfusion.org/v6/New_session_NEWSESSION_NESTEDSESSION/).

**Regla crítica:** la acción aplicada dentro de APPLY puede ejecutarse más de una vez si la transacción se reintenta por conflicto, deadlock o timeout. No enviar un cobro, emitir un documento fiscal, imprimir un ticket no repetible ni llamar a un proveedor externo como efecto irreversible dentro de esa transacción. En su lugar:

1. crear/persistir una intención con ID e idempotencia;
2. confirmar localmente el estado pendiente;
3. ejecutar el adaptador externo fuera de la transacción crítica;
4. guardar respuesta/evento y correlación;
5. conciliar el resultado antes de crear el siguiente efecto contable.

Para pagos o emisión fiscal, la respuesta incierta no significa rechazo: puede haberse confirmado en el proveedor aunque se pierda la respuesta. Consultar por la referencia/idempotency key antes de reintentar.

### 4.3 WHEN y eventos

Las expresiones WHEN, ON CHANGE, ON INIT y los eventos locales/globales no son todos equivalentes. Su momento de ejecución depende de la clase de evento y del ciclo de sesión. Un cambio a una propiedad no significa que todas las reacciones globales ya se hayan aplicado. El APPLY procesa los eventos globales síncronos y las restricciones dentro de la transacción.

Los handlers que pueden ejecutarse más de una vez deben ser deterministas e idempotentes. No usar eventos declarativos como sustituto de una llamada externa transaccionalmente segura ni para un efecto físico irreversible.

## 5. Comunicación con sistemas externos

### 5.1 Entrada a lsFusion

La Action API expone acciones concretas por HTTP (por ejemplo /exec), con parámetros y, cuando se configura, propiedades de resultado. lsFusion distingue EXEC, EVAL y EVAL ACTION.

Norma Rubrova:

- exponer acciones nominales específicas con @@api;
- mantener enableAPI=0 y autenticación obligatoria;
- no habilitar @@noauth;
- no habilitar evaluación arbitraria (/eval, /eval/action) para integraciones ordinarias;
- dentro de cada acción comprobar permisos/rol y validar los argumentos; @@api no es por sí mismo una autorización granular por usuario;
- publicar un esquema de respuesta versionado, no el modelo físico completo.

El endpoint de integración debe indicar schemaVersion, unidades, precisión, fecha de corte, significado de NULL, cero, ausencia y listas vacías, errores y semántica de reintentos. Un HTTP 200 no prueba que el JSON sea válido ni completo.

Precaución de v6: una respuesta JSON formada sólo por propiedades NULL o sin registros puede resultar en un valor JSON nulo/cuerpo vacío. No inferir que equivale a []. Cuando un consumidor necesite representar listas vacías, incluir contadores explícitos y probar el cuerpo HTTP real.

### 5.2 Salida desde lsFusion

El operador EXTERNAL permite que la instancia haga llamadas a otro sistema, entre ellas HTTP GET/POST/PUT/PATCH/DELETE. Por defecto la llamada se realiza desde el servidor de aplicaciones; la ejecución en cliente cambia la conectividad y limitaciones.

- cada llamada debe usar timeout finito;
- no reenviar credenciales en logs ni guardar cuerpos sensibles;
- distinguir timeout, error HTTP, autenticación, autorización, conflicto y respuesta inválida;
- reintentar sólo cuando el método/operación y el proveedor permiten hacerlo con seguridad;
- un GET de lectura no equivale a un POST de cobro;
- guardar referencia local, referencia remota opaca e ID de correlación;
- validar firma de webhooks y deduplicar eventos de proveedor.

RubrovaIntegrationResilience ya persiste incidencias, clasifica HTTP y aplica un máximo de 30 segundos a su helper GET; no reintenta automáticamente y no implementa todavía un cliente HTTP genérico para POST/PUT/DELETE. RubrovaPaymentTerminals define el modelo persistente y las pantallas de configuración/trazabilidad de cuentas, terminales, asignaciones, intenciones, intentos, eventos, reintegros y liquidaciones. **Es infraestructura de dominio preparada, no una integración operativa:** el módulo no contiene aún la acción que inicia un cobro real ni la recepción/validación de webhooks o el protocolo del puente local. En todos los casos, estos datos auxiliares no deben convertirse en un segundo ledger contable.

### 5.3 Frontera de autoridad

Un módulo de adaptación es dueño de la conversación con el proveedor (credenciales, correlación, reintentos, payload normalizado y reconciliación). No es dueño de la venta, el dinero en caja o el stock nativo.

Ejemplo: una intención de cobro puede referenciar Invoice, Retail.Pos y Retail.PaymentMethod; el resultado confirmado se registra como Invoicing.IncomingPayment. La referencia del proveedor y la conciliación pertenecen a Rubrova; el movimiento financiero oficial pertenece a MyCompany.

### 5.4 Estado real de terminales y próximos contratos

La revisión de extensions/lsfusion/RubrovaPaymentTerminals.lsf confirma que actualmente están modeladas las entidades:

- PaymentProviderAccount: proveedor, ambiente, referencia de comercio y referencia al secreto del sistema. No guarda el secreto en claro.
- PaymentTerminal y PaymentTerminalAssignment: terminal, transporte, bridge host/port y asociación a caja y medio de pago.
- PaymentTerminalIntent y PaymentTerminalAttempt: factura/caja/medio, importe, moneda, estado, referencias locales/remotas y claves de idempotencia.
- PaymentProviderEvent: clave de evento, tipo, operación, intento, verificación de firma y estado de procesamiento. No se persiste el cuerpo HTTP completo.
- PaymentRefund: relación con intento original, Bill y OutgoingPayment.
- PaymentSettlement y PaymentSettlementLine: bruto, comisiones, impuestos/retenciones, neto y conciliación con IncomingPayment.

El archivo implementa clases, datos, relaciones y formularios de consulta/configuración. No implementa aún el protocolo de cobro contra una terminal, el HTTP POST del proveedor, el worker local, el receptor de webhooks ni las transiciones operativas de los estados. El documento de instalación del runtime ya describe esta pieza como base de configuración y trazabilidad y aclara que todavía no ejecuta cobros reales. La ausencia de acciones EXTERNAL HTTP POST en el código LSF inspeccionado confirma que no se debe vender como integración de terminal terminada.

RubrovaIntegrationResilience:

- Persiste IntegrationIncident en una sesión independiente (NEWSESSION/APPLY); si falla la base principal, intenta un log local de emergencia.
- Clasifica 429, 408/425, 5xx, 401, 403, 409 y fallos de red/timeout.
- Su helper rubrovaHttpGet ejecuta EXTERNAL HTTP GET, tiene timeout configurable de 1 a 30.000 ms, y devuelve estado/categoría para que el llamador decida.
- No reintenta por sí mismo, no expone un cliente HTTP genérico POST/PUT/DELETE y el helper no demuestra todavía firma/verificación de webhooks ni protocolo de terminal local.
- La respuesta, URL completa, cabeceras sensibles y excepción cruda no se persisten en la incidencia.

**Contrato pendiente antes de una integración real:**

1. Definir adapter por proveedor/terminal con operaciones Create/Charge, QueryStatus, Cancel y Refund, más el protocolo de puente local cuando corresponda.
2. Congelar una intención de cobro ligada a una Invoice exacta, caja, medio, moneda e importe; una venta editada debe invalidar o expirar la intención anterior.
3. Derivar una clave estable por intención. Cada reintento de la misma operación remota debe reutilizar la misma clave; una nueva operación comercial recibe otra clave.
4. Distinguir estados terminales confirmados de respuestas inciertas. Timeout después de enviar el cobro significa resultado desconocido y requiere conciliación, no rechazo. Consultar por referencia antes de reintentar.
5. Verificar firma/autenticidad del evento, deduplicar por clave de evento de manera durable y relacionarlo con PaymentTerminalAttempt. Manejar eventos tardíos y fuera de orden.
6. Sólo después de confirmar el cobro, registrar el movimiento autoritativo como Invoicing.IncomingPayment; la intención y el intento no son dinero contabilizado.
7. Conciliar bruto, comisión, impuestos/retenciones y neto en PaymentSettlement/PaymentSettlementLine con el cobro nativo. Las comisiones no deben reducir silenciosamente el total de venta ni duplicarse como egreso.
8. Para un reintegro, enlazar PaymentRefund con el Bill y el OutgoingPayment; distinguir pedido al proveedor, confirmado, rechazado y desconocido. No registrar como reintegrado un importe que sólo fue solicitado.
9. El adaptador debe fallar de manera aislada: efectivo y otras funciones locales siguen operativas aunque el proveedor o el puente estén desconectados.
10. Validar con simulador determinista y luego hardware real: desconexión antes/después de enviar; respuesta perdida; doble click; webhook duplicado/tardío/firma inválida; reinicio; pago parcial; cancelación; reintegro; liquidación con comisión; conciliación tras recuperar red.

El modo offline local no implica que una terminal bancaria o un QR puedan autorizar un pago sin conectividad. Debe preservarse la venta local en efectivo y dejar explícitamente pendiente cualquier método que requiera el proveedor, según las capacidades reales del dispositivo y adquirente. No inventar un pago aprobado offline.

## 6. Mapa de dominios y circuitos comprobados en MyCompany 6.2

### 6.1 Composición superior

MyCompany.lsf incluye como mínimo estos dominios: MasterDataP, Inventory, Invoicing, InvoicingInventory, Purchase, Sales, Retail, Manufacturing, ProjectManagement, HumanResources, CRM y Fleet.

El hecho de que estén incluidos no significa que todas sus opciones estén activadas ni que todos los circuitos se hayan probado en Rubrova. Esta guía profundiza en el núcleo POS, pagos, caja, stock y devoluciones. Compras, mayorista, fabricación, fiscalidad, CRM y demás módulos requieren mapas de uso específicos antes de extenderlos.

### 6.2 Venta POS: de la caja al ledger físico

~~~text
Retail.Pos
  └─ Retail.Session (apertura de turno)
       └─ Invoicing.Invoice
            ├─ Invoicing.InvoiceLine
            └─ Invoicing.IncomingPayment (uno por medio de pago)
                  └─ Invoicing.Payment / saldo de cuenta
       └─ Invoicing.InvoiceShipment
            └─ Inventory.Shipment
                 └─ Inventory.ShipmentLine
                      └─ Inventory.ShipmentInvLedger
                           └─ Inventory.InvLedger / onHand
~~~

Contratos observados:

1. Pos es el objeto de caja. Guarda empresa y asignación a equipo; no es necesario crear una caja espejo para relacionarla con el turno.
2. Session representa el período operativo. Tiene apertura, cierre, caja y propiedades agregadas. openedSession(Pos) selecciona el turno abierto por caja.
3. PosDashboard crea la factura actual asociada al turno y llama al punto abstracto afterCreateInvoice.
4. PosDashboardPayment toma importes por PaymentMethod. Crea un IncomingPayment por cada importe, configura tipo, empresa, cuenta, cliente y factura, lo marca done, marca la factura ready, ejecuta APPLY y después afterPosPayment.
5. PaymentMethod asocia los tipos de ingreso/egreso que debe utilizar. PosPaymentMethod define medios habilitados por POS y cuentas financieras.
6. En MyCompany 6.2, InvoiceShipmentInitial configura el tipo retail con tipo de despacho y autoCreateShipment=true.
7. Cuando la factura minorista queda ready, InvoiceShipment crea automáticamente un Shipment. Si el despacho no es planificado, lo marca inmediato y completo; las líneas toman las cantidades vendidas.
8. ShipmentInvLedger transforma la diferencia entre cantidad efectuada y cantidad ya llevada al ledger en movimientos físicos. El ledger usa la condición active(shipment).

Así, el efecto de stock no es una resta improvisada en la pantalla del POS. Es un movimiento enlazado a la factura y al despacho.

### 6.3 Devolución POS: documento, reintegro y stock

~~~text
Invoice original
  └─ CreditNote.create(Bill, Invoice)
       ├─ Bill / BillLine
       │    └─ invoiceLine(BillLine) → InvoiceLine original
       ├─ OutgoingPayment (por medio de devolución)
       └─ autoCreateReceipt(retailreturn)
            └─ Inventory.Receipt / ReceiptLine
                 └─ Inventory.ReceiptInvLedger
                      └─ InvLedger / onHand
~~~

Contratos observados:

- CreditNote.create(Bill, Invoice) es una acción concreta. Copia tipo, cliente/proveedor, cuentas, empresa, nota, producto, cantidad y relación con la línea original. Por cada línea llama a fill(BillLine, InvoiceLine) y luego llama a fill(Bill, Invoice).
- La relación BillLine → InvoiceLine no es opcional: preserva la procedencia del artículo y permite calcular lo ya devuelto.
- MyCompany valida que la contraparte y el producto de la devolución coincidan con la factura original.
- returned(InvoiceLine) suma cantidades de BillLine de devoluciones activas vinculadas a esa línea.
- La constraint que impide superar la cantidad original sólo se aplica cuando checkReturnedQuantity(type(invoiceLine)) está habilitado.
- CreditNoteInitial asocia retailreturn con el tipo de factura retail; CreditNoteReceiptInitial mapea ese tipo a una recepción de devolución y activa autoCreateReceipt(retailreturn).
- PosDashboardReturnPayment crea documentos OutgoingPayment, los relaciona con Bill y medio de pago, y marca la devolución ready.
- BillReceipt crea una Receipt automáticamente al quedar lista una Bill cuyo tipo tiene autoCreateReceipt; el documento y líneas de recepción se crean completos. ReceiptInvLedger transforma la cantidad completada en entrada física.
- La cantidad física devuelta se acredita a través del ledger de Receipt; no se debe volver a sumar manualmente al stock en un módulo Rubrova.

**Límite funcional relevante:** el formulario nativo limita el importe por medio de pago al importe originalmente pagado con ese medio en la factura, y exige que la suma reintegrada sea igual al importe de la nota. Sin embargo, consulta la factura original y no resta lo reintegrado en devoluciones anteriores. Por tanto, el límite es por cada devolución, no acumulativo para varias devoluciones parciales. Hay que agregar una protección acumulativa Rubrova antes de aceptar ese circuito para operación real.

**Límite técnico:** las devoluciones parciales deben ajustar la línea copiada usando el punto abstracto CreditNote.fill(BillLine, InvoiceLine) antes de completar el documento. No crear una segunda nota de crédito independiente ni modificar manualmente las líneas ya confirmadas. La extensión Rubrova de ese flujo está propuesta en PR #13 y debe superar el smoke funcional completo antes de integrarse a main.

### 6.4 Caja: pagos, cuentas y turno

MyCompany usa una clase financiera común Invoicing.Payment:

- IncomingPayment contribuye con importe positivo a signedAmount.
- OutgoingPayment contribuye con importe negativo.
- Payment.balance(Account) agrega movimientos activos por cuenta; cashBalance(Company) agrega saldos de cuentas de caja.
- Retail.PaymentMethod vincula medios a tipos de ingreso/egreso.
- Retail.PosPaymentMethod vincula cada medio con una cuenta y define cashAccount(Pos) a partir del medio marcado como efectivo.
- Retail.cashBalance(Pos) consulta el saldo de la cuenta de caja de ese POS.
- Los depósitos/retiros del POS crean documentos de ingreso/egreso separados y los relacionan con la sesión. No son una venta ni una devolución.
- SessionPayment calcula lo pagado por medio como cobros de facturas menos egresos de devoluciones para esa sesión.

No confundir:

| Medida | Qué representa |
|---|---|
| Total de ventas | Importe de facturas del turno |
| Total de devoluciones | Importe de notas de crédito del turno |
| Neto comercial del turno | Ventas menos devoluciones |
| Neto por medio | Cobros asociados a ventas menos reintegros asociados a devoluciones |
| Saldo de la cuenta de caja | Ledger de pagos activos de esa cuenta, que también puede incluir depósitos y retiros |
| Arqueo físico | Conteo real de billetes/monedas; no se obtiene automáticamente del ledger |

El modelo de sesión no equivale a un arqueo físico. Diferencias entre efectivo teórico y contado deben tener un documento/registro, motivo, operador, hora y auditoría; no se deben corregir sobrescribiendo el saldo financiero.

Session expone beforeOpen, afterOpen, beforeClose y afterClose. El método habitual openSession(Pos) evita abrir un segundo turno abierto para la misma caja. La lista de sesiones también permite operaciones manuales NEW/EDIT/DELETE: esas operaciones no deben tratarse como equivalentes al caso de uso normal de abrir desde el POS, porque no ejecutan las mismas comprobaciones.

### 6.5 Inventario: físico, reservas y disponible

El ledger físico de MyCompany se construye así:

- InvLedger.quantity es una cantidad abstracta que implementan movimientos concretos.
- inQuantity(location, product) suma movimientos activos y aceptados hacia la ubicación.
- outQuantity(location, product) suma movimientos activos desde la ubicación.
- onHand(location, product) = inQuantity - outQuantity.

Las reservas viven en un modelo separado:

- ResLedger.reserved es el valor firmado del movimiento de reserva.
- Las cantidades positivas representan unidades reservadas.
- Las cantidades negativas representan entradas esperadas.
- planned considera las reservas que no están excluidas (skipAvailable).
- available(location, product) = onHand - planned.

En consecuencia:

- onHand es la existencia física/contable derivada de movimientos ya ejecutados.
- available es lo que queda utilizable después de los compromisos que MyCompany descuenta.
- expected y reserved son componentes de la planificación y no son sinónimos del saldo físico.
- una reserva de despacho no debe restar del ledger físico antes de completar el movimiento;
- una recepción prevista no incrementa necesariamente el disponible hasta que se cumplen los estados/configuraciones de recepción.

InvLedgerAPI.getInventory exporta onHand, no el disponible completo. Para consumir disponible, Rubrova debe usar una propiedad/acción que lo exponga expresamente o derivar el cálculo a partir de componentes compatibles y conciliados; no renombrar onHand como available.

### 6.6 Estados documentales: no inferir semántica desde el nombre

En el código inspeccionado, active se define de forma distinta según el documento:

| Tipo | Expresión observada | Qué habilita |
|---|---|---|
| Invoice | ready AND NOT canceled | Participar como factura activa en los ledgers que la consultan |
| Bill | ready AND NOT canceled | Participar como devolución/factura de proveedor activa |
| IncomingPayment | done AND NOT canceled | Participar en el saldo financiero |
| OutgoingPayment | (ready OR done) AND NOT canceled | Participar en el saldo financiero |
| Shipment | done AND NOT canceled | Participar en el ledger físico de salida |
| Receipt | done AND NOT canceled | Participar en el ledger físico de entrada |

ready y done son propiedades separadas y su significado varía según el módulo. No diseñar código Rubrova que concluya contabilizado, pagado o stock movido sólo por la presencia del documento o por un estado visual. Seguir exactamente la expresión active(...) que consume el ledger que interesa.

### 6.7 Compras y recepción: procure-to-pay

~~~text
Purchase.Order / OrderLine
  └─ confirm Order
       └─ Inventory.Receipt (ready; expected inbound)
            └─ ReceiptLine (initialDemand = residual ordered quantity)
                 ├─ ReceiptResLedger (negative reservation / expected)
                 └─ mark Receipt done
                      └─ ReceiptInvLedger (positive physical stock)
       └─ Invoicing.Bill / BillLine
            └─ Invoicing.BillDebt (supplier liability)
                 └─ OutgoingPayment (supplier payment)
                      └─ Payment / account ledger
~~~

**Confirmación y recepción:**

- Purchase.Order pertenece al namespace Purchase; contiene vendor, company, location, currency, payment terms, representative, lines, quantity y price.
- PurchaseOrderConfirmed.confirm(Order) cambia el pedido a confirmed dentro de una sesión nueva y APPLY.
- PurchaseOrderReceipt relaciona Order/OrderLine con Receipt/ReceiptLine. Calcula recibido como suma de done(ReceiptLine) para recepciones activas y toReceive = ordered - received.
- Cuando el pedido está confirmado, tiene ubicación y su tipo tiene receiptType, el automatismo crea o reutiliza una recepción ready, añade líneas con el remanente toReceive y actualiza sus cantidades previstas. Esto no significa que la mercadería ya haya ingresado físicamente.
- La constraint impide recibir por encima de la cantidad pedida. Varias recepciones parciales se suman por la referencia a la línea de orden original.
- ReceiptResLedger registra reservas esperadas con signo negativo mientras la recepción está ready y no done. La opción increaseAvailableStock(ReceiptType) determina si la recepción esperada se descuenta o no del disponible. No asumir que toda compra confirmada incrementa el stock vendible.
- Al completar la recepción, ReceiptInvLedger crea la entrada física; la existencia pasa a onHand a través del ledger, no por el estado de la orden de compra.
- La recepción enlazada conserva proveedor, ubicación, orden y línea original. La configuración del tipo de orden puede impedir bloquear pedidos con recepciones activas o con faltantes pendientes.

**Costo de mercadería:**

- PurchaseOrderReceiptCost aporta costo de ReceiptLine desde el precio de la línea de orden y la cantidad recibida, ajustada por el coeficiente SKU.
- Es una fuente para enlazar el costo de compra con el movimiento físico, pero no basta por sí sola para aceptar toda la valoración de inventario: todavía hay que mapear lotes, diferencias de precio, moneda, impuestos, ajustes posteriores y política de costo efectiva del resto de módulos.

### 6.8 Factura de proveedor y pago

- PurchaseOrderBill relaciona Order/OrderLine con Bill/BillLine.
- La política InvoicingPolicy.ordered permite facturar el remanente de cantidad pedida que todavía no aparece facturado. La cantidad facturada se calcula desde BillLine de Bills ready y no canceladas.
- La extensión PurchaseOrderBillReceipt añade la política delivered: sólo habilita cantidades de ReceiptLine activas, completadas (done > 0) y todavía no asociadas a una BillLine. Al crear la Bill, copia las cantidades efectivamente recibidas y mantiene los enlaces a la línea original de compra y a la recepción.
- Por ello, pedido, recepción y factura son documentos relacionados pero distintos. Facturar una cantidad no es prueba de que se haya recibido; recibir una cantidad no es prueba de que el proveedor ya haya sido pagado.
- **Precaución de lectura:** en PurchaseOrderBill, la propiedad de línea llamada paid agrega quantity(BillLine) para Bills done. Es una medida basada en estado/cantidad de documento, no un monto monetario liquidado al proveedor. No reutilizarla como importe de caja ni saldo de deuda.
- BillDebt integra Bill al modelo de deuda como IncomingDebt. OutgoingPaymentDebt integra OutgoingPayment como OutgoingDebt; sus acciones de matching relacionan obligaciones y pagos mediante importes pagados y pendientes.
- BillPayment.registerPayment crea un OutgoingPayment vinculado al proveedor, sus cuentas, empresa, moneda y Bill; propone el saldo pendiente y permite registrar el pago. Al completar la conciliación configurada, BillDebt puede cambiar el estado de la Bill a done. Las cuentas y los saldos financieros continúan siendo propiedad del ledger común Payment.

**Invariantes que Rubrova debe preservar:** límite de recibido <= pedido; límite de facturado según la política (pedido o recibido); la misma cantidad recibida/facturada no puede duplicarse por recepciones parciales; deuda y pago se concilian por importe, no por cantidad de producto.

### 6.9 Ventas mayoristas: pedido, reserva, despacho parcial y factura

~~~text
Sales.Order / OrderLine
  └─ confirm Order
       └─ Inventory.Shipment (waiting / reserve)
            ├─ ShipmentResLedger (planned outgoing reservation)
            └─ mark as Ready / Done
                 └─ ShipmentInvLedger (physical outgoing stock)
       └─ Invoicing.Invoice / InvoiceLine
            └─ SalesLedgerInvoice (sales reporting)
~~~

**Pedido y despacho:**

- Sales.Order mantiene customer/department, ubicación, dirección de entrega, moneda, plazo de pago, referencia del cliente, cantidades, precios, descuentos y datos fiscales del pedido.
- SalesOrderConfirmed confirma el pedido con APPLY/NEWSESSION.
- SalesOrderShipment crea o reutiliza un Shipment waiting para el remanente de cada línea confirmada. Ejecuta precheckAvailability, que compara la demanda contra disponible y registra reservas; por tanto, la reserva no es todavía una salida física.
- done(OrderLine) suma unidades despachadas en Shipment activos; toShip es la cantidad pedida menos la despachada. Una constraint impide sobre-despachar.
- El circuito contempla despachos parciales: shipPartially genera un Shipment para el remanente no reservado. Los links a OrderLine permiten conciliar el total despachado a lo largo de varios documentos.
- ShipmentResLedger agrega las reservas netas no completadas; ShipmentInvLedger registra la diferencia efectivamente completada. El stock físico se reduce en el ledger cuando el despacho pasa a su estado final correspondiente, no cuando se confirma el pedido.

**Facturación:**

- SalesOrderInvoice permite facturar lo que queda de la cantidad pedida (InvoicingPolicy.ordered).
- SalesOrderInvoiceShipment agrega la política delivered. La inicialización de ese módulo fija delivered como política predeterminada para los OrderType de Sales.
- Bajo delivered, toInvoiceShipped suma cantidades done de ShipmentLine activas que todavía no tienen InvoiceLine asociada. El hook fill(Invoice, Order) copia sólo las cantidades ya despachadas, mantiene referencia a OrderLine y marca la relación ShipmentLine → InvoiceLine para evitar facturación duplicada.
- En consecuencia, el pedido comercial, la reserva, la salida física y la factura son etapas separadas. Hay que conciliar cada cantidad y no utilizar el estado confirmado como sinónimo de despachado o facturado.

### 6.10 Relación entre venta y aprovisionamiento

SalesOrderPurchase relaciona líneas de Sales.OrderLine con Purchase.OrderLine y permite navegar desde un pedido de venta a sus órdenes de compra relacionadas y viceversa. Suma cantidades de las líneas vinculadas y conserva la trazabilidad de ambas órdenes.

Esto es un vínculo de negocio importante para compras bajo pedido, faltantes, distribución y futura planificación. **No se debe inferir sólo por esta relación que MyCompany compra automáticamente todo lo vendido ni que cada vínculo representa una reserva física**: la generación de compra, las políticas de aprovisionamiento, MOQ, múltiplos, proveedor preferente y cobertura deben mapearse y probarse en módulos separados antes de crear automatismos Rubrova.

### 6.11 Analítica comercial y costo

SalesLedger proporciona una clase abstracta de hechos para informes por producto, cliente, ubicación, fecha, cantidad, precio, costo, margen, impuestos e importe. SalesLedgerInvoice incorpora las líneas de facturas activas con cantidades/importes positivos; SalesLedgerBill incorpora notas de crédito activas con cantidades/importes negativos.

El costo base se deriva de cost(item, date) por cantidad. Esta estructura es preferible a reconstruir ventas desde el formulario POS. Antes de utilizar el margen para decisiones productivas, Rubrova debe verificar la política de costo temporal, ajustes retroactivos, devoluciones parciales, descuentos, impuestos y moneda, y reconciliarlo contra el ledger de costos de inventario.

**Implicación de arquitectura:** los canales local, POS y mayorista deben converger a los documentos y ledgers de origen adecuados; los informes analíticos deben leer esas fuentes con claves de canal/área preservadas. No generar un segundo inventario o una tabla de ventas paralela para cada canal.


### 6.12 Conteo físico de mercadería y logística interna

MyCompany ya incluye el circuito de stocktake mediante Adjustment, AdjustmentInProgress, AdjustmentDone y AdjustmentList. La cantidad teórica se calcula a la fecha del ajuste desde el ledger; la cantidad real se registra durante el estado inProgress y puede capturarse por listas separadas con búsqueda por código de barras. Al validar, el sistema genera InvAdjustment con la diferencia y la publica en InvLedger. No se debe crear un segundo stocktake ni editar onHand directamente.

También están incluidos transferencias en lote/móviles, aceptación en destino, picking por ubicación, put-away de recepción, mermas y gestión de lotes/series. El arqueo físico de efectivo es otro proceso: el modelo Session/POS inspeccionado registra pagos, depósitos y retiros, pero no se encontró en él un formulario/campo central de billetes/monedas contados. La diferencia de efectivo debe quedar documentada como una capacidad Rubrova separada.

## 7. Hallazgos que se deben convertir en regresiones

| Hallazgo | Evidencia en fuente 6.2 | Regla para Rubrova |
|---|---|---|
| GROUP SUM vacío no implica cero | agregados de Session y otras áreas no tienen default intrínseco | Normalizar con OVERRIDE ..., 0 cuando la regla de negocio requiera identidad cero; probar vacío y no vacío |
| El límite de reintegro por medio no es acumulativo | PosDashboardReturnPayment.lsf compara cada Bill con lo pagado en Invoice original | Calcular cuánto ya fue reembolsado en Bills/OutgoingPayments activos y rechazar exceso acumulado |
| La constraint de cantidad devuelta es configurable | CreditNote.lsf condiciona la constraint a checkReturnedQuantity | Activarla explícitamente para retail y probar bypass/rechazo en servidor |
| JSON nulo no es una lista vacía | Action API v6 y exportaciones JSON | Especificar contadores y forma de respuesta; validar cuerpo HTTP |
| APPLY puede reintentarse | contrato transaccional de la plataforma | Nada irreversible dentro de efectos que puedan repetirse |
| Los hooks tienen firma y selección | ABSTRACT LIST / ACTION+ / fill | Extender sólo puntos abstractos y compatibles |
| Formularios dependen del diseño upstream | EXTEND FORM / DESIGN | Probar la pantalla después de cada cambio de base/fork |
| Caja neta no equivale a arqueo | SessionPayment y Payment.balance consultan agregados distintos | Mantener el arqueo físico como registro aparte |
| Las sesiones manuales no son el flujo normal POS | el formulario sessions permite CRUD directo | Abrir/cerrar desde acciones POS controladas; auditar operaciones administrativas |

**Anomalía a verificar:** en el bloque de cancelación de PosDashboardReturnPayment.lsf aparece una eliminación filtrada por IncomingPayment aunque el bloque de confirmación crea OutgoingPayment. No se concluye aún que sea un bug: antes hay que demostrar si la cancelación del diálogo revierte toda la sesión o deja efectos persistentes. Añadir una prueba de cancelación del diálogo y consultar los ledgers antes de tocar el código upstream.

## 8. Método Rubrova para construir sin duplicar ni adivinar

Antes de implementar una capacidad:

1. **Buscar el dueño existente.** Localizar clase, propiedades, acciones, constraints, estados, formularios, REQUIRE y los módulos que los inicializan.
2. **Seguir el caso de uso completo.** No quedarse en la pantalla: documento → pago → ledger → estado → informes → cancelación/reverso.
3. **Identificar la autoridad.** Decidir cuál objeto/ledger es la fuente única de verdad y qué datos nuevos necesita Rubrova.
4. **Buscar un punto de extensión.** Preferir ABSTRACT LIST, ACTION+, propiedad abstracta, EXTEND CLASS o una interfaz expuesta a editar una acción concreta.
5. **Definir el contrato explícito.** Firma, tipos, unidad, moneda, precisión, estados, null/empty, idempotencia, errores, transacción y compatibilidad.
6. **Añadir tests del contrato antes del flujo E2E.** Probar semántica positiva, negativa, vacía, parcial, duplicada, concurrente y cancelada.
7. **Integrar por capas.** Prevalidación estática → compilación → carga real de módulos → API autenticada → caso de uso completo → reinicio/persistencia → backup/restore.
8. **Documentar evidencia.** Commit exacto, runtime, plataforma, resultado, logs y límites de aceptación.

### Matriz de decisiones

| Necesidad | Primera elección | Evitar |
|---|---|---|
| Nuevo campo del dominio existente | DATA sobre la clase nativa, desde módulo Rubrova | tabla espejo independiente para el mismo hecho |
| Nueva regla derivada | propiedad declarativa o constraint sobre fuente nativa | recalcular sólo en UI |
| Enriquecer una acción existente | hook abstracto compatible | ACTION+ sobre acción concreta |
| Mostrar datos Rubrova en pantalla MyCompany | EXTEND FORM + DESIGN | copiar toda la pantalla base |
| Integración con proveedor | adapter + intención + idempotencia + conciliación | bloquear la venta mientras el proveedor está lento |
| Consulta externa del ERP | acción @@api autenticada y esquema versionado | exponer evaluador arbitrario |
| Analítica | proyección/exportación read-only desde ledger y documentos | escribir sobre hechos históricos |
| Capacidad independiente real | servicio con datos y contrato propios | servicio nominal que comparte tablas sin dueño claro |

## 9. Catálogo funcional y conocimiento integral de MyCompany / lsFusion

La auditoría previa de los anexos A y B es la base de trabajo y se conserva. No debe interpretarse como un análisis completo de los 800 módulos: el Anexo A es un inventario reuse-first con estudios por capacidad; el Anexo B profundiza en composición, transacciones, APIs y circuitos comerciales especialmente relevantes. La propia investigación anterior dejó explícita esta limitación. Esta sección convierte ese pendiente en un programa de cobertura trazable para que ninguna capacidad propia se proponga sin conocer primero la alternativa nativa.

### 9.1 Inventario real de MyCompany 6.2

En el árbol vendorizado y fijado por Rubrova se identifican 800 archivos de módulo LSF. Su distribución por carpeta de dominio es:

| Dominio / carpeta | Módulos LSF | Lectura inicial |
|---|---:|---|
| Facturación / invoicing | 134 | facturas, notas de crédito, pagos, deuda, impuestos, documentos e informes |
| Inventario / inventory | 112 | existencias, almacenes, recepciones, despachos, movimientos, reservas, lotes, conteos y costos |
| Regionalizaciones / region | 96 | extensiones específicas de países y proveedores; no se cargan por estar vendorizadas |
| Ventas / sales | 92 | listas de precio, descuentos, pedidos, reservas, fulfillment y ledgers |
| Datos maestros / masterdata | 84 | productos, servicios, socios, empresas, empleados, monedas, ubicaciones, categorías y atributos |
| Proyectos / projectManagement | 78 | proyectos, tareas, asignaciones, tiempo, materiales y vínculos con documentos |
| Compras / purchase | 49 | pedidos, proveedores, abastecimiento, recepciones, facturación y pagos |
| Fabricación / manufacturing | 41 | BOM, operaciones, órdenes, estaciones, consumos, productos terminados y costos |
| Comercio minorista / retail | 30 | POS, cajas, turnos, recibos, pagos, devoluciones y experiencia de mostrador |
| Recursos humanos / humanResources | 25 | empleados, asistencia, reclutamiento y nómina |
| CRM / crm | 24 | leads, actividades, campañas, fuentes y oportunidades comerciales |
| Utilidades / utils | 21 | documentación, herramientas e infraestructura funcional compartida |
| Flota / fleet | 13 | vehículos, conductores, contratos, servicios y mantenimiento |
| Raíz | 1 | composición y punto de entrada del conjunto |

Los conteos describen archivos de módulo por directorio, no cantidad de funciones ni prueba de que cada módulo esté cargado. Los 96 archivos regionales son una señal de extensibilidad, no una invitación a activar indiscriminadamente ATOL, KSeF, CRPT, Wazzup u otros flujos de jurisdicciones y proveedores distintos. En la revisión fijada no hay una raíz argentina/ARCA.

### 9.2 Estado de profundidad del análisis

| Área | Profundidad actual | Qué falta para declarar dominio conocido |
|---|---|---|
| POS, turnos, ventas, pagos, devoluciones y caja | Análisis de fuentes, contratos de ledgers y varias pruebas nativas; el smoke reciente de descarte POS sigue pendiente | completar devolución visual y conciliación; mapear formularios, acciones, parámetros, descuentos, impuestos, roles y escenarios de caja |
| Inventario, stocktake y reservas | Análisis detallado de Adjustment/AdjustmentList, ledger físico, reservas, barcode y API de reposición | cerrar transferencias, picking, put-away, aceptación en destino, mermas, paquetes, multiubicación y concurrencia |
| Compras / procure-to-pay | Circuito y relaciones principales documentados a nivel de fuente | mapa completo de cotizaciones, órdenes, recepciones parciales, factura, costos adicionales, deuda, pagos, devoluciones y permisos |
| Ventas mayoristas / order-to-cash | Pedido, reserva, despacho parcial, facturación y SalesLedger documentados | cobertura de descuentos, crédito, límites, cobros, devoluciones, entregas, cancelaciones y reportes |
| Datos maestros | Inventario de clases y reglas generales | formularios, atributos, variantes, unidades, genealogía de socios, políticas de duplicados y APIs por entidad |
| Costos y valoración | Tipos de costo y relaciones principales revisados; FIFO mantiene escenarios de validación pendientes | capas FIFO, AVCO, costo estándar, costo histórico, gastos de recepción, fabricación, monedas, ajustes retroactivos e informes |
| Fabricación | Existencia de BOM, órdenes, WorkOrder, reservas, costos, lotes y mermas confirmada en fuente | circuito E2E nativo, operaciones/centros, planificación, rendimientos, versiones, subproductos y controles |
| CRM, proyectos, RR. HH. y flota | Capacidades identificadas; sin análisis exhaustivo de formularios y ciclos de vida | casos de uso, estados, permisos, APIs, relaciones con facturación/ventas y pruebas de persistencia |
| Seguridad y plataforma | Roles, permisos, acceso a ubicaciones, scheduler, monitor y backup investigados en fuente | matriz por rol/documento, auditoría de negocio, restauración completa, recuperación y pruebas por sistema operativo |
| Regionalizaciones | Inventario de carpetas y patrones relevantes; módulos no activados por defecto | decisión individual sólo cuando un caso argentino concreto justifique adaptar una integración |

El término analizado se reserva para una capacidad seguida desde su interfaz y configuración hasta acciones, clases y relaciones, estados, restricciones, ledgers, informes, permisos y excepciones. Un nombre de archivo, una entrada en REQUIRE, un formulario compilado o una descripción comercial no bastan.

### 9.3 Ficha obligatoria por módulo y capacidad

Para cada módulo relevante del perfil comercial activo, el catálogo debe responder:

1. **Identidad y carga:** ruta exacta, MODULE, NAMESPACE, REQUIRE, módulo raíz que lo incorpora y dependencias.
2. **Configuración:** datos iniciales, tipos de documento, parámetros, compañía/ubicación, permisos y condiciones que habilitan u ocultan el caso de uso.
3. **Interfaz e interacción:** menú y navegación, formularios, paneles, grillas, filtros, acciones, atajos, diálogos, validaciones y secuencia de operación.
4. **Modelo de datos:** clases, propiedades persistentes/locales/calculadas, cardinalidades, claves, relaciones entre cabecera, líneas y documentos de origen, y snapshots históricos.
5. **Reglas:** estados y transiciones, CONSTRAINT, WHEN, eventos, hooks abstractos, cancelación, aplicación, sesiones anidadas, permisos y efectos concurrentes.
6. **Efecto contable y operativo:** ledger que registra el hecho, momento exacto del movimiento, reservas frente a stock físico, impacto en caja/deuda/costo e informes consumidores.
7. **Integración:** APIs @@api, formato JSON, autenticación, filtros, errores, vacíos, idempotencia, límites y contratos externos.
8. **Excepciones:** edición, borrado, cancelación, devoluciones, duplicados, parcialidad, reversión, simultaneidad, reinicio y restauración.
9. **Evidencia:** pruebas estáticas, build, carga runtime, uso funcional y aceptación E2E; indicar exactamente qué nivel se alcanzó.

Cada ficha enlaza el código exacto, las pantallas y módulos relacionados. Se mantiene un grafo de dependencias REQUIRE y un mapa separado de relaciones de negocio: una dependencia entre módulos no demuestra una relación transaccional.

### 9.4 Orden de cobertura y criterio reuse-first

El relevamiento avanzará por recorridos de negocio relacionados, no por orden alfabético:

1. **Fundaciones compartidas:** navegación, configuración, compañías, socios, catálogo, unidades, categorías, roles, seguridad y ubicaciones.
2. **Comercio minorista:** apertura/cierre de turnos, recibos, búsqueda/barcode, precios, descuentos, pagos, caja, devoluciones, stock y reportes.
3. **Inventario completo:** recepciones, despachos, reservas, lotes, ubicaciones, transferencias, stocktake, picking, put-away, mermas, valoración y conciliaciones.
4. **Compras:** demanda, cotización, pedido, recepción, factura, costos de servicio/flete, deuda, pagos y devoluciones.
5. **Ventas:** cotización, pedidos, reserva, despacho, facturación, cobranzas, deuda, devoluciones y SalesLedger.
6. **Producción:** BOM, órdenes, estaciones, WorkOrder, consumo real, producto terminado, subproductos, merma, costos y aprovisionamiento por demanda.
7. **Finanzas e informes:** cuentas, bancos, deuda, calendario, impuestos, valoración, reportes y límites fiscales argentinos.
8. **Dominios complementarios:** CRM, proyectos, RR. HH., flota, documentación, scheduler y servicios regionales aplicables.

Para cada necesidad, la decisión queda en una de cuatro categorías: **nativo configurable**; **extensión Rubrova sobre contrato nativo**; **adaptador** para fronteras externas; **desarrollo propio nuevo** sólo si la brecha está probada. Debe indicarse el módulo nativo considerado y por qué no alcanza antes de aprobar una nueva entidad, pantalla, API, proceso o ledger.

La meta no es activar los 800 módulos indiscriminadamente. Es conocerlos y aprovechar las capacidades pertinentes de cada perfil, manteniendo desactivadas las opciones regionales, especializadas o innecesarias hasta que exista un caso real, configuración segura y aceptación. Cada producto, documento, pago, deuda y movimiento conserva una única autoridad.

### 9.5 Diferenciales propios de Rubrova

El diferencial no debe reemplazar el ERP base, sino potenciarlo donde el negocio lo necesita:

- UX de operación diaria simplificada y coherente, con perfiles de comercio, autoservicio, rotisería y otros rubros.
- Localización argentina real: vocabulario, impuestos, comprobantes/ARCA, medios de cobro, formatos, políticas y contingencia.
- Operación local recuperable, sincronización selectiva y flujos resistentes a cortes, sin duplicar autoridad de datos.
- Inteligencia operativa auditable: rentabilidad, demanda, reposición, mermas y recomendaciones, separando hechos y estimaciones.
- Trazabilidad alimentaria y controles de rotisería sobre inventario y fabricación nativos.
- Integraciones locales de hardware, pagos, comercio electrónico y logística por adaptadores sustituibles.

Estas son líneas de producto; no equivalen a declarar que cada capacidad está implementada.

### 9.6 Localización en español argentino (es_AR): cobertura y puerta de aceptación

La plataforma de interfaz y los mensajes del motor tienen bundles propios; la traducción del negocio MyCompany utiliza MyCompanyResourceBundle. No se debe confundir que el cliente GWT y los mensajes de servidor estén en español con que todos los rótulos de MyCompany lo estén.

En el snapshot upstream 6.2 se encontraron los bundles base, polaco y ruso; no hay un bundle español upstream. Rubrova mantiene su propio archivo MyCompanyResourceBundle_es_AR.properties. Tras incorporar New_receipt=Nueva venta, el cotejo estático del bundle base (1.559 claves) registra 122 claves upstream presentes en es_AR; 121 tienen un valor distinto al inglés, una conserva exactamente el valor upstream y 1.437 no tienen entrada local. Además hay 59 claves propias de Rubrova. Estos conteos miden presencia y diferencia de valores; **no certifican calidad lingüística ni aceptación visual**.

La documentación funcional incluida en el snapshot MyCompany también necesita su propio mapa: \`src/main/resources/docs\` contiene 112 archivos Markdown en inglés, 121 en polaco y 114 en ruso, además de 113 imágenes en ruso. No se encontró documentación de MyCompany en español ni en español argentino en esa ruta. Los recursos de idioma del producto incluyen \`MyCompanyResourceBundle.properties\`, \`MyCompanyResourceBundle_pl.properties\` y \`MyCompanyResourceBundle_ru.properties\`; no existe una variante upstream \`_es\` o \`_es_AR\`. Por lo tanto, el español argentino de Rubrova es una responsabilidad propia y debe cubrir tanto la interfaz como la documentación funcional que se entregue a sus usuarios.

Reglas obligatorias:

- Todo menú, formulario, botón, acción, filtro, estado, diálogo, mensaje, reporte y documentación operativa visible al usuario debe presentarse en español argentino cuando el usuario opera con locale es_AR.
- No se acepta el fallback inglés en los flujos habilitados del perfil. Una clave traducida en un archivo no cierra el trabajo hasta verla en el runtime.
- Traducir por los módulos realmente activados y sus pantallas; no es necesario activar ni traducir funcionalidad regional que no se utiliza, pero sí cubrir por completo cada perfil habilitado.
- Revisar por separado los recursos de MyCompany, GWT, servidor y web. Los captions hard-coded en LSF deben usar claves de recursos o una extensión explícita y testeada.
- Mantener un glosario común (por ejemplo: caja, turno, cobro, reintegro, recepción, despacho, existencia, reserva, proveedor y orden de producción) y no mezclar dos términos para el mismo concepto.
- El smoke nativo debe comprobar menús y acciones visibles en español. Para la devolución POS, la aceptación exige Nueva venta (con o sin el atajo visible), no New receipt.

La cobertura de recursos se compara automáticamente con el bundle base, pero la puerta definitiva es visual y funcional: abrir cada pantalla del perfil activo, comprobar sus controles y mensajes y fallar ante texto inglés inesperado. La cifra de cobertura debe actualizarse junto con cada traducción y no puede presentarse como completa mientras haya claves o pantallas activas sin validar.

### 9.7 Puerta obligatoria de cierre del relevamiento (bloqueante)

<text>**Estado: ABIERTA.** No se habilita el avance a nuevas funciones de Rubrova ni a otro hito del roadmap mientras esta puerta siga abierta.</text>

El objetivo es conocer de manera verificable todo lo que ofrecen las versiones fijadas de MyCompany 6.2 y lsFusion 6.2: funcionalidades visibles, operaciones, configuraciones, herramientas administrativas, puntos de extensión, APIs, reglas, relaciones y límites. No alcanza con inventariar archivos, leer nombres de módulos o confirmar que el proyecto compila.

#### Alcance que debe quedar cubierto

**MyCompany 6.2 — los 800 módulos LSF**

- Cada archivo y módulo debe aparecer en el catálogo, con ruta, nombre, namespace, dependencias REQUIRE, dominio, versión de origen y relación con el módulo raíz.
- Cada módulo se debe clasificar: cargado por MyCompany, dependencia indirecta, opcional, regional, específico de un proveedor, de soporte interno, ejemplo/fixture o fuera de uso. La clasificación debe estar justificada; «no se usa» sin revisar no es una conclusión válida.
- Para cada módulo se deben identificar sus clases, datos iniciales, propiedades y cálculos, acciones, formularios, navegación, validaciones, eventos, APIs, permisos, informes y dependencias.
- Se debe explicar qué caso de uso resuelve, cómo se configura, qué pasos sigue el usuario, qué otros módulos intervienen y qué sucede al confirmar, cancelar, modificar, duplicar o revertir una operación.
- Para cada circuito documental se debe seguir el dato desde la pantalla y la acción hasta el documento, sus líneas, las relaciones con el origen, los estados, los pagos/deudas, los ledgers y los informes que consumen el hecho.
- Los módulos opcionales o regionales también deben quedar identificados y documentados. No se activan por el solo hecho de estar incluidos en el código.

**lsFusion 6.2 — plataforma y herramientas**

El mapa debe cubrir las capacidades del lenguaje, del servidor, de la base de datos, de los clientes y de la administración. Como mínimo:

- Modelo de datos, clases, herencia, polimorfismo, propiedades, datos persistentes y locales, cálculos, agregaciones, índices, materialización y modelo físico.
- Acciones, operadores, expresiones, restricciones, eventos, reactividad, concurrencia, sesiones, transacciones, APPLY, CANCEL, NEWSESSION y NESTEDSESSION.
- Módulos, namespaces, REQUIRE, extensiones, puntos de extensión, metaprogramación y generación de código.
- Formularios, componentes, diseños, navegación, filtros, búsquedas, reportes, impresión, importación y exportación.
- Persistencia, SQL, optimización, adaptadores, conexión con Java, archivos y sistemas externos.
- Action API, EXEC/EVAL y sus límites, autenticación, permisos y seguridad por usuario, rol, acción, propiedad y navegación.
- Cliente web, cliente de escritorio, comunicación cliente-servidor, internacionalización, recursos y herramientas de desarrollo/IDE.
- Instalación, configuración, compilación, empaquetado, despliegue, logs, diagnóstico, Process Monitor, profiler, scheduler, backups y restauración.
- Capacidades incorporadas en MyCompany que dependen de la plataforma, con el mecanismo concreto que las hace posibles.

Cada herramienta debe tener una ficha de propósito, quién la utiliza, cómo se habilita, configuración necesaria, entradas/salidas, permisos, efectos, límites y forma de verificarla. Se deben distinguir las funciones documentadas de las que están presentes en el código y de las que efectivamente están disponibles en el runtime de Rubrova.

#### Ficha y evidencia obligatorias

La ficha definida en 9.3 se aplica a todos los módulos. Cuando un archivo no tenga una función de negocio independiente, se debe documentar qué aporta y a qué módulo/capacidad sirve; no se lo puede dejar sin clasificar.

Cada afirmación debe etiquetarse como **hecho de fuente**, **hecho de prueba**, **interpretación**, **hipótesis**, **decisión** o **pendiente**, siguiendo la sección 1.2. La evidencia tiene que indicar commit exacto, archivo y líneas, configuración, escenario, entorno y resultado.

Los niveles de evidencia no se mezclan:

1. **Inventariado:** el archivo, módulo, API o herramienta está identificado.
2. **Analizado en fuente:** se siguió la implementación y se entienden sus contratos y límites.
3. **Cargado:** el módulo o subsistema inicia en la composición y configuración que se está estudiando.
4. **Verificado en interfaz o API:** se ejecutó una operación real y se observó su resultado.
5. **Conciliado de punta a punta:** los documentos, estados, saldos, ledgers, reportes y efectos relacionados coinciden.
6. **Aceptado:** hay pruebas repetibles para el escenario y sus excepciones relevantes.

Una compilación verde no equivale a un módulo cargado; un formulario visible no equivale a una operación correcta; una prueba aislada no equivale a conciliación integral.

El mapa funcional ampliado se mantiene en [MYCOMPANY_6_2_FUNCTIONAL_MAP.md](platform-audit/MYCOMPANY_6_2_FUNCTIONAL_MAP.md). Este archivo documenta procesos y relaciones por dominio, fuentes de documentación upstream y evidencia pendiente. No reemplaza las fichas por módulo que todavía faltan.

El mapa específico de la plataforma está en [LSFUSION_6_2_CAPABILITY_MAP.md](platform-audit/LSFUSION_6_2_CAPABILITY_MAP.md). Separa modelo lógico, ejecución física, lenguaje, UI, persistencia, integración, seguridad y operación. Su estado de evidencia es preliminar y no reemplaza el estudio por mecanismo ni las pruebas.

#### Composición real y módulos fuera del cierre

##### Resultados estructurales iniciales (no equivalen a aceptación funcional)

La primera ejecución satisfactoria del catálogo sobre los locks fijados de 6.2 obtuvo:

| Control | Resultado |
|---|---:|
| Módulos MyCompany inventariados | 800 de 800 |
| Módulos lsFusion LSF inventariados | 49 |
| Fuentes Java de lsFusion | 3.330 de 3.330 del lock |
| Módulos LSF de extensiones Rubrova | 7 |
| Módulos en el cierre \`REQUIRE\` de \`RubrovaCustom\` | 719: 688 MyCompany, 24 lsFusion y 7 Rubrova |
| Dependencias sin resolver desde \`RubrovaCustom\` | 0 |
| Módulos MyCompany fuera del cierre | 112: 96 regionales y 16 no regionales |
| Módulos LSF de plataforma fuera del cierre | 25 |
| Archivos LSF sin encabezado \`MODULE\` | 0 |
| Nombres de módulo duplicados en las fuentes relevadas | 0 |

En los 800 módulos MyCompany, el escaneo estructural reconoce 296 declaraciones de clase, 1.271 de formulario, 104 de navegación, 24 tablas, 158 restricciones, 23 índices, 257 eventos \`WHEN\`, un evento \`ON\` y 20 marcas \`@@api\`. Estos valores describen los patrones que detectó el parser; no son el inventario de todas las propiedades, acciones, expresiones, APIs ni flujos funcionales. Una definición puede tener varias declaraciones y un mismo formulario puede mostrar muchas operaciones.

Cada idioma de la documentación de la plataforma contiene 342 archivos Markdown y 89 imágenes. Los conteos anteriores coinciden con los archivos de origen; todavía falta leer y clasificar funcionalmente cada módulo y página pertinente.

**Resultado válido:** se pudo construir un grafo de dependencias estático completo desde la raíz actual y se conciliaron los conteos de los locks. **Resultado que todavía no se puede afirmar:** que los 719 módulos estén todos cargados en un runtime probado, que sus operaciones funcionen de punta a punta o que se hayan entendido todas sus reglas y excepciones.

La raíz de la aplicación de Rubrova es `RubrovaCustom`, no `MyCompany` a secas. La auditoría debe recorrer `REQUIRE` desde esa raíz e incluir, además de los snapshots de MyCompany y lsFusion, los siete módulos LSF propios de `extensions/lsfusion`. El catálogo separa el cierre de MyCompany base de la composición real de Rubrova para no confundir módulos opcionales con dependencias ya cargadas.

En una primera lectura de la fuente 6.2 aparecen 112 módulos MyCompany fuera del cierre del módulo base: 96 corresponden a regionalizaciones y 16 son módulos no regionales que necesitan revisión individual. Entre estos últimos hay extensiones de lotes para put-away y picking, correcciones de facturas y facturas de compra, anticipos, embalajes, GTIN, impresión de deuda, módulos fiscales de caja y movimientos de devolución. **Estar fuera de `REQUIRE` no demuestra que un módulo sea inútil o inaccesible**; significa que todavía no forma parte del cierre de dependencias calculado y que debe analizarse antes de decidir activarlo.

La distribución inicial de los 96 módulos regionales es Bulgaria (7), Polonia (26) y Rusia (63). No se debe asumir que los módulos de esos países resuelven obligaciones argentinas. La presencia o ausencia de soporte fiscal argentino debe investigarse contra los módulos concretos y sus contratos, no inferirse únicamente de los nombres de carpetas.

En lsFusion también hay módulos de soporte del servidor fuera de la composición actual: herramientas de documentos, Excel, impresión, imágenes, OpenCV, SQL, mensajería, RabbitMQ, WebSocket, gráficos y componentes de interfaz. Se deben identificar como capacidades opcionales y describir su configuración, dependencias y condiciones de uso; no se deben presentar como activadas en Rubrova mientras no se incorporen al grafo y se prueben.

El detalle de los 96 módulos regionales (Bulgaria, Polonia y Rusia), con ruta, área y estado de revisión, está en [MYCOMPANY_6_2_REGIONAL_MODULES.md](platform-audit/MYCOMPANY_6_2_REGIONAL_MODULES.md). Se mantienen fuera del cierre, no descartados; la capacidad se describe como inferida cuando todavía no se leyó la fuente.

El análisis en profundidad de inventario y los tres ledgers está en [MYCOMPANY_6_2_INVENTORY_LEDGER_MAP.md](platform-audit/MYCOMPANY_6_2_INVENTORY_LEDGER_MAP.md). Incluye la fuente exacta, los cálculos, circuitos y riesgos pendientes de prueba.

El análisis de las 21 utilidades compartidas de MyCompany está en [MYCOMPANY_6_2_UTILITY_MODULES.md](platform-audit/MYCOMPANY_6_2_UTILITY_MODULES.md). Incluye dependencias, macros, recursos web, contratos abstractos y riesgos pendientes de prueba.

El análisis de facturación, deuda, imputaciones, pagos, cuentas, monedas, impuestos y calendario está en [MYCOMPANY_6_2_INVOICING_LEDGER_MAP.md](platform-audit/MYCOMPANY_6_2_INVOICING_LEDGER_MAP.md).

El detalle de ventas, listas de precios, descuentos, ledger comercial, márgenes, APIs y generación de compras/fabricación está en [MYCOMPANY_6_2_SALES_PRICING_LEDGER_MAP.md](platform-audit/MYCOMPANY_6_2_SALES_PRICING_LEDGER_MAP.md).

El mapa específico de compras, recepción, facturación por pedido/recibido, listas de precios, importación, reposición y relación con fabricación está en [MYCOMPANY_6_2_PURCHASE_REPLENISHMENT_MAP.md](platform-audit/MYCOMPANY_6_2_PURCHASE_REPLENISHMENT_MAP.md).

El detalle de las 84 fuentes de datos maestros, sus entidades, reglas de titularidad, unidades/ratios, variantes, APIs, importadores y relaciones está en [MYCOMPANY_6_2_MASTERDATA_RELATIONSHIPS_MAP.md](platform-audit/MYCOMPANY_6_2_MASTERDATA_RELATIONSHIPS_MAP.md).

El análisis específico de los 30 módulos de retail, sesiones POS, cobros mixtos, efectivo, devoluciones y contrato fiscal está en [MYCOMPANY_6_2_RETAIL_POS_SESSIONS_MAP.md](platform-audit/MYCOMPANY_6_2_RETAIL_POS_SESSIONS_MAP.md).

El mapa completo de los 24 módulos CRM, estados por tipo, Kanban, comunicaciones, marketing y conversión de leads a documentos está en [MYCOMPANY_6_2_CRM_LEADS_MAP.md](platform-audit/MYCOMPANY_6_2_CRM_LEADS_MAP.md).

El análisis de los 25 módulos de RR. HH., reclutamiento, asistencia móvil/kiosco, recibos, lotes, deuda y pagos está en [MYCOMPANY_6_2_HR_ATTENDANCE_PAYROLL_MAP.md](platform-audit/MYCOMPANY_6_2_HR_ATTENDANCE_PAYROLL_MAP.md).

El mapa de los 78 módulos de proyectos, tareas, equipos, workflow, tiempos, turnos y sus integraciones con fabricación, nómina, asistencia, compras, ventas e inventario está en [MYCOMPANY_6_2_PROJECT_MANAGEMENT_INTEGRATIONS_MAP.md](platform-audit/MYCOMPANY_6_2_PROJECT_MANAGEMENT_INTEGRATIONS_MAP.md).

El análisis de los 13 módulos de flota, asignación de conductores, odómetro, servicios, contratos y gastos asociados a facturas está en [MYCOMPANY_6_2_FLEET_VEHICLE_COSTS_MAP.md](platform-audit/MYCOMPANY_6_2_FLEET_VEHICLE_COSTS_MAP.md).

#### Los 16 módulos MyCompany no regionales fuera del cierre

La siguiente clasificación es una lectura inicial de sus fuentes; no implica que estén descartados ni que se haya validado su uso en el runtime. Cada uno debe quedar analizado y con una decisión explícita.

| Módulo | Capacidad que se observa en la fuente | Qué falta verificar |
|---|---|---|
| \`ReceiptPutAwayLot\` | Asigna cantidades de recepción a lotes durante la ubicación/put-away y suma el movimiento al ledger de inventario por lote | Secuencia de ubicación, edición, reversión, permisos y consistencia con la recepción |
| \`ShipmentPickingLot\` | Registra el picking por artículo, depósito y lote; alimenta los datos de picking y el ledger de despacho por lote | Reserva, asignación simultánea, faltantes, sustituciones y cierre del despacho |
| \`BillCorrection\` | Vincula una factura de proveedor de corrección con la original, mantiene una secuencia, calcula diferencias e incorpora reversión | Ciclo de vida, impuestos, documentos originales, notas de crédito y conciliación con deuda |
| \`BillCorrectionDebt\` | Integra la corrección de compra al modelo de deuda saliente y actualiza el importe pagado asociado | Efectos en deuda, pagos parciales, monedas, cancelación y reportes |
| \`InvoiceAdvance\` | Marca tipos y facturas como anticipos, permite imputarlos total o parcialmente a facturas del mismo cliente y empresa y calcula saldos | Anticipos aplicados, remanentes, cancelación, impuestos, monedas y reportes |
| \`InvoicePack\` | Agrega a las facturas macros de búsqueda y selección de productos embalados y códigos de barras | Configuración de paquetes, unidades, cantidades y efecto en stock |
| \`InvoiceCorrection\` | Vincula facturas de corrección con la original, valida cliente y empresa, ordena correcciones y calcula diferencias | Notas de crédito/débito, impuestos, cancelación, emisión y conciliación fiscal |
| \`InvoiceCorrectionDebt\` | Integra las correcciones de venta al modelo de deuda entrante | Efecto real sobre saldos, pagos, cobranzas y reportes |
| \`InvoicePrintDebt\` | Incorpora importes cobrados y pendientes a la impresión de factura | Plantillas, monedas, anticipos, pagos imputados y formatos impresos |
| \`ProductGtin\` | Agrega GTIN de hasta 14 caracteres al producto y permite consultarlo desde formularios y listados | Unicidad, múltiples códigos por producto, validación del dígito de control e interoperabilidad |
| \`CashRegister\` | Define un controlador de caja por POS con host, puerto, usuario y contraseña | Driver concreto, almacenamiento del secreto, permisos, cifrado, protocolo, reconexión y hardware compatible |
| \`CashRegisterFiscal\` | Define hooks abstractos para apertura/cierre fiscal, ingreso/egreso de efectivo, comprobantes de venta/devolución, reimpresión y reporte X | No es por sí solo un controlador fiscal: faltan driver concreto, homologación, contingencia, idempotencia y pruebas por proveedor |
| \`PosDashboardReturnShipment\` | Extiende la pantalla POS de devolución para mostrar la ubicación vinculada al ingreso de mercadería | Confirmar si sólo informa el depósito o si genera recepción/movimiento; revisar conciliación y permisos |
| \`SalesOrderPrintDebt\` | Agrega a la impresión de pedido datos bancarios de la empresa y montos pagados/pendientes | Datos bancarios por empresa/moneda, autorización de impresión y formatos |
| \`Audio\` | Ofrece reproducción de audio remoto/local mediante un componente web propio | Compatibilidad de navegador, permisos, formatos, seguridad y uso real en pantallas |
| \`Crypto\` | Usa \`pgcrypto\` y acciones Java internas para RSA-OAEP, generación CSR, firma XAdES, claves AES/IV, AES-CBC-PKCS7 y hash SHA-256 en Base64 | Algoritmos, modos y parámetros, gestión de claves, certificados, rotación, permisos, dependencias y casos de uso; no asumir que implementa facturación ARCA |

**Prioridad de revisión:** \`CashRegister\`/\`CashRegisterFiscal\`, \`Crypto\`, \`InvoiceAdvance\` y las correcciones de facturas tienen impacto directo en integraciones, fiscalidad, caja y contabilidad. No se deben implementar sustitutos sin terminar primero el análisis de estos módulos y sus dependencias.

#### Primera lectura de los módulos de plataforma que sí entran en la composición

Estos módulos aparecen en el cierre de la aplicación y su código ya fue revisado a nivel de fuente. La descripción indica capacidades visibles, no una aceptación operativa de cada flujo.

| Módulo | Capacidades identificadas | Puntos de control pendientes |
|---|---|---|
| \`Authentication\` | Usuarios y contactos, login, contraseña con hash SHA-256, token de autenticación, recuperación de contraseña, LDAP y configuración OAuth2 | Ciclo completo de alta/recuperación, MFA, expiración y revocación de tokens, secretos, configuración LDAP/OAuth2 y política de hash |
| \`Security\` | Roles y membresías; permisos sobre navegación, acciones, propiedades y grupos; permisos heredados; formularios por defecto, acceso móvil/escritorio, reconexión y prevención de formularios duplicados | Denegación por defecto, herencia, caché, cambios de rol durante una sesión, cuentas privilegiadas y pruebas negativas por perfil |
| \`Scheduler\` | Tareas programadas y sus detalles; ejecución por acción o script, inicio, horarios, días de semana/mes, periodicidad, timeout, manejo de excepciones y logs | Zona horaria, horario de verano, solapamientos, reintentos, idempotencia, permisos del usuario ejecutor y efectos de tareas fallidas |
| \`Backup\` | Backups completos y parciales, rutas de binarios/dumps, multihilo, exclusión de tablas, rotación/depuración, logs y restauración personalizada por tabla/columna | Consistencia transaccional, cifrado, almacenamiento externo, retención, restauración real, recuperación ante desastre y auditoría de acceso |
| \`ProcessMonitor\` | Monitor de procesos SQL y Java, usuario/equipo, consultas, transacciones, esperas, locks, bloqueos, deadlocks, stack traces, cancelación y terminación | Permisos estrictos, impacto de las acciones, sensibilidad de consultas/variables y pruebas controladas de cancelación |
| \`Service\` | Diagnóstico y mantenimiento: validar clases/tablas/índices/materializaciones, recalcular estadísticas y propiedades, analizar/vacuum de base, limpiar temporales, reiniciar, consultar JVM, recolectar basura y generar heap dumps | Restringir cada acción, ventanas operativas, backup previo, impacto en producción y trazabilidad de ejecuciones |
| \`Reflection\` | Metadatos de clases, formularios, navegador, acciones/propiedades, tablas, dependencias, materialización, estadísticas y configuración de columnas por usuario | Exposición de metadatos, límites de reflexión en runtime, permisos y diferencia entre introspección y ejecución dinámica |
| \`Eval\` | Registro y ejecución de scripts desde un intérprete, variables tipadas y formularios de diagnóstico de errores | Alcance real de ejecución, permisos, aislamiento, auditoría, restricciones y posibilidad de acceder a datos o acciones privilegiadas |
| \`Integration\` | Macros para identificar objetos exportables mediante IDs externos y facilitar relaciones con sistemas externos | Unicidad, sincronización, borrado, cambios de clave, idempotencia, versiones y resolución de conflictos |
| \`SystemEvents\` | Eventos de inicio de cliente/sistema, conexiones, excepciones, trazas, usuario, dirección remota, cabeceras, cookies, parámetros y contexto HTTP | Retención, datos personales/secretos en logs, correlación, acceso y limpieza de información sensible |
| \`System\` | Ciclo de vida de formularios (aplicar, cancelar, refrescar, cerrar), navegación, sesiones, eventos locales, apertura de archivos/enlaces y contexto HTTP | Semántica exacta de transacciones, cancelación, eventos anidados, permisos y comportamiento ante desconexiones |
| \`Time\` | Cálculos de fechas, horas, intervalos, conversiones, truncado, diferencias, zonas horarias y fórmulas para PostgreSQL/SQL Server | Zona horaria efectiva, UTC/local, precisión, límites de calendario, horario de verano y diferencias entre motores |
| \`Numerator\` | Numeradores configurables, series, mínimos/máximos, longitud, valor actual, relleno con ceros, generación automática y valores por defecto | Concurrencia, unicidad, huecos, anulaciones, cierres y requisitos legales de numeración |
| \`DefaultData\` | Contrato y formulario para cargar datos iniciales mediante implementaciones de carga | Orden de carga, repetibilidad, actualización, rollback, separación entre datos iniciales y datos productivos |

La revisión de estas fuentes ya permite identificar herramientas valiosas, pero también riesgos: \`Eval\`, \`Service\`, \`Backup\`, \`ProcessMonitor\` y las operaciones de autenticación requieren controles de acceso y procedimientos operativos específicos. No deben quedar habilitados indiscriminadamente para todos los usuarios.

#### Módulos LSF de plataforma fuera del cierre actual

El catálogo identifica 25 módulos del servidor lsFusion que no entran en el cierre de \`RubrovaCustom\`. Son candidatos de análisis, no capacidades activas de Rubrova:

- **Datos y utilidades:** \`Com\`, \`Document\`, \`Excel\`, \`Historizable\`, \`I18n\`, \`Image\`, \`OpenCV\`, \`Printer\`, \`ProcessUtils\`, \`SQLUtils\`, \`Schedule\`, \`UserEvents\`, \`WebSocket\`, \`Word\`.
- **Rendimiento e infraestructura:** \`Profiler\`, \`RabbitMQ\`.
- **Componentes visuales:** \`Carousel\`, \`Chart\`, \`JKanban\`.
- **Mensajería:** \`Messenger\`, \`Skype\`, \`Slack\`, \`Telegram\`, \`Viber\`, \`Whatsapp\`.

La clasificación anterior surge del nombre de módulo y su ubicación. Cada módulo todavía necesita lectura de fuente, dependencias, clases Java asociadas, configuración, permisos, contratos de integración y una prueba cuando su uso sea pertinente. Que no esté en \`REQUIRE\` no significa que la funcionalidad no exista en otras APIs o librerías de la plataforma.

#### Catálogo estructural automático

El script [audit-lsf-source.mjs](../scripts/platform/audit-lsf-source.mjs) genera un índice de los archivos LSF de MyCompany, la plataforma y las extensiones Rubrova; calcula el cierre de `RubrovaCustom`, diferencia módulos cargados de los que quedan fuera de esa composición y registra declaraciones estructurales. También compara los conteos con los locks de origen y cuenta por separado archivos Markdown e imágenes de la documentación. La prevalidación ejecuta sus pruebas y GitHub Actions conserva el JSON como artefacto.

Este catálogo ayuda a detectar archivos no inventariados, dependencias y cambios en la base. **No interpreta por sí solo todas las funciones, no descubre la semántica completa del código y no reemplaza las fichas manuales ni las pruebas de runtime.** Sus conteos nunca deben presentarse como porcentaje de cobertura funcional.

#### Consulta de impacto estructural por módulo

El CLI [module-integration-route.mjs](../scripts/platform/module-integration-route.mjs) usa ese catálogo para ubicar un módulo por su declaración `MODULE`, su archivo o su ruta exacta. Además de `REQUIRE` y consumidores directos, recorre el grafo en ambas direcciones y devuelve dependencias y consumidores transitivos con la profundidad mínima. La consulta separa referencias no resueltas y ambiguas, prioriza una ficha individual si existe y recomienda dossiers/lecturas transversales. La opción `--json` ofrece el mismo resultado en formato estructurado para automatizaciones.

El recorrido usa búsqueda en anchura y evita ciclos; sólo afirma relaciones estructurales demostrables en los snapshots. No infiere relaciones de negocio, ejecución, visibilidad, permisos ni habilitación en runtime. Una cadena transitiva de `REQUIRE` no equivale a una cadena de documentos o ledgers: esas relaciones deben seguirse en las fichas y dossiers funcionales. Las pruebas dedicadas cubren profundidad, ciclos, dependencias ausentes/ambiguas y serialización JSON.

#### Congelamiento de alcance mientras la puerta esté abierta

Hasta cerrar el relevamiento, el trabajo permitido se limita a investigar, inventariar, leer fuentes, documentar, crear herramientas de auditoría, corregirlas y ejecutar pruebas necesarias para obtener evidencia. También se permiten correcciones técnicas imprescindibles para poder cargar y estudiar la plataforma.

Quedan en pausa la incorporación de nuevas funciones de negocio, nuevas integraciones, nuevos frameworks, cambios de arquitectura por anticipado y la ampliación del roadmap funcional. No se activa una integración regional ni se desarrolla un reemplazo propio mientras no se haya evaluado primero la alternativa nativa.

#### Condiciones para cerrar la puerta

La puerta sólo se cierra cuando se cumplan todas estas condiciones:

- Los 800 módulos MyCompany están identificados y clasificados, sin archivos ni dependencias relevantes sin explicar.
- Todas las funciones de negocio, administrativas y de integración disponibles están asociadas a sus módulos, configuración, pantallas/acciones, datos, reglas, permisos, relaciones y límites.
- La composición efectiva está diferenciada de los módulos opcionales, y se conoce qué necesita cada perfil para activarse.
- Los circuitos entre dominios tienen un mapa de relaciones y propiedad de datos; están identificados los documentos y ledgers que constituyen la fuente de verdad.
- Las capacidades y herramientas de lsFusion están cubiertas desde la documentación de la versión fijada y contrastadas con su código cuando corresponda.
- Cada capacidad relevante tiene un estado de evidencia honesto; no quedan afirmaciones de disponibilidad apoyadas únicamente en nombres o documentación de otra versión.
- Existe una matriz reuse-first completa: nativo configurable, extensión sobre contrato nativo, adaptador externo o brecha real que justifique desarrollo propio.
- Los perfiles que se habiliten tienen cobertura visual y funcional en español argentino, sin textos en inglés en los flujos aceptados.
- Las pruebas seleccionadas demuestran los recorridos críticos y sus excepciones; quedan registradas las limitaciones conocidas y los puntos que deliberadamente no se activan.
- Una revisión técnica final no encuentra módulos, dependencias, funciones expuestas o relaciones relevantes sin identificar.

Al cerrar esta puerta se retoma el roadmap que ya existe, utilizando la matriz de reutilización y sin volver a investigar desde cero. **Hasta entonces, el estado oficial sigue siendo «relevamiento incompleto».**

#### Glosario de interfaz es_AR

| Concepto | Término preferido |
|---|---|
| Caja lógica de venta | Caja |
| Período de trabajo de la caja | Turno |
| Cobro de una venta | Cobro |
| Dinero devuelto al cliente | Reintegro |
| Lugar físico de almacenamiento | Depósito |
| Cantidad física registrada | Stock |
| Cantidad comprometida | Stock reservado |
| Conteo físico de mercadería | Conteo de stock |
| Conteo de billetes y monedas | Arqueo de caja |
| Entrada de mercadería | Recepción |
| Salida o envío de mercadería | Despacho |
| Documento de compra | Pedido de compra |
| Producción | Orden de producción |
| Código tributario argentino | CUIT |
| Organismo fiscal argentino | ARCA |

Los textos de interacción deben sonar naturales en Argentina y usar voseo cuando corresponda: «Ingresá», «Elegí», «Guardá», «Consultá» y «Anulá». El tono debe ser claro y profesional, sin forzar modismos ni cambiar un término de dominio por una traducción que altere su significado.

## 10. Referencias de código y documentación

### Fuentes exactas de Rubrova

- [Lock MyCompany 6.2](../../platform/mycompany-6.2.lock.json)
- [Lock de fuentes](../../platform/source-lock.json)
- [MyCompany top module](../../vendor/mycompany/src/main/lsfusion/MyCompany.lsf)
- [Retail module](../../vendor/mycompany/src/main/lsfusion/retail/Retail.lsf)
- [POS dashboard](../../vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/PosDashboard.lsf)
- [POS payment](../../vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/PosDashboardPayment.lsf)
- [POS return](../../vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/return/PosDashboardReturn.lsf)
- [POS return payment](../../vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/return/PosDashboardReturnPayment.lsf)
- [Session](../../vendor/mycompany/src/main/lsfusion/retail/sessions/Session.lsf)
- [Session invoices](../../vendor/mycompany/src/main/lsfusion/retail/sessions/SessionInvoice.lsf)
- [Session payment totals](../../vendor/mycompany/src/main/lsfusion/retail/sessions/SessionPayment.lsf)
- [CreditNote](../../vendor/mycompany/src/main/lsfusion/invoicing/invoices/creditnotes/CreditNote.lsf)
- [CreditNoteReceipt](../../vendor/mycompany/src/main/lsfusion/invoicing/inventory/receipts/CreditNoteReceipt.lsf)
- [BillReceipt](../../vendor/mycompany/src/main/lsfusion/invoicing/inventory/receipts/BillReceipt.lsf)
- [InvoiceShipment](../../vendor/mycompany/src/main/lsfusion/invoicing/inventory/shipments/InvoiceShipment.lsf)
- [ShipmentInv ledger](../../vendor/mycompany/src/main/lsfusion/inventory/shipments/ShipmentInv.lsf)
- [ReceiptInv ledger](../../vendor/mycompany/src/main/lsfusion/inventory/receipts/ReceiptInv.lsf)
- [Physical inventory ledger](../../vendor/mycompany/src/main/lsfusion/inventory/ledgers/inv/InvLedger.lsf)
- [Reservation ledger](../../vendor/mycompany/src/main/lsfusion/inventory/ledgers/res/ResLedger.lsf)
- [Payment ledger](../../vendor/mycompany/src/main/lsfusion/invoicing/ledgers/Payment.lsf)
- [POS payment method/account mapping](../../vendor/mycompany/src/main/lsfusion/retail/pos/PosPaymentMethod.lsf)
- [Cash movements](../../vendor/mycompany/src/main/lsfusion/retail/pos/dashboard/cash/PosDashboardCash.lsf)

### Documentación oficial

- [lsFusion 6.x — Modules](https://docs.lsfusion.org/v6/Modules/)
- [lsFusion 6.x — Extensions](https://docs.lsfusion.org/v6/Extensions/)
- [lsFusion 6.x — Action extension](https://docs.lsfusion.org/v6/How-to_Action_extension/)
- [lsFusion 6.x — Session management](https://docs.lsfusion.org/v6/Session_management/)
- [lsFusion 6.x — APPLY](https://docs.lsfusion.org/v6/Apply_changes_APPLY/)
- [lsFusion 6.x — Integration](https://docs.lsfusion.org/v6/Integration/)
- [lsFusion 6.x — Access from an external system](https://docs.lsfusion.org/v6/Access_from_an_external_system/)
- [lsFusion 6.x — EXTERNAL](https://docs.lsfusion.org/v6/Access_to_an_external_system_EXTERNAL/)
- [MyCompany v6 — System modules overview](https://mycompany-docs.lsfusion.org/v6/)
- [MyCompany v6 — Sessions](https://mycompany-docs.lsfusion.org/v6/retail/sessions/)

Los manuales MyCompany v7 sobre POS, pagos y devoluciones son referencias complementarias para el usuario final, no prueba directa del comportamiento de la fuente 6.2 fijada:
- [POS](https://mycompany-docs.lsfusion.org/retail/pos/)
- [Payments](https://mycompany-docs.lsfusion.org/retail/payments/)
- [Returns](https://mycompany-docs.lsfusion.org/retail/returns/)


<a id="c-contracts"></a>

## Anexo C — Contratos de integración históricos

> **Archivo histórico consolidado.** El contenido original se preserva; su estado está subordinado a las secciones vigentes de este manual.

**Estado general:** catálogo inicial; los contratos específicos de MyCompany están en estado candidato, pendientes de aceptación funcional nativa y conciliación real.  
**Regla:** el contrato es el acuerdo entre productor y consumidor. El código, los tests y la documentación deben coincidir.

## 1. Contrato común de módulos

### 1.1 Propiedad y límites

- Cada módulo declara qué conceptos y datos posee.
- El módulo propietario define las reglas de escritura y exposición.
- En una misma instancia lsFusion integrada, otros módulos consumen los elementos lógicos públicos mediante dependencias REQUIRE, clases, propiedades, acciones, restricciones y puntos abstractos de extensión. Esto no equivale a una API HTTP entre microservicios.
- No se debe eludir el modelo lógico escribiendo directamente por SQL en las tablas físicas que sostienen otro módulo ni depender de detalles internos no declarados como contrato.
- Entre servicios/procesos independientes, cada sistema conserva su almacenamiento y los datos se intercambian mediante APIs/eventos/archivos versionados; no hay escrituras cruzadas.
- Un adaptador transforma formatos y significados, pero no se convierte en dueño del dato original.
- La analítica conserva la procedencia y el período de los datos; no reemplaza el registro transaccional.

Para el contrato específico de módulos, extensiones y transacciones lsFusion/MyCompany 6.2, ver la [Guía de integración](#b-integration).

### 1.2 Intercambio síncrono

Toda API debe definir:

- nombre y versión del endpoint;
- método y transporte;
- autenticación y autorización;
- parámetros, formato, tamaño y validación;
- esquema de respuesta y tipos;
- significado de ausente, NULL, cero y colección vacía;
- unidad, precisión, moneda y zona horaria;
- errores funcionales y técnicos;
- timeout, concurrencia, límites y política de reintento;
- idempotencia, consistencia y trazabilidad;
- compatibilidad y política de retiro.

HTTP 200 sólo indica el estado de transporte. El consumidor valida el cuerpo y el contrato completo.

### 1.3 Eventos y procesos asíncronos

Cuando se incorpore mensajería/eventos:

- el evento representa un hecho ocurrido y no una orden implícita;
- lleva eventId, tipo, versión, fecha de ocurrencia, emisor, identificador de correlación y referencia de agregado;
- el consumidor deduplica de forma durable;
- la entrega puede ser al menos una vez; no se promete exactamente una vez sin evidencia;
- los estados finales no retroceden ante mensajes tardíos;
- se documenta orden esperado, particionado y estrategia de replay;
- los cambios incompatibles requieren versión/migración y ventana de coexistencia.

### 1.4 Reintentos y errores

- Todo llamado externo tiene timeout finito.
- Sólo se reintentan operaciones idempotentes o protegidas con una clave de idempotencia.
- Los errores distinguen validación, autorización, conflicto, saturación, timeout, indisponibilidad y fallo interno.
- Se registra correlación de extremo a extremo, sin exponer credenciales ni datos sensibles.
- La caída de una integración no debe derribar capacidades que no dependen de ella.

## 2. Contrato MyCompany 6.2 — fuente nativa de reposición

**Estado: candidato, no productivo.**

### 2.1 Identificación y seguridad

| Elemento | Contrato |
|---|---|
| Plataforma fijada | MyCompany 6.2 / lsFusion 6.2 |
| Módulo | RubrovaReplenishmentExport |
| Namespace | Rubrova |
| Acción principal | rubrovaExportReplenishmentSource |
| Sondas | rubrovaProbeInventory, rubrovaProbeOutgoingCommitments, rubrovaProbeReceipts |
| Exposición | acciones específicas con @@api |
| Seguridad | mantener enableAPI=0; llamadas autenticadas; no usar @@noauth ni habilitar evaluación arbitraria |
| Naturaleza | sólo lectura; no crea, modifica, confirma ni elimina documentos de MyCompany |

**Compatibilidad de sintaxis:** la línea base del proyecto es lsFusion 6.2. En esa versión RETURN es un operador de salida sin expresión; la forma RETURN JSON FROM no es válida para el parser 6.2. Los endpoints existentes de Rubrova para CI usan EXPORT JSON FROM sin destino explícito, según el patrón de la API de esa versión. No trasladar sintaxis de documentación 7.x sin comprobarla contra la versión fijada. Referencias:
- [lsFusion 6.x — Access from an external system](https://docs.lsfusion.org/v6/Access_from_an_external_system/)
- [lsFusion 6.x — RETURN operator](https://docs.lsfusion.org/v6/RETURN_operator/)
- [lsFusion 6.x — EXPORT operator](https://docs.lsfusion.org/v6/EXPORT_operator/)

La semántica de respuesta y la selección de propiedades de resultado deben seguir la documentación v6 y los endpoints existentes. El test estático protege el patrón sintáctico; el smoke autenticado debe confirmar el cuerpo HTTP real.

### 2.2 Esquema de nivel superior

| Campo | Tipo / regla | Significado |
|---|---|---|
| schemaVersion | entero, actualmente 2 | versión del esquema de Rubrova; v2 exporta componentes nativos de reserva por ShipmentLine |
| snapshotType | string fijo | mycompany-replenishment-source-export |
| sourceSystem | string fijo | MyCompany |
| sourceVersion | string fijo | 6.2 |
| asOf | fecha ISO YYYY-MM-DD | fecha de corte |
| asOfDateTime | fecha-hora ISO actual del servidor | instante de corte; la zona/offset explícitos siguen pendientes de formalización |
| quantityUnit | string fijo | product-uom; la cantidad está en la unidad del producto |
| quantityPrecision | entero fijo 3 | precisión de cantidades; no redondear silenciosamente |
| readOnly | booleano true | declaración del carácter de sólo lectura |
| sourceSemantics | objeto | diccionario explícito de significado de cada campo |
| inventoryCount | entero no negativo | conteo independiente bajo el mismo filtro de inventario |
| outgoingCommitmentsCount | entero no negativo | conteo independiente bajo el mismo filtro de compromisos |
| outgoingReservationsCount | entero no negativo | conteo independiente de líneas de envío enlazadas a compromisos abiertos |
| receiptsCount | entero no negativo | conteo independiente bajo el mismo filtro de recepciones |
| inventory | lista de objetos | hechos de inventario por producto/ubicación |
| outgoingCommitments | lista de objetos | líneas de venta confirmadas aún abiertas |
| outgoingReservations | lista de objetos | hechos nativos por ShipmentLine, separados por despacho parcial |
| receipts | lista de objetos | recepciones de compra elegibles pendientes |

### 2.3 Semántica de inventario

No intercambiar estas magnitudes:

- onHand: existencia física nativa, derivada del ledger físico de MyCompany.
- available: disponible nativo calculado por MyCompany.
- plannedNetReservation: reserva neta firmada que participa en el disponible.
- La conciliación adoptada por el adaptador es available = onHand - plannedNetReservation. Si no coincide a precisión de tres decimales, se bloquea el snapshot.
- grossReserved y expectedInbound no son sinónimos de la reserva neta; se conservan por separado.
- Los campos *Native preservan el valor nativo crudo cuando puede ser NULL; los campos efectivos usan respaldo numérico explícito cuando la regla del contrato lo permite.

La definición de expectedInbound cubre las reservas entrantes negativas de los ledgers para la ubicación/producto exactos; no equivale automáticamente a la lista de recepciones que el planificador considera elegibles.

### 2.4 Compromisos de salida

- Origen: Sales.OrderLine de una orden confirmada.
- Sólo se exportan líneas con Sales.toShip(ol) > 0.
- openQuantity representa lo que todavía queda por despachar.
- outgoingReservations emite una fila por ShipmentLine enlazada a una Sales.OrderLine confirmada y todavía abierta. Incluye reservedQuantityNative = OVERRIDE Inventory.reserved(ShipmentLine), 0, ledgerReservedQuantityNative = OVERRIDE Inventory.ledgerReserved(ShipmentLine), 0, shipmentId, shipmentLineId, sourceLineId y reserveEligible; ambos campos se serializan aunque el valor nativo sea NULL.
- El adaptador normaliza cada componente NULL a cero y calcula lineReserved = reservedQuantityNative - ledgerReservedQuantityNative; sólo suma diferencias positivas cuando reserveEligible=true, agrupadas por sourceLineId.
- Varios despachos parciales no deben duplicar una línea abierta.
- Identidad compuesta acordada: número de orden + índice de línea. La identidad debe ser estable dentro del documento y no debe inventarse a partir de IDs no expuestos por MyCompany.

### 2.5 Recepciones previstas

- Origen: ReceiptResLedger y su línea/recepción relacionada.
- Elegibilidad actual: recepción ready, no done, no cancelada y orden de compra confirmada.
- expectedReservationSigned conserva el signo nativo negativo.
- expectedQuantity es la magnitud positiva calculada como 0 - expectedReservationSigned.
- Se conserva increaseAvailableStock; no se debe asumir que toda recepción incrementa el disponible inmediatamente.
- La identidad compuesta conserva número de recepción + índice de línea y referencia a la línea de orden de compra.

### 2.6 Colecciones vacías y conteos

El consumidor nunca debe convertir una respuesta ausente en lista vacía sin evidencia.

Regla:
1. cada consulta calcula un contador nativo independiente con el mismo filtro que su colección;
2. si la propiedad JSON está ausente y el contador es exactamente cero, el adaptador puede normalizarla a [];
3. si el contador es mayor que cero y la propiedad está ausente, se rechaza;
4. si la lista está presente pero su longitud no coincide con el contador, se rechaza;
5. un NULL, cuerpo vacío, texto plano o JSON con otra forma no equivale a una lista vacía.

Este control evita confundir “no hay filas” con “la API no entregó la colección”.

### 2.7 Adaptador y límites de responsabilidad

- adapt_mycompany_native_export.py sólo lee un documento JSON ya exportado.
- No abre conexiones a PostgreSQL, RMI, HTTP ni al servidor MyCompany.
- Convierte cantidades a milésimas enteras sin redondear.
- Valida cabecera, versión, semánticas, conteos, claves únicas, política de planificación y conciliación antes de producir un snapshot del planificador.
- No inventa demanda, lead time, stock de seguridad, MOQ ni múltiplos.
- No crea ni modifica objetos en MyCompany.

### 2.8 Pruebas de contrato exigidas

- JSON de raíz válido y cabecera exacta.
- Las cuatro colecciones presentes o ausentes sólo bajo la regla de conteos.
- Conteo = longitud de filas.
- Elementos de cada colección son objetos.
- Campos obligatorios, tipos, unidades y precisión.
- IDs compuestos únicos y estables.
- Magnitudes y signos conciliados.
- Despachos parciales consolidados.
- Recepciones elegibles, no elegibles e increaseAvailableStock.
- Inventario físico/disponible/reservado diferenciado.
- Rechazo seguro ante versión desconocida, campos incompatibles o datos no conciliados.
- Sólo lectura comprobada por revisión del módulo y permisos.

## 3. Estados de madurez de un contrato

- **Propuesto:** diseño documentado, aún no implementado.
- **Candidato:** implementado y con pruebas locales/unitarias, pero no aceptado en todos los runtimes o con datos reales.
- **Aceptado en CI:** pruebas de contrato y runtimes requeridos aprobados sobre un SHA identificable.
- **Aceptado con datos reales:** además concilia contra una base de origen real controlada, con evidencia anonimizada.
- **Productivo:** supera instalación, operación, seguridad, backup/restore, monitoreo y procedimientos de recuperación del entorno objetivo.
- **Retirado:** sustituido por otro contrato; se conserva la referencia histórica y la guía de migración.

No usar “terminado” como estado ambiguo.


## 4. Reutilización de módulos incorporados

Antes de proponer una entidad, API o proceso nuevo, consultar la [auditoría de reutilización de la base incorporada](#a-reuse-first). Allí se catalogan los circuitos de MyCompany 6.2, módulos regionales opcionales, APIs existentes y límites conocidos que deben superar pruebas antes de uso productivo. La regla es reutilizar primero el dueño/ledger nativo y añadir una extensión Rubrova sólo para el comportamiento que realmente falta.


<a id="d-domain-relationships"></a>

## Anexo D — Relaciones y propiedad de datos (histórico)

> **Archivo histórico consolidado.** El contenido original se preserva; su estado está subordinado a las secciones vigentes de este manual.

**Alcance inicial:** integración de reposición con MyCompany 6.2.  
**Estado:** extensión integrada en `main`; el smoke macOS ARM64 [45855055565](https://github.com/JavierGrecco/Rubrova/actions/runs/45855055565) ejecutó las sondas y verificó las colecciones de exportación contra fixtures sintéticas. Sigue pendiente la conciliación contra una base MyCompany local con datos comerciales controlados.  
**Regla de lectura:** una expresión de relación usada por el código es evidencia de cómo el módulo navega el modelo; no implica que conozcamos todas las restricciones internas, cardinalidades o claves físicas del ERP.

## 1. Recorrido entre componentes

```text
MyCompany 6.2 / lsFusion 6.2
    |
    | consultas autenticadas @@api (solo lectura)
    v
RubrovaReplenishmentExport
    |-- inventario por ubicación/producto
    |-- compromisos por línea de venta
    |-- recepciones por ledger
    |
    v
JSON nativo versionado
    |
    +--> inspect-mycompany-ui.py
    |       valida HTTP, esquema, conteos y conciliaciones en el smoke
    |
    +--> adapt_mycompany_native_export.py
            valida y normaliza un archivo JSON
                |
                v
        import_mycompany_snapshot.py
                |
                v
        plan_replenishment.py
```

El adaptador Python no consulta directamente la base de datos ni llama a RMI/HTTP de MyCompany. La comunicación con el ERP está aislada en las acciones nativas autenticadas y en el proceso de inspección del smoke.

## 2. Matriz de propiedad

| Concepto | Fuente propietaria actual | Consumidor | Observación |
|---|---|---|---|
| Stock físico | MyCompany `Inventory` | Exportación / planificador | Ledger de movimientos físicos |
| Disponible nativo | MyCompany `Inventory.available` | Exportación / planificador | No recalcularlo sustituyendo la propiedad nativa |
| Reserva neta planificada | MyCompany `Inventory.planned` | Exportación / planificador | Conserva signo y semántica del ERP |
| Línea abierta de venta | MyCompany `Sales.OrderLine` | Exportación / planificador | La cantidad abierta procede de `Sales.toShip` |
| Reserva de despacho | MyCompany `ShipmentResLedger` | Exportación / planificador | Se consolida por línea de venta |
| Recepción prevista | MyCompany `ReceiptResLedger` y entidades relacionadas | Exportación / planificador | Se mantiene el signo del ledger |
| Política de planificación | Fixture/configuración explícita de Rubrova | Adaptador / planificador | No se infiere a partir de stock ni de ventas |
| Snapshot de planificación | Adaptador de Rubrova | Planificador | Es una representación derivada, no reemplaza el origen |

## 3. Relaciones observadas en las expresiones LSF

### 3.1 Inventario por ubicación y producto

La consulta usa el par `(Location, Product)` como ámbito de inventario y consulta las propiedades:

- `Inventory.inQuantity(l, p)`
- `Inventory.outQuantity(l, p)`
- `Inventory.onHand(l, p)`
- `Inventory.available(l, p)`
- `Inventory.reserved(l, p)`
- `Inventory.planned(l, p)`
- `Inventory.expected(l, p)`

**Interpretación adoptada:** la clave de conciliación del inventario exportado es `(productId, locationId)`. Es obligatorio rechazar pares duplicados.

**Distinción de dominio:** `onHand` representa existencia física; `available` es el valor nativo del ERP; `planned` representa reservas netas firmadas que participan en el cálculo de disponible. No son campos intercambiables.

**Conciliación actual del adaptador:** `available = onHand - plannedNetReservation`. Se rechaza cualquier diferencia a la precisión que declara el contrato. Esta regla tiene que mantenerse compatible con la versión fijada de MyCompany y volver a comprobarse ante cambios de versión o de configuración de inventario.

### 3.2 Compromisos de salida

Las relaciones navegadas por el módulo son:

1. `Sales.OrderLine ol` identifica la línea.
2. `Sales.order(ol)` navega a la orden.
3. `Sales.shippedProduct(ol)` obtiene el producto.
4. `Sales.location(Sales.order(ol))` obtiene la ubicación asociada a la orden.
5. `Sales.toShip(ol)` determina la cantidad todavía abierta.
6. `Sales.scheduledDateTime(Sales.order(ol))` determina la fecha prevista.
7. `Inventory.ShipmentResLedger rr` se relaciona con la línea de MyCompany mediante `Sales.orderLine(Inventory.line(rr)) = ol`.
8. La suma de `Inventory.lineReserved(Inventory.line(rr))` se agrupa por la línea `ol`.

Filtro exportado: orden confirmada, cantidad abierta mayor que cero y producto/ubicación navegables.

**Interpretación:** una línea de venta parcialmente despachada se representa una sola vez con la cantidad que falta despachar y la reserva efectiva agregada. No generar un compromiso por cada movimiento parcial del ledger.

**Identidad de intercambio:** `Sales.number(Order) + Sales.index(OrderLine)`. Esta clave compuesta es una identidad de contrato, no una promesa de que sea el identificador primario interno de la base.

### 3.3 Recepciones previstas

Relaciones navegadas:

1. `Inventory.ReceiptResLedger rr` identifica la reserva de recepción.
2. `Inventory.line(rr)` navega a la línea de inventario.
3. `Inventory.receipt(Inventory.line(rr))` navega a la recepción.
4. `Purchase.orderLine(Inventory.line(rr))` obtiene la línea de orden de compra relacionada.
5. `Purchase.order(...)` obtiene la orden de compra.
6. `Inventory.product(Inventory.line(rr))` obtiene el producto.
7. `Inventory.location(Inventory.receipt(...))` obtiene la ubicación asociada.
8. `Inventory.scheduledDateTime(...)` determina la fecha prevista.
9. `Inventory.increaseAvailableStock(Inventory.type(...))` conserva la política del tipo de recepción.

Filtro exportado: recepción lista, no completada, no cancelada y orden de compra confirmada.

**Semántica de cantidad:** `Inventory.reserved(rr)` conserva el signo negativo del ledger; `expectedQuantity` se representa como `0 - reserved`, una magnitud positiva.

**Identidad de intercambio:** número de recepción + índice de línea. Se exporta además la referencia compuesta a la línea de compra para trazabilidad.

## 4. Relaciones que todavía no deben asumirse

- No asumir que el número visible de un documento es una clave primaria global, ni que lo es fuera de la compañía/serie correspondiente.
- No asumir cardinalidad uno-a-uno entre una línea de venta y sus movimientos de despacho: precisamente se agregan varios registros del ledger por línea.
- No asumir que cada reserva negativa del ledger representa una recepción elegible: la política de elegibilidad filtra las recepciones que el planificador puede tratar como entrada confirmada.
- No asumir que todas las recepciones incrementan el disponible de inmediato: conservar `increaseAvailableStock`.
- No asumir que una ubicación con cero movimientos debe aparecer en el listado actual: el filtro de inventario selecciona pares con cantidades o reservas relevantes.
- No inferir moneda, unidad de medida, conversión de unidades o zona horaria a partir de nombres o valores; deben ser campos explícitos del contrato.
- No tratar identificadores compuestos del contrato como claves de escritura hacia MyCompany.

## 5. Pendientes para confirmar con base real

1. Obtener una exportación autenticada desde una base MyCompany local controlada.
2. Comparar `inventoryCount` y longitudes de listas con una consulta de referencia dentro del ERP.
3. Confirmar conteos y cardinalidades de líneas parcialmente despachadas y recepciones parciales.
4. Verificar ubicaciones, productos inactivos, productos sin movimiento y registros sin referencia comercial.
5. Comprobar fechas con configuración regional/zona horaria y cambios de horario.
6. Verificar la unicidad práctica de las identidades compuestas en las series y compañías que soporte la instalación objetivo.
7. Registrar cualquier diferencia entre fixture, código y datos reales como decisión o iteración nueva.

## 6. Regla para ampliar este mapa

Cada módulo nuevo debe añadir:

- dueño de cada dato;
- entidad/propiedad de origen;
- relaciones usadas y sentido de navegación;
- cardinalidad observada o desconocida;
- clave técnica y clave de intercambio (si son distintas);
- invariantes y filtros;
- consumidores;
- nivel de evidencia;
- comportamiento ante ausencia, duplicado, borrado lógico y cambio de versión.

La falta de conocimiento se registra como desconocida; nunca se completa inventando una relación.


<a id="e-decisions"></a>

## Anexo E — Decisiones de arquitectura (histórico)

> **Archivo histórico consolidado.** El contenido original se preserva; su estado está subordinado a las secciones vigentes de este manual.

Este registro conserva el contexto y el motivo de las decisiones. Es acumulativo: una decisión posterior puede reemplazar a otra, pero no debe borrar la historia anterior.

Estados permitidos: **Propuesta**, **Aceptada**, **Reemplazada**, **Rechazada**. Una decisión aceptada en CI no implica por sí misma aceptación productiva.

## ADR-0001 — Respetar la versión de lenguaje fijada por la plataforma

- **Estado:** Aceptada.
- **Ámbito:** módulos lsFusion de Rubrova.
- **Contexto:** el runtime del proyecto está fijado a MyCompany 6.2 / lsFusion 6.2. La documentación de la plataforma cambia entre versiones; una forma válida en 7.x no necesariamente pertenece a la gramática 6.2.
- **Evidencia:** el run [45730502272](https://github.com/JavierGrecco/Rubrova/actions/runs/45730502272), commit `b189e2c7d526d5b9eebcf39590d845016ed8f742`, mostró al inicializar el servidor Linux y macOS: `RubrovaReplenishmentExport:11:12 mismatched input 'JSON' expecting ';'` al usar `RETURN JSON FROM`. El parser v6 define `RETURN` como una instrucción sin expresión. Los endpoints de CI existentes usan `EXPORT JSON FROM`.
- **Decisión:** todo módulo se escribe y revisa contra la documentación de la versión bloqueada en `platform/mycompany-6.2.lock.json`. Una actualización de plataforma requiere una prueba explícita de sintaxis y comportamiento; no copiar fragmentos de la documentación latest sin adaptación.
- **Consecuencia:** los cuatro endpoints de reposición vuelven a `EXPORT JSON FROM`. La regresión estática fija el contrato v6.
- **Referencias:** [lsFusion 6.x Access from an external system](https://docs.lsfusion.org/v6/Access_from_an_external_system/), [RETURN operator](https://docs.lsfusion.org/v6/RETURN_operator/), [EXPORT operator](https://docs.lsfusion.org/v6/EXPORT_operator/).
- **Límite:** queda pendiente validar en runtime el cuerpo HTTP y la regla de colecciones vacías bajo este patrón v6.

## ADR-0002 — No inferir una colección vacía por la ausencia de una propiedad JSON

- **Estado:** Aceptada como regla del adaptador; pendiente de aceptación nativa.
- **Ámbito:** exportaciones jerárquicas de MyCompany hacia Rubrova.
- **Contexto:** las pruebas nativas previas respondieron HTTP 200 y JSON parseable, pero el inspector no encontró `outgoingCommitments` como lista. El access log registró cuerpos de 12 bytes para sondas de compromisos en Linux y macOS. La prueba fallaba después del transporte.
- **Decisión:** las tres colecciones deben ir acompañadas de conteos independientes calculados con los mismos filtros. Sólo se normaliza una colección ausente a `[]` cuando el contador nativo vale cero; si el contador es positivo, falta la propiedad o la longitud no coincide, se rechaza.
- **Consecuencia:** se añaden `inventoryCount`, `outgoingCommitmentsCount` y `receiptsCount`; el adaptador y el inspector verifican ambos valores.
- **Riesgo pendiente:** falta confirmar que el conteo y el `JSON FROM` de lsFusion 6.2 recorren exactamente el mismo conjunto de filas con datos reales.

## ADR-0003 — La compilación no sustituye la carga del modelo en runtime

- **Estado:** Aceptada.
- **Ámbito:** CI de MyCompany/lsFusion y pruebas de módulos.
- **Contexto:** el build de artefactos del run [45730502272](https://github.com/JavierGrecco/Rubrova/actions/runs/45730502272) terminó correctamente, pero ambos servidores nativos fallaron al cargar el módulo por sintaxis inválida.
- **Decisión:** la aceptación requiere ejecutar el servidor recién construido, esperar la carga de módulos y ejecutar una acción autenticada de contrato. Los tests estáticos y la compilación son gates previos, no evidencia final de runtime.
- **Consecuencia:** el smoke nativo es obligatorio para afirmar que un módulo lsFusion puede ejecutarse. Un job marcado `continue-on-error` queda clasificado como diagnóstico y no como aceptación.

## ADR-0004 — Usar una clave compuesta de negocio para serializar líneas de venta

- **Estado:** Aceptada para el contrato de exportación; su estabilidad con distintas series/compañías requiere prueba de instalación real.
- **Ámbito:** identidad de compromisos de salida en la exportación nativa.
- **Contexto:** el agregado de negocio que se consolida es `Sales.OrderLine`, pero la capa de exportación no debe asumir que toda clase tenga un `id()` utilizable. La lógica actual serializa cada línea con el número comercial de la orden y el índice de la línea.
- **Decisión:** dentro de MyCompany se agrupa y suma por el objeto `Sales.OrderLine`; hacia JSON se expone `sourceLineId = Sales.number(Order) + Sales.index(OrderLine)`. Esta es una clave de intercambio, no una sustitución del agregado interno ni una promesa de clave primaria universal.
- **Consecuencia:** el adaptador rechaza claves compuestas duplicadas; la documentación de proyección debe describir la misma identidad. La versión de `main` consultada todavía contiene una redacción anterior que menciona `Sales.OrderLine.id`; esa diferencia se debe reconciliar al actualizar la rama contra `main`, sin reintroducir un ID que el contrato actual no usa.
- **Evidencia:** `RubrovaReplenishmentExport.lsf`, `scripts/replenishment/adapt_mycompany_native_export.py`, `docs/PROJECTED_STOCK_AND_REPLENISHMENT.md` de esta rama. Las pruebas estáticas prohíben el uso de `Sales.id(...)` y `Purchase.id(...)`.
- **Pendiente:** verificar unicidad de número de orden + índice dentro de las series, compañías y particiones del MyCompany real que se soporten. Si el ámbito de unicidad necesita compañía/serie, ampliar el contrato con una versión explícita.


## ADR-0005 — Prevalidación local común y CI escalonada

- **Estado:** Aceptada como estrategia de trabajo; pendiente de la primera ejecución del nuevo workflow.
- **Ámbito:** validación de plataforma, reposición y runtime local.
- **Contexto:** se observaron ejecuciones CI de más de 30 minutos. En [45637101959](https://github.com/JavierGrecco/Rubrova/actions/runs/45637101959), el build tomó 401 segundos, el smoke macOS 417 segundos y el diagnóstico Docker/Linux 1.005 segundos. El diagnóstico Docker es no bloqueante y no es el runtime de desarrollo prioritario.
- **Decisión:** mantener una sola rutina `scripts/platform/local-preflight.sh` con capas `--platform` y `--replenishment`, invocada tanto por el desarrollador como por los workflows. Mantener en cada PR la compilación desde fuentes propias y el smoke nativo macOS ARM64. Pasar Linux nativo y Docker/Linux a `workflow_dispatch`; siguen disponibles para investigar compatibilidad, pero no frenan cada cambio. Cancelar workflows anteriores cuando llega un nuevo commit al mismo PR.
- **Consecuencia:** el ciclo normal evita Docker/Linux, pero sigue exigiendo build completo y prueba autenticada en Apple Silicon. Se elimina la divergencia entre los comandos locales y los rápidos de CI.
- **Límite:** preflight verde no prueba parser/carga de lsFusion, consulta SQL generada, autenticación HTTP, persistencia ni flujo POS. No habilita merge por sí solo ni equivale a aceptación productiva.
- **Reversión:** volver a activar los jobs Linux/Docker en cada PR si una regresión demuestra que el runtime o artefacto que cubren no puede detectarse con el build, el smoke macOS y los tests rápidos.

## ADR-0008 — Serializar la inicialización RMI por usuario

- **Estado:** Aceptada.
- **Ámbito:** runtime lsFusion 6.2, conexiones remotas del cliente web y cualquier cliente que cree varias conexiones para el mismo usuario.
- **Hecho observado:** el smoke [45741635022](https://github.com/JavierGrecco/Rubrova/actions/runs/45741635022) registró dos transacciones PostgreSQL que intentaron actualizar simultáneamente `Authentication_customUser.clientLanguage_CustomUser` para el usuario `admin` (`key0=786`). PostgreSQL informó `could not serialize access due to concurrent update`. El servidor sí llegó a iniciar y el usuario se autenticó; el smoke terminó fallando por otra aserción (`effectiveReserved=0`), por lo que estos conflictos eran un problema real adicional y no la causa directa de aquel exit code.
- **Causa:** cada nueva conexión RMI ejecuta `RemoteConnection.initConnectionContext()` y `saveUserContext()`, que persiste `clientLanguage`, `clientCountry`, zona horaria y formatos en la misma fila `CustomUser`. El cliente web puede abrir el navegador de navegación y conexiones de formularios casi simultáneamente. En PostgreSQL con transacciones serializables, dos sesiones del mismo usuario pueden competir al inicializar `clientLanguage`.
- **Decisión:** agrupar 64 bloqueos ligeros por hash de login. `initConnectionContext()` valida/obtiene el login del token y adquiere su bloqueo antes de abrir `ExecSession`; así la segunda conexión del mismo usuario toma su snapshot transaccional después de que la primera haya terminado. Usuarios distintos continúan inicializando en paralelo salvo colisión de stripe.
- **Alternativas descartadas:** ignorar el log; rebajar el aislamiento de PostgreSQL; quitar la persistencia de idioma; o presembrar `clientLanguage` sólo en el usuario de CI. Ninguna corrige el problema general sin cambiar semántica o esconder el conflicto.
- **Consecuencia:** las escrituras de contexto de un mismo usuario se ordenan al crear conexiones, sin serializar peticiones normales ni conexiones de otros usuarios.
- **Regresión:** la prueba estática exige adquirir el bloqueo antes de `getExecSession()`. El smoke nativo busca el `SQLConflictException` específico en los logs del runtime y falla si reaparece.
- **Límite:** la protección cubre inicialización de `RemoteConnection` dentro de un mismo proceso de servidor. No reemplaza la gestión de conflictos de negocio ni resuelve escrituras concurrentes ajenas al contexto del usuario.

## ADR-0009 — Extender contratos abstractos y preservar los ledgers nativos

- **Estado:** Aceptada como regla de diseño para extensiones LSF; las implementaciones deben validar sus escenarios de runtime.
- **Ámbito:** módulos Rubrova integrados en MyCompany 6.2.
- **Contexto:** la investigación de CreditNote, CreditNoteContract, CreditNoteReceipt e InvoiceShipment confirmó que MyCompany expone puntos explícitos como fill ABSTRACT LIST (...), mientras que acciones como CreditNote.create(Bill, Invoice) son concretas. Extender una acción concreta con ACTION+ no es el contrato disponible. Los flujos POS ya conectan factura, pago, despacho/recepción y ledgers.
- **Decisión:** antes de implementar un caso de uso se localiza el dueño del dato, se reconstruye el flujo y se prefiere un punto abstracto declarado. Las extensiones agregan sólo reglas/datos Rubrova. Los hechos financieros y físicos continúan en los objetos y ledgers nativos; no se crean balances paralelos.
- **Reglas derivadas:** (1) una propiedad abstracta se extiende con la sintaxis de propiedad `+=`; una acción abstracta se extiende con el operador de acción `+` (ACTION+); no intercambiar ambos operadores; (2) una acción concreta no se transforma en hook por pertenecer a un módulo requerido; (3) UI invoca el caso de uso, pero constraints y reglas transaccionales viven en el modelo/acción; (4) HTTP se reserva para fronteras externas, no módulos de la misma instancia.
- **Consecuencia:** cada cambio registra firma del hook, punto de llamada, selección/multiplicidad, momento transaccional, entidades tocadas y ledger resultante. Se añaden pruebas estáticas y runtime por caso de uso.
- **Evidencia:** guía [Anexo B](#b-integration); fuentes 6.2 CreditNote.lsf, InvoiceShipment.lsf, ShipmentInv.lsf, ReceiptInv.lsf, Payment.lsf; PR #13, commit correctivo 26a60fd1f88fd2b355b8a72baafbd9688ed5ff53.
- **Límites:** el mapa cubre en profundidad POS, devoluciones, pagos, caja e inventario; no afirma que Compras, mayorista, ARCA, fabricación o seguridad estén completamente inventariados.


## ADR-0010 — Separar pedido, movimiento físico, factura y liquidación

- **Estado:** Aceptada como regla de modelado; los módulos que la implementan se deben validar con pruebas de escenarios parciales.
- **Ámbito:** compras, ventas mayoristas, POS, stock, cuentas por cobrar/pagar e informes.
- **Contexto:** las fuentes MyCompany 6.2 muestran flujos desacoplados por documentos relacionados: Purchase.Order puede originar Receipt y Bill; Sales.Order puede originar Shipment e Invoice; los pagos se registran y concilian en el modelo común Debt/Payment. Las cantidades se enlazan por líneas originales a través de entregas parciales.
- **Decisión:** Rubrova debe tratar cuatro etapas diferentes: (1) pedido/compromiso comercial; (2) recepción o despacho físico; (3) factura/nota de crédito y deuda; (4) cobro/reintegro/pago y liquidación. El estado de una etapa no implica que las otras hayan ocurrido. Las políticas ordered/delivered se seleccionan explícitamente por tipo de documento.
- **Consecuencias:** los límites y reportes concilian cantidades ordenadas, recibidas/despachadas, facturadas y dinero pagado en dimensiones independientes. El stock físico procede del ledger de inventario; las reservas proceden del ledger de reservas; las deudas y pagos proceden del modelo financiero. Los reportes de ventas usan SalesLedger y preservan el origen del dato.
- **Advertencias:** el campo de línea PurchaseOrderBill.paid representa cantidad asociada a Bills done, no un valor monetario. El enlace SalesOrderPurchase une líneas de órdenes, pero por sí mismo no prueba compra automática ni reserva de inventario.
- **Evidencia:** guía [Anexo B](#b-integration), secciones 6.7–6.11; fuentes PurchaseOrderReceipt, ReceiptRes, ReceiptInv, PurchaseOrderBill, PurchaseOrderBillReceipt, BillDebt, BillPayment, SalesOrderShipment, ShipmentRes, SalesOrderInvoiceShipment, SalesOrderPurchase y SalesLedger.


## ADR-0011 — No considerar operativa una integración de terminales por tener el modelo de datos

- **Estado:** Aceptada.
- **Ámbito:** terminales POS, cobros electrónicos, reintegros y liquidaciones.
- **Contexto:** RubrovaPaymentTerminals declara clases y formularios para cuentas, terminales, asignaciones, PaymentTerminalIntent, PaymentTerminalAttempt, PaymentProviderEvent, PaymentRefund y PaymentSettlement. Sin embargo, el módulo inspeccionado no implementa un comando de cobro real, HTTP POST al proveedor, receptor de webhooks ni protocolo de bridge local. El runtime install doc ya etiqueta el módulo como configuración/trazabilidad, no como cobro real. RubrovaIntegrationResilience sólo implementa rubrovaHttpGet, clasificación y registro de incidencias; no realiza reintentos automáticos.
- **Decisión:** el estado de capacidad es modelo preparado / no operativo hasta que exista adaptador de terminal/proveedor, protocolo local, idempotencia durable, confirmación de proveedor, reconciliación y prueba hardware end-to-end. Un intento/intención no es un cobro contable; sólo IncomingPayment representa el cobro en el ledger nativo después de confirmación. Un timeout posterior al envío queda desconocido y requiere conciliación.
- **Consecuencia:** los métodos de pago con terminal no deben mostrarse como integrados ni usarse en operación real hasta cumplir la matriz de pruebas; las ventas locales en efectivo no deben depender de la terminal. Se separan bruto, comisiones, impuestos y neto de liquidación.
- **Evidencia:** extensions/lsfusion/RubrovaPaymentTerminals.lsf; extensions/lsfusion/RubrovaIntegrationResilience.lsf; docs/MYCOMPANY_RUNTIME_INSTALL.md; búsqueda de acciones EXTERNAL HTTP POST en el snapshot actual sin resultados.


## ADR-0012 — Reutilizar APIs y procesos nativos antes de crear contratos paralelos

- **Estado:** Aceptada.
- **Ámbito:** integración de e-commerce, marketplaces, apps y servicios externos.
- **Contexto:** MyCompany 6.2 ya incluye ItemAPI, CategoryAPI, ItemAttributeAPI, SalesPricelistAPI, InvLedgerAPI, SalesOrderAPI y TaskAPI en los árboles de dominios principales. No todas tienen semánticas suficientes para sincronización bidireccional o reintentos.
- **Decisión:** los consumidores parten de la API o acción nativa. Se añade wrapper/adapter sólo para versionar esquema, completar validaciones, idempotencia, paginación, correlación o proyecciones que falten. No habilitar @@noauth ni evaluación arbitraria para integraciones ordinarias.
- **Consecuencia:** SalesOrderAPI.newOrders es alta por número, no upsert: ignora órdenes cuyo número ya existe; deleteOrders sólo elimina drafts. InvLedgerAPI.getInventory devuelve onHand, no available. Cada contrato debe probar duplicados, conflicto de contenido, estado y respuesta perdida.
- **Evidencia:** [Anexo A](#a-reuse-first), sección 4; fuentes ItemAPI.lsf, CategoryAPI.lsf, ItemAttributeAPI.lsf, SalesPricelistAPI.lsf, InvLedgerAPI.lsf, SalesOrderAPI.lsf y TaskAPI.lsf.


## ADR-0013 — Mantener el costo planificado separado del costo real de inventario

- **Estado:** Aceptada como regla de analítica; valoración FIFO histórica pendiente de regresión.
- **Ámbito:** compras, inventario, devoluciones, fabricación y rentabilidad.
- **Contexto:** MyCompany implementa ItemCost (planificado por fecha) y CostLedger (FIFO/AVCO/standardPrice), enlaza costos de Receipt/Shipment/Adjustment/Manufacturing con movimientos y extiende SalesLedger con costo real de ShipmentLine y ReceiptLine.
- **Decisión:** no calcular margen sólo desde ItemCost cuando existe costo real de movimiento. Conservar fuente, método, fecha, ubicación y documento de origen; reportar desde SalesLedger y ledgers nativos.
- **Riesgo:** CostLedger.lsf tiene comentados filtros temporales dateTime(inCost) <= dateTime(outCost) en dos asignaciones FIFO. No se concluye bug sin reproducir; bloquear afirmaciones sobre FIFO retroactivo hasta cubrir salidas anteriores a entradas y recálculo.
- **Evidencia:** [Anexo A](#a-reuse-first), sección 3.6; ItemCost, CostLedger, ReceiptCost, ShipmentCost, SalesLedgerInvoiceShipment y SalesLedgerBillReceipt.


## ADR-0014 — Reutilizar stocktake nativo y separar arqueo de efectivo

- **Estado:** Aceptada.
- **Ámbito:** stock, caja y auditoría física.
- **Contexto:** MyCompany tiene Adjustment/AdjustmentList, estados de conteo, cantidad teórica, cantidad real, hojas y barcode; la validación genera InvAdjustment en el ledger. Session/POS registra pagos, depósitos y retiros, pero no se encontró conteo físico de billetes/monedas en el modelo POS central inspeccionado.
- **Decisión:** stocktake Rubrova extenderá Adjustment para conteo ciego/reconteo/autorización. El arqueo físico de efectivo será una capacidad separada ligada a Session/Pos que compare saldo esperado y contado con motivo, operador y autorización; nunca sobrescribe Payment.balance.
- **Evidencia:** [Anexo A](#a-reuse-first), sección 3.4; Adjustment.lsf, AdjustmentInProgress.lsf, AdjustmentDone.lsf, AdjustmentList.lsf, Session.lsf y PosDashboardCash.lsf.


## ADR-0015 — Complementar backup nativo con paquete verificado y recuperación probada

- **Estado:** Aceptada; riesgo en restore selectivo upstream pendiente de regresión.
- **Ámbito:** operación local y recuperación.
- **Contexto:** lsFusion trae backup completo/parcial, retención, scheduler y restauración selectiva; Rubrova tiene paquete PostgreSQL con manifiesto/SHA-256 y restauración a base nueva.
- **Decisión:** mantener ambos como complementarios hasta demostrar equivalencia: nativo aporta selección lógica; Rubrova aporta paquete, integridad y recuperación completa. Toda restauración crítica debe validar resultado y limpiar temporales ante error.
- **Hallazgo:** PostgreDataAdapter.customRestoreDB devuelve el nombre de la DB temporal desde el catch de IOException de pg_restore y no hace dropDB en ese catch. Debe probarse el fallo y evitar tratar el retorno no nulo como éxito.
- **Evidencia:** [Anexo A](#a-reuse-first), sección 5.3; Backup.lsf; BackupAction.java; PostgreDataAdapter.java; native-postgres-backup.py.


## ADR-0016 — Activar integraciones regionales sólo con adaptación local y seguridad

- **Estado:** Aceptada.
- **Ámbito:** ARCA, terminales, WhatsApp, e-commerce, WMS y telecomunicaciones.
- **Contexto:** el snapshot incluye raíces optativas RU/PL/BG con ATOL, Wazzup, EnterpriseData, KSeF, WMS, CRPT y telefonía; MyCompany.lsf no las requiere y el árbol no incluye raíz Argentina/ARCA.
- **Decisión:** no añadir raíces regionales al topModule argentino indiscriminadamente. Reutilizar patrones sólo después de definir contrato legal/proveedor local, autenticación, secreto, idempotencia, replay, timeout y reconciliación.
- **Riesgo concreto:** WazzupWebhook usa @@noauth y registra el body completo; el handler revisado no evidencia verificación de firma. No copiar esa política a endpoints Rubrova.
- **Evidencia:** [Anexo A](#a-reuse-first), secciones 2.2 y 6; MyCompanyRu.lsf, MyCompanyPl.lsf, CashRegisterAtol.lsf y WazzupWebhook.lsf.


## ADR-0017 — Transportar el resultado de un APPLY rechazado sin perderlo al cerrar la sesión

- **Estado:** Aceptada para fixtures, APIs y diagnósticos transaccionales.
- **Ámbito:** pruebas de constraints, rechazo funcional y persistencia de evidencias.
- **Contexto:** en run 45872444450, MyCompany rechazó la sobredevolución de 0,7 unidades sobre un remanente de 0,6, pero la fixture escribió el indicador durable dentro de la misma NEWSESSION cuyo APPLY fue cancelado. Al cerrarse esa sesión, la marca no llegó al API; la respuesta contenía overReturnRejected = NULL aunque el servidor había registrado el mensaje de constraint.
- **Decisión:** usar DATA LOCAL NESTED para transportar la marca de cancelación hacia la sesión padre. Fuera de la sesión fallida, persistir una evidencia durable mediante un APPLY independiente y exitoso cuando el contrato de prueba requiera observarla después del reinicio.
- **Consecuencia:** una prueba nunca debe sustituir una constraint real por una asignación de bandera optimista ni escribir la evidencia en la transacción que se espera cancelar.
- **Evidencia:** fuente v6 Session management/APPLY/NEWSESSION; [Anexo B](#b-integration), sección 4.2; PR #13.


<a id="f-iterations"></a>

## Anexo F — Investigaciones y pruebas cronológicas (histórico)

> **Archivo histórico consolidado.** El contenido original se preserva; su estado está subordinado a las secciones vigentes de este manual.

Registro cronológico de hechos y resultados. No reemplaza a los commits ni a los logs originales: los enlaza y conserva la explicación necesaria para no repetir diagnósticos.

## 2026-11-25 — REP-001 — Primeras sondas nativas de reposición

- **Pull request:** [#8](https://github.com/JavierGrecco/Rubrova/pull/8).
- **Run:** [45727626334](https://github.com/JavierGrecco/Rubrova/actions/runs/45727626334).
- **Resultado:** en Linux x86_64 y macOS ARM64 arrancaron PostgreSQL, el servidor lsFusion y Tomcat; el login y la navegación funcionaron.
- **Hecho observado:** las sondas de inventario, compromisos y recepciones devolvieron HTTP 200 y JSON parseable. El inspector rechazó `outgoingCommitments` porque no era una lista. El access log mostró respuestas de 12 bytes para la sonda de compromisos.
- **Interpretación:** el transporte y la autenticación no eran suficientes para demostrar el contrato. La estructura del JSON no contenía la colección esperada.
- **Decisión/cambio:** añadir conteos nativos independientes a las colecciones y comprobar raíz, tipo, filas y conteo. El consumidor sólo interpreta ausencia como lista vacía si el conteo confirma cero.
- **Estado:** regla incorporada al módulo, adaptador, inspector y fixtures; aceptación nativa pendiente.

## 2026-11-25 — REP-002 — Incompatibilidad de sintaxis entre lsFusion 6.2 y 7.x

- **Pull request:** [#8](https://github.com/JavierGrecco/Rubrova/pull/8).
- **Run:** [45730502272](https://github.com/JavierGrecco/Rubrova/actions/runs/45730502272).
- **Commit probado:** `b189e2c7d526d5b9eebcf39590d845016ed8f742`.
- **Hecho observado:** build de lsFusion/MyCompany y publicación de artefactos completaron. En el arranque nativo Linux y macOS, el parser reportó `RubrovaReplenishmentExport:11:12 mismatched input 'JSON' expecting ';'` en `RETURN JSON FROM`, seguido por errores en cascada en las columnas del mismo bloque. El contenedor Docker presentó la misma causa de inicio; no fue un problema exclusivo de arquitectura ARM.
- **Interpretación confirmada por fuente:** el proyecto está fijado a lsFusion 6.2. Su documentación define `RETURN` sin expresión y documenta los resultados de API v6 mediante propiedades de resultado. El patrón de endpoints existentes de Rubrova utiliza `EXPORT JSON FROM`. La forma `RETURN JSON FROM` consultada pertenece a documentación 7.x.
- **Corrección aplicada:** reemplazar `RETURN JSON FROM` por `EXPORT JSON FROM` en los cuatro endpoints y cambiar la prueba estática para impedir que se vuelva a introducir sintaxis 7.x en módulos 6.2.
- **Advertencia metodológica:** la recomendación anterior de reemplazar `EXPORT` por `RETURN JSON FROM` fue incorrecta para la versión fijada. Se conserva aquí para evitar repetirla.
- **Resultado esperado:** el servidor debe poder parsear y cargar el módulo; después se debe validar el cuerpo HTTP y la estructura de las tres colecciones.
- **Estado al actualizar este registro:** corrección subida a la rama del PR; aún no hay un run de aceptación sobre el nuevo SHA.

## 2026-11-25 — REP-003 — Fijación de sintaxis y protección del contrato

- **Cambios:**
  - `extensions/lsfusion/RubrovaReplenishmentExport.lsf`: volver al patrón `EXPORT JSON FROM`.
  - `scripts/platform/validate-mycompany-extension.test.mjs`: exigir ese patrón para las cuatro acciones API y rechazar `RETURN JSON FROM`.
  - Se conservan los conteos independientes y la política de colecciones ausentes.
- **Commits:** `e8e20e8c28e1e1f2479d07604668030603598c1f` y `c99c9941836571a7465066eefda31179dd6a26c5`.
- **Validación:** pendiente de la ejecución de CI sobre el SHA resultante.

## Plantilla de nuevo registro

Copiar el formato de [RECORD_TEMPLATE.md](#g-record-template). Registrar también las hipótesis descartadas y las limitaciones que siguen abiertas.

## 2026-11-25 — REP-004 — Regresión del matcher estático y verificación de endpoints

- **Workflow afectado:** [45732148752](https://github.com/JavierGrecco/Rubrova/actions/runs/45732148752).
- **Hecho observado:** el job de validación estática falló antes de compilar; `assert.equal(replenishmentApiActions.length, 4)` recibió cero acciones.
- **Causa raíz:** la expresión regular del test se escribió con escapes duplicados. El archivo fuente tenía cuatro acciones; el matcher no las reconocía por un defecto del test.
- **Corrección:** se fijó el patrón de captura y se comprobó contra el contenido real de `RubrovaReplenishmentExport.lsf`: cuatro acciones detectadas, las cuatro empiezan con `EXPORT JSON FROM` y ninguna con `RETURN JSON FROM`.
- **Commit correctivo:** `073a22915b34baf0816a456d2b815bb355726be8`.
- **Estado:** el matcher quedó corregido y verificado contra los archivos recuperados del branch; todavía falta una ejecución de CI que confirme el test en GitHub Actions.

## 2026-11-26 — REP-005 — Verificación de la regresión, mapa de relaciones y divergencia con main

- **Cambios documentales:** se añadió [DOMAIN_RELATIONSHIPS.md](#d-domain-relationships), con el recorrido entre módulos, matriz de propiedad, relaciones navegadas de inventario, venta, ledger de despachos y recepciones; también se añadió ADR-0004 para la identidad compuesta de líneas de venta.
- **Hecho observado:** la rama feature define `sourceLineId` como número comercial de orden + índice de línea, mientras que la versión actual de `main` todavía tiene una descripción antigua basada en `Sales.OrderLine.id`. La extracción de esta rama agrupa por el objeto `Sales.OrderLine` y serializa una clave compuesta; el contrato debe conservar esa distinción.
- **Verificación estática local del contenido recuperado:** cuatro acciones API detectadas; todas utilizan `EXPORT JSON FROM`; ninguna utiliza `RETURN JSON FROM`; los tres contadores aparecen en la exportación y en su sonda; adaptador e inspector validan conteo y longitud; fixture JSON válido; están presentes las tres pruebas nuevas de colecciones vacías/conteos.
- **Límite de esa verificación:** es una comprobación del contenido del branch; no sustituye Node, Python, el parser de lsFusion ni el runtime real de CI.
- **Estado de CI:** el último workflow de plataforma visible sigue siendo [45732148752](https://github.com/JavierGrecco/Rubrova/actions/runs/45732148752), que falló por un matcher estático defectuoso antes de compilar. El matcher se simplificó luego a verificaciones inequívocas, pero todavía no hay una ejecución registrada sobre el SHA actual.
- **Divergencia de ramas:** el PR #8 continúa apuntando al SHA base anterior `bab975fd...`; `main` avanzó 21 commits documentales y GitHub informa `mergeable_state=dirty`. Antes de fusionar hay que incorporar los cambios de `main` y reconciliar, como mínimo, README, Calidad y pruebas, soporte macOS, instalación MyCompany y el documento de stock proyectado; no se debe resolver sobrescribiendo documentación sin revisión.
- **Criterio de cierre:** validar el test estático en CI; compilar y cargar lógica en Linux/macOS; verificar la respuesta autenticada y las colecciones; después sincronizar con `main` y volver a ejecutar los gates del SHA final.


## 2026-11-25 — REP-006 — Prevalidación compartida y reducción del ciclo CI

- **Hechos de duración:** en [45637101959](https://github.com/JavierGrecco/Rubrova/actions/runs/45637101959) el workflow tardó 31m32s: el build del fork duró 401s, el diagnóstico Docker/Linux 1.005s y el smoke nativo macOS 417s. En [45723325906](https://github.com/JavierGrecco/Rubrova/actions/runs/45723325906), el build duró 363s, Docker/Linux 226s y el smoke macOS 294s.
- **Diagnóstico:** Docker/Linux era un job no bloqueante y no era el entorno local prioritario; su coste puede superar el de todos los tests rápidos juntos. No aporta evidencia superior a la ruta nativa cuando la aceptación prioritaria es macOS ARM64.
- **Cambio:** se añadió `scripts/platform/local-preflight.sh` con modos `--platform`, `--replenishment` y `--all`. Los workflows llaman a las mismas rutinas para evitar que la validación local difiera de CI.
- **Cambio CI:** el build completo y el smoke nativo macOS ARM64 permanecen automáticos. Los jobs Linux nativo y Docker/Linux quedan bajo ejecución manual. Se añade concurrencia a nivel workflow para cancelar una corrida antigua al llegar un commit nuevo al mismo PR.
- **Integración de ramas:** se creó `integration/replenishment-mainline-preflight` desde `main` (base `699eb8343706acd9631ca83150eb54ba8fba71e3`) para reconstruir un PR corto y evitar arrastrar los 118 commits divergentes del PR #8.
- **Límite de validación:** esta entrada registra la decisión y la implementación del preflight/workflows; hasta que el nuevo PR ejecute Actions, no se marca la nueva capa como aprobada. El script rápido tampoco carga lsFusion ni consulta una base MyCompany.
- **Próximo criterio de cierre:** nueva ejecución de CI para el commit integrado; build + smoke macOS ARM64 + respuesta JSON válida de las cuatro acciones y conteos conciliados; después probar el runtime en el MacBook local.


## 2026-11-26 — REP-007 — Primera ejecución del preflight unificado

- **PR:** [#10](https://github.com/JavierGrecco/Rubrova/pull/10).
- **Run:** [45735337191](https://github.com/JavierGrecco/Rubrova/actions/runs/45735337191), SHA `5ac3c75f`.
- **Hecho observado:** el workflow ejecutó el nuevo preflight. En la suite Node pasaron 28 de 29 pruebas; falló una aserción de concurrencia en `validate-mycompany-extension.test.mjs`, que esperaba cuatro apariciones globales de `cancel-in-progress: true`.
- **Causa:** el nuevo `concurrency` a nivel workflow añadió una quinta regla global, mientras que los cuatro controles por job siguen siendo correctos. La aserción existente contaba ambos niveles como si fueran una sola política.
- **Corrección:** distinguir en el test la regla global por PR de las cuatro reglas por job; añadir una regresión que verifica que Linux/Docker son manuales y que el smoke macOS ARM64 permanece automático; comprobar que ambos workflows invocan el mismo preflight local.
- **Alcance del fallo:** no llegó a la compilación Maven ni al smoke de runtime porque el job `validate` es una dependencia previa. Windows pasó y el workflow del planificador terminó en verde.
- **Estado:** corrección subida al branch; la segunda ejecución sobre el nuevo SHA debe confirmar el arreglo.


## 2026-11-26 — REP-008 — Preflight unificado aprobado en la nueva rama principal

- **PR:** [#10](https://github.com/JavierGrecco/Rubrova/pull/10), SHA probado `9b9083c35570675a1bb7055fd86d235bf9ab4fde`.
- **Preflight de plataforma:** [run 45735930978](https://github.com/JavierGrecco/Rubrova/actions/runs/45735930978), job `Prevalidación local compartida`: aprobado.
- **Resultados:** 30/30 tests Node de la extensión; 34/34 tests Node de evaluación; 10 tests de configuración Python, 5 de URL/runtime nativo y 18 de supervisor nativo; pruebas de listener y despliegue aprobadas. La validación sintáctica de Windows también pasó.
- **Preflight de reposición:** [run 45735930945](https://github.com/JavierGrecco/Rubrova/actions/runs/45735930945): aprobado, usando `local-preflight.sh --replenishment`.
- **Corrección de iteración:** las ejecuciones iniciales del PR #10 descubrieron (a) una aserción que mezclaba concurrencia global y por job, y (b) que el workflow de reposición conservaba sus pasos anteriores. Ambos casos se corrigieron y se añadieron pruebas estáticas para que no vuelva a producirse la divergencia.
- **Concurrencia:** al llegar el SHA corregido, la corrida anterior fue cancelada; no se debe tomar como fallo funcional de código.
- **Estado:** primera capa de validación rápida aprobada en GitHub. La compilación completa del fork continúa; el smoke macOS ARM64 y la API nativa siguen pendientes.

## 2026-11-26 — REP-011 — Conflicto de concurrencia al persistir el idioma del usuario

- **PR:** #10.
- **Evidencia:** [run 45741635022](https://github.com/JavierGrecco/Rubrova/actions/runs/45741635022), log PostgreSQL y `server-console.log`.
- **Síntoma:** dos transacciones del usuario admin (`CustomUser.key0=786`) intentaron actualizar `Authentication_clientLanguage_CustomUser` con `en` al mismo tiempo. PostgreSQL devolvió `could not serialize access due to concurrent update`; el log de lsFusion registró `SQLConflictException: UPDATE_CONFLICT` para el mismo `UPDATE Authentication_customUser`.
- **Alcance:** el servidor terminó su inicio y la UI alcanzó `UI_LOGIN_STATUS=authenticated:admin`; por tanto, el conflicto no fue la causa inmediata del fallo de esa corrida, que se detuvo por una reserva de salida igual a cero. Se registra como fallo concurrente independiente.
- **Causa localizada:** `RemoteConnection.initConnectionContext()` crea una sesión por conexión RMI y `saveUserContext()` escribe los cinco datos de locale/formato en la fila compartida de `CustomUser`. El cliente web puede inicializar varias conexiones para el mismo usuario en paralelo.
- **Corrección:** bloqueo por stripe derivado del login, adquirido antes de `getExecSession()`. La creación de conexiones del mismo usuario queda serializada; los demás usuarios conservan concurrencia.
- **Regresión:** el preflight comprueba estáticamente el orden bloqueo→sesión; el smoke nativo busca el conflicto específico en los logs y debe imprimir `RUBROVA_AUTH_USER_CONTEXT_SERIALIZATION=passed`.
- **Estado:** fix subido; compilación y smoke nativo de un SHA nuevo pendientes.

## 2026-11-26 — REP-012 — Error de parseo lsFusion en fixture de reposición

- **PR:** [#10](https://github.com/JavierGrecco/Rubrova/pull/10), rama de integración existente.
- **Evidencia:** [run 45744747100](https://github.com/JavierGrecco/Rubrova/actions/runs/45744747100), job macOS ARM64.
- **Síntoma:** el proveedor simulado y PostgreSQL iniciaron, pero el supervisor terminó durante el arranque del servidor. `stderr.log` señaló `RubrovaCIReplenishmentFixture:71:61 — WHERE clause is forbidden with GroupingType`.
- **Causa raíz:** `rubrovaCIOutgoingOrder() = GROUP MAX Sales.Order o WHERE ...` usa una cláusula no admitida por ese tipo de agrupación en lsFusion 6.2.
- **Corrección:** se reemplazó `WHERE` por `IF`, siguiendo la sintaxis de agrupación ya usada por `RubrovaCISalesFixture.lsf` y otros módulos del repositorio.
- **Regresión:** se añadió al preflight una aserción positiva para `GROUP MAX ... IF` y otra negativa para `GROUP MAX ... WHERE`.
- **Alcance:** esta corrección resuelve el error de parseo identificado; no se declara validada hasta que el servidor arranque y el smoke macOS pase las sondas y la exportación.


## 2026-11-26 — REP-013 — Consolidación main y aceptación nativa integrada

- **Commit canónico:** [`f545c907`](https://github.com/JavierGrecco/Rubrova/commit/f545c907b12a9eed4cf5e532edd3434babb64139).
- **Estado del repositorio:** una única rama visible (`main`) y cero pull requests abiertos. La exportación nativa de reposición y el runtime quedaron integrados; no continuar desarrollando ramas paralelas para el mismo alcance.
- **Validación:** [run 45847755524](https://github.com/JavierGrecco/Rubrova/actions/runs/45847755524), concluido con `success`; [planificador run 45847755643](https://github.com/JavierGrecco/Rubrova/actions/runs/45847755643), concluido con `success`.
- **Hechos observados en macOS ARM64:** login autenticado; sondas de inventario, compromisos y recepciones HTTP 200; exportación con conteos y filas verificables; venta sintética ARS 1.250; pago exacto en efectivo; stock 10 → 9; turno `CLOSED`; persistencia después del reinicio; Demo aislada aprobada.
- **Límites:** egress externo habilitado (`RUBROVA_NATIVE_OFFLINE_ACCEPTANCE=not_tested`); Linux nativo y Docker/Linux `skipped`; los datos son sintéticos y todavía no hay aceptación en el Mac físico ni jornada productiva.

## 2026-11-26 — REP-014 — Primer respaldo lógico PostgreSQL nativo

- **Motivo:** el supervisor ya conservaba la base entre reinicios, pero aún no existía un paquete comprobable ni una restauración protegida.
- **Implementación:** `scripts/platform/native-postgres-backup.py` crea un paquete de base PostgreSQL en formato custom, con manifiesto y SHA-256; verifica el paquete y restaura sólo a una base nueva, nunca sobre `rubrova_dev`.
- **Seguridad:** comprueba que el servidor sea PostgreSQL 18 y que el directorio de datos y puerto correspondan al clúster privado de Rubrova; sólo conecta a loopback; no exporta secretos; ante un fallo intenta retirar únicamente la base nueva incompleta.
- **Pruebas añadidas:** corrupción de dump/manifiesto, entradas extra, directorio de datos ajeno, confirmación explícita, base ya existente y limpieza de una restauración fallida.
- **Aceptación:** preflight y smoke nativo macOS ARM64 aprobados en [run 45855055565](https://github.com/JavierGrecco/Rubrova/actions/runs/45855055565). El log confirma creación, SHA-256, verificación y restauración a `rubrova_restore_ci`; se emitió `RUBROVA_NATIVE_POSTGRES_BACKUP_RESTORE=passed`.
- **Límite:** protege PostgreSQL, no adjuntos, documentos, configuración del SO ni credenciales. La aceptación local en Mac físico/Windows y el paquete completo siguen pendientes.


## 2026-11-26 — REP-015 — Aceptación nativa integrada y restauración PostgreSQL

- **Commit probado:** `ac758d01e8fb1ef2bfdd65900a23281c9aab3c3a`.
- **Workflow:** [45855055565](https://github.com/JavierGrecco/Rubrova/actions/runs/45855055565), terminado con `success`.
- **Build:** preflight compartido, validación sintáctica Windows y compilación completa del servidor, cliente GWT y lógica MyCompany aprobados.
- **Smoke macOS ARM64:** login, API autenticada de reposición sobre fixtures, venta ARS 1.250, efectivo exacto, factura/pago, stock 10 → 9, cierre de turno, reinicio/persistencia y Demo aislada aprobados.
- **Backup/restore:** paquete PostgreSQL creado y verificado por SHA-256 y `pg_restore --list`; restauración a `rubrova_restore_ci`; la base original `rubrova_dev` no se sobrescribió.
- **Límites:** egress estuvo habilitado (`offline acceptance not tested`); Linux/Docker fueron `skipped`; Windows sólo comprobó sintaxis; aún no hay prueba en Mac físico, base comercial real, periféricos ni jornada real.
- **Siguiente iteración:** proteger devolución parcial/total y reintegro contra sobredevolución; luego movimientos y arqueo físico, utilizando los ledgers originales de MyCompany sin duplicarlos.


## 2026-11-26 — REP-016 — Investigación de contratos lsFusion/MyCompany y parser de booleanos

- **Repositorio:** https://github.com/JavierGrecco/Rubrova
- **Documentación consolidada:** commit ef008fe0f3bf6bad5bf27aa1440c8acb760cf0fb; guía [Anexo B](#b-integration), índice de ingeniería y contrato general.
- **Fuentes fijadas:** lsFusion 6.2 commit dd4dbe5bf9b136e73e18fe25d741253929324350; MyCompany 6.2 commit d21ca6978717b98b6300d90267f9767db7414008.
- **Alcance investigado:** modelo de módulos y dependencias; REQUIRE/NAMESPACE; propiedades declarativas y DATA; acciones; hooks abstractos; constraints; formularios; eventos; APPLY/CANCEL/NEWSESSION/NESTEDSESSION; Action API y EXTERNAL; POS, facturas, notas de crédito, cobros/reintegros, sesiones, caja, despachos, recepciones, ledger físico y reservas.
- **Hechos observados:** runtime LSF integrado, no conjunto de microservicios; el POS conecta Session/Invoice/IncomingPayment/Shipment/InvLedger y la devolución conecta Bill/BillLine/OutgoingPayment/Receipt/InvLedger. onHand y available son magnitudes distintas. La fórmula active(...) varía según el documento. Los agregados vacíos pueden retornar NULL y no deben compararse como cero sin normalización explícita.
- **Riesgo de negocio descubierto:** el formulario nativo de reintegro limita cada nota frente a lo cobrado originalmente por medio de pago, pero no resta los reintegros de devoluciones anteriores; la validación acumulativa es una brecha a proteger en Rubrova.
- **Hecho observado de CI:** run 45870077864, SHA 698cba2db3567f07478dede2950b07b6e4a265f5: preflight, validación Windows y compilación pasaron; el arranque macOS ARM64 falló al inicializar la lógica con RubrovaCISalesFixture:206:83 use NULL instead of FALSE. El parser llegó a procesar 719 de 722 módulos; no fue un fallo de PostgreSQL ni de compilación.
- **Corrección aplicada:** commit 26a60fd1f88fd2b355b8a72baafbd9688ed5ff53 de la rama del PR #13 cambia los dos campos de diagnóstico a enteros 1/0 y actualiza las aserciones estáticas. Evita usar FALSE, que no es el literal de falso aceptado por el lenguaje/versión.
- **Validación posterior:** run 45872444450, SHA 26a60fd1f88fd2b355b8a72baafbd9688ed5ff53: prevalidación y Windows aprobados; compilación Maven completa en curso al registrar esta iteración; smoke nativo aún no ha comenzado. No se declara corregido hasta que el parser cargue los módulos y el escenario E2E pase.
- **Pendientes de investigación:** Compras/abastecimiento; pedidos mayoristas y canales; fiscalidad ARCA; lotes/costos/producción; CRM/cuenta corriente; autorizaciones/auditoría; instalación local Mac físico y Windows; periféricos, desconexión de red y backup completo.


## 2026-11-26 — REP-017 — Flujos de compras, ventas mayoristas y analítica comercial

- **Base:** MyCompany 6.2 vendorizado en Rubrova, revisión fijada en platform/mycompany-6.2.lock.json.
- **Documentación:** se amplió [Anexo B](#b-integration) (secciones 6.7–6.11) en commit 5484d1beece3bcc5ec6c40b9c569b1890e1dbf9c.
- **Compras:** Purchase.Order confirmado puede generar Receipt ready con ReceiptLine/initialDemand. ReceiptResLedger representa la entrada esperada como reserva firmada; increaseAvailableStock condiciona su efecto en available. ReceiptInvLedger sólo incorpora la cantidad efectivamente completada al inventario físico. PurchaseOrderReceipt limita recibido a la cantidad pedida.
- **Facturación proveedor:** PurchaseOrderBill soporta cantidad pedida no facturada; PurchaseOrderBillReceipt añade facturación por cantidad recibida y evita reutilizar ReceiptLine ya vinculadas. BillDebt y OutgoingPaymentDebt conectan obligaciones y pagos; BillPayment.registerPayment crea OutgoingPayment.
- **Ventas mayoristas:** SalesOrderShipment crea/reutiliza Shipment waiting para el remanente, ejecuta precheckAvailability y registra reservas antes de la salida física. Los despachos parciales se concilian por Sales.OrderLine; una constraint evita sobre-despacho. ShipmentInvLedger registra la salida física final.
- **Facturación de venta:** SalesOrderInvoice permite la política ordered; SalesOrderInvoiceShipment añade delivered y factura sólo ShipmentLine completadas, activas y aún no facturadas, preservando los enlaces de línea.
- **Relación venta-compra:** SalesOrderPurchase enlaza líneas de Sales.OrderLine con Purchase.OrderLine para trazabilidad. No se interpreta como compra automática ni como reserva física sin evidencia adicional.
- **Analítica:** SalesLedger agrega hechos por producto, cliente, ubicación y tiempo, con cantidad, importe, costo y margen; SalesLedgerInvoice aporta ventas positivas y SalesLedgerBill aporta notas de crédito negativas. La política exacta de costo/retroactividad requiere una investigación específica antes de usar el margen en decisiones productivas.
- **Reglas incorporadas:** pedido, recepción/despacho, factura y pago son etapas distintas; las cantidades y los importes deben conciliarse por separado; los ledgers nativos siguen siendo la fuente de verdad.
- **Límites pendientes:** políticas de valoración de stock, lotes y costos ajustados; impuestos/ARCA; compras automáticas, MOQ/múltiplos y proveedor preferente; stock de seguridad, plazo de entrega y abastecimiento multi-sucursal; seguridad/roles y escenarios con datos reales.


## 2026-11-26 — REP-018 — Del modelo de terminales al estado real de integración

- **Fuentes inspeccionadas:** extensions/lsfusion/RubrovaPaymentTerminals.lsf, extensions/lsfusion/RubrovaIntegrationResilience.lsf, scripts/platform/fixtures/RubrovaCIIntegrationFixture.lsf, docs/MYCOMPANY_RUNTIME_INSTALL.md.
- **Hecho observado:** PaymentTerminals define persistencia y formularios para cuenta de proveedor, terminal, asignación POS/medio, intención, intento, evento, reintegro y liquidación. Contiene claves de idempotencia y una bandera de firma verificada, y deliberadamente no guarda el cuerpo HTTP entero.
- **Límite probado por inspección:** no hay acciones de cobro real ni EXTERNAL HTTP POST en el código LSF del módulo; no hay receptor de webhook ni bridge local implementado. El propio documento de instalación califica el módulo como configuración/trazabilidad y dice que aún no ejecuta cobros reales.
- **Resiliencia actual:** rubrovaHttpGet clasifica respuestas 429, 408/425, 5xx, 401, 403, 409 y fallo de conexión/timeout, establece timeout entre 1 y 30.000 ms y persiste una incidencia separada. No realiza reintentos automáticos ni implementa métodos HTTP de escritura.
- **Decisión:** la integración electrónica queda clasificada como modelo preparado, no operativa. Los intentos e intenciones no son el movimiento contable. El cobro confirmado debe registrarse como IncomingPayment; el reintegro confirmado debe conciliarse con Bill y OutgoingPayment; las liquidaciones separan bruto, comisión, retenciones y neto.
- **Pruebas requeridas:** doble envío, timeout con resultado remoto desconocido, consulta de estado, webhook duplicado/tardío/firma inválida, reinicio, reintegro y conciliación con liquidación; pruebas con bridge y hardware real.


## 2026-11-26 — REP-019 — Auditoría ampliada de reutilización de la base incorporada

- **Revisión auditada:** Rubrova main 475ca9224520d296b23990071b1c79f00d6dced9; lsFusion 6.2 dd4dbe5bf9b136e73e18fe25d741253929324350; MyCompany 6.2 d21ca6978717b98b6300d90267f9767db7414008.
- **Inventario confirmado:** 1.335 archivos MyCompany, 800 módulos LSF y 18.067.796 bytes; 4.887 archivos lsFusion, 3.330 fuentes Java y 62.696.269 bytes. El módulo principal carga los dominios de datos maestros, inventario, facturación, compras, ventas, retail, fabricación, proyectos, RR. HH., CRM y flota, junto con servicios transversales. Las raíces regionales quedan fuera del REQUIRE de core.
- **Capacidades no aprovechadas identificadas:** stocktake Adjustment/AdjustmentList/barcode/InvAdjustment; transferencias, aceptación, picking, put-away y lotes; costeo FIFO/AVCO/standard, valoración histórica y asignación de costos de servicios/fabricación; SalesLedger con costo real de ShipmentLine/ReceiptLine; APIs nativas Item/Category/Attribute/Price/Inventory/SalesOrder/Task; permisos Security/LocationEmployee; Backup/Scheduler/ProcessMonitor/Documentation; CRM Lead→SalesOrder y Marketing attribution.
- **Hallazgo de stocktake:** la base calcula teórico histórico desde prevOnHandB, registra realQuantity, permite hojas separadas y barcode, y genera diferencias en InvLedger al validar. No se debe desarrollar un stocktake paralelo. El arqueo de efectivo es distinto y sigue pendiente en el POS central inspeccionado.
- **Hallazgos de integración:** SalesOrderAPI.newOrders es alta por número y no upsert; deleteOrders sólo borra drafts; InvLedgerAPI devuelve onHand, no available. Las APIs se deben envolver/adaptar si el contrato necesita idempotencia, paginación, versión o sincronización bidireccional.
- **Costos:** ItemCost planificado no equivale a CostLedger real. SalesLedger tiene rutas para costos reales ligados a despacho/recepción. Los filtros temporales FIFO comentados son riesgo de backdating por reproducir, no bug declarado.
- **Backup:** se detectó que el restore selectivo puede devolver el nombre de DB temporal al capturar error pg_restore, sin eliminarla en ese catch. Requiere prueba/mitigación antes de usarlo en recuperación crítica. El backup Rubrova con SHA y restore a DB nueva se mantiene como complemento.
- **Regionales:** no hay raíz ARCA; ATOL, Wazzup, EnterpriseData, KSeF y otros son patrones opcionales. WazzupWebhook registra el body y usa @@noauth en el handler revisado; no copiar sin firma/deduplicación/protección de PII.
- **Documento:** [Anexo A](#a-reuse-first), enlazado desde índice, contratos y guía.
- **Pendiente:** pruebas de runtime del stocktake, FIFO retroactivo, coste real por documento, API duplicada, restore selectivo fallido, permisos por depósito y arqueo físico de efectivo.


## 2026-11-26 — REP-020 — Evidencia de rechazo transaccional y pago de devolución parcial

- **Run:** [45872444450](https://github.com/JavierGrecco/Rubrova/actions/runs/45872444450), SHA 26a60fd1f88fd2b355b8a72baafbd9688ed5ff53.
- **Hechos del runtime:** parser y carga de los 722 módulos aprobados; servidor nativo macOS ARM64 inició en 158.053 ms. El smoke funcional creó la primera devolución de 0,4 unidades, importe ARS 500 y el stock subió de 9 a 9,4. La constraint nativa produjo el mensaje “The returned quantity on the invoice line exceeds the original quantity” al intentar 0,7 sobre remanente 0,6.
- **Causa del primer fallo de fixture:** el indicador overReturnRejected se escribía como DATA persistente dentro de la NEWSESSION cuyo APPLY quedaba cancelado; ese valor no sobrevivía al cierre de la sesión. La API devolvía NULL y no ejecutaba el paso posterior de 0,6.
- **Corrección en PR #13:** commit f2c35de9965842b64861d49a78367d1d10f2d3f8 usa DATA LOCAL NESTED BOOLEAN para llevar el resultado al padre y registra la marca durable después, en un APPLY independiente. El helper de devolución también crea directamente el OutgoingPayment nativo en efectivo, sin depender del buffer LOCAL usado por la pantalla de cobro.
- **Regresión estática inicial:** run 45876753464 falló antes del build por cuatro secuencias literales \\n insertadas al editar el test JavaScript; no ejecutó lógica de producto.
- **Corrección del test:** commit d5edc886c2c9fa827d8eedff9e7951eeefb36194 reemplazó esos cuatro escapes por saltos de línea reales.
- **Estado:** run [45876903441](https://github.com/JavierGrecco/Rubrova/actions/runs/45876903441) sobre d5edc88 quedó en cola al registrar este documento. La validación final sigue pendiente; no afirmar todavía que la segunda devolución, los reintegros y la persistencia E2E hayan pasado.


<a id="g-record-template"></a>

## Anexo G — Plantilla histórica de registro

> **Archivo histórico consolidado.** El contenido original se preserva; su estado está subordinado a las secciones vigentes de este manual.

## Identificación

- Fecha local:
- ID:
- PR:
- Commit SHA:
- Workflow/run/job:
- Plataforma/arquitectura:
- Versión de runtime:

## Síntoma

Describir el comportamiento observable sin atribuir causa.

## Evidencia reproducible

- Logs/rutas/fragmentos:
- Entrada o fixture:
- Resultado esperado:
- Resultado observado:

## Clasificación

- Hechos:
- Interpretación:
- Hipótesis pendientes:
- Hipótesis descartadas:

## Causa raíz

Explicar el mecanismo y enlazar código/documentación de la versión afectada.

## Cambio realizado

- Código:
- Contrato/documentación:
- Test de regresión:
- Migración/compatibilidad:
- Riesgos:

## Validación

- Comandos/tests ejecutados:
- SHA exacto:
- Entorno:
- Resultado:
- Artefactos y digest:
- Qué no se probó:

## Cierre

- Estado: abierto / corregido sin validar / validado en CI / validado con datos reales / productivo.
- Criterio objetivo para cerrar:
- Decisión relacionada:
- Contrato relacionado:
- Próxima revisión:


## Anexo H — Roadmap previo, preservado

> **Archivo histórico consolidado.** El contenido original se preserva; su estado está subordinado a las secciones vigentes de este manual.

**Revisión:** 26 de noviembre de 2026  
**Dirección prioritaria:** POS y operación comercial → ERP de gestión → contabilidad/fiscalidad → análisis y reportes → perfiles sectoriales y canales → logística avanzada.
**Gobierno del repositorio:** seguir [Política de ramas e integración](BRANCHING_STRATEGY.md); `main` es la única fuente de verdad y se mantiene `main` como única rama persistente; cualquier rama temporal se cierra al integrar el hito.

## Estado real

Rubrova está en **Fase 0: piloto integrado POS + ERP**, con el runtime nativo y la exportación de reposición integrados en `main`. El commit actual es [`ac758d0`](https://github.com/JavierGrecco/Rubrova/commit/ac758d01e8fb1ef2bfdd65900a23281c9aab3c3a). El workflow [45855055565](https://github.com/JavierGrecco/Rubrova/actions/runs/45855055565) aprobó preflight, compilación completa y smoke nativo macOS ARM64.

El smoke verificó login, sondas de inventario/compromisos/recepciones, exportación nativa sobre fixtures, venta sintética ARS 1.250, pago exacto en efectivo, stock 10 → 9, cierre de turno y persistencia tras reinicio. También creó un backup lógico PostgreSQL, comprobó su SHA-256 y lo restauró en una base nueva sin sobrescribir la activa.

El backup cubre **sólo PostgreSQL**; todavía faltan adjuntos, documentos externos, retención, copia externa y recuperación guiada. La exportación de reposición requiere conciliación contra una base MyCompany comercial real.

El run reciente dejó `RUBROVA_NATIVE_EGRESS_BLOCKED=false` y `RUBROVA_NATIVE_OFFLINE_ACCEPTANCE=not_tested`. Los diagnósticos Linux/Docker fueron `skipped`, y Windows sólo validó sintaxis PowerShell. No hay aún aceptación en el Mac físico ni jornada comercial.

Los árboles fuente de lsFusion 6.2 y MyCompany 6.2 siguen fijados en `vendor/platform/` y `vendor/mycompany/`; servidor, cliente GWT y lógica se compilan desde Rubrova. El camino local prioritario continúa siendo Java 21, PostgreSQL 18 y Tomcat 9 sin Docker.

La capa de pagos presenciales conserva arquitectura y trazabilidad iniciales, pero no hay conector homologado ni cobros reales. La siguiente prioridad funcional es devolución/reintegro vinculados a la factura original y movimientos de efectivo, utilizando los ledgers nativos de MyCompany.

## Prioridad del producto

El seguimiento de envíos **no es una prioridad de inicio**. Se conserva en el modelo de dominio para que una venta pueda despacharse después y tenga uno o varios envíos, pero los conectores de transportistas se dejan para la última etapa.

| Orden | Resultado | Qué tiene que resolver |
|---:|---|---|
| 1 | POS y venta | Carrito, catálogo, clientes, precios, descuentos, cobro, vuelto, pagos mixtos, caja, devoluciones y ticket |
| 2 | ERP de gestión | Stock, depósitos, compras, proveedores, recepción, costo, clientes, cuentas corrientes y sucursales |
| 3 | Contabilidad y fiscalidad argentina | Libro mayor, cuentas, bancos, impuestos, ARCA, facturas, notas y conciliación |
| 4 | Reportes, control de gestión e inteligencia comercial | Ventas, caja, compras, inventario, rentabilidad por producto/marca/canal/área, preferencias de marcas, tendencias y pronósticos trimestrales/estacionales |
| 5 | Capacidades sectoriales | Recetas, producción, mermas, lotes, vencimientos, mayorista, distribución y servicios B2B |
| 6 | Canales externos | Ecommerce, Mercado Libre, WhatsApp, delivery y pedidos de otras plataformas |
| 7 | Logística avanzada | Transportistas, tarifas, etiquetas, retiro, entrega, tracking y reclamos |

Las dimensiones que afectan costos y reportes (unidad de negocio, canal, sucursal, centro de costo, depósito y proyecto) se incorporan desde el primer modelo. Se posterga el desarrollo sofisticado de BI, no la captura correcta de sus datos.

## Fase 0 — arrancar el piloto MyCompany 6.2

**Objetivo:** instalar una suite POS + ERP reproducible, extenderla desde fuera de su núcleo y probar el circuito antes de crear módulos equivalentes.

### Orden de ejecución

1. **MyCompany 6.2 / lsFusion:** primer piloto integrado; utilizar Retail POS, sesiones, pagos, devoluciones, inventario, costos, compras y facturación.
2. **Tryton 8.0 + tryton-ar 8.0:** contraste fiscal argentino y alternativa si MyCompany no supera las puertas.
3. **ERPNext 16 / Frappe 16:** reserva; reabrir sólo ante una brecha funcional o técnica medida.
4. **Dolibarr 24.0.3:** filtro corto si las opciones principales no superan las puertas.
5. **Posnic 1.9.2:** referencia POS secundaria, nunca dueño paralelo de ventas o inventario.

El lock de versión, la extensión modular, los scripts de preparación y el detalle de módulos están en [Inicio de implementación](IMPLEMENTATION_START.md).

### Tareas de esta fase

- [x] Fijar MyCompany 6.2 por tag y commit; registrar los hashes oficiales del instalador Windows y del JAR.
- [x] Inspeccionar el código fuente de POS, sesiones, pagos mixtos, efectivo, devoluciones, inventario, costos y compras.
- [x] Crear el punto de entrada RubrovaCustom y el módulo separado RubrovaPOSLocalization, con el glosario es_AR.
- [x] Agregar captions localizados para el primer flujo POS en RubrovaPOSLocalization; validar que los 36 identificadores propios tienen traducción.
- [ ] Cargar los dos módulos Rubrova en MyCompany 6.2 real, confirmar los captions y traducir filtros/mensajes de error heredados.
- [x] Incorporar validación automática del lock, composición de módulos y traducciones; workflow correcto en CI.
- [x] Probar el staging de despliegue Docker en un directorio temporal: copia de los tres archivos, conservación de settings y backups, sin invocar Docker.
- [x] Preparar scripts de despliegue de RubrovaCustom + RubrovaPOSLocalization para Docker, Linux nativo y Windows nativo, con copia previa de settings y módulos existentes.
- [x] Registrar limitación de arquitectura de imagen Docker MyCompany 6.2 en ARM64.
- [ ] Ejecutar la instalación y carga en el equipo anfitrión; la CI no puede sustituir esta prueba.
- [ ] Descargar los artefactos, verificar hashes en la máquina de ejecución e instalar en entorno local aislado.
- [ ] Ejecutar apertura → escaneo → carrito → pagos mixtos/vuelto → venta → stock → devolución → cierre.
- [ ] Probar dos cajas, pagos pendientes/repetidos, caída/reinicio, exportación, backup y restauración.
- [ ] Contrastar con Tryton 8.0 fiscalidad y comprobantes; homologar ARCA antes de producción.

**Criterio de salida:** instalación reproducible, extensión cargada, POS completo en español, permisos, integridad de ventas/pagos/caja/stock, recuperación, exportación y restauración demostradas. Hasta entonces el piloto no se habilita para uso diario.

### Cierre actual de Fase 0 y próximo bloque

- [x] MyCompany 6.2 y lsFusion 6.2 fijados; fuentes completas vendorizadas y compiladas desde Rubrova.
- [x] Runtime nativo macOS ARM64 con Java 21, PostgreSQL 18 y Tomcat 9; sin Docker.
- [x] Login, navegación Comercio → Punto de venta y apertura de turno sintético.
- [x] Venta ARS 1.250, pago exacto en efectivo, factura persistida y stock conciliado (10 → 9).
- [x] Cierre básico del turno y conciliación de efectivo.
- [x] Exportación nativa de reposición de sólo lectura y sondas autenticadas verificadas contra fixtures.
- [x] Persistencia después de reiniciar el runtime y segunda instancia Demo aislada.
- [x] Backup lógico PostgreSQL creado, verificado y restaurado a una base nueva en el smoke nativo.
- [ ] Devolución parcial/total vinculada a la factura original, con límite de cantidad, reintegro y reposición de stock.
- [ ] Ingresos/retiros, arqueo físico y diferencias de caja.
- [ ] Vuelto, pagos mixtos, terminal real, cancelación y pagos pendientes.
- [ ] Exportación de reposición conciliada con una base MyCompany local con datos controlados.
- [ ] Continuidad offline macOS, prueba en Mac físico, Windows nativo y periféricos reales.
- [ ] Backup portable completo, copia externa, restauración guiada y rollback.

**Dirección inmediata:** completar devolución y reintegro usando las entidades/acciones de MyCompany; después probar ingresos/retiros y arqueo contado. No crear un segundo ledger de inventario ni de efectivo. A continuación cerrar modo offline, Windows y recuperación integral antes del piloto comercial.

## Fase 1 — primera entrega: POS con gestión mínima real

**Objetivo:** tener un circuito comercial que se pueda usar y auditar, no una pantalla de demostración.

Alcance:

- Organización, sucursal, usuarios, roles, dispositivos, caja y depósito básicos.
- Catálogo, variantes, códigos de barras, unidades, productos pesables, precios y clientes.
- Capturar desde el inicio marca, fabricante y segmento comercial configurable por categoría (primera/líder, segunda, económica, propia, alternativa/genérica), con vigencia desde/hasta, motivo, responsable e historial; no inferir el segmento sólo por precio.
- Capturar unidad base y comparable, contenido neto, equivalencias de pack/caja/bulto y precios/costos históricos con vigencias. La venta conserva el precio, costo de referencia, marca, segmento y presentación aplicados en ese momento.
- Registrar disponibilidad y existencia por producto/ubicación, reservas, tránsito, períodos sin stock, productos no vendibles, horarios, cambios de surtido, promociones y demanda no satisfecha cuando se pueda observar; son datos obligatorios para corregir la demanda censurada.
- Carrito editable antes del cobro; descuentos, promociones e impuestos recalculables.
- Efectivo, vuelto, medios mixtos y registro del resultado de cada pago.
- Apertura, movimientos, arqueo y cierre de caja.
- Venta, ticket propio, cancelación y devolución parcial/total.
- Reservas y movimientos de stock con una autoridad única y ledger trazable.
- Documento fiscal separado del ticket, con estados visibles.
- Lector e impresora mediante adaptadores; terminal de pago real sólo tras pruebas de sandbox/homologación.
- Panel operativo con ventas netas, devoluciones, medios de pago, diferencia de caja y productos vendidos.
- Persistencia local, idempotencia, audit trail, backup automático, portable y verificable, restauración guiada en Windows limpio y reinicio del proceso. La copia externa debe poder continuar en otro equipo.

**Criterio de salida:** una jornada repetible sin pérdida ni duplicación; ventas, pagos, caja, stock y documento fiscal conciliados; recuperación demostrada.

## Fase 2 — ERP administrativo

**Objetivo:** administrar el negocio de punta a punta detrás de la caja.

Alcance:

- Clientes/empresas, proveedores, contactos, condiciones y listas de precios.
- Cuenta corriente, crédito, vencimientos, saldos y límites con aprobación.
- Compras, órdenes, recepción parcial/total, devoluciones a proveedor y costos accesorios.
- Depósitos, transferencias, conteos, ajustes autorizados, reservas, lotes y vencimientos según el rubro.
- Ledger de inventario valorizado con método documentado (FIFO/promedio móvil u otro soportado por el núcleo elegido), costo de cada recepción, descuentos/bonificaciones, flete y costos puestos; distinguir costo histórico, costo vendido y costo de reposición.
- Costos variables atribuibles (comisiones de medios de pago/canales, embalaje, preparación y entrega) y gastos directos/compartidos con reglas de asignación versionadas; nunca publicar rentabilidad firme con costos ausentes.
- Importación masiva, normalización y validación de datos.
- Sucursales y varias áreas de negocio; captura de unidad de negocio y centro de costo por línea cuando corresponda.
- Documentos, adjuntos, historial y auditoría.

**Criterio de salida:** ventas, recepciones, compras, costo y disponibilidad coinciden; toda diferencia tiene origen, responsable y tratamiento.

## Fase 3 — contabilidad, fiscalidad y administración argentina

**Objetivo:** convertir los hechos comerciales en resultados contables/fiscales confiables.

Alcance:

- Libro mayor, plan de cuentas, diarios, períodos, cierres y asientos.
- Cuentas por cobrar/pagar, bancos, conciliación, medios de pago, liquidaciones y comisiones.
- Impuestos, tipos documentales, puntos de venta, numeración y reglas argentinas.
- ARCA en homologación; emisión, consulta, estados inciertos, nota de crédito/débito y recuperación.
- CUIT, condición fiscal, retenciones/percepciones aplicables.
- Exportación e importación idempotente para el estudio o sistema contable usado (Tango, Catedral, Bejerman, Xubio, Colppy u otro).
- Conciliación desde la venta hasta el pago, el movimiento de stock, el comprobante y el asiento.

Bigcapital sólo se prueba si la contabilidad de la plataforma elegida no alcanza. No se mantienen libros mayores paralelos.

**Criterio de salida:** débitos/créditos, saldos, impuestos, ventas y documentos conciliados; ARCA homologado antes de cualquier habilitación productiva.

## Fase 4 — reportes y control de gestión

### Capacidades obligatorias de inteligencia comercial

- Seguimiento diario, semanal, mensual, trimestral y por estación del hemisferio sur.
- Detección temprana de productos emergentes, acelerados, desacelerados, estancados y en caída.
- Pronóstico por SKU/familia, marca, categoría, sucursal, canal y área, con horizonte explícito.
- Comparación interanual equivalente y ajuste por días sin stock, promociones, cambios de precio y surtido.
- Alertas y recomendaciones de compra/reposición antes de cada trimestre y estación, considerando lead time, stock de seguridad y presupuesto.
- Rentabilidad absoluta y porcentual por producto/marca/categoría/cliente; distinguir facturación de contribución real.
- Perfil 360 por cliente/empresa: productos, categorías, marcas/segmentos, preferencias de canal, recurrencia, RFM, retención, CLV y contribución, con ventas anónimas preservadas.
- Recomendaciones por cliente (recompra, sustitución, complementos y recuperación) sólo con evidencia suficiente, permiso de contacto cuando corresponda y aprobación humana.
- Segmentación configurable de primeras marcas, segundas, económicas, propias y alternativas; medir participación por unidades, tickets, facturación y ganancia.
- Detección de sustitución y cambios de preferencia entre marcas, controlando faltantes y diferencias de presentación/precio por unidad.
- Simulación de precio, promoción, surtido y compra; toda ejecución requiere aprobación.
- Medición posterior del pronóstico frente al resultado real, con error y sesgo por horizonte/segmento.


**Objetivo:** transformar datos correctos en decisiones sin inventar costos o conclusiones.

Orden de construcción:

1. Cierre diario: ventas netas, tickets, ticket promedio, descuentos, devoluciones, pagos y caja.
2. Ventas: artículo, variante, marca, categoría, cajero, cliente, sucursal, canal y área.
3. Inventario: disponible, reservado, en tránsito, rotación, cobertura, quiebres, excedentes, antigüedad y vencimientos.
4. Costos y margen: costo vendido, margen bruto, contribución neta de comisiones, embalaje y logística, precio de reposición y GMROI.
5. Compras y proveedores: cumplimiento, plazos, costos, diferencias y propuesta de reposición.
6. Finanzas: cuentas por cobrar/pagar, mora, caja, bancos, flujo y estados contables.
7. Rentabilidad por área y consolidado: minorista, ecommerce, mayorista/distribución y servicios.
8. Perfil 360 por cliente: RFM, retención, marcas/productos preferidos, contribución y acciones sugeridas; exportar datos fuente y explicar cada segmento.

Primero usar los reportes nativos del ERP y validar su costo/ledger contra movimientos. Para proyecciones, probar StatsForecast como primera biblioteca de modelos estadísticos; MLForecast queda condicionado a datos exógenos e historial suficientes, y HierarchicalForecast para una etapa posterior cuando haya que reconciliar SKU/familia/marca/categoría/sucursal/canal. DemandSense se inspecciona como referencia MIT de demanda intermitente, backtesting y escenarios, pero su madurez es baja; DemandOS queda como referencia para inspección: la ausencia de licencia no concede permiso para copiar o modificar su código; reproducir ideas de forma independiente o pedir autorización. Para el análisis local, probar DuckDB sobre snapshots/Parquet canónicos y elegir como máximo una herramienta BI posterior (Metabase o Superset) si existe una necesidad multiusuario. La comparación de primera/segunda marca se implementa con reglas y métricas propias de Rubrova: no se sustituye por ABC ni por notebooks exploratorios. Ninguna herramienta analítica escribe en ventas, pagos, inventario o contabilidad. El detalle de licencias, decisiones y pruebas está en [Inteligencia de demanda, rentabilidad y marcas](DEMAND_AND_MARGIN_INTELLIGENCE.md).

**Criterio de salida:** las métricas cuadran con los movimientos originales, muestran fórmula/fuente/filtros/actualización y declaran costos o datos faltantes. Los reportes no bloquean la caja. La inteligencia comercial demuestra backtesting, análisis ajustado por disponibilidad, tableros de rentabilidad y participación de marcas, y perfil 360 reproducible por cliente; las recomendaciones declaran confianza y no ejecutan compras/precios automáticamente.

## Fase 5 — perfiles sectoriales y capacidades de expansión

- Gastronomía, panadería y rotisería: recetas, BOM, rendimiento, merma, tandas de producción, comandas, cocina, pesables y vencimientos.
- Mayorista/distribución: mínimos, múltiplos, escalas, listas por cliente, crédito, entregas parciales y costo de servir.
- Servicios B2B: contratos, recurrencias, agenda, SLA, órdenes de trabajo, técnicos, horas, materiales, viáticos y rentabilidad.
- Varias áreas: permisos, recursos y resultados separados; consolidado sin ingresos internos ficticios.

**Criterio de salida:** perfiles que reutilizan los mismos maestros y servicios, sin duplicar clientes, ventas, inventario ni reglas contables.

## Fase 6 — canales e integraciones comerciales

- Ecommerce, pedidos por WhatsApp, Mercado Libre, delivery y otros canales reales.
- Integrar un canal por vez; probar pedidos, cancelaciones, pagos, comisiones y devoluciones.
- Webhooks firmados, idempotencia, estados externos, conciliación y prevención de doble factura/sobreventa.
- Spree o Saleor sólo como posible canal ecommerce, nunca como ERP/POS paralelo.
- PowerSync sólo si una prueba demuestra valor para lecturas/tareas offline; no coordina la última unidad de stock.

**Criterio de salida:** cada pedido externo se reconcilia con venta, pago, inventario y fiscalidad sin duplicados.

## Fase 7 — logística avanzada

El modelo de fulfillment y la posibilidad de agregar una guía después de vender existen desde el diseño inicial. La construcción de integraciones se posterga:

1. Retiro por cliente y entrega/reparto propio.
2. Carga manual de operador, guía, paquete y eventos.
3. Andreani, Correo Argentino PAQ.AR y OCA con credenciales de QA.
4. Vía Cargo como tracking externo mientras no haya API de booking verificada.
5. Agregadores, cotización, etiquetas, manifiestos, reclamos y analítica logística.
6. Kangu sólo si se confirma operación argentina.

**Criterio de salida:** los transportistas no controlan venta, pago ni stock maestro; cada envío conserva su vínculo con el pedido y su trazabilidad.

## Calidad transversal y definición de terminado

Todas las fases deben pasar las pruebas que correspondan:

- POS: rapidez, accesibilidad, teclado, lector, pantalla táctil, carrito editable, devoluciones y permisos.
- Integridad: idempotencia, CAS para stock, caja reconciliada y ausencia de doble emisión.
- Resiliencia: corte de red, terminación abrupta del proceso, reintentos, broker caído, restore y rollback.
- Seguridad: permisos en servidor, aislamiento por negocio/sucursal, gestión de secretos y auditoría.
- Datos: importación validada, fórmulas trazables, moneda/redondeos y costo explícito.
- Operación: instalación local, actualización, documentación en español y recuperación guiada por una persona autorizada después de reinstalar Windows o cambiar la PC.
- Reutilización: versión/commit, licencia por archivo/dependencia, avisos, pruebas y costo de mantenimiento.

Ninguna capacidad se marca terminada porque exista una pantalla, documentación o demo. Se requiere evidencia reproducible.

## Entregables de investigación ya completados

- [x] Catálogo de código reutilizable y estrategia reuse-first.
- [x] Requisitos POS, checkout, efectivo, vuelto, pagos mixtos y terminales.
- [x] Modelo de dominio que separa venta, pago, stock, comprobante y envío.
- [x] Arquitectura de servicios de dominio, APIs/eventos, ownership, idempotencia, CAS, Outbox/Inbox y recuperación.
- [x] Dataset de evaluación y validador automático: 34/34 pruebas de fixture aprobadas en CI (20/11/2026).
- [x] Benchmark mensual de demanda regular e intermitente con StatsForecast 2.1.1 y baselines; CI aprobado sobre 48 meses sintéticos por serie (20/11/2026).
- [x] Primer experimento aislado de demanda censurada por stockout: ajuste conservador por días disponibles, fixture de 36 meses, umbrales explícitos, cobertura/exclusiones y 9/9 pruebas en CI (25/11/2026); no usa datos reales ni escribe en el POS/ERP.
- [x] Investigación de ERPNext, MyCompany/lsFusion, Tryton, Dolibarr y Posnic.
- [x] Revisión de la localización argentina Odoo y de tryton-ar; se encontraron ocho ramas coordinadas 8.0 con manifiestos y tests; instalación y homologación pendientes.
- [x] Shortlist de componentes para fiscalidad, importación, hardware, analítica, producción, ecommerce, backup y logística.
- [x] Requisitos de reportes, métricas y rentabilidad por área.
- [x] Diseño detallado de demanda, pronósticos, rentabilidad y análisis de primeras/segundas marcas con herramientas y licencias candidatas registradas.
- [x] Especificación de captura temporal para canales, formatos, compras, recepción, disponibilidad, pagos, caja, cajeros, promociones, reclamos y devoluciones.
- [x] Matriz de exportación portable e investigación de DuckDB, Parquet/Arrow, Polars, dbt Core, Evidence, Superset y Metabase.
- [x] Diseño de identidad de pagos por canal, conciliación y límites de uso de datos de pagador; shortlist de SDK/API de Mercado Pago, Payway, Getnet, MODO y Fiserv.
- [x] Evaluación de S-Tech como proveedor potencial de terminales, efectivo inteligente y autoservicio.

## Próximos pasos concretos

1. Ejecutar el filtro comparativo POS + ERPNext 16 y MyCompany 6.2 con el mismo dataset y circuito.
2. Ejecutar Tryton 8.0 en paralelo con las ramas argentinas 8.0; instalar el conjunto, ejecutar tests y homologar. Tryton 8.2 se evalúa como actualización posterior.
3. Pasar Dolibarr 24.0.3 por el filtro corto y llevar como máximo dos finalistas a P01–P67.
4. Resolver las puertas de licencia, API, localización argentina, exportación, backup/restore y límite de dominio. P49 añade la comprobación de historial comercial; P50–P57 validan temporalidad, caja, promociones, reclamos y exportaciones; P58–P60 validan el perfil 360; P61–P67 validan identidad de pagos, conciliación, privacidad, PCI e integraciones.
5. Elegir la base del primer circuito y recién entonces implementar/adaptar las brechas concretas.
6. Extender el experimento inicial de quiebres de stock —ya incorporado con datos sintéticos— con promociones, cambios de precio, productos nuevos, granularidad diaria/horaria y más horizontes. Después preparar una entrada de datos reales conciliados una vez elegida la plataforma POS/ERP. Evaluar MLForecast y HierarchicalForecast sólo después de medir la mejora frente a baselines.

El requisito de copia portable y recuperación en PC nueva está en [Copias de seguridad y recuperación](BACKUP_AND_MIGRATION_STRATEGY.md). El backup de aplicación será portable y sin cifrado propio; se valida mediante checksums, reconciliación y restauración en PC nueva. El cifrado del disco completo puede habilitarse opcionalmente desde el sistema operativo.

La captura desde el primer día, los escenarios P50–P57 y la capa de BI/exportación se especifican en [Captura de datos y base analítica](DATA_CAPTURE_AND_ANALYTICAL_FOUNDATION.md). El Perfil 360 y las pruebas P58–P60 quedan en [Perfil 360 e inteligencia por cliente](CUSTOMER_360_AND_INTELLIGENCE.md). La comparación de alternativas de mercado se documenta en [Revisión competitiva](COMPETITIVE_MARKET_REVIEW.md). La arquitectura de terminales, sus tres modos, contratos y entidades está en [Arquitectura de terminales de pago](PAYMENT_TERMINAL_INTEGRATION_ARCHITECTURE.md); la identidad y el tratamiento de datos de pagador está en [Identidad del pagador y conciliación](PAYMENT_IDENTITY_AND_RECONCILIATION.md). S-Tech queda como proveedor complementario a evaluar en [S-Tech para Rubrova](S_TECH_EVALUATION.md), no como núcleo POS+ERP.

La [investigación logística argentina](ARGENTINA_LOGISTICS_INTEGRATION.md) se conserva, pero no desplaza estos pasos ni condiciona el inicio del producto.


## Anexo I — Estado previo, preservado

> **Archivo histórico consolidado.** El contenido original se preserva; su estado está subordinado a las secciones vigentes de este manual.

**Corte:** 26 de noviembre de 2026, 16:16 UTC  
**Rama canónica:** `main`  
**Commit integrado:** [`ac758d0`](https://github.com/JavierGrecco/Rubrova/commit/ac758d01e8fb1ef2bfdd65900a23281c9aab3c3a)  
**Estado GitHub:** una única rama visible (`main`), cero pull requests abiertos. La rama no está protegida por ruleset de GitHub.

## Resumen ejecutivo

Rubrova dispone de un runtime propio de MyCompany 6.2 + lsFusion 6.2, compilado desde fuentes fijadas en el repositorio. El workflow [Validación de plataforma #609](https://github.com/JavierGrecco/Rubrova/actions/runs/46113654320) terminó correctamente e incluyó compilación completa, empaquetado y smoke nativo macOS ARM64 sin Docker. Además, la cancelación de una recepción prevista Ready fue verificada con ledgers nativos antes y después del reinicio. El snapshot MyCompany ya protegido quedó incorporado en [`32c5d75`](https://github.com/JavierGrecco/Rubrova/commit/32c5d759b07d7af0c620633bf87cc33b38b585ac); su compilación desde el árbol incorporado se está validando por separado.

Esto habilita una siguiente etapa de ingeniería funcional sobre una base reproducible. **No significa que Rubrova esté listo para operación diaria ni producción.** Los datos del smoke son sintéticos, la exportación de reposición aún no se ha conciliado con una base comercial real y no se ha probado el runtime en el Mac físico del usuario.

## Última validación de plataforma

[Run #609](https://github.com/JavierGrecco/Rubrova/actions/runs/46113654320), SHA `12f041d93d361d16a938a48f803248e70e5b6e8f`, terminó con `success`. Prevalidación compartida, validación sintáctica Windows, compilación completa, empaquetado y smoke nativo macOS ARM64 aprobaron. La segunda compilación desde el snapshot integrado `32c5d75` está en el workflow [#28](https://github.com/JavierGrecco/Rubrova/actions/runs/46113654281) y se mantiene pendiente hasta su conclusión.

| Trabajo | Resultado | Alcance real |
|---|---|---|
| Prevalidación local compartida | Aprobado | Suites Node/Python, contratos, scripts, configuración, listener y tests del backup |
| Validación Windows | Aprobado parcialmente | Sintaxis PowerShell; no instalación ni smoke funcional de Windows |
| Compilación del fork | Aprobado | Servidor lsFusion, cliente GWT y lógica MyCompany desde fuentes Rubrova |
| Smoke macOS ARM64 nativo | Aprobado | Java 21 ARM64, PostgreSQL 18, lsFusion/MyCompany, Tomcat y Chromium; sin Docker |
| Diagnóstico Linux nativo | Omitido | `skipped`; no es aprobación |
| Diagnóstico Docker/Linux | Omitido | `skipped`; no es aprobación |

La suite del planificador también aprobó en [run 45854940442](https://github.com/JavierGrecco/Rubrova/actions/runs/45854940442), sobre el commit anterior `c0dacb7`; el commit final `ac758d0` sólo corrigió el simulador de fallo de restauración.

## Evidencia funcional del smoke nativo

La evidencia funcional base de POS, stock y backup se conserva en [run #600](https://github.com/JavierGrecco/Rubrova/actions/runs/46108699011). La validación más reciente de runtime [run #609](https://github.com/JavierGrecco/Rubrova/actions/runs/46113654320) agregó la conciliación de reservas de recepción prevista y confirmó persistencia tras reinicio:

- Login autenticado con Chromium y navegación a Comercio → Punto de venta.
- Sondas autenticadas de inventario, compromisos de salida y recepciones con HTTP 200.
- Exportación nativa de sólo lectura, con colecciones verificadas contra fixtures sintéticas; no es aún conciliación con una base comercial real.
- Venta sintética de ARS 1.250, factura y pago en efectivo exacto; el inventario pasó de 10 a 9 unidades.
- Cierre del turno `SM/000001`, estado `CLOSED`, neto y efectivo de ARS 1.250.
- Reinicio de PostgreSQL/servidor/cliente y verificación de persistencia de factura, pago, stock, turno cerrado e incidencias.
- Segunda instancia Demo con configuración, puertos y base separada; abrió turno y encontró el artículo de muestra.
- Creación de respaldo lógico PostgreSQL; paquete y SHA-256 verificados; restauración a `rubrova_restore_ci`; la base activa `rubrova_dev` no se sobrescribió.
- Marcador de aceptación: `RUBROVA_NATIVE_POSTGRES_BACKUP_RESTORE=passed`.

El backup es **sólo PostgreSQL**. No incluye adjuntos, documentos externos, imágenes, binarios ni secretos. Tampoco existe todavía un asistente visual de restauración.

La ejecución usó `RUBROVA_NATIVE_EGRESS_BLOCKED=false` y dejó `RUBROVA_NATIVE_OFFLINE_ACCEPTANCE=not_tested`. No se certifica aún continuidad offline en macOS.

### Conciliación de cancelación de recepción prevista — run #609

| Fase | expected | planned | available |
|---|---:|---:|---:|
| Ready original, `increaseAvailableStock=NULL` | 3 | 2 | 8 |
| Misma recepción, flag `TRUE` | 3 | -1 | 11 |
| Cancelación nativa de recepción original | 0 | 2 | 8 |
| Recepción distinta Ready por 4 unidades | 4 | -2 | 12 |

- La API usó la acción nativa `Inventory.cancel`; la recepción original quedó `canceled=true` y `ready=true`, sin estar `done`. La orden generó otra recepción distinta y Ready, con demanda 4.
- La sonda entregó los mismos valores antes y después del reinicio y emitió `UI_REPLENISHMENT_RECEIPT_CANCELLATION_DIAGNOSTICS_VERIFIED=true` en ambas lecturas. El smoke general y la instancia Demo separada terminaron con sus marcadores `passed`.
- El siguiente gate incorpora comparación estricta de estas cantidades y captura `onHand` en cada etapa. La prueba de recepción Done, reversión del stock físico, put-away y costo aún no está implementada ni aceptada.

## Estado por capacidad

| Capacidad | Estado | Límite pendiente |
|---|---|---|
| Fuentes propias fijadas y compilación | Aprobado en CI | Mantener locks y revisión upstream |
| Runtime nativo macOS ARM64 | Smoke aprobado en runner | Ejecutar en el Mac físico |
| Login, navegación y POS básico | Aprobado con fixture sintético | No equivale a una jornada real |
| Venta, factura, pago y stock | Aprobado | Vuelto, medios mixtos, descuentos complejos y cancelaciones |
| Cierre básico de turno | Aprobado | Arqueo físico, diferencias e ingresos/retiros end-to-end |
| Persistencia tras reinicio | Aprobado | Recuperación integral y rollback |
| Cancelación de recepción prevista Ready | Aprobada en run #609 | Recepción Done: reversión física, put-away y costo |
| Exportación de reposición | API y fixtures aprobadas | Conciliar con base MyCompany local real |
| Planificador | Suite aprobada | Datos reales, cobertura y desempeño fuera de muestra |
| Backup lógico PostgreSQL | Creación, verificación y restore a nueva DB aprobados | Adjuntos, documentos, retención, disco externo y asistente |
| Devolución y reintegro | Componentes upstream existentes identificados | Activación del control de cantidad y recorrido E2E |
| Terminales de pago | Modelo y trazabilidad inicial | Proveedor, sandbox, hardware y homologación |
| ARCA/fiscalidad | Diseño e investigación | Integración y homologación |
| Offline macOS | Pendiente | Repetir con egress bloqueado |
| Windows nativo | Parcial | Instalación, operación, reinicio y persistencia funcional |
| Linux/Docker en último push | Omitido | Diagnóstico manual separado |
| Instalador y periféricos | Pendiente | PC limpia, lector, impresora, cajón, balanza y terminal |
| Uso productivo | No autorizado | Jornada supervisada, recuperación externa y homologación |

## Arquitectura y propiedad

- `vendor/platform/`: fuentes fijadas de lsFusion 6.2.
- `vendor/mycompany/`: fuentes fijadas de MyCompany 6.2.
- `extensions/lsfusion/`: módulos Rubrova y localización propia.
- `patches/lsfusion/`: cambios directos al motor sólo cuando una extensión no alcanza.
- `build/rubrova/pom.xml`: reactor de compilación propio.
- Runtime local prioritario: Java 21 + PostgreSQL 18 + Tomcat 9, sin Docker como requisito de ejecución.

La reposición es estrictamente de lectura: no ejecuta `fillAuto`, no crea órdenes ni altera inventario. Devoluciones, pagos y caja deben seguir usando los ledgers de MyCompany; Rubrova no debe introducir un segundo registro de existencias o efectivo.

## Próximas prioridades

1. **Cancelación de recepción completada:** completar la prueba de recepción parcial y total Done; conciliar inventario por ubicación, put-away, costo, persistencia y recepción de reemplazo sin doble contabilización.
2. **Devolución segura:** activar y probar el control de cantidad retornada contra la factura original; validar devolución parcial/total, reintegro al medio original y stock restaurado sin duplicaciones.
2. **Caja completa:** probar ingreso/retiro nativos, saldo teórico por medio y arqueo físico con diferencia registrada, responsable y hora.
3. **Prueba local en el Mac físico:** ejecutar preflight, doctor, arranque, venta, backup, restore y revisión de logs con Java 21 y PostgreSQL 18 ARM64.
4. **Continuidad offline macOS:** repetir el smoke con salida externa bloqueada y recuperación de integraciones pendientes.
5. **Windows x64:** instalación y smoke nativos completos.
6. **Backup integral:** adjuntos, documentos, manifiesto, checksums, retención, copia externa desconectable y restauración guiada en otro equipo.
8. **Reposición real:** capturar exportación autenticada de una base MyCompany local y conciliarla con sus ledgers antes de sugerir compras con datos reales.

## Protección de la rama principal

GitHub informa `protected: false` para `main`. No se debe confundir tener una sola rama con tener protección obligatoria. La protección debe activarse desde GitHub Settings con un ruleset que requiera los workflows aplicables, impida force-push y defina quién puede integrar. No se declara habilitada hasta verificarla.

## Límites de aceptación

No habilitar uso productivo hasta demostrar una jornada repetible con venta, devolución, pago/reintegro, caja, arqueo físico, stock, documentos fiscales, auditoría, modo offline, copia externa y restauración. Ningún smoke sintético sustituye esa aceptación.


## Anexo J — Plan maestro previo, preservado

> **Archivo histórico consolidado.** El contenido original se preserva; su estado está subordinado a las secciones vigentes de este manual.

**Revisión:** 26 de noviembre de 2026  
**Base técnica:** MyCompany 6.2 + lsFusion 6.2, con fuentes completas fijadas en el repositorio; Tryton 8.0 + tryton-ar 8.0 se conserva como contraste fiscal argentino, no como segundo núcleo operativo.

**Estado real:** el fork compila servidor, cliente GWT y lógica desde fuentes propias. El workflow [45855055565](https://github.com/JavierGrecco/Rubrova/actions/runs/45855055565) terminó con `success` en el SHA `ac758d01`: preflight, compilación y smoke nativo macOS ARM64 aprobados. El POS básico sintético, persistencia tras reinicio, exportación de reposición contra fixtures y backup/restore PostgreSQL a una base nueva fueron verificados. No existe aceptación productiva.

**Hito activo:** consolidar el circuito comercial y su recuperación. El backup lógico PostgreSQL ya restaura a una base nueva sin sobrescribir la activa, pero aún no incluye adjuntos/documentos ni tiene asistente guiado. El puente de reposición sigue siendo sólo lectura y falta conciliarlo con una base MyCompany real. El siguiente bloque funcional reutiliza los módulos nativos de devolución/reintegro y caja de MyCompany, comenzando por activar y probar el límite de cantidad devuelta contra la factura original.

**Límites pendientes:** devoluciones/reintegros E2E, arqueo físico y diferencias de caja, ingresos/retiros probados, vuelto y pagos mixtos, ARCA/adquirentes reales, exportación conciliada con base real, offline macOS, Mac físico, Windows nativo, instalación limpia y backup portable completo.

## 1. Decisión ejecutiva

Rubrova no se debe desarrollar alrededor del seguimiento de envíos ni como una colección de integraciones. El centro es la **operación y gestión del negocio**.

La experiencia empieza en el POS, pero el POS tiene que usar desde el primer día datos y reglas del sistema de gestión: catálogo, precios, clientes, stock, pagos, caja, devoluciones y estado fiscal. Después se completa el ERP administrativo, se consolida contabilidad y costos, y recién entonces se construyen los análisis de gestión con resultados confiables.

La secuencia aprobada para dirigir el trabajo es:

1. **Operación comercial y POS:** vender, cobrar, devolver, abrir/cerrar caja y dejar el stock correcto.
2. **ERP de gestión:** productos, clientes, proveedores, compras, recepción, inventario, costos, cuentas corrientes, depósitos y sucursales.
3. **Contabilidad y fiscalidad argentina:** libro contable, impuestos, ARCA, comprobantes, conciliación, bancos, cuentas por cobrar/pagar y cierres.
4. **Reportes y control de gestión:** ventas, costos, márgenes y rentabilidad por producto/marca/canal/área/cliente; ficha 360, RFM, retención, compras, stock, caja y finanzas.
5. **Capacidades sectoriales y crecimiento:** producción, recetas, lotes, vencimientos, mayorista, distribución, servicios B2B y contratos.
6. **Canales externos:** ecommerce, Mercado Libre, WhatsApp, delivery y otras fuentes de pedidos.
7. **Logística avanzada:** fulfillment, agregadores, transportistas, etiquetas y seguimiento unificado.

No significa postergar toda la administración hasta terminar el POS: las dimensiones de negocio, centros de costo, sucursal, canal, cliente, depósito, trazabilidad y reglas de precios deben estar en el modelo inicial. Lo que se posterga es la profundidad funcional de cada área, no los cimientos que después serían caros de corregir.


### Decisión técnica para comenzar (20/11/2026)

El primer piloto será MyCompany 6.2: su código ya contiene Retail POS, sesiones, pagos mixtos, devoluciones, inventario, costos, compras y facturación dentro de una suite integrada. El tag y commit están fijados en el lock de plataforma. La suite comparte servidor y base, por lo que se evaluará como una aplicación integrada, no como microservicios.

Tryton 8.0 con el conjunto argentino fijado se mantiene como contraste para fiscalidad, comprobantes y recuperación. ERPNext 16 queda en reserva; no se mantendrán tres implementaciones activas en paralelo. La extensión Rubrova se carga por encima de MyCompany y los árboles fuente completos están vendorizados. CI ya probó venta en efectivo, factura/pago persistidos, salida de stock y cierre básico en la instancia efímera. La localización sigue en ampliación y debe superar el smoke actualizado; todavía faltan devoluciones, pagos mixtos/vuelto, ARCA, hardware, modo offline, persistencia tras reinicio, exportación y restauración en una instalación de uso. El plan detallado está en [Inicio de implementación](IMPLEMENTATION_START.md).

## 2. Qué tiene que ser la primera entrega

La primera entrega no es una demo de caja ni un CRUD de artículos. Es un **circuito comercial completo y repetible**, inicialmente en una sucursal y con datos sintéticos:

1. Alta/importación de un producto con código de barras, unidad, variante y precio.
2. Consulta del artículo por código o búsqueda desde el POS.
3. Carrito editable: agregar, quitar y cambiar cantidades antes de iniciar el cobro.
4. Recalcular descuentos, promociones, impuestos y total sin modificar ventas anteriores.
5. Asociar un cliente cuando corresponda, sin forzar una ficha para cada consumidor de mostrador.
6. Comprobar disponibilidad y reservar o confirmar el movimiento de stock con la autoridad del inventario.
7. Cobrar en efectivo, calcular vuelto exacto y admitir más de un medio de pago.
8. Confirmar el turno de caja, el movimiento de efectivo y el resultado de cada pago.
9. Registrar la venta y conservar ticket, voucher y documento fiscal como documentos diferentes.
   - Política de impresión: efectivo y transferencia verificada en impresora térmica de caja; QR/tarjeta preferentemente en terminal inteligente con ticket detallado generado por Rubrova y voucher; impresora de caja como respaldo si el modelo no admite impresión personalizada. Evitar duplicados y permitir reimpresión auditada.
10. Cerrar o reiniciar el POS/servicio y demostrar que la operación confirmada no se pierde ni se duplica.
11. Devolver parcial o totalmente una venta, vinculando la operación original y dejando los movimientos compensatorios.
12. Consultar un cierre básico: ventas netas, devoluciones, medios de pago, efectivo esperado, diferencia de caja y unidades vendidas.
13. Crear una copia portable verificable, sin cifrado propio de Rubrova, y restaurarla en una instalación Windows limpia o en una PC de reemplazo, verificando ventas, pagos, caja, stock, costos, documentos y auditoría antes de habilitar el uso.

**Para dar por terminada esta entrega:** cada total debe poder reproducirse; ventas, pagos, caja, inventario y fiscalidad deben conciliar; los errores y estados pendientes deben ser visibles; y la caja debe poder usarse con teclado, lector y pantalla táctil. No se declara una venta cobrada porque el POS haya mostrado una pantalla de éxito o porque el cliente presente una captura.

## 3. Fundaciones que se incorporan desde el primer día

Aunque se implementen progresivamente, estas dimensiones deben existir desde el comienzo para evitar migraciones destructivas:

- Organización y entidad legal; sucursal, caja, depósito, ubicación, usuario, rol y dispositivo.
- Producto/servicio, variante, código, unidad de medida, conversión, precio, costo, impuesto y proveedor.
- Marca y segmento comercial configurable por categoría (primera/líder, segunda, económica, propia o alternativa), unidad comparable, historial de precios/costos y vigencias.
- Historial de disponibilidad y quiebres de stock, cambios de surtido, promociones y períodos sin operación para distinguir demanda observada de demanda censurada.
- Cliente y proveedor; persona/empresa, CUIT cuando corresponda, condiciones comerciales, crédito y cuenta corriente.
- Unidad de negocio, canal, sucursal, centro de costo y proyecto como dimensiones distintas.
- Pedido, venta, pago, movimiento de stock, sesión de caja, comprobante fiscal y despacho como hechos distintos.
- Identificador externo, correlation ID, clave de idempotencia, auditoría y estado de sincronización.
- Tiempos de ocurrencia, registro y vigencia; historial de precio, marca/segmento, presentación, disponibilidad y costo; snapshots por línea; detalle de cajero/turno/caja, intentos y liquidaciones de pago, promociones, reclamos y devoluciones.
- Una clasificación separada de área, canal, formato sectorial, sucursal, depósito y método de cumplimiento. La matriz detallada de captura está en [Captura de datos y base analítica](DATA_CAPTURE_AND_ANALYTICAL_FOUNDATION.md).
- Política de respaldo desde el primer uso: copia completa portable, puntos incrementales, documentos/adjuntos, configuraciones y auditoría; secretos excluidos del paquete y re-vinculados por separado; restauración a equipo limpio.
- Fecha/hora, moneda, tipo de cambio, política de redondeo y fotografía de las condiciones aplicadas a la operación.

Una venta puede incluir líneas de áreas diferentes. La dimensión económica debe guardarse a nivel de línea cuando corresponda; el consolidado no debe duplicar ingresos, stock ni costos internos.

## 4. Arquitectura objetivo y límites de reutilización

Rubrova debe ser una **composición de módulos y servicios de dominio con responsabilidades reales**, no una aplicación propia gigante ni un conjunto de microservicios diminutos.

Los límites que se deben respetar son:

| Dominio | Qué posee | Prioridad de construcción |
|---|---|---|
| Identidad y organización | Usuarios, roles, permisos, entidades, sucursales, cajas y dispositivos | Fundación |
| Catálogo y precios | Productos, variantes, códigos, unidades, listas, reglas y vigencias | Fundación |
| Clientes y proveedores | Maestros, contactos, condiciones, crédito y cuentas de relación | Inicial |
| POS, pedidos y ventas | Carrito, pedido, venta, devoluciones, estados comerciales y ticket | Primera entrega |
| Inventario y almacenes | Ledger de stock, reservas, ubicaciones, lotes, conteos y disponibilidad | Primera entrega |
| Pagos y caja | Intentos, asignaciones, efectivo, vuelto, turnos, arqueos, reembolsos y liquidaciones | Primera entrega |
| Compras y abastecimiento | Órdenes, recepción, costos de compra, proveedores y reposición | Segunda entrega |
| Contabilidad y fiscal | Asientos, períodos, cuentas, impuestos, ARCA, comprobantes y conciliación | Segunda entrega; homologación antes de operar fiscalmente |
| Inteligencia y reportes | Métricas, proyecciones de lectura, dashboards y pronósticos | Reportes básicos iniciales; BI avanzado después de validar costos |
| Producción y servicios | Recetas/BOM, órdenes, consumos, rendimiento, mermas, contratos y SLA | Expansión sectorial |
| Canales e integraciones | Adaptadores, webhooks, importación/exportación y bandejas Inbox/Outbox | Según necesidad; ecommerce después del núcleo |
| Logística y fulfillment | Preparación, bultos, entrega, booking, guías, operadores y tracking | Modelo básico temprano; conectores y tracking al final |

Los servicios propios de Rubrova se comunican por API/eventos versionados, tienen datos y credenciales propios y se pueden desplegar/actualizar/recuperar sin actualizar todo Rubrova. Una suite integrada elegida como núcleo mantiene sus módulos internos dentro de su límite de aplicación y se consume sólo mediante interfaces soportadas; no se simula una independencia que no existe ni se permite acceso SQL cruzado desde otros módulos.

**No se exige un proceso por cada tabla o pantalla.** Se definen límites por consistencia y propiedad del dato. Las operaciones que deben ser inmediatas (por ejemplo, confirmar una reserva de stock) se resuelven en el servicio propietario. Las tareas asíncronas se implementan con Outbox/Inbox, mensajes durables e idempotencia. El número de tecnologías se mantiene pequeño.

Un ERP existente puede evaluarse como núcleo operativo integrado. Sus módulos internos no se describen como microservicios si comparten servidor, base o migraciones. Puede adoptarse si el conjunto completo forma una unidad operativa útil, es la autoridad única de los dominios que cubre y supera las puertas de uso, extensión, exportación, backup/restore, seguridad y actualización. Los componentes de Rubrova que queden fuera se aíslan por contratos y no duplican los datos del núcleo.

**Regla para elegir entre una suite integrada y servicios independientes:** una base POS+ERP existente puede adoptarse como **núcleo operativo integrado** aunque sus módulos compartan servidor, base de datos o ciclo de actualización. Esa integración no se llamará microservicios. Para nuestro uso privado local puede ser la opción más segura y eficiente si completa bien el circuito, mantiene una única autoridad para ventas, pagos/caja, inventario, compras, costos y contabilidad, tiene extensiones/API soportadas, exportación íntegra, backup y restauración en otro equipo, permisos auditables y una ruta de actualización razonable. La base compartida se registra como trade-off de acoplamiento y actualización, no como rechazo automático. Los servicios propios de Rubrova se separan sólo cuando exista una necesidad probada (por ejemplo, analítica de lectura, adaptadores o logística) y consumen contratos/exportaciones soportados; nunca replican el ledger ni escriben en tablas privadas. Se descarta la suite si no permite recuperar/exportar los datos, obliga a mantener autoridades duplicadas, requiere cambios inseguros del núcleo, impide controles críticos o no supera los escenarios operativos.


### Composición de referencia para las brechas que Rubrova deba desarrollar

La siguiente tabla expresa límites lógicos y posibles unidades propias de Rubrova; **no obliga a dividir en procesos separados una suite POS+ERP que se elija como núcleo integrado**. Si el candidato resuelve ventas, inventario, compras, pagos/caja y contabilidad dentro de una aplicación, esa aplicación será la autoridad de esos dominios. Sólo se extraerá un servicio cuando exista una razón operativa y una API/contrato estable. La prioridad es una instalación local recuperable y coherente, no multiplicar procesos.

| Unidad desplegable | Autoridad | Incluye al inicio |
|---|---|---|
| Gateway local | Entrada y enrutamiento, sin ser dueño de ventas/stock/dinero | Autenticación de dispositivo, routing, permisos de acceso, rate limits y correlation ID |
| Identidad y organización | Usuarios, roles, entidad, sucursal, caja, depósito y dispositivos | Administración básica de usuarios y contexto operativo |
| Catálogo y precios | Artículos, variantes, códigos, unidades, listas y reglas vigentes | Importación básica, búsqueda y snapshot de precios |
| POS / Ventas | Carrito, pedido, venta, líneas, descuentos y devoluciones | Interfaz de caja y estados comerciales |
| Inventario | Ledger, reservas, disponibilidad, movimientos y conteos | Reserva atómica, salida de venta y devolución |
| Pagos y Caja | Intentos de pago, medios, efectivo, vuelto, turnos, arqueos y reembolsos | Efectivo, medios manuales y un adaptador de terminal sólo cuando esté probado |
| Fiscal | Numeración fiscal, comprobantes, ARCA, notas y estados inciertos | Contrato y homologación; no se considera productivo hasta superar las pruebas fiscales |

Clientes/proveedores pueden comenzar dentro de una unidad de Maestros/Relaciones si la plataforma elegida lo exige; deben conservar identificadores y contratos propios para separarlos después sin migración destructiva. Compras, contabilidad general y BI se incorporan en las siguientes entregas, sin crear procesos vacíos sólo para completar un diagrama.

**Flujo coordinado de una venta:**

1. El POS consulta Catálogo/Precios y conserva la fotografía de artículo, precio, impuesto y promoción aplicada.
2. Ventas registra un carrito/operación con clave idempotente y solicita a Inventario una reserva con cantidad y versión esperada.
3. Si la reserva no se confirma, el checkout ofrece alternativas; no inicia el cobro por una unidad no reservada según la política.
4. Pagos procesa cada medio. Una respuesta incierta queda pendiente de consulta/conciliación y no permite enviar otro cobro a ciegas.
5. Cuando se cumplen las reglas comerciales y de pago, Ventas confirma la operación; Inventario transforma la reserva en movimiento definitivo mediante una operación idempotente.
6. Fiscal recibe el evento y emite/consulta el comprobante según la obligación fiscal; un fallo de ARCA no borra la venta ni genera doble factura.
7. Caja cierra el turno con cobros, vuelto, retiros, ajustes autorizados y diferencias conciliadas.

Cada unidad tiene almacenamiento y migraciones propios. En instalaciones pequeñas se pueden co-alojar en una misma máquina/instancia física, pero con bases o esquemas, roles, credenciales y despliegues separados. La comunicación es por APIs versionadas y eventos Outbox/Inbox, no por SQL cruzado.



## 5. Selección de plataformas: qué probar y qué no asumir

Las plataformas se comparan por el circuito POS + gestión que realmente necesitamos, no por la cantidad de módulos de su página de inicio. La prueba debe medir instalación, caja, inventario, reportes, localización argentina, APIs, extensión, portabilidad, recuperación, experiencia y costo de mantenimiento.

### Candidatos de primera evaluación

| Candidato | Por qué merece prueba | Riesgo/condición | Prioridad |
|---|---|---|---|
| **ERPNext 16 / Frappe 16** | Cobertura amplia de ERP, compras, inventario, manufactura, contabilidad, dimensiones y POS con perfiles, depósitos, impuestos y pagos | El POS debe medirse con una jornada real y hardware; stack y operación más pesados; localización argentina y adaptación fiscal deben probarse. Sus apps comparten el site/bench y persistencia: no equivale a microservicios. | Primera ronda |
| **MyCompany 6.2 / lsFusion** | Cobertura integrada de Retail POS, ventas, CRM, compras, inventario, fabricación, facturación y RR. HH.; módulos extensibles | Todos los módulos de una instalación comparten base. Verificar API, usabilidad real de caja, Argentina/ARCA, instalación y recuperación. No considerarlo arquitectura distribuida por ser modular. | Primera ronda |
| **Tryton 8.0 + tryton-ar 8.0** | ERP/POS con PostgreSQL; la localización cubre plan contable, CUIT/padrón, facturación WSFE/WSFEX, bancos, vouchers, cheques y reportes | Hay ocho ramas argentinas coordinadas con manifiestos 8.0.0/8.0.1 y tests. `sale_point` 8.0 cubre la operación minorista. Los módulos comparten servidor/base; no son microservicios independientes. Tryton 8.2 queda como actualización posterior, condicionada al port. | Primera ronda condicionada a instalación y pruebas |
| **Dolibarr 24.0.3** | CRM/ERP, API REST, hooks y triggers; TakePOS y módulos extensibles; posible camino de instalación más sencillo | Medir profundidad del POS, gestión de costos, producción y la localización argentina. Sus módulos también comparten una aplicación/base. | Filtro corto / alternativa |
| **Posnic 1.9.2** | POS dedicado, ventas, compras, clientes, caja, catálogo e inventario | No cubre el ERP integral; revisar AGPL, MongoDB SSPL y componente comercial de gráficos; orientado a reglas fiscales de India, no Argentina; su prueba offline pública es limitada y el paquete macOS no está resuelto. | Referencia POS, no base principal |

No se declara un ganador antes de instalar y recorrer la misma prueba. El filtro documental reduce candidatos; las pruebas reproducibles deciden.

### Hallazgos específicos que cambian la evaluación

- **ERPNext:** su POS Profile configura empresa, depósito, medios de pago, lista de precios, impuestos y cuentas. Su POS puede actualizar stock y alimentar contabilidad, admite varios medios de pago y ofrece reportes/dimensiones. Esto lo hace un candidato fuerte para demostrar rápido el circuito completo; no prueba por sí solo velocidad, experiencia de caja, terminales ni fiscalidad argentina.
- **MyCompany:** su cobertura funcional es muy amplia y el POS retail forma parte de la distribución. La base compartida es una restricción de arquitectura, no un detalle menor.
- **Tryton:** probar primero la serie 8.0 junto con las ramas argentinas 8.0 coordinadas. El POS oficial `sale_point` cubre ventas minoristas, pagos, vuelto, sesiones y efectos de stock/contabilidad. La localización 8.0 aporta plan contable, CUIT/padrón, WSAA/WSFE, comprobantes, bancos, pagos/cheques y reportes. Tryton 8.2 es más reciente, pero requiere adaptar y revalidar ese conjunto; no actualizar antes de completar una prueba funcional y fiscal en 8.0.
- **ARCA para Tryton:** ver el [lock reproducible del conjunto tryton-ar 8.0](TRYTON_ARGENTINA_8_0_LOCK.md). Incluye `account_invoice_ar` 8.0.1, `account_ar`, `party_ar`, `bank_ar`, vouchers, cheques, reportes y `sale_pos_ar` 8.0.0/8.0.1. `account_invoice_ar` incluye escenarios WSFE, FCE, WSFEX y recuperación; `party_ar` depende de `pyafipws` (LGPL-3). Instalar las ocho ramas juntas, fijar commits, ejecutar sus tests y homologar antes de confiarle emisión. La documentación histórica de instalación contiene referencias antiguas, por lo que mandan los manifiestos, dependencias y pruebas del código 8.0.
- **Odoo argentino:** el addon público l10n_ar cubre la localización contable base; no es el emisor WSFE por sí solo. La documentación menciona l10n_ar_edi, pero su código no apareció en el repositorio Community inspeccionado. El addon comunitario disponible para WSAA/WSFE se declara Beta. OCA l10n-argentina 19.0, al momento de la revisión, no contenía addons instalables.
- **Bigcapital:** conservar como candidato contable especializado sólo si la contabilidad nativa de los finalistas no alcanza. No sumar un segundo libro mayor ni otro inventario.

## 6. Cómo decidir: pruebas comparables y puertas obligatorias

Antes de ejecutar el protocolo completo, hacer un filtro rápido. ERPNext, MyCompany y Tryton 8.0 + tryton-ar 8.0 pasan por el mismo circuito corto; como máximo dos finalistas pasan a la evaluación profunda. Tryton 8.0 debe superar instalación conjunta, tests de los ocho módulos y homologación fiscal.

**Puertas obligatorias** (no compensables con puntaje):
1. Fuente, versión y licencia verificables de todos los componentes necesarios.
2. Instalación reproducible y operación local sin depender de un servicio cloud propietario.
3. Exportación de datos, backup y restauración en una instancia limpia.
4. APIs/contratos o mecanismos soportados; nada de integrarse escribiendo tablas privadas.
5. Una autoridad única por dato; sin duplicar ventas, pagos, stock, comprobantes o ledger.
6. POS completo: carrito editable, venta por código/peso, pagos, vuelto, turnos, devolución y auditoría.
7. Recuperación tras desconexión y terminación abrupta del proceso.
8. Camino argentino concreto: impuestos, CUIT, tipo de comprobante, punto de venta, ARCA/homologación y conciliación.
9. Interfaz en español, permisos por rol y experiencia viable para cajero y administrador.

**Ponderación después de superar las puertas:**

| Criterio | Peso |
|---|---:|
| POS y flujo de ventas/caja: velocidad, facilidad, devoluciones, pagos y hardware | 25% |
| ERP diario: catálogo, clientes/proveedores, compras, stock y costos | 20% |
| Contabilidad, fiscalidad y adaptación argentina | 15% |
| Arquitectura, APIs, extensibilidad y separación de datos | 15% |
| Reportes, dimensiones de negocio y trazabilidad hasta el movimiento | 10% |
| Confiabilidad, offline, backup, restore y actualización | 10% |
| Usabilidad administrativa y mantenimiento de la instalación | 5% |
| **Total** | **100%** |

El puntaje es evidencia de una prueba, no una preferencia subjetiva. Una plataforma que no supere una puerta se descarta para esa responsabilidad aunque tenga buen promedio.

### Circuito común de evaluación

- Catálogo: importación, variantes, códigos, unidad y peso.
- POS: escaneo, búsqueda, carrito editable, descuentos, impuestos, efectivo, vuelto y pago mixto.
- Caja: apertura, fondo inicial, movimientos, arqueo, cierre y diferencia.
- Ventas: contado, cuenta corriente, cancelación, devolución parcial/total y nota de crédito.
- Stock: reserva, salida, devolución, compra, recepción parcial, costo y conteo.
- ERP: proveedor, cliente, lista de precio, crédito, cuenta corriente y permisos.
- Finanzas: diarios, asiento, cuenta por cobrar/pagar, bancos y reportes.
- Argentina: CUIT, condiciones IVA, comprobantes A/B/C/E cuando correspondan y homologación ARCA.
- Robustez: proceso terminado abruptamente, red caída, reintento, webhook duplicado y restauración.
- Gestión: ventas por día/caja/operador/producto/área, stock, costo, margen y conciliación.

Los escenarios P01–P67 existentes siguen vigentes; la prioridad de ejecución se organiza por este circuito, no por el orden numérico ni por la facilidad de una integración.

## 7. Construcción e integración por entregas

### Entrega 0 — Seleccionar el núcleo (ahora)

- Fijar referencias: ERPNext 16, MyCompany 6.2, Tryton 8.0 + ocho módulos tryton-ar 8.0 y Dolibarr 24.0.3. Mantener Tryton 8.2 como objetivo de actualización posterior.
- Preparar laboratorio reproducible para cada candidato, sin datos reales ni credenciales productivas.
- Reutilizar el dataset sintético existente y ampliar los casos POS, inventario, caja y contabilidad.
- Probar ERPNext, MyCompany y Tryton 8.0 + localización argentina alineada con el mismo circuito POS+ERP; usar Dolibarr como filtro de menor complejidad. Sólo dos finalistas pasan a la evaluación profunda.
- Registrar capturas, tiempos, pasos, errores, salida exportada, licencias, hashes y resultados.
- Decidir qué capacidades del núcleo serán plataforma externa encapsulada, qué componentes se integran como servicios independientes y qué brechas requieren código propio.

**Salida:** decisión sustentada sobre el primer núcleo operativo; no se construyen todavía más módulos sobre una plataforma no seleccionada.

### Entrega 1 — POS operativo con el mínimo de gestión real

El primer despliegue implementa el flujo sobre las unidades del apartado anterior. Si un candidato externo cubre una parte completa, se encapsula detrás de su API y se mantiene su propia autoridad; no se convierte su base compartida en una base global de Rubrova.

- Identidad, roles, organización, sucursal, caja y depósito básicos.
- Catálogo, precios, variantes, códigos, unidades y clientes.
- Carrito y checkout de mostrador; efectivo, vuelto y medios mixtos.
- Pagos/caja, turnos, arqueos, devoluciones y anulaciones.
- Inventario con reservas y ledger; compras/recepción inicial para que exista costo de stock.
- Ticket propio, comprobante fiscal por estado separado y auditoría.
- Adaptador inicial para lector/impresora; terminal física sólo después del sandbox del adquirente.
- Panel operativo de cierre, venta neta y conciliación.

**Salida:** una jornada de prueba repetible, sin duplicados ni diferencias inexplicadas, con recuperación probada.

### Entrega 2 — ERP administrativo y control de inventario

- Artículos, listas, proveedores, clientes empresariales, condiciones y cuentas corrientes.
- Solicitud/orden de compra, recepción total/parcial, devoluciones a proveedor y costos accesorios.
- Múltiples depósitos, transferencias, conteos, ajustes autorizados, lotes y vencimientos según perfil.
- Métodos de valuación de inventario y costo histórico/reposición.
- Presupuestos, límites de crédito, aprobaciones, documentos y vencimientos.
- Importación masiva y validación de datos, sin fusionar automáticamente coincidencias dudosas.

**Salida:** compras, recepciones, stock, costo y ventas reconcilian; los reportes pueden explicar de dónde viene cada saldo.

### Entrega 3 — Contabilidad y Argentina

- Libro mayor y submayores; cuentas por cobrar/pagar; bancos y conciliaciones.
- Períodos, cierre, centros de costo y dimensiones por unidad de negocio, sucursal y canal.
- Impuestos, tipos de comprobante, numeración y punto de venta.
- ARCA en homologación con consulta/recuperación ante timeout y estados inciertos.
- Facturas, notas de crédito/débito, pagos, retenciones/percepciones según la operatoria real.
- Exportación al estudio/ERP que se use (Tango, Catedral, Bejerman, Xubio, Colppy u otros), con lotes idempotentes y conciliación.

**Salida:** ventas, stock, pagos, impuestos y ledger cuadran; no hay doble emisión ni asientos sin origen.

### Entrega 4 — Reportes de gestión y analítica

Primero usar los reportes nativos de la plataforma elegida y validar el Stock Ledger, la valuación y los reportes de utilidad bruta contra movimientos. Después construir read models analíticos de sólo lectura. DuckDB es la primera opción a probar para snapshots/Parquet; Metabase o Superset se comparan sólo si hay necesidad demostrada de BI multiusuario. La plataforma POS+ERP debe superar P49 y preservar datos históricos exportables para BI. StatsForecast 2.1.1 es la primera biblioteca de forecasting a evaluar mediante un benchmark walk-forward reproducible sobre series sintéticas regulares e intermitentes, comparada con naive, seasonal naive y promedios móviles; MLForecast sólo si variables exógenas e historial mejoran el backtesting; HierarchicalForecast queda para reconciliar agregados en una etapa posterior. DemandSense se inspecciona como referencia MIT de demanda intermitente y escenarios, no como motor de producción; DemandOS se estudia como referencia de diseño; la ausencia de licencia no permite copiar/modificar su código sin autorización. La segmentación de primeras/segundas marcas y el análisis de sustitución se implementan en el dominio Rubrova, no con una etiqueta ABC ni un notebook externo. Todas las herramientas analíticas trabajan sobre datos conciliados y no escriben en los ledgers transaccionales. Ver [Inteligencia de demanda, rentabilidad y marcas](DEMAND_AND_MARGIN_INTELLIGENCE.md).

Requisitos obligatorios de inteligencia comercial:

- Seguimiento diario, semanal, mensual, trimestral y por estación del hemisferio sur.
- Alertas tempranas de crecimiento, aceleración, desaceleración, estancamiento y caída por SKU, familia, marca, sucursal y canal.
- Pronóstico previo a cada trimestre/estación, con rangos, confianza, historial disponible, calendario y factores relevantes; comparar baselines y métodos de series regulares/intermitentes, ejecutar backtesting temporal y declarar cobertura/limitaciones. El benchmark mensual de referencia queda en scripts/forecasting y el dataset correspondiente en docs/fixtures.
- Ajuste por quiebres de stock, disponibilidad, promociones, precios y surtido.
- Rentabilidad por producto/marca: ganancia absoluta, margen porcentual, contribución neta de costos variables, costo de reposición, GMROI y capital inmovilizado.
- Matriz de alta/baja venta versus alta/baja rentabilidad.
- Clasificación configurable y con vigencia histórica de primeras marcas, segundas, económicas, propias y alternativas por categoría; medir participación por unidades, tickets, ventas netas, ganancia y contribución, precio comparable por unidad y sustitución con control de faltantes/promociones.
- Detección de sustitución y cambios de preferencia entre segmentos.
- Simulación de compras, precios y promociones; toda ejecución requiere aprobación.
- Backtesting y medición de error/sesgo de pronósticos.

Orden de informes:

1. Cierre diario: ventas netas, cantidad de tickets, ticket promedio, descuentos, devoluciones, medios de pago y diferencias de caja.
2. Ventas: producto, variante, marca, categoría, cajero, cliente, sucursal, canal y área.
3. Inventario: disponible, reservado, en tránsito, rotación, cobertura, quiebre, excedente, vencimiento y antigüedad.
4. Costos y rentabilidad: costo vendido, margen bruto, contribución después de comisiones/envíos, precio de reposición y GMROI.
5. Compras/proveedores: plazo, cumplimiento, costo, diferencias y propuestas de reposición.
6. Finanzas: caja, bancos, cuentas por cobrar/pagar, mora, flujo de caja y resultados.
7. Áreas: minorista, ecommerce, mayorista/distribución y servicios, además del consolidado.

Cada métrica documenta fórmula, fuente, filtros, fecha de actualización, manejo de datos faltantes y posibilidad de navegar al documento/movimiento de origen. No publicar margen si el costo está ausente o desactualizado sin mostrar esa limitación.

**Salida:** indicadores que concilian con el sistema transaccional y no bloquean el POS.

### Entrega 5 — Perfiles sectoriales y expansión comercial

- Gastronomía/panadería/rotisería: recetas, BOM, rendimiento, merma, producción por tandas, comandas, cocina y vencimientos.
- Mayorista/distribución: mínimos, múltiplos, escalas, listas por cliente, crédito, entregas parciales y costo de servir.
- Servicios B2B: cotización, contratos versionados, recurrencia, SLA, agenda, órdenes de trabajo, materiales, horas y rentabilidad.
- Multiárea: reglas y permisos por unidad, reportes por línea y consolidación sin ingresos internos ficticios.

**Salida:** los perfiles reutilizan los mismos contratos y datos base, sin duplicar POS, clientes o inventario.

### Entrega 6 — Omnicanalidad e integraciones

- Ecommerce, pedidos por WhatsApp, marketplaces y delivery.
- Integrar un canal por vez, empezando por el que tenga demanda real y documentación/sandbox.
- Importar pedido/pago/devolución/comisión con IDs externos e idempotencia.
- Evitar doble emisión fiscal y sobreventa; preservar quién es la autoridad del pedido, pago y stock.

Spree y Saleor quedan como candidatos para canal ecommerce, no como ERP/POS principal. PowerSync se prueba para lectura/tareas offline no conflictivas, no para decidir quién vende la última unidad.

**Salida:** los pedidos externos se concilian con ventas, pagos, impuestos y stock sin duplicados.

### Entrega 7 — Logística avanzada

- Fulfillment independiente de la venta desde el modelo inicial.
- Primero retiro y entrega propia/manual.
- Después Andreani, Correo Argentino PAQ.AR y OCA según credenciales y pruebas de QA.
- Vía Cargo mediante tracking externo hasta confirmar API operativa; Kangu sólo si se verifica servicio argentino.
- Agregadores, tarifas, etiquetas, webhooks, seguimiento, reclamos e indicadores logísticos.

**Salida:** ningún transportista controla la venta ni el inventario maestro; cada guía y evento conserva el vínculo al pedido y a la entrega.

## 8. Estrategia de reutilización según la fase

| Necesidad | Candidato | Momento | Qué no delegar |
|---|---|---|---|
| POS + ERP base | ERPNext, MyCompany, Tryton, Dolibarr | Entrega 0 | Decisión de arquitectura y prueba de caja |
| POS específico | POS incluido; Posnic sólo referencia | Entrega 0–1 | Fuente única de stock, pagos y venta |
| Hardware | QZ Tray / pos-toolkit | Entrega 1 | Reglas comerciales y autorización del pago |
| Fiscal argentina | Addons Tryton/Odoo verificados; arca-sdks / LaPyme / pyafipws según stack | Entrega 0–3 | Idempotencia, conciliación y estado fiscal final |
| Importación/normalización | OpenRefine, Frictionless, RapidFuzz, python-stdnum, Pint | Entrega 1–2 | Aprobación/fusión humana de registros ambiguos |
| Contabilidad especializada | Nativa del ERP; Bigcapital sólo como alternativa completa | Entrega 0–3 | Dos libros mayores simultáneos |
| Analítica | Reportes nativos; DuckDB; Metabase/Superset | Entrega 4 | Escrituras sobre ledgers operativos |
| Producción | Módulos de fabricación del núcleo; InvenTree/OCA sólo si encajan | Entrega 5 | Segundo dueño de stock |
| Ecommerce | Spree o Saleor, uno como máximo | Entrega 6 | Autoridad del catálogo, precio e inventario |
| Offline | Capacidades nativas, después PowerSync si aporta valor | Entrega 1–6 | Reservas/stock sin coordinación |
| Logística | Adaptadores directos, Karrio/agregador si conviene | Entrega 7 | Venta, cobro y stock maestro |
| Observabilidad/SSO | Logs nativos primero; OpenTelemetry/Grafana/Keycloak si la escala lo exige | Cuando haya varios servicios | Operación básica y permisos del dominio |

Regla general: primero capacidades nativas y extensiones soportadas; luego aplicación de dominio externa; después biblioteca/SDK; por último desarrollo propio de la brecha. Registrar tag/commit, licencia de cada componente y dependencia, pruebas, backup, exportación y costo de actualizar.

## 9. Criterios de terminado por entrega

Ninguna entrega se cierra por tener pantallas o completar un README. Requiere:

- Flujo principal, errores y estados pendientes documentados.
- Pruebas unitarias, integración, contrato y end-to-end según alcance.
- Permisos, auditoría y aislamiento verificados.
- Idempotencia para comandos reintentables y webhooks.
- Concurrencia de stock y caja controlada.
- Backup y restauración probados; actualización y rollback definidos.
- Rendimiento medido en caja y reportes sin bloquear la operación.
- Textos y errores en español, experiencia accesible y documentación de uso.
- Dependencias, licencias, hashes y avisos inventariados.
- Evidencia de pruebas y limitaciones conocidas; nada se marca aprobado sin ejecutar.

## 10. Qué queda deliberadamente fuera del inicio

No construir primero tracking multioperador, ecommerce complejo, asistente con IA, pronósticos avanzados, dashboards sofisticados, WMS completo, nómina, infraestructura de Kubernetes/Kafka ni numerosos microservicios. Los pronósticos avanzados y tableros quedan diferidos a Entrega 4, pero sus datos fuente se capturan desde el POS/ERP y sus pruebas se preparan con fixtures. Tampoco elegir Bigcapital, InvenTree, PowerSync, Metabase, Superset, Keycloak o Grafana sólo porque existan.

Cada uno podrá entrar cuando una brecha concreta y medible justifique su costo de instalación, integración, actualización y soporte.

## 11. Decisiones que necesitamos cerrar con evidencia

1. ¿Qué candidato permite la mejor experiencia POS y el circuito de ventas/caja/inventario sin parches invasivos?
2. ¿Cuál cubre el ERP diario y los cálculos de costos con menos adaptación?
3. ¿Qué límites de servicio se pueden mantener sin convertir un ERP integrado en la base de todos los dominios?
4. ¿Existe localización argentina mantenida y compatible con la versión exacta? ¿Qué parte requiere un servicio fiscal propio?
5. ¿Se puede exportar y restaurar sin dependencia del proveedor?
6. ¿Cuánto cuesta mantener las extensiones en cada actualización?

La decisión no se tomará por cantidad de funciones ni por estrellas de GitHub. Se elegirá la composición que complete mejor el circuito operativo, respete límites de datos, sea recuperable y tenga el menor costo total de adaptación y mantenimiento.

## Referencias principales

- [ERPNext — POS Profile](https://docs.frappe.io/erpnext/pos-profile)
- [ERPNext — Point of Sale](https://docs.frappe.io/erpnext/point-of-sale)
- [ERPNext — Accounting Introduction](https://docs.frappe.io/erpnext/accounting-introduction)
- [ERPNext — Accounting Dimensions](https://docs.frappe.io/erpnext/accounting-dimensions)
- [Tryton 8.0 — Sale Point](https://docs.tryton.org/8.0/modules-sale-point/design.html)
- [Tryton 8.2 — Sale Point, actualización posterior](https://docs.tryton.org/8.2/modules-sale-point/design.html)
- [Localización argentina Tryton — ramas 8.0](https://github.com/tryton-ar)
- [Tryton 8.2 — Accounting releases](https://docs.tryton.org/8.2/modules-account/releases.html)
- [MyCompany 6.2](https://github.com/lsfusion-solutions/mycompany/releases/tag/6.2)
- [Dolibarr — API, triggers and hooks](https://www.dolibarr.org/presentation-api.php)
- [Estrategia reuse-first](REUSE_FIRST_IMPLEMENTATION_STRATEGY.md)
- [Evaluación de plataformas](PLATFORM_EVALUATION.md)
- [Requisitos del POS](POS_REQUIREMENTS.md)
- [Arquitectura modular distribuida](DISTRIBUTED_MODULAR_ARCHITECTURE.md)
- [Inteligencia del negocio](BUSINESS_INTELLIGENCE.md)
- [Captura de datos y base analítica](DATA_CAPTURE_AND_ANALYTICAL_FOUNDATION.md)
- [Perfil 360 e inteligencia por cliente](CUSTOMER_360_AND_INTELLIGENCE.md)
- [Identidad del pagador, pagos y conciliación](PAYMENT_IDENTITY_AND_RECONCILIATION.md)
- [Evaluación de S-Tech](S_TECH_EVALUATION.md)
- [Revisión competitiva del mercado](COMPETITIVE_MARKET_REVIEW.md)
- [Inteligencia de demanda, rentabilidad y marcas](DEMAND_AND_MARGIN_INTELLIGENCE.md)
- [Copias de seguridad y recuperación](BACKUP_AND_MIGRATION_STRATEGY.md)
- [Continuidad y recuperación](OPERATIONAL_RESILIENCE_AND_RECOVERY.md)


## Anexo K — Calidad y pruebas previas, preservadas

> **Archivo histórico consolidado.** El contenido original se preserva; su estado está subordinado a las secciones vigentes de este manual.

## Regla

Una capacidad no se considera terminada por mostrar una pantalla. Debe cumplir reglas, permisos, persistencia, integridad, accesibilidad, recuperación y pruebas.

## Memoria técnica y contratos

Toda modificación de lógica, datos o integración debe actualizar este manual: [contratos](#c-contracts), [decisiones](#e-decisions), [relaciones entre dominios](#d-domain-relationships) e [iteraciones](#f-iterations). La documentación conserva la razón y la evidencia; no reemplaza a los tests.

## Prevalidación local compartida con CI

Antes de publicar cambios, ejecutá desde la raíz:

```bash
bash scripts/platform/local-preflight.sh
```

Las capas se pueden ejecutar por separado:

```bash
bash scripts/platform/local-preflight.sh --platform
bash scripts/platform/local-preflight.sh --replenishment
```

El mismo script se invoca en GitHub Actions. Comprueba Node/Python, extensiones estáticas, tests del supervisor, scripts y shell, suite del planificador, fixtures y el puente JSON nativo. Es una primera barrera rápida y repetible; **no** demuestra que el módulo lsFusion pueda cargarse, ni que la API autenticada funcione contra MyCompany.



## Estrategia

- Unitarias: cálculos, reglas, validaciones y estados.
- Integración: base de datos, transacciones, eventos y adaptadores.
- Contrato: APIs internas y externas.
- Componentes: interfaz y estados visibles.
- End-to-end: recorridos completos por perfil y canal.
- Resiliencia: desconexiones, reinicios, reintentos y fallos parciales.
- Seguridad: permisos, aislamiento, abuso y datos sensibles.
- Rendimiento: caja, búsqueda, sincronización y reportes.

## Entorno de ejecución para pruebas

Para el desarrollo local se prioriza el runtime nativo, sin Docker: Java 21, PostgreSQL 18 y Tomcat 9.0.124. El supervisor utiliza una carpeta PostgreSQL exclusiva, no adopta ni detiene servicios personales de la máquina y conserva los datos cuando se detienen los procesos.

En CI, la puerta principal del runtime es el smoke nativo macOS ARM64, ejecutado después de la compilación completa. Los diagnósticos Linux nativo y Docker/Linux se ejecutan manualmente mediante `workflow_dispatch`; no retrasan cada pull request y no son gates de aceptación. Un job con `continue-on-error` nunca se interpreta como aprobación funcional.

### Estado de evidencia

- La validación de runtime más reciente [#609](https://github.com/JavierGrecco/Rubrova/actions/runs/46113654320), SHA `12f041d`, terminó con `success`: preflight compartido, compilación, empaquetado y smoke nativo macOS ARM64. La fuente parcheada quedó incorporada en `main` mediante `32c5d75`; el workflow #28 comprueba en paralelo la compilación desde las fuentes vendorizadas.
- El smoke autenticó mediante Chromium, confirmó las sondas de inventario/compromisos/recepciones HTTP 200 y verificó la exportación de reposición contra fixtures.
- La prueba ejecutó venta sintética ARS 1.250, pago exacto en efectivo, factura/pago persistidos, salida de stock 10 → 9 y cierre de turno conciliado.
- Tras reiniciar el runtime, factura, pago, stock, turno e incidencias siguieron disponibles en PostgreSQL. La Demo usó otra base y puertos aislados.
- El backup lógico PostgreSQL se ejecutó contra PostgreSQL 18 real de CI: paquete custom, manifiesto, SHA-256 y verificación `pg_restore --list`; la restauración a `rubrova_restore_ci` terminó correctamente sin modificar `rubrova_dev`.
- La suite de backup contiene 9 pruebas; contempla checksum/manifiesto alterados, entradas extra, clúster ajeno, nombre/confirmación de destino, base ya existente y limpieza tras restauración fallida.
- El alcance del paquete es **sólo PostgreSQL**. No contiene archivos adjuntos, imágenes, documentos externos, secretos ni binarios; no equivale a un backup portable completo.
- La ejecución dejó `RUBROVA_NATIVE_EGRESS_BLOCKED=false` y `RUBROVA_NATIVE_OFFLINE_ACCEPTANCE=not_tested`. El modo offline macOS sigue pendiente.
- Linux nativo y Docker/Linux fueron `skipped` en el push actual. La validación Windows fue de sintaxis, no de instalación funcional.
- La cancelación de una recepción prevista Ready fue conciliada en #609, pero cancelar una recepción Done requiere todavía pruebas de reversión física, ubicación put-away y costo. La exportación de reposición requiere conciliación con una base MyCompany local real; los fixtures son sintéticos. También falta aceptación en el Mac físico, periféricos y jornada supervisada.

### Controles del smoke nativo

- Inicio desde una base vacía, verificación del servidor, RMI, `onStarted` y respuesta web.
- Login y navegación en español mediante Chromium.
- Verificación de la API autenticada cuando el cambio modifica el contrato.
- Captura de errores del navegador, requests fallidos, respuestas HTTP y tiempos de `dispatch`.
- Ejecución con salida externa bloqueada cuando se evalúa la continuidad offline; distinguirla de los smokes que habilitan Internet para dependencias o integraciones simuladas.
- Crear un paquete PostgreSQL, verificar checksums y restaurarlo en una base nueva sin modificar la base activa.
- Rechazar paquetes alterados, bases destino existentes y restauraciones parciales; comprobar que la limpieza sólo retire la base nueva creada por esa operación.

Los tests unitarios del supervisor no sustituyen las pruebas de runtime, y el inicio de sesión no sustituye la prueba de una API de dominio.

## Flujos POS obligatorios

Venta en efectivo con vuelto; venta con medios mixtos; descuentos por línea, carrito, cupón, combo y horario; reglas de acumulación; excepción autorizada; devolución parcial y total; anulación; productos pesables; caja compartida; apertura, arqueo, cierre y diferencia; impresión y recuperación ante impresora desconectada.

## Integridad y auditoría

- El operador no aprueba su propia excepción cuando la política exige separación.
- Los registros de auditoría no se editan ni borran desde la aplicación.
- Cada devolución remite al original.
- Repetir solicitud no duplica venta ni pago.
- Cambiar un precio no modifica ventas anteriores.
- Una salida interna no se cuenta como venta.
- Los perfiles sin permiso no acceden a operaciones restringidas.
- Un usuario no accede a otro negocio alterando identificadores.

## Offline y sincronización

Probar desconexión antes/durante/después de confirmar; cierre y reapertura con pendientes; reinicio; interrupción y repetición de sincronización; mensajes externos repetidos; cambios concurrentes; ventas desde cajas desconectadas; conflictos de stock; restauración de backup.

Criterios: una operación confirmada no se pierde; no se procesa dos veces; el usuario ve qué está pendiente; no se simula autorización fiscal o pago sin confirmación; los conflictos relevantes siguen reglas explícitas.

## Fiscalidad e integraciones

Homologación ARCA; factura y nota de crédito; integración de facturación externa y propia; no doble emisión; webhooks repetidos/tardíos/fuera de orden; pago autorizado, rechazado, pendiente y reembolsado; caída de proveedor; conciliación con liquidaciones.

## Inteligencia y datos

Cálculos financieros con casos conocidos; ventas netas, costo, margen y contribución; períodos incompletos y días sin stock; estacionalidad con datos sintéticos e históricos; no inferir causalidad de correlaciones; pronósticos fuera de muestra; error, sesgo e intervalos; promociones con contribución incremental; datos faltantes reducen confianza y se declaran.

## Seguridad

Pruebas de roles y permisos en servidor; aislamiento de negocios y sucursales; sesión; límites de solicitudes; secretos fuera del código; logs sin datos sensibles; validación de entradas/salidas; dependencias y secretos analizados en CI; revisión de cambios de autenticación, autorización y auditoría.

## Experiencia y rendimiento

Venta habitual con pocos pasos; teclado, lector y pantalla táctil; errores accionables; contraste, foco y semántica; pantallas pequeñas y grandes; latencia de búsqueda y confirmación; informes no bloquean caja.

## Evidencia

Cada entrega registra qué se probó, entorno y versión, resultado, evidencia, limitaciones y riesgos pendientes. No se informa "aprobado" sin ejecutar las pruebas correspondientes. Los datos de prueba son sintéticos.


## Marcos de calidad y accesibilidad

- **ISO/IEC 25010:2023** como modelo de calidad de producto: adecuación funcional, eficiencia de desempeño, compatibilidad, capacidad de interacción, fiabilidad, seguridad, mantenibilidad, flexibilidad y seguridad operacional según el modelo vigente. Traducir las características aplicables en métricas y pruebas: https://www.iso.org/standard/78176.html.
- **WCAG 2.2 nivel AA** como objetivo de accesibilidad para las interfaces web y administrativas. Validar teclado, foco, contraste, tamaño de objetivos, etiquetas, mensajes y compatibilidad con tecnologías de asistencia: https://www.w3.org/TR/wcag/.
- **OWASP ASVS 5.0** para requisitos verificables de seguridad: https://asvs.owasp.org/.
- **NIST SSDF SP 800-218 v1.1** como guía de prácticas de desarrollo seguro. La revisión 1.2 figuraba como borrador en la consulta del 19/11/2026 y se volverá a verificar antes de adoptar sus identificadores: https://csrc.nist.gov/Projects/ssdf/publications.
- **PCI DSS v4.0.1** cuando el alcance de pagos lo requiera. Se busca reducir dicho alcance mediante terminales y proveedores certificados: https://www.pcisecuritystandards.org/es/document_library/.

Estos marcos guían requisitos y pruebas. No se afirmará cumplimiento o certificación sin una evaluación formal y evidencia suficiente.


## Código de terceros y licencias

Toda dependencia, plugin, fragmento de código, plantilla, fuente, icono o recurso externo debe pasar una revisión antes de incorporarse.

La revisión registra:

- Repositorio y URL de origen.
- Versión, etiqueta o commit exacto.
- Licencia efectiva del archivo y del proyecto, más avisos y excepciones.
- Licencias de dependencias transitivas y recursos incluidos.
- Partes comerciales, Enterprise, duales o con condiciones especiales.
- Archivos modificados, avisos que deben conservarse y obligaciones de distribución.
- Mantenimiento, vulnerabilidades conocidas, cobertura de pruebas y compatibilidad.

Reglas de aceptación:

1. Preferir MIT, ISC, BSD y Apache 2.0 cuando el componente cubra la necesidad y su calidad sea suficiente.
2. Revisar LGPL con detalle antes de combinar, modificar o distribuir.
3. No incorporar GPL o AGPL al núcleo sin una decisión explícita sobre la licencia y el modelo de distribución del producto.
4. No usar código sin licencia identificable ni asumir que un repositorio público concede permiso de reutilización.
5. No incorporar código o recursos de una edición Enterprise/comercial sin contrato válido.
6. Conservar avisos, archivos LICENSE y NOTICE, atribuciones y fuentes de origen según las condiciones aplicables.
7. Fijar versiones; no depender de ramas flotantes para software de producción.
8. Mantener un SBOM en SPDX o CycloneDX y analizar dependencias, vulnerabilidades y licencias en CI.
9. Un cambio de versión obliga a revisar cambios de licencia y dependencias transitivas.

La guía completa y las licencias de los candidatos están en [Estrategia de reutilización de código abierto](OPEN_SOURCE_STRATEGY.md).

Para el protocolo de respaldo portable, migración de equipo, cifrado y restauración en Windows limpio, ver [Copias de seguridad y recuperación](BACKUP_AND_MIGRATION_STRATEGY.md).

La aprobación legal de una licencia no reemplaza la revisión técnica; una biblioteca permisiva también puede ser insegura, estar abandonada o no cumplir nuestras invariantes.


## Continuidad y recuperación

Además de las pruebas funcionales P01–P26, la aceptación de confiabilidad debe ejecutar P27–P48. Simulan terminación abrupta del proceso (sin apagar físicamente el equipo), comandos y webhooks duplicados, conflicto de clave, concurrencia CAS, cuotas offline, restauración, migraciones, despliegue independiente, Outbox y Sagas. El guion completo está en [Continuidad operativa y recuperación](OPERATIONAL_RESILIENCE_AND_RECOVERY.md).

## Arquitectura distribuida y aislamiento de servicios

- Cada servicio tiene almacenamiento/credenciales privados; se prueba que otros servicios no puedan leer ni escribir tablas ajenas.
- APIs y eventos con esquema/versionado, autenticación y pruebas de compatibilidad entre versiones coexistentes.
- Outbox/Inbox durables, idempotencia atómica y claves estables; reintentos concurrentes producen un solo efecto.
- Correlation ID de extremo a extremo, métricas y trazas que permiten reconstruir el recorrido de una operación.
- Reiniciar o actualizar un servicio no debe obligar a reiniciar o desplegar todos los demás.
- Un servicio nuevo o caído debe degradar sólo capacidades dependientes; los estados quedan visibles.
- Las transacciones distribuidas se prueban mediante Sagas y compensaciones idempotentes.
- Las copias de varios servicios se restauran con un manifiesto coherente de versiones y offsets de eventos.

## Contratos entre módulos externos

- Prueba de contrato de cada puerto/API con ejemplos válidos, inválidos y esquemas versionados.
- Reintentos repetidos con la misma clave no duplican venta, pago, movimiento, cupón ni factura.
- Webhooks duplicados o fuera de orden se deduplican y no retroceden estados finales.
- Un módulo no puede leer ni modificar el agregado de otro módulo por acceso directo a tablas.
- Aislamiento por negocio, sucursal, caja, dispositivo y permiso.
- Caída del servicio externo, timeout, respuesta parcial y recuperación.
- Outbox/inbox durables, dead-letter, replay autorizado y conciliación.
- Sustitución de adaptador sin modificar la lógica de negocio.
- Compatibilidad y build de cada puente en Windows, Linux y macOS por separado.

## Pruebas de checkout y terminal

- Retirar un producto del carrito antes del pago: total, descuentos e impuestos recalculados; sin venta ni salida de stock para esa línea.
- No permitir cambios silenciosos del importe una vez enviada la orden a terminal.
- Efectivo exacto, exceso y faltante: vuelto y neto de caja correctos al centavo.
- Pago mixto: suma de asignaciones igual al total; cada medio conserva su importe y estado.
- Terminal creada/en terminal/no confirmada: nunca se marca pagada.
- Aprobación, rechazo, cancelación, expiración, acción requerida y reembolso.
- Timeout después de que el cliente pudo haber pagado: consulta de estado antes de otro intento.
- Repetición de webhook y request: un único efecto.
- Voucher de terminal, ticket de venta y documento fiscal se concilian por separado.


---

Fin del manual técnico canónico. Toda nueva evidencia, contrato, decisión, investigación y actualización del roadmap técnico debe agregarse aquí.


### 2026-11-27 — REP-044 — Estabilización de la grilla de ventas antes de devolver

- **Síntoma:** el run #516 / `46050676363` falló al comprobar la cantidad de filas de `GRID(si)`. La API de estado del turno ya había confirmado `salesCount=1`; la captura posterior mostró una venta visible y la acción nativa `Devolver` habilitada. La lectura del DOM podía ocurrir antes de finalizar la actualización asíncrona de la grilla.
- **Hipótesis:** la condición falló en una observación transitoria y el segundo `count()` usado para interpolar el error devolvió 1 después del refresco. Los datos disponibles no prueban que la grilla se haya mantenido en un estado incorrecto.
- **Cambio:** `inspect-mycompany-ui.py` espera a que el DOM contenga simultáneamente exactamente una fila y una fila seleccionada; después lee cada contador una sola vez. Si no se estabiliza, genera diagnóstico con ambos valores. La regresión exige que esa espera y el conteo guardado existan.
- **Commits:** `847cdcd090ac3356bb7a0634fe96e88cc1c2031b` (smoke) y `fb1ba3032108ccf71a81e1d8c840b71150520de5` (regresión estática).
- **Evidencia del run #527:** prevalidación compartida y sintaxis PowerShell pasaron; la compilación lsFusion/MyCompany terminó y el empaquetado seguía en ejecución al corte. El smoke macOS ARM64 aún no se acepta.
- **Criterio de cierre:** run completo en `success`; marcadores `UI_RETURN_ACTION_CLICKED`, `UI_RETURN_DRAFT_GRID_RENDERED`, `UI_RETURN_DRAFT_DISCARDED` y `UI_RETURN_DRAFT_NO_LEDGER_EFFECT`; conservar turno, caja y stock originales.

### 2026-11-27 — REP-045 — Perfil inicial de producción alimentaria documentado

- La inspección de `MyCompany.lsf` y `Manufacturing.lsf` confirma que fabricación nativa, BOM, órdenes, consumo, producto terminado, costos, merma y lotes ya forman parte de la suite vendorizada. `InvLedgerLot` mantiene el stock por lote y `PosDashboardLot` permite capturar lotes desde el POS.
- `Inventory.Lot` sólo mantiene ID y producto; no contiene fecha de elaboración, vencimiento ni condición de conservación.
- `ManufacturingOrderReady.checkAvailability` trabaja con disponibilidad por ubicación/producto (`prevAvailable(location, item)`), no con FEFO ni reservas por lote. `ManufacturingOrderLot` permite asignar lotes a líneas, mientras `defineDocLot` sólo verifica identidad de producto y cantidad total asignada. No valida expiración ni cuarentena.
- `ManufacturingOrderDone.markAsDone` puede completar producción y consumo reales con las cantidades previstas cuando están vacías. Para alimentos se necesita una barrera de confirmación de cantidades reales antes de finalizar una tanda.
- Se documentó en `docs/FOOD_PRODUCTION_AND_TRACEABILITY.md` la forma de extender esos contratos nativos para tienda + rotisería, con versiones de receta, tandas, consumos/producción reales, merma, costo, trazabilidad hacia adelante/atrás y validación sanitaria supervisada. Se enlazó desde `SECTOR_PROFILES.md` y `PRODUCT_CAPABILITY_MAP.md`.
- **Estado:** especificación funcional en `main`; no hay todavía código ni aceptación runtime de vencimientos, FEFO, temperatura, recall o lotes alimentarios. No activar el flujo como productivo.

### 2026-11-27 — REP-046 — Descarte POS independiente de la etiqueta traducida

- **Evidencia:** en el run #527, la UI abrió el borrador y mostró New receipt (shift F12); el test buscaba Nueva venta y falló. El servidor lsFusion informó que la instancia y el servidor se iniciaron correctamente; no fue un fallo de arranque.
- **Cambio inicial:** el inspector pasó a identificar la acción por PROPERTY(newReceipt(s)), sin depender del texto visible. El helper admitió ambas etiquetas para el diagnóstico.
- **Run #529:** la prevalidación falló en la aserción estática que usaba una regex con paréntesis sobreescapados. Windows pasó; compilación y smoke se omitieron.
- **Run #530:** la prevalidación señaló una expectativa de alias que seguía describiendo la rama genérica anterior, no el nuevo parámetro require_spanish. Windows pasó; build y smoke se omitieron.
- **Run #531:** la prevalidación detectó dos regex que escapaban incorrectamente el asterisco de los parámetros keyword-only. Windows pasó; build y smoke se omitieron.
- **Corrección actual:** el commit bedaecec reemplaza esas expectativas por comparación literal de la firma. Run #532 pasó prevalidación y Windows; la compilación estaba en curso al último corte.
- **Regla de aceptación:** el test debe identificar la propiedad nativa y fallar si el usuario ve un caption inglés en el flujo POS. La clave New_receipt=Nueva venta está en el bundle es_AR; el runtime debe probar que efectivamente se aplica.
- **Estado:** el gate está corregido a nivel de fuente; clic, caption real en español, descarte del borrador y ausencia de efectos en ventas, devoluciones, caja y stock todavía requieren smoke nativo exitoso.

### 2026-11-27 — REP-047 — Contrato técnico de trazabilidad alimentaria sobre los ledgers nativos

- Se inspeccionaron los módulos nativos `ReceiptLot`, `BillReceiptLot`, `ManufacturingOrderLot`, `InvoiceLot`, `PosDashboardLot`, `ShipmentLot`, `InvoiceShipmentLot`, `CreditNoteLot` e `InvLedgerLot`.
- El lote ya circula por recepción, consumo, producción, venta, despacho y devolución. `InvLedgerLot` calcula existencia por ubicación/lote; no se necesita otro libro de movimientos.
- La extensión propia debe ampliar `Inventory.Lot` con metadata alimentaria y diferenciar productos con política alimentaria de productos que sólo usan lotes por trazabilidad general. La elegibilidad se comprobará al consumir/vender/despachar, no al aceptar físicamente una recepción.
- `PosDashboardLot.processBarCode` registra el lote escaneado en la línea, pero no hace el control de vencimiento/retención. `ReceiptDone.validate` puede ofrecer rellenar cantidades faltantes con `initialDemand`; el dato previsto no debe sustituir el conteo físico de un ingreso alimentario. `ManufacturingOrderDone.markAsDone` puede sustituir datos reales vacíos por cantidades planificadas.
- FEFO requiere asignación y reserva transaccional por lote, no sólo ordenar los lotes por fecha. Hasta que haya prueba de concurrencia y ausencia de doble consumo, se mantiene la asignación explícita nativa.
- **Estado:** contrato de diseño precisado en `FOOD_PRODUCTION_AND_TRACEABILITY.md` y Hito E bis. No se agregó todavía código funcional ni se afirma una aceptación runtime alimentaria.

### 2026-11-28 — REP-048 — Cobertura integral de la base y localización real de MyCompany 6.2

- Se confirma que el análisis previo se conserva en los anexos A y B. El Anexo A inventaría y estudia capacidades reuse-first; el B profundiza la composición, transacciones, APIs y circuitos POS, devolución, caja e inventario. No constituye una ficha funcional exhaustiva de los 800 módulos.
- Se verificó el inventario de 800 archivos LSF y su distribución por dominio en la sección 9.1. Los 96 módulos regionales son opcionales y no deben activarse sin justificar país, proveedor y adaptación.
- Se establece una ficha común por capacidad: carga y dependencias, configuración, pantallas, acciones/hooks, clases/relaciones, estados/constraints, ledgers, reportes, APIs, permisos, excepciones y evidencia runtime.
- Se establece que primero se configura y utiliza la función nativa; después se extiende un contrato nativo; se utiliza un adaptador en fronteras externas; sólo se crea una capacidad propia nueva cuando la brecha esté demostrada.
- El bundle base MyCompany contiene 1.559 claves y no hay bundle español upstream en la fuente fijada. El bundle es_AR de Rubrova, tras añadir New_receipt=Nueva venta, tiene 181 entradas: 122 claves upstream presentes (121 con valor distinto del inglés y una idéntica), 1.437 claves upstream sin entrada local y 59 claves específicas de Rubrova.
- La presencia de una clave no demuestra calidad ni visualización. El smoke POS exige ahora el caption español real en la acción nativa Nueva venta antes de descartar el borrador. El runtime debe demostrarlo.
- **Estado:** el catálogo de cobertura y el conteo de traducciones están incorporados; el relevamiento exhaustivo y la aceptación visual de la nueva localización siguen pendientes.

### 2026-11-28 — REP-049 — Alineación de las regresiones del inspector POS

- La incorporación del requisito de etiqueta española amplió la firma de click_exact_action y añadió una rama de aceptación de captions específica para Nueva venta. Las regresiones iniciales todavía esperaban la firma y expresión de alias antiguas.
- #530 identificó la aserción de alias obsoleta; #531 identificó dos regex de firma mal escapadas. En ambos casos la validación PowerShell pasó, pero la prevalidación falló y evitó que el build y el smoke se ejecutaran.
- El commit bedaecec reemplazó ambas regex por comparación literal de la firma keyword-only actual. #532 aprobó la prevalidación compartida y Windows; el build estaba en ejecución al corte.
- **Pendiente:** el smoke funcional debe verificar el botón real en español, hacer el descarte nativo, volver al recibo y demostrar que no cambian ventas, devoluciones, caja ni ledger.

### 2026-11-27 — REP-050 — Puerta bloqueante y catálogo estructural de fuentes

- Se formaliza el relevamiento exhaustivo de MyCompany 6.2 y lsFusion 6.2 como puerta bloqueante: no se avanza con nuevas funciones ni con la siguiente etapa del roadmap hasta cerrar la cobertura definida en 9.7.
- Se vuelve explícito que los 800 módulos tienen que estar identificados y clasificados, incluidos los opcionales y regionales; los conteos del árbol no equivalen a cobertura funcional.
- El inventario de la revisión fijada identifica 800 módulos LSF MyCompany, 49 archivos LSF de la plataforma y 3.330 fuentes Java. La documentación de plataforma contiene 342 archivos Markdown y 89 imágenes en cada idioma (431 recursos en inglés y 431 en ruso). Estos conteos sirven como base de trazabilidad, no como análisis semántico de todas las capacidades.
- Se incorpora un catálogo automático de estructura y dependencias, con pruebas y comparación contra los locks de origen. El resultado se publica como artefacto de CI para poder revisar el inventario completo.
- **Límite explícito:** el catálogo automático no certifica comportamiento, carga, permisos, configuración ni conciliación. La ficha funcional y la evidencia de runtime siguen siendo obligatorias.
- **Estado:** puerta ABIERTA. Se permite únicamente investigación, inventario, documentación, herramientas de auditoría y pruebas necesarias para demostrar las capacidades nativas.

### 2026-11-28 — REP-052 — Aceptación nativa del descarte de devolución y restauración del recibo

- **Bloqueo abordado:** issue #19, donde el smoke podía abrir una nota de crédito desde una venta, pero no demostraba que el descarte devolviera al POS a un recibo nuevo.
- **Revisión probada:** `main`, SHA `664aef83fd89a2dd404b3e35ac43e1f2400e825c`.
- **Workflow:** [run #600](https://github.com/JavierGrecco/Rubrova/actions/runs/46108699011), job nativo macOS ARM64 `140868141948`; conclusión `success`.
- **Prevalidación y build:** prevalidación compartida, validación sintáctica Windows, compilación completa de lsFusion 6.2 + MyCompany 6.2, empaquetado del servidor/cliente y smoke nativo aprobaron.
- **Secuencia de interfaz verificada:** el inspector abrió el turno y la grilla de ventas, seleccionó la venta sintética, pulsó la acción nativa `PROPERTY(return(s,si))`, comprobó la grilla `GRID(bl)` con su línea y la acción `PROPERTY(posPayment(s,b))`. Después localizó la acción `Nueva venta` por su propiedad nativa estable, exigió caption español, aceptó la confirmación GWT y esperó hasta que `GRID(l)` volvió a estar visible. No se tomó el marcador del click como evidencia de restauración.
- **Ausencia de efectos:** tras descartar el borrador el turno siguió OPEN, ventas=1 / ARS 1.250, devoluciones=0, caja=ARS 1.250; inventario: entradas=10, salidas=1, `onHand=9`. Marcadores `UI_RETURN_DRAFT_DISCARDED=true` y `UI_RETURN_DRAFT_NO_LEDGER_EFFECT=true`.
- **Cobertura adicional del mismo run:** devolución parcial 0,4 + 0,6, rechazo del exceso 0,7, reintegros sintéticos por ARS 1.250 y reingreso de stock; guard acumulado mixto efectivo/tarjeta y cancelación de egresos; stocktake por barcode; cierre de turno; persistencia de venta, pagos, inventario, devoluciones, reintegros y conteo tras reinicio. Backup/restore PostgreSQL aprobado en una DB aislada.
- **Resultado:** issue #19 cerrado como completado con referencia al run y los marcadores exactos.
- **Límites:** smoke en macOS ARM64 y datos sintéticos. Jobs Linux nativo y Docker/Linux omitidos; Windows sólo validó sintaxis. `RUBROVA_NATIVE_OFFLINE_ACCEPTANCE=not_tested`, `RUBROVA_NATIVE_EGRESS_BLOCKED=false`. El respaldo verificado cubre la base PostgreSQL, no prueba adjuntos ni recuperación integral en una PC nueva. No es homologación productiva.
- **Próxima prioridad:** issue #17 — reproducir en runtime la cancelación de una recepción prevista y comprobar liberación de `ResLedger`, `expected`, `planned` y `available`; la hipótesis estática no se considera defecto confirmado.

### 2026-11-28 — REP-051 — Composición real y conteo de documentación

- Se corrige el inventario de documentación lsFusion: cada idioma contiene 342 archivos Markdown y 89 imágenes (78 PNG, 10 SVG y 1 JPG en inglés; 79 PNG, 9 SVG y 1 JPG en ruso), no 431 páginas Markdown.
- Se establece `RubrovaCustom` como raíz de la aplicación para calcular el cierre de dependencias. El cálculo separado desde `MyCompany` sigue siendo útil para reconocer las dependencias propias de la solución y los módulos opcionales.
- Se incorporan al catálogo los siete módulos LSF propios de Rubrova. El grafo debe resolver el requisito `RubrovaRetailRefundLimits` declarado desde la composición real y no presentarlo como una dependencia externa faltante.
- Los 112 módulos MyCompany fuera del cierre base requieren clasificación: 96 regionales y 16 no regionales. Esta condición es una lista de revisión, no una decisión de descartarlos.
- **Estado:** relevamiento ABIERTA; el nuevo informe debe validar el cierre desde `RubrovaCustom` y los conteos de las dos fuentes fijadas.

### 2026-11-28 — REP-053 — Defecto runtime en reservas de recepciones canceladas

- **Pregunta:** al cancelar una recepción `Ready` antes de completarla, ¿MyCompany 6.2 libera la reserva futura de `ReceiptResLedger` y deja que la orden genere una nueva recepción sin duplicar cantidades?
- **Fuentes contrastadas:** `PurchaseOrderReceipt.lsf`, `ReceiptCanceled.lsf`, `ReceiptRes.lsf` y `ResLedger.lsf`, todas pertenecientes al snapshot MyCompany 6.2 fijado en `platform/source-lock.json`.
- **Evidencia runtime:** [run #608](https://github.com/JavierGrecco/Rubrova/actions/runs/46111973763), SHA `6e79783dc0ec4364d88722e0c4afbf2fbf0bb77f`, macOS ARM64. La compilación completa pasó y el servidor inició. La fixture sintética creó stock disponible 10, reserva de salida 2 y recepción prevista 3. Con `increaseAvailableStock=NULL`, se observó baseline `expected=3`, `planned=2`, `available=8`. Al activar `increaseAvailableStock=TRUE`, se observó `expected=3`, `planned=-1`, `available=11`. Después de la cancelación nativa, la recepción original quedó `canceled=true` y `ready=true`, y los valores no cambiaron: `3/-1/11`. Al actualizar la cantidad del pedido a 4, MyCompany creó una recepción distinta y Ready, pero los agregados pasaron a `expected=7`, `planned=-5`, `available=15`. La misma sonda leyó los valores guardados después del reinicio del servidor.
- **Conclusión:** defecto confirmado en el escenario reproducido. El filtro original de `ReceiptRes.resLedger` no excluye la recepción cancelada; el agregado `ResLedger.expected` tampoco filtra por `skipAvailable`. La reserva antigua persiste y se suma a la nueva. No se atribuye este resultado a las reservas de salida ni a una simulación externa: la API invocó la acción nativa `Inventory.cancel` y leyó propiedades agregadas nativas.
- **Corrección decidida:** patcher versionado e idempotente sobre `ReceiptRes.lsf`: exigir `ReceiptCanceled` además de `ReceiptDone` y agregar `AND NOT canceled(receipt(line))` al filtro del ledger futuro. No usar `active(receipt)`, pues requiere `done(receipt)` y excluiría indebidamente recepciones previstas activas. No borrar ni modificar filas de ledgers manualmente.
- **Control de regresión:** tests de patch limpio, repetición idempotente, rechazo de estado parcial, rechazo de drift de fuente y ausencia del objetivo. El inspector no debe invocar la API CI cuando corre contra la base demo separada; la lectura después del reinicio sigue siendo obligatoria para la instancia CI.
- **Límite del run:** #608 terminó `failure` en la fase separada de demostración local porque el inspector intentó invocar una API exclusiva de la fixture CI, que no existe en la base demo. Las dos lecturas de diagnóstico CI (inicial y tras reinicio) sí respondieron y reportaron los mismos valores. Este error de aislamiento del inspector se corrige separadamente; no cambia el diagnóstico de negocio.
- **Estado en aquel corte:** defecto reproducido; la corrección y validación integrada estaban pendientes. La evidencia y estado posterior se registran en REP-054.

### 2026-11-28 — REP-054 — Corrección y conciliación de reservas tras cancelar una recepción prevista

- **Cambio de código:** commit `12f041d93d361d16a938a48f803248e70e5b6e8f` incorpora un patcher estricto e idempotente, pruebas de sus cinco escenarios y una protección para que el inspector no invoque la API CI al abrir la instancia Demo. El snapshot `ReceiptRes.lsf` ya parcheado se integró automáticamente a `main` en [commit `32c5d75`](https://github.com/JavierGrecco/Rubrova/commit/32c5d759b07d7af0c620633bf87cc33b38b585ac).
- **Validación:** [run #609](https://github.com/JavierGrecco/Rubrova/actions/runs/46113654320), con checkout de `12f041d`, terminó `success`. Pasaron prevalidación, sintaxis Windows, compilación de lsFusion/MyCompany, empaquetado, servidor nativo macOS ARM64, smoke UI, reinicio y Demo aislada. No se ejecutó Linux ni Docker; Windows sólo validó sintaxis.
- **Resultado medido:** baseline Ready `3/2/8`; con `increaseAvailableStock=TRUE` `3/-1/11`; tras cancelar la recepción original `0/2/8`; después de generar una recepción distinta de 4 unidades `4/-2/12`, en orden `expected/planned/available`. El registro volvió a coincidir después del reinicio. Marcadores `UI_REPLENISHMENT_RECEIPT_CANCELLATION_DIAGNOSTICS_VERIFIED=true` en ambas lecturas y `RUBROVA_NATIVE_SMOKE=passed`.
- **Alcance de aceptación:** se corrigió el ledger futuro de una recepción Ready y no Done. El siguiente gate hará estrictas las cifras y añadirá `onHand` en cada fase. No se afirma todavía que la cancelación de una recepción Done revierta correctamente inventario, ubicaciones put-away o costo.
- **Estado:** la hipótesis de reservas futuras se considera corregida y reproducida en CI; **issue #17 sigue abierto** por el segundo tramo: recepción parcial/completa Done, ledgers físicos, put-away, costo, persistencia y reemplazo, sin duplicaciones.

### 2026-11-28 — REP-055 — Preparación de aceptación runtime para recepción parcial/completa Done y cancelación

- **Objetivo:** completar la evidencia pendiente de la issue [#17](https://github.com/JavierGrecco/Rubrova/issues/17): comprobar que cancelar una recepción ya completada retira los movimientos físicos de la ubicación principal y de las ubicaciones hijas, revierte el costo activo y permite que la orden vuelva a recibir su cantidad pendiente sin duplicaciones.
- **Fuentes nativas revisadas:** ReceiptDone.lsf, ReceiptInv.lsf, ReceiptPutAway.lsf, ReceiptCost.lsf, ReceiptCanceled.lsf, PurchaseOrderReceipt.lsf y PurchaseOrderReceiptCost.lsf, todas fijadas al snapshot MyCompany 6.2.
- **Fixture incorporada:** commits 63c6732, f7dc084 y 8e46ff6. El primer caso usa una orden de 3 unidades: recibe 2, distribuye 1 a la ubicación hija y conserva 1 pendiente. El segundo usa una orden independiente de 4 unidades, recibe todo y no hace put-away. Ambos usan precio de $1.000 por unidad y un depósito de prueba separado del resto del smoke.
- **Acciones comprobadas por la sonda:** creación de pedido/recepción con flujos nativos, Inventory.validate, detalle nativo Inventory.ReceiptPutAway, Inventory.markAsPutAway e Inventory.cancel. No se insertan, borran ni alteran manualmente registros de InvLedger, ReceiptPutAwayLedger o ReceiptCostLedger.
- **Objetivos cuantitativos de aceptación, todavía no medidos:** pedido A después de recibir: ubicación principal 11, hija 1, costo $2.000 y pendiente 1; después de cancelar: principal 10, hija 0, costo $0 y pendiente 3 con una recepción Ready distinta. Pedido B después de recibir: principal 14, hija 0, costo $4.000 y pendiente 0; después de cancelar: principal 10, hija 0, costo $0 y pendiente 4 con una recepción Ready distinta. Tolerancia máxima 0,001.
- **Persistencia e idempotencia del test:** la primera llamada ejecuta las operaciones una sola vez y persiste las lecturas intermedias; la llamada posterior al reinicio consulta los datos persistidos, sin volver a crear documentos ni movimientos. El smoke exige el marcador UI_REPLENISHMENT_RECEIPT_DONE_CANCELLATION_VERIFIED=true en ambas fases.
- **Estado de CI:** el workflow de plataforma #613 está ejecutándose sobre SHA 8e46ff6eb5452ba467bafd187696117b464366e1; prevalidación compartida y validación sintáctica Windows aprobaron. La compilación completa y el smoke nativo aún no tienen resultado final. Las ejecuciones asociadas a los SHAs anteriores se cancelaron al reemplazarse por la revisión corregida; no se cuentan como aprobación.
- **Conclusión al corte:** fixture, aserciones y documentación integradas; aceptación runtime pendiente. No cerrar #17 ni afirmar que la reversión física/costo está aprobada hasta que el workflow del SHA actual termine en verde y vuelva a conciliar tras el reinicio.

### 2026-11-28 — REP-056 — Aceptación runtime completa de cancelación de recepción Done

- **Ejecución:** workflow [#613](https://github.com/JavierGrecco/Rubrova/actions/runs/46119691078), checkout exacto SHA `8e46ff6eb5452ba467bafd187696117b464366e1`, terminó `success`. Prevalidación, validación sintáctica Windows, compilación lsFusion/MyCompany 6.2, empaquetado y smoke nativo macOS ARM64 aprobaron. Linux y Docker quedaron omitidos; Windows sólo tuvo comprobación sintáctica.
- **Caso parcial medido:** pedido 3, se recibieron 2, una unidad ubicada en la hija. Antes de cancelar: principal 11, hija 1, costo de recepción 2.000 y pendiente 1. Después: principal 10, hija 0, costo 0 y pendiente 3. La recepción `PIC/000002` fue cancelada y la nueva recepción `PIC/000005` quedó Ready por 3 unidades.
- **Caso completo medido:** pedido 4, se recibieron 4 sin put-away. Antes de cancelar: principal 14, hija 0, costo 4.000 y pendiente 0. Después: principal 10, hija 0, costo 0 y pendiente 4. La recepción `PIC/000003` fue cancelada y la nueva recepción `PIC/000006` quedó Ready por 4 unidades.
- **Persistencia:** el smoke repitió la sonda después del reinicio sin ejecutar operaciones por segunda vez. La lectura persistida confirmó principal 10, hija 0 y costo activo 0 para ambos casos. Los marcadores `UI_REPLENISHMENT_RECEIPT_DONE_CANCELLATION_VERIFIED=true` aparecieron en la lectura inicial y en la posterior al reinicio; `RUBROVA_NATIVE_RESTART_PERSISTENCE=passed` y `RUBROVA_NATIVE_SMOKE=passed`.
- **Conclusión:** la regresión de reserva de recepción Ready/no Done corregida en REP-054 y la reversión física/put-away/costo de una recepción Done se consideran aceptadas en el alcance sintético reproducido. La issue #17 puede cerrarse por cumplimiento de sus criterios. Esto no homologa WMS, base comercial real, producción, Linux/Docker ni Windows funcional.


### 2026-11-28 — REP-057 — Pasaporte integrado del ciclo de recepción MyCompany 6.2

- **Cobertura:** se documentó como un único circuito coherente el contrato de 14 módulos relacionados: Receipt, ReceiptType, ReceiptSelection, ReceiptReady, ReceiptDone, ReceiptCanceled, ReceiptRes, ReceiptInv, ReceiptPutAway, ReceiptCost, PurchaseOrderReceipt, PurchaseOrderReceiptCost, PurchaseOrderReceiptInitial y PurchaseOrderReceiptStatus. Se conservaron separadas las autoridades de Order/OrderLine, Receipt/ReceiptLine y los tres ledgers.
- **Lectura de fuente:** se contrastaron REQUIRE, propiedades, acciones, eventos, fórmulas, formularios, configuración, ubicación jerárquica y límites de cada productor. Se enlazaron los módulos de dependencia ResLedger, InvLedger, CostLedger y Location.
- **Hallazgo de configuración importante:** doNotCheckDone desactiva tanto el límite inferior como el superior de la cantidad recibida; no es sólo una opción para admitir sobrantes. Además, la fuente de ReceiptPutAway no muestra un constraint explícito de cantidad no negativa ni obliga a que put = done al marcar el documento Put away; ambos casos quedan señalados como pruebas pendientes, no como defectos confirmados.
- **Reuse-first:** se conserva el flujo nativo y el parche estrecho de ReceiptRes; no se crea otro documento, inventario, mecanismo de ubicación ni costo propio. WMS continúa opcional/no aceptado hasta una revisión de país, contrato y permisos.
- **Evidencia de runtime:** los resultados parciales/completos y la cancelación de Done ya se aceptaron en #613; el documento remite a los resultados medidos en REP-056. La ficha nueva separa esa aceptación sintética de permisos, multi-ubicación, recepción inmediata, facturación E2E, WMS y recuperación ante interrupciones todavía pendientes.
- **Impacto en cobertura:** se mantiene el conteo de 22 fichas individuales y se añade 1 pasaporte integrado de circuito. El árbol Markdown aumenta de 1.136 a 1.137 archivos; los registros se recalculan en el workflow documental.
- **Puerta 9.7:** continúa ABIERTA. Este avance no declara inventariados funcionalmente ni aceptados los 800 módulos MyCompany o las 49 fuentes LSF de la plataforma.

### 2026-11-28 — REP-058 — Pasaporte integrado de factura de proveedor, deuda y pagos

- **Cobertura:** se documentó un grupo de 37 módulos MyCompany 6.2 que conectan PurchaseOrderBill, Bill, BillReceipt, BillPayment, OutgoingPayment, Debt y Payment. Se mantuvieron diferenciadas las fuentes de verdad de pedido, recepción, factura, deuda y movimiento de cuenta.
- **Políticas de compra:** se revisaron ordered y delivered. La primera factura contra cantidad pedida; la segunda consume ReceiptLine activas y todavía no facturadas, y marca el vínculo billLine para impedir consumir dos veces la misma línea.
- **Dos rutas de recepción:** BillReceipt puede crear Receipt inmediata/Done desde la factura; PurchaseOrderBillReceipt puede facturar una recepción previa. Se identificó una condición de riesgo si autoCreateReceipt se combina con delivered; el trigger automático debe probarse con las configuraciones efectivas antes de habilitarlo.
- **Costo:** MyCompany requiere Purchase antes de BillReceiptCost/BillReceiptCostService. ReceiptCost declara ABSTRACT CASE y lsFusion 6.x documenta que CASE usa OVERRIDE por defecto, FIRST ante múltiples implementaciones y que la última añadida queda seleccionada. Por ello, cuando una ReceiptLine está ligada a OrderLine y BillLine, se espera que el costo basado en factura prevalezca sobre el costo basado en pedido, sin sumarlos. Es una inferencia de composición; necesita prueba runtime con precios diferentes y servicios asignados.
- **Deuda/pago:** Bill es IncomingDebt y OutgoingPayment es OutgoingDebt; Debt permite imputación monetaria parcial sujeto a socio/empresa/actividad/saldos. Payment usa movimientos firmados por cuenta. Se señaló que BillPayment crea OutgoingPayment Ready y que Ready ya participa de los ledgers activos: debe validarse la semántica de saldo comprometido vs ejecutado.
- **Riesgos pendientes:** coincidencia automática por substring de referencia; Done manual vs auto por deuda totalmente imputada; autoCreateReceipt y posible duplicación; costo por factura/moneda/servicios; pagos parciales y sobreimputación; conciliación bancaria; seguridad; fiscalidad argentina.
- **Reuse-first:** no crear documentos, deuda, pagos, cuentas, imputaciones ni ledgers paralelos. El grupo utiliza módulos nativos y deja la adecuación fiscal argentina como proyecto separado.
- **Evidencia:** lectura de fuentes y composición; no se declara runtime E2E de factura/proveedor/pago aceptado. #613 sólo acepta el circuito Receipt/stock/put-away/costo, no Bill/Debt/Payment.
- **Impacto en cobertura:** se añade un segundo pasaporte integrado (SupplierBillLifecycle) y se mantienen 22 fichas individuales. El árbol Markdown crece de 1.137 a 1.138; los documentos mantenidos fuera de vendor pasan de 99 a 100.
- **Puerta 9.7:** continúa ABIERTA.

### 2026-11-28 — REP-059 — Riesgo de enlace de línea persistente al cancelar factura delivered

- **Fuentes contrastadas:** `utils/Doc.lsf` macro `defineDocLineRelation`, `PurchaseOrderBillReceipt.lsf`, `PurchaseOrderBill.lsf`, `BillCanceled.lsf` y `BillReceipt.lsf`.
- **Contrato de la relación:** la macro define `billLine = DATA BillLine (ReceiptLine)`, una referencia persistente de la línea de recepción a la línea de factura.
- **Asimetría observada en fuente:** `PurchaseOrderBill.billed` suma sólo Bill Ready no canceladas; por tanto, la cantidad de la factura cancelada deja de contar como facturada. Sin embargo, `PurchaseOrderBillReceipt.toBillShipped` sólo suma ReceiptLine activas con `NOT billLine(sl)`; no filtra la factura relacionada por su estado activo. `BillCanceled.cancel` marca el flag en una nueva sesión, sin limpiar la relación de línea.
- **Hipótesis funcional:** al cancelar una Bill creada bajo política `delivered`, la ReceiptLine física podría seguir activa pero continuar excluida de otra factura, impidiendo reemitir/corregir el documento por la misma política. La macro de relación genera navegación y vínculos documentales; no aporta por sí sola una liberación al cancelar.
- **No es un defecto confirmado:** debe probarse en runtime aislado: PO de 3, Receipt Done de 2, Bill delivered de 2, cancelación nativa, recalcular `toBillShipped`, generar una Bill sustituta y comprobar que sólo exista una factura activa por cantidad. Registrar también que stock/costo de la recepción existente no se dupliquen ni se cancelen por una cancelación financiera.
- **Diferenciar de BillReceipt autoCreateReceipt:** ese flujo tiene otro `WHEN` que cancela una Receipt ligada si `autoCreateReceipt` es verdadero y hay una sola Bill. No confundir esa ruta con una Receipt nacida del pedido y posteriormente facturada por delivered.
- **Estado:** riesgo de fuente documentado; prueba runtime pendiente. No modificar upstream hasta observar el comportamiento y confirmar la regla operativa.

### 2026-11-28 — REP-060 — Validación nativa de plataforma #615 (revisión completada)

- **SHA probado:** `f873f31ae0f2a24c6803222bb64fc7e575a52e00`. El checkout ejecutó workflow [#615](https://github.com/JavierGrecco/Rubrova/actions/runs/46158247302), conclusión `success`. `main` avanzó luego al commit `144bcdc89400eb029b445f02da4cb6a1f7f1b077`, que sólo amplía documentación/riesgo de integración, sin cambiar código LSF, Java, configuración ni scripts ejecutables del smoke.
- **Prevalidación:** aprobó; validación sintáctica PowerShell/Windows aprobó.
- **Build:** plataforma lsFusion 6.2, API/server, desktop-client, web-client, las diez permutaciones GWT y MyCompany 6.2 empaquetaron correctamente. GWT se compiló una vez y el empaquetado posterior confirmó que omitió la segunda compilación.
- **Runtime nativo:** PostgreSQL 18 ARM64 y servidor Java/Tomcat respondieron; RMI y PostgreSQL escucharon en loopback; HTTP 200. Chromium ejecutó UI smoke. POS, ventas, devoluciones, reglas de reintegro, inventario/reposición, recepción prevista y cancelación Done pasaron. La sonda de recepción Done se consultó antes y después del reinicio sin repetir operaciones. También pasó el backup/restore de PostgreSQL aislado, supervivencia tras la sonda local, reinicio, apagado limpio y liberación de puertos.
- **Marcadores:** `RUBROVA_NATIVE_SERVER_READY=true`, `RUBROVA_NATIVE_UI_SMOKE=passed`, `RUBROVA_NATIVE_POS_ACCEPTANCE=passed`, `RUBROVA_NATIVE_POSTGRES_BACKUP_RESTORE=passed`, `RUBROVA_NATIVE_RESTART_PERSISTENCE=passed`, `RUBROVA_NATIVE_DEMO_ACCEPTANCE=passed`, `RUBROVA_NATIVE_SMOKE=passed`.
- **Límites:** Linux x86_64 y Docker/Linux fueron omitidos; Windows tuvo sólo validación sintáctica; `RUBROVA_NATIVE_EGRESS_BLOCKED=false` y `RUBROVA_NATIVE_OFFLINE_ACCEPTANCE=not_tested`. El backup/restore comprobado fue de PostgreSQL aislado, no una recuperación integral con adjuntos en otra máquina. No extrapolar a producción.
- **Próxima puerta:** el workflow #615 no ejercita Bill/Debt/OutgoingPayment. La fixture de SupplierBillLifecycle debe pasar su propia aceptación runtime.

### 2026-11-28 — REP-061 — Fixture runtime de cancelación de factura delivered

- **Fixture agregada:** `scripts/platform/fixtures/RubrovaCIReplenishmentFixture.lsf` crea un pedido de compra independiente de 3 unidades, precio de origen 1.000, y deja desactivada explícitamente la creación automática de una Receipt desde Bill para aislar la ruta PurchaseOrder→Receipt→Bill.
- **Secuencia:** recepción nativa Done de 2 unidades, `Purchase.createBill` bajo política delivered, cambio deliberado del precio de la línea de factura a 1.250, captura de costo de Receipt, cancelación nativa de Bill y captura de si ReceiptLine sigue activa/vinculada y si la cantidad vuelve a estar disponible para reemitir.
- **Persistencia:** la API de diagnóstico guarda los resultados una sola vez y devuelve los mismos datos en la segunda lectura posterior al reinicio. La fixture no modifica filas de ledgers; utiliza acciones y propiedades nativas.
- **UI/smoke:** `inspect-mycompany-ui.py` ejecuta la sonda en el smoke inicial y en el modo persisted-only; el workflow exige un marcador de evidencia capturada en ambos momentos.
- **Pruebas estáticas:** los guards Node y la prevalidación compartida aprobaron en el workflow #616. La validación sintáctica Windows también aprobó.
- **Estado runtime:** el build/packaging de lsFusion/MyCompany y smoke nativo sigue en curso. No declarar todavía el comportamiento delivered aceptado ni parchear upstream.
- **Decisión:** si la cancelación de Bill deja Receipt activa pero `toBillShipped` en cero por la referencia persistente, confirmar primero la regla funcional y luego diseñar una corrección que mantenga el historial. Si el costo permanece basado en la factura cancelada, verificar precedencia de `ABSTRACT CASE` y el fallback al precio del pedido.
- **Próximo paso:** revisar logs del workflow [#616](https://github.com/JavierGrecco/Rubrova/actions/runs/46160101852), ajustar la fixture si la acción API de creación requiere interacción UI, y sólo tras un resultado medido abrir cambio upstream.


### 2026-11-28 — REP-062 — Corrección de límite de referencia en fixture Bill delivered

- **Workflow:** [#617](https://github.com/JavierGrecco/Rubrova/actions/runs/46160821559), SHA `1f551d4b03283e1bd61bcf46e2d8117bfb871c94`. La prevalidación compartida, Windows y la compilación/empaquetado completo de lsFusion 6.2 + MyCompany 6.2 terminaron correctamente.
- **Fallo nativo:** el smoke macOS ARM64 no llegó a ejecutar la API de cancelación. La inicialización de datos intentó guardar `vendorReference = 'rubrova-ci-bill-delivered-cancel'` (32 caracteres) en un campo PostgreSQL `varchar(30)`. SQL informó `value too long for type character varying(30)` y el servidor abortó. Los timeouts de consultas observados durante el apagado son secundarios a la interrupción; no son evidencia de un fallo funcional del circuito Bill.
- **Corrección:** se acortó la referencia del fixture a `rubrova-ci-bill-delivered`, manteniendo el mismo identificador en creación y búsqueda. Se agregó un guard Node que exige la coincidencia exacta y valida `Buffer.byteLength(..., 'utf8') <= 30`, para detectar futuras expansiones antes del runtime.
- **Alcance de evidencia:** el workflow #617 **no** ejecutó la creación/cancelación de Bill ni midió `billLine`, `toBillShipped`, stock o costo. Por tanto, REP-059 continúa como hipótesis de fuente; no se confirma ni se descarta un defecto funcional.
- **Estado:** corregido el fixture; pendiente nueva ejecución de prevalidación, build y smoke nativo. No cerrar la puerta de auditoría 9.7 ni aceptar todavía SupplierBillLifecycle en runtime.

### 2026-11-28 — REP-063 — Auditoría exacta del pago a proveedor en MyCompany 6.2

- **Fuentes fijadas:** se inspeccionó el código upstream MyCompany 6.2 en SHA `d21ca6978717b98b6300d90267f9767db7414008`: `BillPayment`, `BillPaymentInitial`, `OutgoingPayment`, `OutgoingPaymentReady`, `OutgoingPaymentDone`, `OutgoingPaymentCanceled`, `OutgoingPaymentDebt`, `OutgoingPaymentLedger`, `BillDebt`, `Debt`, `Payment`, `Account` y `CashAccount`.
- **Acción de operador:** `BillPayment.registerPayment` sólo aparece en Bill Ready; aplica el documento, crea OutgoingPayment Ready en una sesión nueva, ejecuta `fill(p,b)` para copiar tipo/proveedor/cuentas/empresa/moneda, propone el saldo remanente, imputa `left(b,p)` y abre el diálogo nativo para ajustar. Si el importe se reduce, la propia acción recorta la imputación a `amount[Debt](p)`.
- **Configuración predeterminada:** `BillPaymentInitial` asigna `vendorbank` al tipo Bill `bill`. Una fixture que use CashAccount debe elegir explícitamente `vendorcash` y asignar cuentas de caja compatibles; no debe depender del default ni de las cuentas POS ajenas a la prueba.
- **Estados y ledger:** Ready y Done son activos para OutgoingPayment; OutgoingPaymentLedger incorpora un único movimiento negativo. La transición Ready→Done no duplica el saldo. BillDebt puede marcar Bill Paid al cubrirse toda la deuda imputada, incluso si el pago que completó el saldo sigue Ready. La cancelación del pago lo vuelve inactivo y debe recalcular imputación y deuda.
- **Restricciones:** cada cuenta debe pertenecer al proveedor/empresa correspondiente y ser del tipo permitido; Payment.balance no puede ser negativo salvo `allowNegative`. La aceptación necesita fondos de apertura creados por una operación nativa y debe medir cuenta, deuda y documentos por separado.
- **Plan de prueba:** automatizar la acción UI real `registerPayment` (tiene `DIALOG`, por lo que un endpoint/API wrapper que inserta OutgoingPayment no sería equivalente). Para 100, registrar 40 y 60; comprobar saldo restante, transición de Bill a Paid, Ready→Done sin doble movimiento, cancelación, reaparición de deuda y persistencia tras reinicio. Probar `reference` substring en una prueba independiente.
- **Fuentes:** [BillPayment 6.2](https://github.com/lsfusion-solutions/mycompany/blob/d21ca6978717b98b6300d90267f9767db7414008/src/main/lsfusion/invoicing/bills/payments/BillPayment.lsf), [BillPaymentInitial 6.2](https://github.com/lsfusion-solutions/mycompany/blob/d21ca6978717b98b6300d90267f9767db7414008/src/main/lsfusion/invoicing/bills/payments/BillPaymentInitial.lsf), [OutgoingPaymentLedger 6.2](https://github.com/lsfusion-solutions/mycompany/blob/d21ca6978717b98b6300d90267f9767db7414008/src/main/lsfusion/invoicing/payments/outgoing/OutgoingPaymentLedger.lsf), [BillDebt 6.2](https://github.com/lsfusion-solutions/mycompany/blob/d21ca6978717b98b6300d90267f9767db7414008/src/main/lsfusion/invoicing/bills/BillDebt.lsf), [Payment 6.2](https://github.com/lsfusion-solutions/mycompany/blob/d21ca6978717b98b6300d90267f9767db7414008/src/main/lsfusion/invoicing/ledgers/Payment.lsf).
- **Estado:** confirmado sólo por lectura estática de la revisión 6.2 fijada. No es resultado de runtime, no constituye conciliación bancaria y no autoriza crear un ledger paralelo. La aceptación UI sigue pendiente y va después de cerrar la sonda de cancelación delivered.


### 2026-11-28 — REP-064 — Ejecutar createBill en sesión UI y no desde @@api

- **Workflow observado:** #619, SHA `41406291`, prevalidación, sintaxis Windows, compilación completa, empaquetado, arranque de servidor, autenticación UI y pruebas de recepción Ready/Done aprobaron. El paso de factura delivered falló con `UnsupportedOperationException: createFormInstance is not supported`.
- **Causa raíz:** la acción upstream `PurchaseOrderBill.createBill` crea Bill/BillLine y finaliza con `SHOW bill OBJECTS b = nb DOCKED`. Invocarla desde un endpoint `@@api` carece de contexto interactivo para construir el formulario. No es una falla de inicialización MyCompany ni evidencia de bug funcional.
- **Corrección de diseño:** separar la preparación del recibo (API de acciones nativas de Inventory), la creación de factura (Playwright navega `Compras → Órdenes de compra`, abre el pedido por `vendorReference` y pulsa `PROPERTY(createBill(o))`) y la captura/cancelación financiera (API sin formularios interactivos). El endpoint de lectura persiste los mismos valores y no vuelve a ejecutar acciones tras reinicio.
- **Integridad:** no insertar BillLine/ReceiptLine ni editar ledgers manualmente; no copiar la implementación upstream de `createBill`; no parchear MyCompany para ocultar una limitación de contexto. El botón mantiene su semántica nativa y se traduce mediante `Create_bill=Crear factura`.
- **Estado:** refactorización preparada en `main`; todavía no hay aceptación runtime de cancelación Bill delivered. Sólo se acepta cuando build, smoke UI ARM64, lecturas antes/después de reinicio y conciliación de stock/costo/enlace pasan.


### 2026-11-28 — REP-065 — Reutilizar la clave upstream Create_bill y estabilizar navegación

- **Workflow:** #620, SHA `0fd0819`. La validación documental pasó; la prevalidación compartida se detuvo en el test del glosario: `localeEntries` medía 182 frente a 181 en el lock.
- **Causa:** MyCompany 6.2 ya contiene la clave `Create_bill` (no `Create_Bill`). La traducción española fue agregada con distinta capitalización y se contó temporalmente como clave propia, sin actualizar el inventario de cobertura.
- **Corrección:** reutilizar `Create_bill=Crear factura`, recalcular el lock (`localeEntries=182`, `upstreamKeysPresent=123`, `upstreamValuesChanged=122`, `upstreamKeysMissing=1436`) y proteger el valor en el test.
- **Robustez UI:** el clic en Compras espera la visibilidad del submenú Órdenes de compra y luego abre ese elemento antes de buscar la referencia; así se evita una búsqueda inmediata mientras el navegador termina de actualizarse.
- **Estado:** corrección estática lista; no hay todavía build/smoke de la nueva ruta UI. La siguiente validación debe volver a pasar preflight, build, aceptación UI macOS ARM64 y persistencia.


### 2026-11-28 — REP-066 — Aislar la aserción de traducción al bundle global

- **Workflow:** #621, SHA `863c4b9a`. La validación documental y Windows pasaron; la prevalidación ejecutó los 40 tests de extensión y falló sólo el test de recepción Done.
- **Causa:** la aserción de la clave `Create_bill` quedó expresada como `entries.get(...)` dentro de otro test. `entries` es una variable local del test del glosario, por lo que el test de recepción produjo `ReferenceError: entries is not defined`. El contenido del bundle y el lock ya concilian.
- **Corrección:** comprobar la traducción en la fuente compartida `bundle` con una aserción de línea exacta; mantener los tests del ciclo Receipt/Bill sin dependencias de variables locales ajenas.
- **Estado:** corrección estática preparada en `main`; #622 incorpora además la apertura explícita del submenú de compras. Falta una prevalidación verde antes de habilitar build y smoke UI.


### 2026-11-28 — REP-067 — Diagnóstico de cantidad nula en preparación de recepción Bill delivered

- **Evidencia:** [workflow #623](https://github.com/JavierGrecco/Rubrova/actions/runs/46165889909), SHA `4e8bb3edee4f10ee8051d4f299ace9be9e87bf8f`. Prevalidación compartida (40 tests), sintaxis Windows, compilación completa y empaquetado de lsFusion 6.2 + MyCompany 6.2 terminaron correctamente.
- **Hecho de runtime:** el servidor nativo registró `Logics instance has successfully started` y `Server has successfully started`; la UI respondió HTTP 200 y llegó a `/main`. Los escenarios de recepción Ready/Done, cancelación y persistencia ejecutados antes de la sonda Bill reportaron éxito.
- **Fallo delimitado:** `rubrovaPrepareSupplierBillDeliveredReceiptApi` respondió HTTP 200; el inspector confirmó `executed=true` y `orderReference=rubrova-ci-bill-delivered`, pero leyó `receiptQuantity=null` en lugar de 2. La función abortó antes de navegar al pedido y antes de invocar `Purchase.createBill` en UI. No se observó error de compilación, arranque, HTTP, `Bill`, deuda ni ledger.
- **Hipótesis aún abiertas:** `done(ReceiptLine)` no queda asignado; la acción nativa `Inventory.validate(Receipt)` cambia/limpia su valor; el objeto de línea consultado no es el esperado; o la respuesta JSON no refleja la propiedad almacenada. #623 no imprimía el cuerpo antes de la aserción y no discrimina entre ellas.
- **Diagnóstico implementado en este cambio:** el fixture persiste snapshots de `done(ReceiptLine)` tras la asignación y después de `Inventory.validate`, además del estado `done(Receipt)` del encabezado; el inspector conserva el JSON bruto de la API antes de las aserciones. Las regresiones estáticas obligan a mantener esta evidencia. No se sortea la validación nativa ni se reemplaza el dato por un valor esperado.
- **Regla:** no limpiar `billLine`, no cambiar el comportamiento de ReceiptDone/Inventory, no escribir ledgers y no avanzar a pago hasta disponer de la medición de Bill entregada/cancelada.
- **Próximo criterio:** `receiptQuantity=2`, `lineDoneAfterAssignment=2`, `lineDoneAfterValidate=2`, `receiptDoneAfterValidate=true`, stock 10→12 y `toBillShipped=2`; luego la creación de factura debe ocurrir mediante el botón UI nativo y no desde `@@api`.


### 2026-11-28 — REP-068 — Mantener identidad de Receipt después del recálculo de PurchaseOrderReceipt

- **Fuente upstream exacta:** `vendor/mycompany/src/main/lsfusion/purchase/inventory/receipts/orders/PurchaseOrderReceipt.lsf`, SHA `9cecd0ea10c6a630c717b8c1a244229ce03a5d9a`. `reserveReceipt` es `DATA Receipt (Order)`. El evento limpia el vínculo si la Receipt deja de estar Ready; luego busca otra Ready ligada al pedido o crea una nueva si `toReceive(Order)>0`.
- **Interpretación del falso nulo:** el fixture usaba `Purchase.reserveReceipt(order)` y derivaba `ReceiptLine` de esa función incluso después de `Inventory.validate()`. Para PO qty 3 y Receipt Done qty 2, el evento puede mover la referencia del pedido a una nueva Receipt Ready por qty 1. Consultar después la cantidad Done de la reserva nueva devuelve NULL aunque la Receipt original conserve su cantidad Done y su movimiento físico.
- **Cambio:** persistir referencias `ReceiptOriginal`/`ReceiptLineOriginal` antes de completar la recepción; usarlas para costo, cantidad, estado y vínculo BillLine. Guardar aparte `ReceiptReplacement`/línea/demanda y observar `toBillShipped` después de validar, antes de crear Bill. El inspector exige original=2, replacement Ready=1, `toReceive=1`, `toBillShipped=2`, stock 10→12, sin suprimir los eventos nativos.
- **Evidencia runtime:** run #624, que prueba la etapa de snapshots anterior al cambio, debe registrarse por separado cuando termine; este ajuste de identidad requiere su propia prevalidación, build y smoke. No declarar todavía Bill delivered/cancellation aceptado.

### 2026-11-28 — REP-069 — Ejecutar cancelación de factura mediante la acción nativa UI

- **Evidencia:** [workflow #625](https://github.com/JavierGrecco/Rubrova/actions/runs/46168291911), SHA `fbf43c4ed04f3693b4561014b65190bc0be9d85b`. Prevalidación, validación Windows y compilación/packaging pasaron. El smoke nativo macOS ARM64 confirmó el recibo Done parcial (2), reserva sustituta Ready (1), `toBillShipped=2`, stock 10→12 y el clic UI de Crear factura.
- **Fallo delimitado:** la lectura posterior a creación/cancelación devolvió HTTP 200 con cuerpo que no se pudo interpretar como JSON. La UI confirma `UI_SUPPLIER_BILL_CREATE_ACTION_EXECUTED=true`; no hay marcador de cancelación ni evidencia suficiente para concluir si el documento fue cancelado.
- **Corrección:** desdoblar la secuencia. Primero endpoint de preparación actualiza la línea de factura a 1.250 y captura cantidad/precio/costo. Luego Playwright pulsa `PROPERTY(cancel(b))` mediante la acción nativa UI. Por último, un endpoint de sólo lectura registra la cancelación real, costo restante, enlace a BillLine, stock y capacidad de reemisión. El inspector conserva el cuerpo bruto de respuestas para no ocultar futuros errores.
- **Integridad:** no se invoca `Invoicing.cancel` desde `@@api`; no se parchea MyCompany ni se alteran ledgers. La acción de cancelación usada es la misma que ofrece la pantalla Bill.
- **Estado:** el cambio se incorporó en `2a14874`; prevalidación y Windows están en ejecución. Aún no declarar aceptada la cancelación ni avanzar al ciclo de pagos hasta obtener lectura persistida después del reinicio.

### 2026-11-28 — REP-071 — Guardar la factura con el control GWT nativo

- **Evidencia histórica:** en #634 el formulario Bill mostraba el control inferior Guardar, pero el test no lo identificaba por roles ni por input submit.
- **Corrección:** resolución alternativa por texto exacto visible, con unicidad, estado enabled y diagnóstico de ancestros. No se usan coordenadas ni posiciones fijas; no se rellenan número o precio.
- **Alcance:** permite aplicar la sesión de `Purchase.createBill`; por sí sola no demuestra que Bill se haya persistido ni que el número se haya generado.

### 2026-11-28 — REP-072 — Diagnosticar lectura de Bill mediante el vínculo nativo

- **Evidencia:** [workflow #636](https://github.com/JavierGrecco/Rubrova/actions/runs/46191574213), SHA `e4306f162104302808bbb743e8c3ad5f11a96e5f`. Prevalidación, validación Windows, build/empaquetado, inicio del runtime nativo macOS ARM64 y autenticación pasaron. Las pruebas previas de recepción parcial también pasaron: Receipt Done=2, reserva reemplazante Ready=1, `toBillShipped=2`, stock 10→12.
- **Acción real observada:** Playwright ejecutó `Crear factura` y aplicó `Guardar` por texto exacto del control GWT; el dispatch respondió HTTP 200 y la UI indicó que los cambios se guardaron.
- **Fallo delimitado:** el endpoint de lectura posterior respondió HTTP 200 con `receiptNumber` y `receiptQuantity`, pero no devolvió `executed`, número/referencia de Bill ni relaciones. La captura posterior muestra Número vacío. El test se detuvo antes de cancelar; no hay evidencia de costo Bill activo, cancelación, reemisión ni persistencia de Bill tras reinicio.
- **Investigación de fuente:** `PurchaseOrderBill.createBill` crea el documento en `NEWSESSION`, asigna tipo/proveedor/referencia y líneas, y la macro `defineDocLineRelation(order,bill)` genera la relación nativa `Purchase.in(Order,Bill)`. `BillInitial` configura serie `PDP`; `MetaNumerator.defineNumberType` genera número al cambiar el tipo cuando existe numerador. `BillReceiptCost` es productor nativo de costo por precio Bill × cantidad recibida × tipo de cambio / coeficiente SKU + costo de servicios adicional.
- **Cambio diagnóstico:** la fixture identifica Bill por `Purchase.in(Order,Bill)` y exporta conteos independientes por vínculo y `vendorReference`, además de estado, número, tipo y numerador. La UI exige una única Bill para cada criterio. Se agregan regresiones estáticas; creación y guardado continúan siendo acciones UI. No se modifica MyCompany ni documentos/ledgers por SQL/API.
- **Ajuste de preflight:** el primer run #637 (commit `9580f88`) ejecutó 39/40 tests y detectó una aserción de regresión mal acotada: comprobaba una función auxiliar de conteo dentro del endpoint, aunque está declarada al nivel del fixture. Se corrigió para comprobarla en el archivo completo; no llegó a ejecutarse build ni runtime. La nueva ejecución debe confirmar este ajuste.
- **Criterio siguiente:** repetir el runtime y obtener Bill única, número no vacío, referencia, vínculos OrderLine/ReceiptLine y costo medido. Después cancelar por UI y leer el estado; probar reemisión y persistencia sólo según el resultado. No limpiar `billLine(ReceiptLine)`, no editar Bill Ready ni empezar pagos hasta aceptar esta ruta.

### 2026-11-28 — REP-073 — Auditoría de rama fusionada y limpieza remota completada

- **Commit principal auditado:** `d564c3617004edff416a3bbc6ce1228ab4224559`. **PR #16:** cerrado y fusionado por squash en `4f166410d9ca9c02e570b8b9159167064380bc89`; el commit de squash es ancestro de main.
- **Rama revisada:** `work/pos-refund-cumulative-method-guard`, HEAD `c214e1d1f8ca17a62286aa9e0056d871b69f53bd`. La comparación mostró 64 commits exclusivos debido a que la integración fue por squash, no porque el código siguiera pendiente.
- **Contenido verificado:** módulos/propiedades del guard de reintegros acumulados, cambio de formulario POS, `APPLY SERIALIZABLE`, localización, lock, patcher upstream, fixtures, escenarios concurrentes, cancelación/persistencia, staging y scripts de despliegue están en main. El run #509 aceptó esa implementación sobre el HEAD del PR; los archivos funcionales principales revisados coinciden con main o están superados por versiones posteriores.
- **Limpieza remota completada:** el propietario ejecutó `git push origin --delete work/pos-refund-cumulative-method-guard` el 28/11/2026. La verificación posterior de ramas devuelve exclusivamente `main`; el listado de PR abiertos devuelve 0. No queda una rama funcional pendiente de integrar ni un puntero remoto histórico por limpiar.
- **CI del diagnóstico Supplier Bill:** commit `d564c3617004edff416a3bbc6ce1228ab4224559`, run [#638](https://github.com/JavierGrecco/Rubrova/actions/runs/46194671275). A las 22:09 UTC del 28/11, preflight compartido (40/40), validación Windows y compilación completa lsFusion/MyCompany estaban en success. El smoke macOS ARM64 había completado preparación de toolchains/artefactos y estaba iniciando el servidor nativo con Java, PostgreSQL y Tomcat; todavía no tenía conclusión. Los diagnósticos Docker/Linux y Linux nativo están configurados como no bloqueantes y quedaron omitidos. La validación documental [#111](https://github.com/JavierGrecco/Rubrova/actions/runs/46194943176) terminó en success. No declarar aceptación runtime ni Supplier Bill hasta cerrar el smoke y conciliar los datos.

### 2026-11-28 — REP-074 — Vía nativa para diferenciar el costo Bill vs Order

- **Fuente exacta:** MyCompany 6.2 fijado. `utils/Doc.lsf` define `readonly(doc)` a partir de `readonly(status(doc))`/ `dataReadonly(doc)`; `BillReady.lsf` declara Ready sin marcarlo readonly; `Bill.lsf` expone precio de BillLine condicionado a `readonly(b)`.
- **Implicación:** el estado Ready (“A pagar”) no implica por sí solo que el precio de línea sea ineditable. Existe una vía legítima potencial para variar el precio mediante el formulario nativo antes de Guardar, sin API, SQL ni patch upstream.
- **Diseño del ensayo discriminante:** fixture separada con OrderLine a $1.000 y BillLine ajustada a $1.250 por UI; 2 unidades, `rate1=1`, coeficiente SKU=1 y `extraCost=0`. Medir costo de ReceiptLine para distinguir el cálculo basado en pedido ($2.000) del basado en Bill ($2.500), y volver a medir tras cancelación.
- **Límite:** análisis estático; falta comprobar control visible/editable, aplicar cambio en UI y medir resultado runtime. Mantener separado de SB-02/SB-04 y no escribir precio ni costo por API.

### 2026-11-28 — REP-075 — Prioridad estática del productor de costo de factura

- **Declaración dueña:** `ReceiptCost.cost(ReceiptLine)` es `ABSTRACT CASE`; MyCompany 6.2 añade implementaciones desde `PurchaseOrderReceiptCost` y `BillReceiptCost`.
- **Orden de composición:** `MyCompany.lsf` exige `Purchase` antes de `BillReceiptCost` y comenta explícitamente que este último debe inicializarse después de Purchase. En lsFusion 6.x, `ABSTRACT CASE` usa `OVERRIDE FIRST` por defecto; la última implementación agregada tiene prioridad cuando varias condiciones coinciden. La hipótesis estática es que `BillReceiptCost` prevalece cuando ReceiptLine tiene vínculos a OrderLine y BillLine.
- **Riesgo tras cancelar:** la condición de `BillReceiptCost` comprueba vínculo BillLine, crédito y dataCost, no el estado activo/cancelado de Bill. Si `billLine(ReceiptLine)` persiste luego de cancelar, el costo podría continuar basado en Bill y la ReceiptLine podría seguir excluida del cálculo delivered. SB-04 ya captura costo, vínculo y cantidades; interpretar el runtime antes de decidir reemisión.
- **Diseño discriminante:** una fixture aparte variará el precio de BillLine mediante UI nativa ($1.250 frente a OrderLine $1.000), con 2 unidades, rate 1, coeficiente 1 y extraCost 0. Medir costo antes y después de cancelar, incluyendo `ReceiptCostLedger`/ `costAmount(Receipt)`.
- **Límite:** análisis de fuente, no resultado funcional. No limpiar relaciones, modificar precio por API ni introducir un patch upstream hasta observar el comportamiento nativo.

### 2026-11-28 — REP-076 — Primer foco comercial Retail y corrección de la relación Order-Bill

- **Decisión de producto:** el primer objetivo comercial será Rubrova Retail para kioscos, almacenes y minimercados; el piloto inicial se limita a una sucursal, una caja y un depósito. Rotisería será la primera expansión sectorial y panadería vendrá después, sobre el mismo POS, catálogo, compras, inventario, caja y datos. Supermercado, multisuucursal, mayorista y canales externos se escalan luego del piloto.
- **Datos desde la primera operación:** la especificación `docs/DATA_CAPTURE_AND_ANALYTICAL_FOUNDATION.md` ya define dimensiones, temporalidad, fotografías históricas de producto/precio/costo, ventas, compras/recepciones, inventario, pagos, caja, devoluciones, calidad y exportación. Es una especificación, no evidencia de implementación completa. No crear una base analítica paralela ni postergar captura; primero validar las autoridades nativas y luego construir una capa de informes de sólo lectura, conciliada. Candidatos iniciales: DuckDB + Parquet y SQL versionado; no se aceptan como dependencias de producción todavía.
- **Resultado del run #643:** preflight (40/40 en la suite de extensión y suites complementarias), Windows y build/packaging completos pasaron. El servidor nativo macOS ARM64 arrancó. La UI ejecutó la acción nativa Crear factura y Guardar; la lectura independiente observó una única Bill por relación con el pedido y por referencia, número `PDP/000001`, cantidad 2, precio 1.000, vínculos OrderLine/ReceiptLine y costo 2.000. El smoke falló al comprobar `billBelongsToOrder`: `Purchase.in(Order, Bill)` retorna un conteo numérico (1), mientras Python exigía identidad booleana `is True`. No era ausencia de relación ni fallo de numeración; cancelación aún no se ejecutó.
- **Corrección en main:** fixture `RubrovaCIReplenishmentFixture.lsf` convierte el conteo en condición booleana `Purchase.in(...) > 0` (commit `7aeeab10d1090139094e25ab1af122754d0aeaa8`); regresión estática actualizada (commit `839dde0adccbc7923f2ee47a250b8def114b1180`). La prevalidación y Windows de #645 pasan; al registrar esta entrada, la compilación completa estaba en curso. Run [#645](https://github.com/JavierGrecco/Rubrova/actions/runs/46197696231) es la próxima evidencia; no declarar cancelación, costo posterior, reemisión ni reinicio aceptados hasta observar sus resultados.
- **Cambio de secuencia del roadmap:** cerrar primero ciclos transaccionales y de costos; después preparación local, Retail MVP, piloto, informes/analítica, rotisería, panadería y escala de canales. El diseño admite futuras sucursales desde el inicio, pero el primer despliegue no las exige.



### 2026-11-29 — REP-079 — Revalidación Supplier Bill #669 y ficha individual de PurchaseOrderBillReceipt

- **Base/evidencia:** `main` SHA `bf0ba29cd33f22a485ef422b8922651eb85f9582`; [run #669](https://github.com/JavierGrecco/Rubrova/actions/runs/46301121593). Prevalidación, Windows, build/packaging y smoke macOS ARM64 terminaron en success. Linux nativo y Docker/Linux quedaron omitidos/no bloqueantes.
- **Comportamiento:** el runtime creó Bill desde UI nativa, canceló y confirmó por lectura independiente `canceled(Bill)=true`. Receipt física siguió activa/Done y stock persistido fue 12 (10 inicial + 2 recibidas). El puntero ReceiptLine→BillLine siguió presente y `toBillShipped=0`. El smoke informó `UI_SUPPLIER_BILL_DELIVERED_REISSUE_BLOCKED=true` como diagnóstico esperado; no se marca la reemisión como aceptada.
- **Diagnóstico del test:** se separó stock pre-recepción de stock persistido tras la recepción. No se relajó la regla de negocio ni se presentó una prueba omitida como aprobada.
- **Ruta exacta del módulo:** el catálogo de módulos del run #669 identifica `PurchaseOrderBillReceipt`, REQUIRE `PurchaseOrderBill`, `PurchaseOrderReceipt` y `BillReceipt`; consumidores directos `Purchase` y `PurchaseOrderBillReceiptInitial`. El módulo es alcanzable desde `MyCompany` y desde Rubrova. Fuente: política `delivered`, `toBillShipped(Order)`, `toBill(Order)+=`, `fill(Bill,Order)+`, `fill(ReceiptLine,BillLine)+`; sin clases, formularios, APIs o ledgers propios.
- **Decisión:** agregar ficha individual `docs/platform-audit/modules/PurchaseOrderBillReceipt.md`, enlazarla en directorio/índice y proteger su presencia/inventario con el test documental. Su matriz RI-01…RI-11 define cancelación, reemisión, historia, rollback, recepción inmediata, costo diferencial, concurrencia y reinicio antes de programar.
- **Diseño permitido, todavía no implementado:** módulo Rubrova aislado que contribuya a `toBill(Order)` y agregue implementación `fill(Bill,Order)`; registro histórico tipado append-only para match anterior/nuevo. No borrar Bill1 ni escribir SQL, stock, costo, deuda o pagos directamente.
- **Consumidores a proteger:** `BillReceipt.done(BillLine)`, `BillReceiptCost.cost(ReceiptLine)`, `BillReceiptCostService.extraCost(ReceiptLine)`; excluir `immediate(Receipt)` y permitir sólo una Bill activa por cantidad.
- **Pendientes:** orden ABSTRACT LIST en lsFusion 6.2; semántica CHANGED/PREV/DROPPED; atomicidad/rollback de puntero e historia; concurrencia; costo Bill vs Order; permisos negativos; persistencia tras reinicio. SB-04 confirmado; SB-05, SB-06 y SB-07 pendientes.


### REP-080 — Hallazgo AutoReceipt y efecto de costo (2026-11-29)

- La fuente `BillReceipt.lsf` puede crear Receipt inmediata desde Bill Ready cuando `autoCreateReceipt(type(Bill))` está activo. Para el flujo Purchase→Receipt→Bill, donde la recepción física ya existe, es una precondición que el flag del BillType esté en NULL/FALSE; la fixture CI lo desactiva. No alternar ese dato global desde la acción de reemisión.
- #669 observó `receiptCostAfterBillCancel=2000`: el costo continúa utilizando la BillLine cancelada mientras el puntero nativo permanezca asignado. No hay aceptación de Bill2 ni de costo diferencial.
- La semántica upstream de `ABSTRACT LIST` está documentada: ejecución secuencial y LAST por defecto. El gate pendiente es runtime 6.2 para NEWSESSION/APPLY, cancelación del formulario y rollback de relación + historia tipada.


### REP-081 — Efecto de reasignación de BillLine sobre CostLedger (2026-11-29)

- `ReceiptCostLedger` se define como AGGR de ReceiptLines Done cuya Receipt permanece activa. `calcAmount(ReceiptCostLedger)` consume `cost(ReceiptLine)`, mientras `InCostLedger.amount` es MATERIALIZED.
- `BillReceiptCost.cost(ReceiptLine)` consulta el BillLine vigente; `BillReceiptCostService.extraCost` también se distribuye usando el mismo puntero.
- El valor medido por #669 tras cancelar Bill1 fue ARS 2.000, pero aún no hay sustituta. Una reasignación a Bill2 podría alterar la fuente calculada sin que esté probado cómo se actualiza el importe materializado y sus agregados.
- Gate RI-08 ampliado: PO $1.000 / Bill1 $1.000 / Bill2 $1.250; leer costo de ReceiptLine, registro ReceiptCostLedger y agregados por ubicación/producto antes y después. No escribir `dataAmount` ni generar ajuste compensatorio hasta comprobar el mecanismo nativo y aprobar una política de valuación.


### REP-082 — RI-08: costo manual y servicios (2026-11-29)

- `ReceiptCost.cost` prioriza `dataCost(ReceiptLine)` cuando existe; `BillReceiptCost.cost` sólo aporta precio de BillLine si `NOT dataCost`. RI-08 debe confirmar que el campo manual está NULL para el caso dinámico y probar el override manual por separado.
- `BillReceiptCostService.extraCost` usa `costAllocated(billLine(ReceiptLine))`; agregar escenario de servicio cuando se acepta costo diferencial.


### REP-083 — Historial tipado y protección de Receipt inmediata (2026-11-29)

- La auditoría visual reutilizará el historial documental de Receipt mediante `defineDocHistoryLineProperty`, luego de validar la presentación de Bill/BillLine anterior/nueva. `defineHistoryProperty` genérico aporta fecha, usuario, equipo y PREV, pero obedece `disableHistory()`; no es autoritativo.
- La fuente de verdad será un historial Rubrova tipado append-only (ReceiptLine, BillLine anterior/nueva, tipo, fecha/hora, usuario y correlación). Su inserción debe confirmar/revertir en la misma sesión que la reasignación; proteger objetos eliminados con IS ReceiptLine y gestionar DROPPED.
- `PREV/CHANGED` compara con el estado inicial de la sesión. Un Bill1→Bill2 produce un único match por transición final.
- `BillReceipt.newReceipt` marca Receipt generada como immediate y Done; su evento de cancelación de Bill puede cancelar Receipt relacionada cuando AutoReceipt está activo. Excluir immediate aunque exista OrderLine, porque el hook BillReceipt copia orderLine a la Receipt inmediata.
- RI-12 agrega historial con `disableHistory` activo, rollback al descartar formulario, bajas de ReceiptLine y configuración AutoReceipt NULL/FALSE/TRUE.


### 2026-11-29 — REP-084 — Revalidación integral #670 sobre main

- **SHA probado:** `5ac7d9941e0ff240d6b6a3d65f1cd11002a5a4b7`. [Workflow #670](https://github.com/JavierGrecco/Rubrova/actions/runs/46304407048) terminó `success`; [mapa documental #134](https://github.com/JavierGrecco/Rubrova/actions/runs/46304407120) también terminó `success`.
- **Jobs bloqueantes en success:** prevalidación local compartida, validación Windows, compilación completa del fork lsFusion 6.2 + MyCompany 6.2 y smoke del servidor nativo macOS ARM64. Los diagnósticos de Linux x86_64 nativo y Docker/Linux quedaron `skipped`, no aprobados.
- **Runtime general:** RMI y PostgreSQL ligados a loopback; interfaz HTTP 200; autenticación y UI POS aceptadas; cierre ordenado y liberación de puertos; backup/restauración PostgreSQL del entorno de prueba; prueba general de persistencia tras reinicio; demo local aceptada. `RUBROVA_NATIVE_EGRESS_BLOCKED=false` y `RUBROVA_NATIVE_OFFLINE_ACCEPTANCE=not_tested`.
- **Supplier Bill:** el flujo de UI creó `PDP/000001` a partir de orden `ZKP/000004` y Receipt `PIC/000004`, con 2 unidades Done. La cancelación nativa fue confirmada por lectura independiente: `canceled(Bill)=true`; Receipt activa/Done; stock 10→12 antes y después de cancelar. La referencia singular ReceiptLine→BillLine quedó vinculada; `billed(OrderLine)=0`, `toBillShipped(Order)=0` y `UI_SUPPLIER_BILL_DELIVERED_REISSUE_BLOCKED=true`. Esto vuelve a aceptar el diagnóstico: cancelar Bill no libera automáticamente la ReceiptLine para reemisión.
- **Límite de la aceptación:** no se creó Bill2 ni se probó persistencia específica de Bill1/Bill2 y match tipado tras reiniciar. El costo reportado ARS 2.000 usa precio de orden y factura ambos ARS 1.000; no discrimina productores ni valida costo diferencial. No es evidencia de aceptación de RI-06…RI-12.
- **Siguiente trabajo:** cerrar el route exacto de `PurchaseOrderBillReceipt`, proteger AutoReceipt y CostLedger con regresiones estáticas, validar la ficha y diseñar el match tipado/rollback. Sólo después abrir un test runtime dedicado para Bill2, precio diferencial, concurrencia, permisos y restart.


### REP-085 — Ciclo nativo de sesión de Supplier Bill (2026-11-29)

- Fuente 6.2: `PurchaseOrderBill.createBill` hace APPLY de la orden; inicia NEWSESSION; crea la Bill y líneas ordered; llama `fill(nb,o)`; ejecuta `executeLocalEvents()`; y abre `SHOW bill OBJECTS b=nb DOCKED` dentro de la sesión.
- La extensión de reemisión debe limitarse a `toBill(Order)+=` y `fill(Bill,Order)+`; no copiar createBill ni interponer HTTP. La asignación de BillLine nueva, puntero vigente e historial tipado se crean dentro del mismo hook antes de mostrar Bill2.
- La guía lsFusion 6.x indica que SHOW espera por defecto (WAIT), que DOCKED es presentación como pestaña y que el formulario puede ser dueño de la sesión. Guardar aplica la sesión; Cancelar descarta sus cambios. APPLY ejecuta eventos de aplicación dentro de la transacción.
- Diseño respaldado por fuente/documentación: Bill2+puntero+match tipado deberían commit/rollback juntos si todas las escrituras ocurren en esa NEWSESSION. La aceptación runtime sigue pendiente.
- RI-13 agrega Guardar, Cancelar, Cerrar, eventos y concurrencia. No se debe marcar el diseño como aceptado hasta probar RI-13a/b/c/d/e en el runtime de la versión fijada.


### REP-086 — Control de concurrencia al guardar Bill2 (2026-11-29)

- lsFusion v6 documenta que APPLY usa el aislamiento predeterminado de base; APPLY SERIALIZABLE se debe pedir explícitamente. PurchaseOrderBill.createBill sólo declara APPLY para guardar la orden antes de NEWSESSION; el formulario Bill DOCKED aplica después con su ciclo estándar y la fuente no especifica SERIALIZABLE.
- Rubrova tiene precedente en la protección de reintegros acumulados POS: patch fuente RETURN_PAYMENT_APPLY_AFTER agrega APPLY SERIALIZABLE y el smoke enfrenta dos solicitudes concurrentes.
- La documentación oficial v6 distingue `APPLY BEFORE` (antes de la transacción), `APPLY` (dentro de la transacción) y `APPLY AFTER` (después del commit). Un handler `APPLY BEFORE` no convierte por sí mismo el Guardar estándar en `SERIALIZABLE`; ejecutar otro APPLY desde él introduce un segundo ciclo que requiere prueba de reentrada y propiedad de sesión.
- `Bill.lsf` declara el formulario editable `FORM bill ... EDIT Bill OBJECT b`. En el runtime 6.2, `System.formApply` (Alt+Enter) usa `context.apply()` sin solicitar serializable; `System.formCancel` (Shift+Escape) descarta la sesión mediante `form.formCancel(context)`. `DefaultFormView` coloca ambas acciones en la barra derecha y MyCompany usa `REMOVE PROPERTY(formRefresh())` en `Authentication.lsf`.
- Se agregó `RubrovaCIBillSerializableSaveFixture.lsf`, fixture sólo de CI que retira `System.formApply` del formulario nativo Bill y agrega una acción `APPLY SERIALIZABLE`. El instalador temporal la agrega al `REQUIRE` sólo para el runtime descartable; `RubrovaCustom.lsf` de producción no la requiere. El navegador verifica que Alt+Enter no persista Bill, que `System.formCancel` permanezca visible y que el botón propio confirme la misma Bill mediante una lectura HTTP independiente. La reemisión continúa bloqueada hasta que el smoke sea verde y aún requiere RI-13/RI-14, historial tipado, precio diferencial y concurrencia real.
- El snapshot vendorizado lsFusion 6.2 confirma reintentos en `DataSession.transactApply` cuando una `SQLHandledException` autoriza `repeatApply`: conflictos/deadlocks y ciertos tipos de timeout son repetibles; `CANCEL` no lo es; `SQLRetryException` tiene límite. El timeout transaccional puede pedir intervención del usuario o usar un límite en background. Bill2, la reasignación y el match deben ser transaccionales e idempotentes; no ejecutar efectos externos irreversibles dentro del APPLY. Ver §18 del pasaporte `PurchaseOrderBillReceipt`.
- RI-14a…e prueba el aislamiento real, la única vía de guardado, doble operador, reintentos, rollback y cancelación concurrente. Hasta entonces la reemisión no se acepta para operación concurrente.
- Referencias: [Form events v6](https://docs.lsfusion.org/v6/Form_events/) · [Apply changes v6](https://docs.lsfusion.org/v6/Apply_changes_APPLY/).

### 2026-11-30 — REP-099 — El informe de gastos exige columnas calculadas en PROPERTIES READONLY independientes

- El workflow [#718](https://github.com/JavierGrecco/Rubrova/actions/runs/46564747820), commit `73c0b931b3a0d85827f772636d4fc67f31230ad9`, pasó prevalidación compartida, validación Windows, compilación completa lsFusion 6.2 / cliente GWT / MyCompany 6.2, empaquetado y publicación de artefactos.
- El smoke macOS ARM64 preparó correctamente Java 21 ARM64, Python 3.13, PostgreSQL 18 ARM64 y Chromium. La inicialización de lógica falló antes de abrir HTTP, con `RUBROVA_NATIVE_FAILURE_KIND=lsfusion_logic_initialization` y ubicación `RubrovaRetailCashExpenses:261:63`.
- Diagnóstico íntegro del parser: `RubrovaRetailCashExpenses:257:40 mismatched input '(' expecting ';'` y `RubrovaRetailCashExpenses:261:63 no viable alternative at input ','`. La causa fue incluir alias calculados `'Turno' = number(session(e))` y `'Caja' = namePos(session(e))` dentro de `PROPERTIES(e)`, donde el parser espera propiedades del objeto.
- **Corrección:** separar las columnas calculadas en una declaración `PROPERTIES READONLY` independiente, conforme al patrón upstream de `SalesLedgerReport.lsf`; mantener el resto de columnas como `PROPERTIES(e)`. El menú se hace explícito en español con la carpeta `Comercio > Informes`.
- **Nueva aceptación UI:** después de marcar el gasto sintético como pagado, Chromium abrirá el informe y verificará `RCE/000001`, categoría Otros gastos operativos, ARS 300, turno `SM/000001`, POS Caja de prueba Rubrova, y regresará a Punto de venta para continuar el cierre. Se agregan marcadores separados de resumen por categoría y detalle.
- **Estado:** #718 no llegó a iniciar la aplicación ni a la UI. La compilación aprobada no se interpreta como aceptación del informe; sólo la próxima ejecución nativa completa puede aceptar RCE-REPORT-01. Los jobs Linux/Docker `skipped` no son aprobaciones.

### 2026-11-30 — REP-098 — RCE-01 aceptado: cierre de turno y persistencia tras reinicio

- El workflow [#717](https://github.com/JavierGrecco/Rubrova/actions/runs/46561796058), commit `363ac9acd51d5e747bb8d9482dc095db3d27a4fe`, concluyó `success`: prevalidación compartida, Windows, compilación/empaquetado de lsFusion/MyCompany 6.2 y smoke nativo macOS ARM64 terminaron correctamente.
- RCE-01a/b/c: fondo ARS 500, alta UI de `RCE/000001` ARS 300 en Draft, relación con `SM/000001`, categoría `RCE-OTR`, cuenta correcta y saldo sin cambios.
- RCE-01d: `beforeClose` bloqueó cerrar con el Draft. Tras descartar `MESSAGE` mediante «Cerrar», la fixture confirmó OPEN, un borrador y saldo ARS 500.
- RCE-01e: la acción UI marcó Done; una lectura independiente confirmó `paidCount=1`, `paidAmount=300`, saldo ARS 200 y ningún pago espejo.
- RCE-01f: después del pago, el cierre nativo guardó `closingDateTime=2026-12-01T02:44:38`; la API informó CLOSED y saldo ARS 200. El supervisor/servidor se detuvo limpiamente y, después del reinicio, la fixture volvió a leer el mismo RCE/000001 Done por ARS 300, su nota, categoría, cuenta, turno cerrado, cero borradores, cero espejos y saldo ARS 200. Marcadores finales: `UI_RESTART_PERSISTENCE_CASH_EXPENSE=true` y `UI_RESTART_PERSISTENCE_CASH_RECONCILED=true`.
- La captura `rubrova-native-login-cash-expense-paid.png` muestra el RCE en la grilla POS como «Finalizado» y el monto ARS 300; `rubrova-native-login-session-closed.png` muestra la sesión cerrada y la acción «Abrir turno». Artefacto CI: `rubrova-native-runtime-smoke-macos-arm64.zip`, ID `15446492585`.
- **Decisión:** RCE-01a…RCE-01f queda aceptado en la arquitectura runtime nativa macOS ARM64. Los jobs opcionales Linux x86_64 y Docker/Linux quedaron `skipped`, no aprobados; no se amplía la afirmación a esas plataformas. Arqueo físico, permisos negativos por rol y movimiento compensatorio siguen fuera de este criterio.

### 2026-11-30 — REP-097 — RCE: validar la sesión al pagar, no durante toda la vida del gasto

- El workflow [#716](https://github.com/JavierGrecco/Rubrova/actions/runs/46558274495), commit `c2b6d0e`, pasó validación Windows, prevalidación compartida (incluida la regresión del selector MESSAGE), compilación/empaquetado de lsFusion/MyCompany 6.2 y preparación/arranque del runtime nativo macOS ARM64.
- El smoke verificó alta UI del Draft `RCE/000001` por ARS 300, bloqueo de cierre mientras el borrador estaba pendiente (incluida lectura posterior independiente), y pago Done por ARS 300 con saldo que pasó de ARS 500 a ARS 200 y cero ingresos espejo.
- **Fallo funcional real:** el cierre normal posterior al pago fue rechazado por la constraint global de `RubrovaRetailCashExpenses`, que exigía `opened(session(op))` para todo gasto Done. MyCompany `Session.close` asigna `closingDateTime` antes de `APPLY`, por lo que el cambio esperado a CLOSED hacía falsa esa invariante incluso para un egreso pagado correctamente. El API confirmó que el turno quedó OPEN; no fue un timeout ni un fallo del test harness.
- **Corrección:** la constraint permanente conserva importe positivo, nota y categoría; una segunda constraint usa `SET(Invoicing.done(op))` para exigir sesión abierta sólo en el cambio NULL → pagado. La acción de UI mantiene su guard de turno abierto. Así el gasto pagado conserva su validez histórica al cerrar el turno, sin permitir pagar desde una sesión cerrada.
- **Estado:** #716 no valida el cierre ni la persistencia final, y RCE-01 no está aceptado. La nueva ejecución debe demostrar cierre con `closingDateTime`, sesión CLOSED, conciliación de saldo ARS 200 y lectura del mismo gasto tras reinicio. Los jobs Linux/Docker `skipped` no son aprobaciones.

### 2026-11-30 — REP-096 — RCE: el MESSAGE de bloqueo usa Cerrar, no btn-primary

- El workflow [#714](https://github.com/JavierGrecco/Rubrova/actions/runs/46555745788), SHA `3c69c94d`, pasó prevalidación, Windows, compilación, empaquetado y arranque de Rubrova en Java 21 ARM64 + PostgreSQL 18 + Tomcat. La UI confirmó el Draft `RCE/000001` por ARS 300, con `RCE-OTR`, cuenta correcta, saldo ARS 500 y una fila visible en Gastos del turno.
- El flujo llegó a ejecutar `Cerrar turno` y aceptar la confirmación `CONFIRM` «Sí». El hook `beforeClose` presentó correctamente el `MESSAGE` «Hay gastos de caja en borrador. Pagalos o eliminá los borradores antes de cerrar el turno»; la captura conservada muestra el turno «Abierto» y un único botón neutral «Cerrar».
- **Causa del fallo #714:** `dismiss_ls_fusion_message` buscaba `.modal-footer button.btn-primary`, selector propio de la confirmación afirmativa «Sí». El mensaje informativo no tiene botón afirmativo; su único botón es «Cerrar». El helper falló antes de consultar `rubrovaTestSessionCloseApi`, así que el estado posterior al hook debe reconciliarse explícitamente en el próximo run.
- **Corrección del harness:** el helper ahora cuenta botones visibles del footer, exige exactamente uno, valida texto exacto «Cerrar» y estado habilitado, lo pulsa y espera que desaparezca el modal. Se añaden aserciones estáticas para mantener separados los contratos `CONFIRM` (btn-primary / Sí) y `MESSAGE` (botón neutral / Cerrar). Luego la prueba consulta la fixture independiente y debe comprobar sesión OPEN, Draft intacto y saldo ARS 500.
- **Estado:** RCE-01b/c tienen evidencia positiva de runtime; RCE-01d tiene evidencia visual del hook, pero está pendiente de lectura posterior del estado; RCE-01e/f aún no se ejecutaron en #714. La próxima ejecución debe demostrar pago Done ARS 300, saldo ARS 200, ausencia de pago espejo y persistencia tras cerrar/reiniciar.

### 2026-11-30 — REP-095 — RCE: confirmar el DIALOG con formOk y validar el numerador real

- La extensión abre `Invoicing.outgoingPayment` mediante `DIALOG` síncrono y ejecuta `APPLY` dentro de su bloque `DO`.
- La documentación oficial lsFusion 6.x distingue Save (`System.formApply`), que aplica cambios pero deja abierto el formulario, de OK (`System.formOk`), que lo cierra y, si es propietario de sesión, aplica los cambios. El `DIALOG` síncrono espera el cierre del formulario y sólo entonces continúa. Fuentes: [Interactive view](https://docs.lsfusion.org/v6/Interactive_view/) · [SHOW/DIALOG](https://docs.lsfusion.org/v6/In_an_interactive_view_SHOW_DIALOG/).
- El smoke #712 (`285adaa0`) sí persistió un Draft: la lectura independiente devolvió `RCE/000001`, ARS 300, nota, categoría `RCE-OTR`, cuenta correcta, `expenseCount=1`, `draftCount=1`, `paidCount=0`, `incomingMirrorCount=0` y saldo ARS 500. La prueba se detuvo porque el inspector exigía `expenseNumber.startswith("/RCE")`, aunque el formato real es `RCE/000001`. Se corrigió la expectativa para que coincida con el numerador nativo.
- El test de #712 usó `formApply()` y dejó abierto el formulario; la persistencia del Draft quedó demostrada, pero no el cierre del `DIALOG` ni la finalización de su bloque `DO`. El harness posterior usa `PROPERTY(formOk())`, comprueba que el diálogo desaparezca y luego vuelve a conciliar el documento. No se modifica el flujo de negocio ni se debilita `NONULL`.
- **Estado:** RCE-01b/c tienen evidencia positiva de persistencia y no impacto de caja en borrador. RCE-01 sigue no aceptado hasta demostrar cierre bloqueado, pago Done que reduzca caja de ARS 500 a ARS 200, ausencia de espejo y persistencia tras reinicio. El workflow #713 ejecuta el commit anterior (`bd4d0a0`) y todavía no incluye la corrección del prefijo del numerador.


### 2026-11-30 — REP-094 — RCE: el DIALOG no termina y la lectura no encuentra el Draft

- El workflow [#711](https://github.com/JavierGrecco/Rubrova/actions/runs/46362942797) compiló lsFusion/MyCompany, empaquetó artefactos e inició Rubrova en Java 21 ARM64 + PostgreSQL 18 + Tomcat. Los escenarios previos de ventas, devoluciones parciales y guard acumulado de reintegros finalizaron antes de RCE-01.
- La captura nativa muestra el documento `RCE/000001`, tipo Gastos operativos, categoría Otros gastos operativos, cuenta Efectivo CI, nota e importe visual `300`. El inspector pulsó `formApply()`; la lectura independiente siguió devolviendo `expenseCount=0`, `draftCount=0` y saldo ARS 500.
- La revisión del artefacto correcto de #711 no contiene el mensaje `Property Importe is not set`. El log de servidor sí muestra que `formApply()` terminó, pero la acción exterior `rubrovaNewCashExpense(p)` permaneció esperando. La hipótesis de que el modelo conservaba NULL por un fallo del editor numérico no estaba demostrada y se retira.
- **Corrección de método:** separar el ciclo del formulario de la persistencia. El inspector posterior conserva la escritura con eventos de teclado y Tab, y debe cerrar el `DIALOG` síncrono con `formOk()`; después consulta la fixture de lectura. No se debilita `NONULL` ni se modifica el flujo comercial para acomodar una prueba incompleta.
- **Estado histórico:** #711 no demostró la creación del Draft. La ejecución #712 sí encontró un Draft `RCE/000001` por ARS 300, cuenta/categoría correctas y saldo ARS 500; su fallo fue una expectativa incorrecta del prefijo del número. Ver REP-095 para el estado posterior. RCE-01 sigue no aceptado hasta comprobar cierre bloqueado, pago de ARS 300, saldo ARS 200 y persistencia tras reinicio.


### 2026-11-30 — REP-093 — Contrato de arqueo interno y procedencia de margen retail
- Precisión de costo agregada a la ficha `PosDashboardCash`: `ShipmentCost.outCostLedger` requiere ShipmentLine Done, Shipment activo y distinto `costLocation(origen/destino)`. `InvoiceShipment.newShipment` asigna el origen y la prueba debe observar `toLocation`, ambos grupos de costo y el OutCostLedger; no basta con ver `InvoiceLine–ShipmentLine`.

- La lectura de `CashRegister.lsf` confirma que el módulo sólo guarda driver, host, puerto y credenciales. `CashRegisterFiscal.lsf` declara hooks para abrir/cerrar un turno de hardware, cash-in/out, ventas/devoluciones y report X; `CashRegisterAtol.lsf` implementa un driver regional específico. Ninguno registra denominaciones contadas, diferencia de arqueo ni snapshot económico. No incorporar esos módulos al Retail MVP no fiscal.
- Arqueo: mantener un registro independiente e inmutable ligado a `Session`, cuenta de efectivo, corte, actor, hora, total contado y líneas por denominación. No crear `IncomingPayment`/`OutgoingPayment` al contar. Capturar en apertura y cierre el saldo del ledger como snapshot, además del total físico.
- Separar diferencia previa y diferencia del turno: `openingVariance = openingCounted - ledgerAtOpen`; `expectedAtClose = openingCounted + (ledgerAtClose - ledgerAtOpen)`; `shiftVariance = closingCounted - expectedAtClose`. Así un descuadre heredado no se atribuye al cajero del nuevo turno. Se requiere resolver la ventana de concurrencia entre conteo y cierre mediante bloqueo/prueba de dos operadores antes de aceptación.
- Margen: `SalesLedger.costAmount` tiene un cálculo base a partir de `ItemCost.cost(item,date)`; `SalesLedgerInvoiceShipment` conecta además `InvoiceLine` con `ShipmentLine`/`ShipmentCost`. `InvoiceShipmentInitial` configura `autoCreateShipment` para el tipo `retail`. La ruta de COGS real debe verificarse contra `CostLedger`, para evitar doble costo o margen estimado presentado como ganancia real.
- La ficha [PosDashboardCash](platform-audit/modules/PosDashboardCash.md) contiene fuentes, decisiones y matrices COST-SALE-01…05. Los informes iniciales deben separar ventas/IVA, costo realizado, devoluciones, gastos pagados y saldo físico; no presentar markupAmount como utilidad neta hasta cerrar conciliación.

### 2026-11-30 — REP-092 — Reconciliación del inventario documental tras agregar el pasaporte de gastos
- El workflow #710, commit `4cb78bd`, volvió a fallar antes de compilar por una ruta omitida en el índice integral: el pasaporte figuraba con enlace relativo, pero el test exige también `docs/platform-audit/modules/RubrovaRetailCashExpenses.md`. Se incorpora la ruta completa; el runtime sigue sin ejecutarse en esa revisión.

- El workflow [#709](https://github.com/JavierGrecco/Rubrova/actions/runs/46362512109), sobre commit `9df8b9b452e498b060ee309a7ba81da6c3cdf43f`, pasó la validación Windows pero falló en la prevalidación compartida antes de compilar.
- Las tres aserciones fallidas pertenecían a `scripts/platform/test-platform-map-entry.mjs`: el índice y el test mantenían el inventario anterior a la nueva ficha propia. El árbol ahora contiene 100 Markdown y 108 archivos totales en `docs/`; los módulos upstream siguen siendo 24 fichas individuales, sin contar la extensión propia como ficha upstream.
- Se actualizan `docs/platform-audit/README.md` y los contadores/contratos del test para reflejar esos valores. No hubo compilación ni smoke en #709: esos jobs quedaron `skipped`, por lo que no hay conclusión funcional de esa revisión.
- **Siguiente gate:** repetir prevalidación y sólo si queda verde continuar a compilación y smoke macOS ARM64.

### 2026-11-30 — REP-091 — Primera ejecución end-to-end de gastos de caja y corrección del alta numerada

- Se agregó RCE-01 al CI nativo macOS ARM64: fondo sintético ARS 500, alta de gasto ARS 300 por UI, borrador sin efecto en saldo, bloqueo de cierre, pago, ausencia de ingreso espejo y persistencia tras reinicio.
- El workflow [#708](https://github.com/JavierGrecco/Rubrova/actions/runs/46360159507), commit `a10d30f61bd426442fe994e60747ab47aba8cd46`, pasó prevalidación, validación Windows, compilación completa del fork lsFusion/MyCompany, empaquetado y preparación ARM64/PostgreSQL/Chromium. El servidor nativo cargó la extensión y ejecutó los escenarios previos de ventas, devoluciones y límite acumulado de reintegros.
- **Resultado funcional:** fallo antes de crear el gasto. La UI abrió el formulario nativo y llenó importe/nota, pero el número del `OutgoingPayment` seguía vacío y la acción estándar `formApply()` permanecía deshabilitada. El inspector buscaba `overFormOk`, que no es el guardado de este formulario. El artefacto de evidencia es `rubrova-native-runtime-smoke-macos-arm64.zip` (artifact ID `15351330182`).
- Corrección de la siguiente iteración: respetar el generador `defineNumberType` de MyCompany y usar sus mismas propiedades `series`, `curStringValue` e `incrementValueSession` sólo como respaldo cuando `number(op)` sigue vacío; el test exige un número `/RCE...` y pulsa `PROPERTY(formApply())`. Se reduce además la salida diagnóstica para evitar que un volcado de DOM provoque un segundo error de escritura.
- **Estado:** RCE-01 aún no está aceptado. La compilación de la iteración siguiente y el smoke macOS deben pasar antes de habilitar el flujo como operativo. Linux/Docker fueron `skipped`; no se cuentan como aprobados.
- **Aprendizaje de integridad:** no es suficiente que el modal se abra o que Playwright pueda rellenar inputs. La prueba debe demostrar documento persistido, número, estado, relación con Session, saldo del ledger y control posterior al reinicio.

### 2026-11-30 — REP-090 — Retail operativo como prioridad; Supplier Bill fuera del camino crítico

- **Decisión de producto:** la primera salida comercial de Rubrova se enfoca en operar y administrar internamente un kiosco/almacén/minimercado. El objetivo es vender, cobrar, controlar caja, contar efectivo, registrar movimientos/gastos, recibir compras, controlar inventario y analizar resultados. No es requisito emitir boletas/facturas fiscales ni llevar libros legales/tributarios.
- **Registros internos:** los documentos/ventas de MyCompany pueden usarse para dejar trazabilidad operativa, pero no se presentan como comprobantes autorizados por ARCA/AFIP. La numeración, ticket y reportes de esta etapa son internos.
- **Prioridad técnica inmediata:** (1) restablecer el smoke nativo que prueba POS/cobros/devoluciones/inventario; (2) implementar y validar arqueo físico por sesión, distinto de SessionPayment y del saldo calculado de la cuenta; (3) ampliar movimientos de caja para guardar concepto/observación y actor; (4) registrar gastos y compras internas sin duplicar el costo de mercadería; (5) entregar informes operativos conciliados.
- **Arquitectura reuse-first:** usar POS, Session, IncomingPayment/OutgoingPayment, Payment, Account, Invoice/InvoiceLine, InvLedger, CostLedger y módulos nativos de reportes. No crear un segundo ledger de caja, stock, venta o costo. Estudiar AnalyticAccount y sus enlaces para clasificar gastos antes de crear un modelo propio.
- **Informes:** reutilizar SalesSummary, SalesLedgerReport, InventoryReport, InventoryValuation y CostLedgerReport. markupAmount/SalesLedger es margen bruto de mercadería, no utilidad neta. El resultado operativo interno requiere restar gastos operativos registrados y advertir cuando falten costos o datos.
- **Supplier Bill #20:** queda aparcado y no bloquea Retail MVP. Se retira del arranque CI la fixture experimental de Guardar APPLY SERIALIZABLE porque su sintaxis REMOVE PROPERTY(System.formApply()) no pasó el parser del runtime 6.2. El run #681 falló al iniciar por ese error de fixture; compilación del fork, prevalidación y Windows sí pasaron. La reemisión/costo diferencial se retomará sólo si un caso operativo prioritario lo requiere.
- **Límites de evidencia:** los tests actuales prueban varios recorridos POS, devoluciones y ledgers, pero la sonda de cierre existente concilia cashPaid/cashBalance del ledger; no demuestra conteo físico real del cajero. Tampoco existe aún aceptación completa del módulo de gastos. Esos dos puntos pasan a ser tareas explícitas, no se marcarán como existentes.
- **Criterio de terminado del primer ciclo:** un día comercial de prueba completo con apertura, ventas, pagos, movimientos, gastos, devoluciones, conteo físico, cierre y lectura independiente de saldos; reinicio sin duplicación; informes reconciliados al ledger fuente.


### 2026-12-01 — REP-100 — RCE-REPORT-01: falso negativo al contar pestañas homónimas

- El commit `d88dbbfe3c8c5c85a378b03c7a32b470a2f77126` ejecutó el workflow [#730](https://github.com/JavierGrecco/Rubrova/actions/runs/46587531390). Prevalidación, validación sintáctica PowerShell, compilación completa lsFusion/GWT/MyCompany 6.2 y empaquetado pasaron; el smoke nativo macOS ARM64 falló en la selección de «Categorías».
- El runtime inició, autenticó, recorrió el POS, creó el egreso `RCE/000001` por ARS 300 y lo marcó Done. La lectura independiente informó `paidCount=1`, `paidAmount=300` y saldo de caja ARS 200. El informe se abrió y presentó las tres pestañas esperadas.
- **Causa del fallo del test:** la búsqueda de candidatos filtraba por visibilidad y encontraba una única pestaña «Categorías» visible, pero la espera posterior volvía a contar globalmente los labels de igual texto dentro de formularios ocultos que permanecían en el DOM. El log mostró tres coincidencias; por eso falló la condición de conteo aunque el hit-test del clic llegaba al label exacto. No se completaron las aserciones del resumen por categoría ni del detalle.
- La fuente vendorizada de lsFusion 6.2 define selección en `FlexTabBar.Item` mediante `ONMOUSEDOWN` y `Space`; `FlexTabbedPanel` muestra el panel asociado y oculta el anterior mediante `setVisible`. El estado válido del smoke debe relacionar el label candidato con su índice dentro de esa misma barra y con el panel hermano correspondiente, verificando que el panel esté visible. No debe sumar formularios ocultos ni utilizar sólo el foco como evidencia.
- **Corrección de harness incorporada en esta revisión:** la espera observa sólo el candidato visible identificado, comprueba la clase `active` dentro de su `FlexTabBar` y exige que el panel hermano del mismo `FlexTabbedPanel` esté visible. Se agregan regresiones estáticas para mantener ese vínculo con los eventos nativos `ONMOUSEDOWN`/`Space` y el comportamiento de visibilidad del panel.
- **Estado:** RCE-01a…RCE-01f sigue aceptado por el run #717. RCE-REPORT-01 permanece pendiente hasta demostrar, en una nueva ejecución nativa, selección real de «Categorías» y «Detalle», valores de RCE-OTR/ARS 300/`RCE/000001`/`SM/000001`/caja y regreso al POS. Los jobs Linux x86_64 y Docker/Linux del run #730 fueron omitidos y no cuentan como aprobados.


### 2026-12-01 — REP-101 — RCE-REPORT-01: el detalle no debe exigir configurar un PIVOT

- El workflow [#732](https://github.com/JavierGrecco/Rubrova/actions/runs/46590846018), commit `b53e2589e13bc24b76852a329e7a8751c328a16a`, pasó prevalidación, PowerShell, compilación lsFusion/GWT/MyCompany 6.2, preparación ARM64, inicialización de lógica y arranque de runtime. La prueba falló al conciliar la pestaña «Detalle».
- **Evidencia que sí pasó:** el informe abrió; las pestañas «Categorías» y «Detalle» quedaron seleccionadas; «Categorías» mostró «Otros gastos operativos» y ARS 300. El egreso UI `RCE/000001` pasó de Draft a Done y el ledger cayó de ARS 500 a ARS 200, sin ingreso espejo.
- **Causa funcional del detalle vacío:** el objeto se definió como `OutgoingPayment PIVOT`. La captura de #732 muestra el configurador de pivot de lsFusion con campos de fecha/número/turno/caja/categoría/nota/estado/importe, pero sin dimensiones configuradas en filas; por eso no presenta el registro en una tabla operativa predeterminada. No es fallo del selector, del pago ni del filtro de categoría.
- **Corrección en esta revisión:** reemplazar únicamente el objeto de detalle por una grilla estándar de sólo lectura; dejar los pivots para evolución y agrupación por categoría. La prueba inspecciona `GRID(e)`, exige una única fila visible y concilia documento, nota, categoría, turno, caja e importe. El resumen por categoría se conserva.
- **Estado:** no aceptar RCE-REPORT-01 hasta que el nuevo smoke nativo demuestre la fila real y después el regreso al POS y el resto del ciclo de cierre/reinicio. El job Linux y Docker de #732 quedó `skipped`.


### 2026-12-01 — REP-102 — sincronizar el regreso al POS antes de inspeccionar el turno

- El workflow #733 (https://github.com/JavierGrecco/Rubrova/actions/runs/46656799826), sobre cc845436738406727824a0431d730a57c88f44b4, pasó prevalidación compartida, validación PowerShell, compilación completa y empaquetado. El runtime nativo macOS ARM64 inició, ejecutó los escenarios de caja y abrió el informe.
- **Evidencia aprobada dentro del run:** UI_CASH_EXPENSE_REPORT_CATEGORY_RECONCILED=true, UI_CASH_EXPENSE_REPORT_DETAIL_GRID_RENDERED=true y UI_CASH_EXPENSE_REPORT_DETAIL_RECONCILED=true. La fila de la grilla estándar GRID(e) fue RCE/000001, ARS 300, «Otros gastos operativos», SM/000001, caja de prueba, descripción y estado «Finalizado». El informe no volvió a requerir configuración de PIVOT.
- **Fallo exacto:** el inspector navegó al formulario «Punto de venta» y consultó el DOM antes de terminar la carga asíncrona del panel DOCKED. UI_FAILURE_BODY_TEXT y la captura rubrova-native-login-failure.png muestran «Cargando»; UI_SESSION_TAB_VISIBLE_MATCHES=0 ocurrió mientras el formulario estaba cargando. No hubo solicitudes HTTP fallidas ni respuestas HTTP de error. El marcador antiguo UI_CASH_EXPENSE_REPORT_RETURNED_TO_POS=true se imprimía demasiado pronto y no significaba que el POS estuviera listo.
- **Corrección:** incorporar wait_until_pos_session_ready, que espera exactamente un h6.caption-panel-header visible «Turno», ausencia del texto visible «Cargando/Loading» y dos lecturas estables. El marcador de retorno queda después de esa espera. La prueba estática verifica el orden y el contrato de sincronización.
- **Estado:** el run #733 sigue siendo failure; no se reinterpreta como éxito. El tramo de informe por categoría/detalle queda verificado; el cierre del turno y la persistencia tras reinicio no llegaron a ejecutarse en #733 y requieren una nueva corrida nativa. Linux x86_64 y Docker/Linux fueron skipped.


### 2026-12-01 — REP-103 — reconocer el MESSAGE de bloqueo del cierre sin cerrar un modal incorrecto

- El workflow #734 (https://github.com/JavierGrecco/Rubrova/actions/runs/46663500737), SHA 66964a5e67507f10c5c0fb56dc048adc84bb6279, pasó prevalidación compartida, PowerShell, compilación completa y empaquetado; el servidor nativo macOS ARM64 arrancó.
- La prueba llegó al cierre de un turno que contenía un OutgoingPayment de gasto en Draft. MyCompany mostró el mensaje nativo beforeClose: «Hay gastos de caja en borrador. Pagalos o eliminá los borradores antes de cerrar el turno». La captura muestra el modal y un único botón neutral «Cerrar». Por tanto, el guard funcional de cierre se manifestó.
- **Fallo:** el helper encontró el texto esperado en body, pero no pudo asociarlo a un cuerpo modal-body dentro de modal.show. La implementación anterior exigía que cada modal tuviera exactamente un cuerpo modal-body, una suposición estructural frágil para DOM GWT con formularios/overlays anidados. No hay evidencia de que el cierre se haya ejecutado ni de que el borrador se haya descartado.
- **Cambio de harness:** ahora se inspeccionan todos los modal-body visibles y se filtra por el contenido del mensaje; se mantiene el requisito de un único modal coincidente y un único botón visible Cerrar habilitado. El diagnóstico incluye clases, cuerpos y botones visibles si no se puede establecer esa asociación.
- **Estado:** #734 es failure; no se alcanzaron el pago del gasto ni el informe en esta corrida. La corrección debe probarse en el siguiente runtime nativo. Los jobs Linux y Docker del #734 quedaron omitidos.


### 2026-12-01 — REP-104 — seleccionar la pestaña interna Turno al regresar del informe

- #735, SHA `823090687c1d5a26413a3d1ea893dfaebda18bfd`, completó el arranque nativo y las pruebas de gasto: el MESSAGE de bloqueo se cerró con el botón correcto, el borrador siguió sin afectar saldo, el gasto RCE/000001 pasó a Done, el saldo cambió de ARS 500 a ARS 200 sin pago espejo, y el informe concilió categoría y detalle.
- El smoke falló después del retorno al formulario POS. La captura muestra «Pantalla táctil» como pestaña interna seleccionada; «Turno» está disponible pero no activo. El helper sólo esperaba el encabezado de panel `h6.caption-panel-header` y nunca activaba la pestaña. No es una falla del servidor ni del flujo de pago.
- Próxima revisión: al no existir encabezado Turno visible, seleccionar la única etiqueta exacta «Turno» visible; registrar diagnóstico de ancestros, rechazar más de una coincidencia, y después exigir encabezado visible, ausencia de «Cargando» y dos lecturas estables. Los marcadores de retorno al POS seguirán posteriores a esa comprobación.
- #735 permanece `failure`; el cierre normal y la persistencia después de reiniciar aún no quedaron probados en esta corrida. Linux/Docker fueron `skipped`.


### 2026-12-01 — REP-105 — separar el gate funcional del runtime de la disponibilidad de macOS ARM64

- El workflow #736, SHA `52bd7732bdc9062cb3ad444268a782eecd4ef667`, pasó prevalidación, PowerShell y compilación/empaquetado completos. El job `Smoke de servidor nativo sin Docker (macOS ARM64)` quedó esperando un runner hospedado `macos-26`; no ejecutó checkout ni un solo paso. El usuario canceló la espera. La ejecución terminó `cancelled`, no `success` ni fallo funcional de Rubrova.
- La fuente del bloqueo fue la adquisición/provisión del runner: no hay evidencia de inicio de Java, PostgreSQL, lsFusion, Tomcat ni Playwright en #736. Por tanto, el fix de selección de pestaña interna «Turno» del SHA probado todavía no cuenta con una nueva aceptación runtime.
- **Cambio de CI:** el smoke nativo Linux x86_64 sin Docker pasa a ser el gate funcional automático y bloqueante en push/PR. Consume los artefactos compilados desde el mismo SHA y ejecuta `test-runtime-native-smoke.sh`, no una prueba HTTP superficial. El smoke macOS ARM64 se conserva, con validación explícita de arquitectura, pero se limita a `workflow_dispatch` para que una cola externa de Apple Silicon no detenga cada iteración.
- **Límites:** un run push con el job macOS omitido no se considera aceptación Apple Silicon. La validación Linux y la validación macOS se registran por separado. No se agrega un reintento ciego: una cancelación en cola sin pasos no permite distinguir de forma fiable una cancelación manual de un fallo de provisión, y no se debe revivir una ejecución cancelada deliberadamente.
- Se agrega un test estático de política CI y se incorpora al preflight compartido. La aceptación de esta modificación exige preflight, compilación y un nuevo smoke nativo Linux; la siguiente ejecución macOS manual deberá validar el último arreglo del POS si se requiere certificar ARM64.
