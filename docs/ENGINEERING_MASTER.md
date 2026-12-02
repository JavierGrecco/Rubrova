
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

### 2026-12-01 — REP-106 — actualizar la regresión de política CI heredada

- El workflow [#738](https://github.com/JavierGrecco/Rubrova/actions/runs/46679195494), SHA `167bd1da2f4d266adc6b1af0c94a8722ce5f906c`, detectó una prueba preexistente en `validate-mycompany-extension.test.mjs` que exigía que el smoke macOS ARM64 corriera automáticamente en cada PR.
- La expectativa era válida para la política anterior, pero contradecía la decisión REP-105. El preflight falló deliberadamente antes de build/runtime; por eso build y Linux native quedaron omitidos. No hubo fallo funcional de Rubrova.
- Se actualiza la regresión: macOS debe estar limitado a `workflow_dispatch` y verificar `uname -m = arm64`; Linux `ubuntu-24.04` debe ejecutarse automáticamente, bloquear ante fallo, usar el mismo script de smoke nativo y conservar egress bloqueado. El timeout esperado es 45 minutos. La comprobación estática se limita a condiciones de nivel job y no confunde `if: always()` de pasos de publicación de evidencias con una condición de omisión del job.
- La nueva prueba específica `test-runtime-workflow-policy.mjs` permanece adicional; no reemplaza las comprobaciones históricas del validador de extensiones.
- **Estado:** la corrección requiere un nuevo preflight completo y luego build + smoke Linux sobre el SHA corregido. #738 queda `failure` y no se reclasifica.


### 2026-12-01 — REP-107 — alinear contrato del workflow e inventario documental

- El run [#740](https://github.com/JavierGrecco/Rubrova/actions/runs/46680021743), SHA `4a12ec4982224adf76d22536b5dbe2527d1da298`, detectó en la regresión histórica del validador una segunda expectativa obsoleta: exigía que el job Linux nativo se ejecutara sólo con `workflow_dispatch`. La prueba falló antes de build/runtime; los smokes quedaron omitidos.
- El siguiente run [#741](https://github.com/JavierGrecco/Rubrova/actions/runs/46680686853), SHA `3bde744a93895d6ed210d485f0b5d69581786c44`, corrigió la expectativa heredada pero detectó un doble escape en la regex del nombre Linux (`\\(` frente a `\(`). El fallo volvió a ocurrir en preflight, antes de build/runtime; se corrige la expresión sin reducir la cobertura del test.
- El workflow documental [#192](https://github.com/JavierGrecco/Rubrova/actions/runs/46680021960) identificó además el documento nuevo `RUNTIME_VALIDATION_POLICY.md` sin clasificar: los conteos de `docs/` y el índice no se habían actualizado. Se agrega al índice de runtime, se corrigen los enlaces y se alinean los conteos exactos: 101 Markdown y 109 archivos totales bajo `docs/`; 105 Markdown mantenidos fuera de `vendor/`.
- Se actualiza la regresión de política: Linux nativo es obligatorio en push/PR, macOS ARM64 sólo manual y con verificación de arquitectura. Las validaciones del script Docker permanecen separadas.
- **Estado:** los fallos #740/#192 son de regresiones/documentación, no de compilación ni runtime; build y smokes fueron omitidos. Aún se requiere una ejecución limpia que supere preflight, build y smoke Linux sobre un único SHA.


### 2026-12-01 — REP-108 — alinear los marcadores del índice documental

- La ejecución [#742](https://github.com/JavierGrecco/Rubrova/actions/runs/46681408023), SHA `eeb9678989cfd06ff3803967fbeb299f6c789e77`, superó las regresiones de runtime gate, pero el test histórico del índice todavía exigía `100` Markdown, `1.141` totales y `108` recursos. El inventario real luego de agregar `RUNTIME_VALIDATION_POLICY.md` es 101 Markdown y 109 archivos bajo `docs/`; el catálogo de Markdown del repositorio totaliza 1.142 y los documentos mantenidos fuera de vendor son 105.
- Se actualizan los marcadores de test sin omitir el recorrido que verifica que cada archivo esté indexado y se agrega una expectativa expresa para `RUNTIME VALIDATION POLICY`.
- El fallo #742 fue de coherencia del test documental; preflight impidió llegar a build/runtime. La siguiente corrida debe confirmar todo el preflight, build y smoke nativo Linux.


### 2026-12-01 — REP-109 — el panel Turno se reconoce por controles reales, no por un encabezado inexistente

- El smoke nativo Linux [#742](https://github.com/JavierGrecco/Rubrova/actions/runs/46681813685), SHA `e3d70984e5e255a4736027f73a54fbac1c48e55d`, superó preflight, compilación, instalación nativa de PostgreSQL 18, Java 21, Chromium y sintaxis. El servidor arrancó y el flujo POS llegó al informe de gastos: la fila y el resumen se mantuvieron visibles. El job terminó `failure` al volver al panel de sesión.
- La evidencia del browser y la captura `rubrova-native-login-failure.png` muestran que la pestaña `Turno` sí fue seleccionada. El panel muestra `Número de turno`, `Efectivo disponible`, el estado `Abierto` y el botón `Cerrar turno`. El helper anterior esperaba un `h6.caption-panel-header` llamado `Turno`, elemento que ese panel POS no renderiza; por eso devolvió timeout aunque la pantalla estaba lista.
- Se reemplaza esa condición por tres marcadores visibles, exactos y únicos del contrato real del panel: número de turno, efectivo disponible y acción nativa de cierre. Se mantiene la selección segura de una única pestaña y dos lecturas estables; no se amplía el timeout ni se acepta sólo texto de navegación.
- **Estado:** el test #742 no aprobó el recorrido completo. La evidencia confirma que el arreglo de selección de pestaña de #736 sí activó el panel; lo que falló fue el criterio de readiness. El nuevo helper requiere otra corrida nativa para validar cierre, reinicio y persistencia. La aceptación macOS ARM64 continúa separada/manual.


### 2026-12-01 — REP-110 — alinear la regresión estática con el contador visible del panel

- El workflow [#744](https://github.com/JavierGrecco/Rubrova/actions/runs/46684796253), SHA `1e69731b3fb9e34fafaa6879bc35291a0cc19512`, llegó a prevalidación y falló en el test de cierre de turno porque éste exigía llamadas directas `page.get_by_text(...)`.
- El helper nuevo usa intencionalmente `visible_exact_text_count(...)` para encapsular conteo y visibilidad en un único punto. La aserción anterior no refleja esa implementación y no indica un error de sintaxis/ejecución Python. Se ajusta para comprobar los tres textos exactos y el contador de elementos visibles.
- #744 no llegó a compilar ni ejecutar runtime. El siguiente run debe superar este contrato estático antes de revalidar el POS con el panel real.


### 2026-12-01 — REP-111 — la prueba estática no debe depender del salto de línea Python

- El workflow [#745](https://github.com/JavierGrecco/Rubrova/actions/runs/46685034018), SHA `a9354d7b6d8ad6400b842cfb02a5b7fcbe636b07`, volvió a detenerse en preflight. El test esperaba la subllamada `visible_exact_text_count("Número de turno")` como una sola cadena, pero el helper Python distribuye el argumento en líneas separadas.
- La implementación tiene la función `visible_exact_text_count` y los tres textos exactos requeridos. La regresión se ajusta para validar la función y cada literal por separado, sin imponer formato monolínea.
- #745 no llegó a build/runtime. El siguiente run debe validar primero el test estático y luego ejecutar el smoke sobre el servidor nativo.


### 2026-12-01 — REP-112 — separar el bloqueo beforeClose de la inspección del MESSAGE GWT

- El workflow [#747](https://github.com/JavierGrecco/Rubrova/actions/runs/46693843251), SHA `54012e7dfbf6dc7bf0f1197aaff794f489eafe64`, completó prevalidación, validación Windows y compilación/empaquetado de lsFusion/GWT/MyCompany 6.2. El smoke nativo Linux x86_64 inició Java 21, PostgreSQL 18, Tomcat y la instancia lsFusion; el servidor informó `Logics instance has successfully started`.
- Antes del bloqueo se reconciliaron la venta POS sintética `HRD/000001`, devoluciones parciales, reingreso de stock y límites acumulados de reintegros. El fixture de gastos abrió `SM/000001` con ARS 500 y creó `RCE/000001` en Draft por ARS 300. La lectura independiente confirmó `draftCount=1`, `paidCount=0`, `incomingMirrorCount=0` y saldo ARS 500: el borrador no alteró el ledger.
- La acción nativa de cierre mostró el MESSAGE del hook `beforeClose`: «Hay gastos de caja en borrador. Pagalos o eliminá los borradores antes de cerrar el turno». El diagnóstico browser registró un único `.modal.show` visible, un `.modal-body` visible con el texto esperado y un botón neutral visible «Cerrar».
- **Fallo real de la ejecución:** el helper Playwright no consiguió asociar de forma única el texto del body a su locator y abortó antes de descartar el MESSAGE. El run terminó `failure`; no se alcanzaron el pago del gasto, el informe, el cierre posterior ni la persistencia tras reinicio. La presencia del mensaje demuestra que el guard se manifestó; no acepta por sí sola todo el caso RCE-01d ni el recorrido integrado.
- **Corrección de harness:** un solo snapshot DOM evalúa visibilidad recorriendo los ancestros y reúne modal, cuerpo, texto y botones. Exige un único cuerpo coincidente y un único botón visible/habilitado «Cerrar», vuelve a inspeccionar la identidad antes del clic y espera que el modal quede oculto (sin exigir que GWT lo elimine del DOM). El botón sigue ejecutándose mediante Playwright y no mediante una llamada JavaScript directa.
- Se actualiza la regresión estática para proteger la inspección DOM, la revalidación del botón y la condición de ocultamiento. Los commits de corrección ya están en `main`; el resultado del nuevo smoke aún debe determinar la aceptación runtime.


### 2026-12-01 — REP-113 — corregir visibilidad/hit-test del MESSAGE de bloqueo RCE

- El workflow [#751](https://github.com/JavierGrecco/Rubrova/actions/runs/46707853501), SHA 75a53c6ae6b9d9d0891dc4a7d0cd03e0c5f4bc66, pasó prevalidación, Windows, compilación y empaquetado completos. El servidor nativo Linux x86_64 inició. En el recorrido de POS se conciliaron venta, devoluciones parciales, retorno de stock y límite acumulado de reintegros; el fixture creó RCE/000001 por ARS 300 en Draft con saldo de caja ARS 500, paidCount=0 e incomingMirrorCount=0.
- El cierre del turno mostró en UI el MESSAGE nativo «Hay gastos de caja en borrador. Pagalos o eliminá los borradores antes de cerrar el turno» y el botón «Cerrar». La captura rubrova-native-login-failure.png prueba que el diálogo estaba dibujado. El helper falló porque exigía dimensiones positivas en todos los ancestros; un wrapper sin caja propia hizo que marcara como oculto un diálogo cuyo contenido desbordado era visible. No se accionó el botón. #751 terminó failure; pago, informe, cierre final y reinicio no se ejecutaron.
- Se cambió el contrato del inspector: visibilidad CSS de ancestros sin exigirles caja propia, caja positiva del body/botón y hit-test con document.elementFromPoint en el centro del botón. El clic usa Playwright mouse en esas coordenadas; se revalidan identidad, etiqueta «Cerrar», unicidad y recepción del puntero antes de operar, y se espera que desaparezca el mensaje. La prueba estática protege esta semántica.
- El workflow [#753](https://github.com/JavierGrecco/Rubrova/actions/runs/46720125513) se detuvo en preflight: 46/47 tests pasaron. La aserción negativa sobre getBoundingClientRect había tomado también funciones posteriores al helper y encontró usos legítimos allí. Se corrigió el límite del bloque probado para cerrar el análisis en activate_open_form_tab.
- El workflow [#754](https://github.com/JavierGrecco/Rubrova/actions/runs/46720222536), SHA 74ff57e5fbae8f4ea43097afe29dd70ed4118749, completó prevalidación compartida, validación Windows, compilación y empaquetado. El smoke Linux nativo se inició, pero fue cancelado mientras esperaba el primer HTTP del servidor (`HTTP=000` a 0/30/60 s); no llegó a iniciar el runtime ni a probar la UI. No aceptar RCE-01d ni RCE-REPORT-01 hasta completar el circuito.

### 2026-12-01 — REP-114 — reconciliar el conteo estructural de módulos y rutas

- El registro `rubrova-lsf-source-catalog` generado en la prevalidación del workflow [#754](https://github.com/JavierGrecco/Rubrova/actions/runs/46720222536) (SHA `74ff57e5fbae8f4ea43097afe29dd70ed4118749`) enumera **800 módulos MyCompany (688 en el cierre)**, **49 módulos lsFusion (24 en el cierre)** y **8 módulos LSF Rubrova (8 en el cierre)**. Las ocho filas propias incluyen `RubrovaCustom` y las siete extensiones que incorpora; el catálogo informa cero dependencias sin resolver.
- Por lo tanto, el snapshot contiene **857 módulos** y el cierre estático desde `RubrovaCustom` contiene **720 módulos**: 688 + 24 + 8. Quedan fuera del cierre 112 módulos MyCompany y 25 módulos lsFusion. El valor anterior de 719/7 contaba un módulo Rubrova menos y era inconsistente con los ocho archivos `.lsf` y sus ocho entradas alcanzables.
- El directorio de integración vigente declara **86 rutas rápidas** y **24 fichas individuales upstream**. Las dos cifras se separan: una ruta rápida no equivale a un pasaporte funcional completo, y los pasaportes de proceso no aumentan el conteo de fichas individuales.
- Se corrigieron los totales en el índice de plataforma, el mapa funcional, la ficha `PosDashboardCash`, el validador documental y el issue #18.
- **Límite de evidencia:** el catálogo demuestra archivos, composición estructural y cierre de dependencias, no lectura funcional de cada módulo ni carga/aceptación runtime de todas sus capacidades. La puerta 9.7 permanece abierta.

### 2026-12-01 — REP-115 — retorno al POS: seleccionar pestaña nativa sin ambigüedad GWT

- El workflow [#756](https://github.com/JavierGrecco/Rubrova/actions/runs/46721808577), SHA `e09ba0759fd01e01d7dccaea8f623c8c3795c53c`, pasó prevalidación compartida, validación Windows, compilación completa y empaquetado de `server.jar`, `logics.jar` y `client.war`. El smoke Linux x86_64 nativo inició lsFusion/MyCompany y confirmó `Logics instance has successfully started`; el servidor registró 158.842 ms de arranque.
- El flujo de caja avanzó: apertura `SM/000001` por ARS 500; alta UI de `RCE/000001` por ARS 300 Draft; intento de cierre bloqueado por `beforeClose`; el MESSAGE nativo se cerró con el botón «Cerrar» mediante hit-test verificado; una lectura independiente confirmó sesión OPEN, Draft intacto y saldo ARS 500.
- Después se pagó desde la UI. La lectura independiente registró `draftCount=0`, `paidCount=1`, `paidAmount=300`, `incomingMirrorCount=0` y saldo ARS 200. Se conciliaron en pantalla Categorías y Detalle del informe `Gastos operativos de caja`, con gasto, turno y caja esperados. El smoke volvió a abrir Punto de venta, activó Turno y verificó el panel (número, efectivo disponible y acción de cierre).
- **Fallo exacto de #756:** no fue una falla de ledger, pago, guard ni reportes. Al continuar con la grilla nativa de ventas, `page.get_by_text("Ventas del turno", exact=True)` devolvió dos nodos conservados por GWT. El selector viejo exigía un único match global y abortó antes de elegir la pestaña. La captura muestra un solo tab operativo; no se accionó el tab ambiguo ni se cerró el turno. Quedan sin ejecutar el cierre normal y la persistencia tras reinicio.
- **Corrección en `main`:** reutilizar `activate_open_form_tab(page, "Ventas del turno")`, que filtra por estructura real de FormsController (`.forms-container .tab-bar .nav-item.nav-link`), caption exacto, visibilidad del tab y ausencia de ancestro de navegador lateral. La regresión estática ahora protege esa ruta y prohíbe volver al selector global ambiguo.
- **Estado de aceptación:** RCE-01d (bloqueo beforeClose con Draft intacto), RCE-01e (pago una sola vez y conciliación ARS 200) y las comprobaciones UI de categorías/detalle se observaron en #756. No se declara aceptado el circuito integrado RCE-01 completo: faltan volver a Ventas del turno sin ambigüedad, cerrar la sesión ya sin Draft, reiniciar el servidor y comprobar persistencia final.

### 2026-12-01 — REP-116 — grilla de ventas: ignorar nodos GWT retenidos sin omitir controles visibles

- El workflow [#757](https://github.com/JavierGrecco/Rubrova/actions/runs/46724559121), SHA `65d8175b0792e99b21b53d39995d317065d38dd0`, pasó prevalidación compartida, Windows, compilación completa y empaquetado. El smoke Linux nativo instaló PostgreSQL/Chromium, arrancó MyCompany/lsFusion y llegó al POS.
- El retorno al formulario y la pestaña `Ventas del turno` se completaron. El fallo siguiente fue del selector automatizado: `[lsfusion-container="GRID(si)"]` devolvió dos nodos DOM. La captura `rubrova-native-login-failure.png` muestra una única grilla visible en el panel Turno, con `HRD/000001` y la acción «Devolver»; el test contaba también contenido retenido de otra vista GWT y abortaba antes de validar la fila.
- Los mensajes del servidor sobre cantidad devuelta superior a la original e importe reintegrado superior al cobrado corresponden a intentos negativos del escenario de devolución; no son la causa del `exit code 1`. No se registraron requests HTTP fallidos en el snapshot final.
- **Corrección en `main`:** distinguir cantidad de nodos DOM de cantidad de grillas visibles. Se registran candidatos con rectángulo, ancestro que los oculta, filas y pestaña activa; Playwright selecciona por índice únicamente si existe exactamente una grilla visible. La validación de filas y selección queda acotada a esa instancia, sin elegir el primer `querySelector` global.
- **Aceptación pendiente:** #757 no alcanzó acción final de devolución de esa venta, cierre normal de turno ni comprobación de persistencia tras reinicio. RCE-01 completo sigue sin aceptación integrada.

### 2026-12-01 — REP-117 — selector de la acción Devolver con proyecciones GWT retenidas

- El workflow [#758](https://github.com/JavierGrecco/Rubrova/actions/runs/46729181377), SHA `e706c2063d11b7b152102218437fe9ad861639cb`, pasó prevalidación compartida, Windows, compilación completa y empaquetado. El runtime Linux nativo arrancó correctamente y el smoke volvió al POS.
- **Progreso real:** el nuevo selector de grilla registró dos nodos `GRID(si)`, descartó el índice 0 (ancestro `tab-pane` con `display:none`) y seleccionó el índice 1 visible, con la única fila `HRD/000001`. La espera de la fila y su selección pasó.
- **Fallo exacto:** el selector nativo `PROPERTY(return(s,si))` devolvió dos botones: uno oculto por otra proyección GWT y otro visible/habilitado en el POS. El test abortó por contar nodos totales antes de probar visibilidad. No se pulsó «Devolver» en el paso final ni se llegó a cerrar el turno.
- **Corrección en `main`:** helper `find_unique_visible_return_action` que registra ancestros, geometría y estado de cada copia; selecciona solo cuando hay exactamente una instancia visible y comprueba que siga habilitada y no `is-readonly`. Se aplica tanto al flujo integrado como al verificador de devolución Draft; este último también deja de asumir que la primera grilla global es la visible.
- **Aceptación pendiente:** la acción de devolución final, el cierre normal del turno y la persistencia después del reinicio todavía deben observarse en una corrida runtime completa. No declarar RCE-01 integrado como aceptado.

### 2026-12-01 — REP-118 — selector nativo Cerrar turno con duplicados GWT

- El workflow [#759](https://github.com/JavierGrecco/Rubrova/actions/runs/46735452687), SHA `88c8e947275510a6fc9577098ee7798ffdf6d6eb`, pasó prevalidación, Windows, build y packaging; MyCompany/lsFusion arrancó en runtime Linux nativo.
- **Progreso demostrado:** el escenario llegó a la venta `HRD/000001`; se resolvió una única grilla visible y una única acción visible/habilitada `Devolver`. La verificación previa de devolución Draft también encontró una acción visible y la accionó por UI.
- **Fallo exacto:** al preparar el cierre final, `button[lsfusion-container="PROPERTY(close(s))"]` tenía dos instancias DOM. Playwright falló en `wait_for(state="visible")` por strict-mode antes de intentar cerrar el turno. La captura muestra el botón «Cerrar turno» visible en la sección Turno; no es un rechazo de negocio ni un cierre ya efectuado.
- **Corrección en `main`:** generalizar la resolución a `find_unique_visible_native_action` (caption esperado, visibilidad, enabled y readonly), aplicarla a `PROPERTY(close(s))` y al botón Devolver. Además `click_exact_action` filtra copias del selector estable por visibilidad y falla explícitamente si hay más de una visible.
- **Aceptación pendiente:** todavía no se accionó Cerrar turno, no se concilió `closingDateTime` ni los totales esperados y no se reinició el servidor. RCE-01 integrado permanece abierto.

### 2026-12-01 — REP-119 — preflight alinea la regresión con el resolver genérico de acciones

- El workflow [#760](https://github.com/JavierGrecco/Rubrova/actions/runs/46746284021), SHA `171243df79927388bd47d63f36ccfdf4483f332b`, se detuvo antes de compilar: 46/47 pruebas estáticas pasaron. La única falla fue una aserción antigua que seguía exigiendo el selector literal `button[lsfusion-container="PROPERTY(return(s,si))"]` después de encapsularlo en `find_unique_visible_native_action`.
- No falló Python `py_compile` ni los 16 tests de parches upstream; la suite Node reportó exactamente una regresión obsoleta. Build y smoke fueron omitidos por la puerta de prevalidación, no ejecutados.
- Se actualiza el test para verificar el contrato nuevo: el helper resuelve el container `PROPERTY(return(s,si))`, caption `Devolver`, exactamente una instancia visible y controles de enabled/readonly; deja de exigir la forma CSS interna que ya no es parte de la interfaz de prueba.
- **Aceptación funcional:** #759 demostró grilla y botón Devolver visibles; #759 todavía no cerró el turno. El cambio de test no agrega evidencia de cierre ni de persistencia. RCE-01 sigue abierto.

### 2026-12-01 — REP-120 — fallback de pestañas GWT e import del resolver nativo

- En #761, intento 1, el smoke nativo Linux detectó una única pestaña visible "Ventas del turno", el hit-test dio sobre esa etiqueta y el clic no cambió la selección. La captura dejó "Ingresos de efectivo" activa; la ejecución se detuvo antes de probar la acción Devolver.
- Se repitió únicamente el job Linux sobre el mismo SHA 4da982c0967bd93e0080d0c8a002ace789fff686. En el intento 2 la pestaña sí quedó activa y el smoke encontró exactamente una grilla GRID(si) visible. Luego apareció NameError: name 're' is not defined en find_unique_visible_native_action, al normalizar el nombre del marcador, antes de accionar Devolver.
- **Correcciones en main:** importar el módulo estándar re; endurecer activate_open_form_tab con el fallback Space nativo que admite FlexTabBar (además del mousedown), y exigir que la única pestaña activa corresponda a un panel hermano realmente visible. El fallback sólo ocurre después del hit-test exacto y de verificar el foco del control.
- La prevalidación estática ahora protege el import utilizado por el resolver y el contrato específico del helper: mousedown, Space, una sola pestaña activa y panel visible.
- **Aceptación pendiente:** los dos intentos #761 se detuvieron antes de accionar Devolver en el flujo Draft; siguen pendientes la devolución UI integrada, el gasto RCE en el mismo turno, el cierre normal y la persistencia tras reinicio. No declarar RCE-01 aceptado.

### 2026-12-01 — REP-121 — aceptación POS nativa Linux y corrección de la matriz CI

- El workflow [#762](https://github.com/JavierGrecco/Rubrova/actions/runs/46752558440), SHA `085d4f277d973fa0ffb82ba9feed4403fba9c002`, terminó `success`: prevalidación compartida, validación Windows, compilación/empaquetado y smoke nativo Linux x86_64 pasaron.
- La corrida nativa registró `RUBROVA_NATIVE_POS_ACCEPTANCE=passed`, `RUBROVA_NATIVE_POSTGRES_BACKUP_RESTORE=passed`, `RUBROVA_NATIVE_RESTART_PERSISTENCE=passed` y `RUBROVA_NATIVE_SMOKE=passed`.
- Evidencia observada: venta de ARS 1.250 y cobro conciliado; gasto POS `RCE/000001` por ARS 300 asociado a `SM/000001`; informe de gastos con categorías/detalle; cierre nativo del turno con `closingDateTime` y estado CLOSED; después de reiniciar, lectura independiente conservó venta/cobro, inventario, turno cerrado, gasto y fixtures de reintegros. El backup/restore PostgreSQL también pasó.
- **Límite de la evidencia de devoluciones:** la acción nativa `Devolver` abrió una nota en borrador desde la venta y se verificó la acción de pago visible; el borrador se descartó deliberadamente para no alterar ese escenario. Las pruebas transaccionales de devoluciones parciales/acumuladas se ejecutaron mediante fixtures/API: rechazo de sobredevolución, notas, reintegros y reingreso de stock. No afirmar todavía que el operador completó el reintegro íntegro desde el formulario UI.
- El cierre y la persistencia de POS/gastos ya no deben figurar como pendientes en la ficha `PosDashboardCash`; siguen pendientes arqueo físico, depósitos/retiros completos y autorización/compensación, además de la devolución finalizada enteramente por UI.
- Los commits posteriores `1ce56a5`–`9665791` no cambiaron lógica funcional: sólo ajustaron la política del workflow y sus regresiones. En el workflow #761 la política nueva se probó inicialmente contra aserciones CI antiguas; se corrigieron para exigir los jobs de macOS/Docker a nivel job, sin confundirlos con condiciones legítimas de pasos.
- **Matriz CI actualizada:** para cambios cubiertos por `.github/workflows/platform-extension.yml`, Linux nativo, macOS ARM64 y el diagnóstico POS Docker/Linux quedan habilitados en push/PR. Linux nativo sigue siendo gate bloqueante; el paso funcional Docker conserva `continue-on-error: true` y es diagnóstico, no sustituye la aceptación nativa. La corrida sobre el commit `9665791` debe completar los tres jobs antes de considerar demostrada la nueva matriz.
- **Estado:** POS nativo Linux con venta, gasto, cierre y persistencia aceptados en #762. La matriz ampliada y el runtime macOS ARM64/Docker sobre la política nueva todavía requieren su corrida completa; la puerta 9.7 de conocimiento integral MyCompany/lsFusion permanece abierta.


### 2026-12-01 — REP-122 — esperar el fade-in del MESSAGE beforeClose sin debilitar el hit-test

- El workflow [#779](https://github.com/JavierGrecco/Rubrova/actions/runs/46792968305), SHA `ee56d9193126345f8cc4aeeac5795470c6a59161`, pasó prevalidación compartida, validación Windows, compilación completa y empaquetado de `server.jar`, `logics.jar` y `client.war`. El diagnóstico POS sobre Docker/Linux terminó `success`; sigue siendo un job no bloqueante.
- Los smokes nativos Linux x86_64 y macOS ARM64 arrancaron PostgreSQL, Tomcat y MyCompany/lsFusion. Ambos llegaron al POS, conciliaron la venta/devoluciones/stock anteriores y crearon desde UI `RCE/000001` por ARS 300 como Draft para `SM/000001`; la lectura del estado previo al cierre informó `draftCount=1`, `paidCount=0` y saldo de caja ARS 500.
- El clic nativo en «Cerrar turno» y la confirmación GWT «Sí» se completaron. El hook `beforeClose` mostró el MESSAGE «Hay gastos de caja en borrador. Pagalos o eliminá los borradores antes de cerrar el turno». La captura del fallo muestra el diálogo «IsFusion» dibujado y un único botón neutral «Cerrar».
- **Causa exacta:** `dismiss_ls_fusion_message` comprobaba `opacity: 0` como no visible, lo cual es correcto para no accionar un control transparente. Sin embargo, el texto ya estaba presente en `body.inner_text()` durante el primer frame de la transición CSS; el helper elevaba inmediatamente una excepción en vez de volver a inspeccionar. El diagnóstico de ambos runners registró cero candidatos genéricos en ese frame; la captura posterior muestra el modal completamente dibujado. Es una carrera del inspector UI, no evidencia de que el guard de negocio haya fallado.
- **Límite de evidencia:** la ejecución no llegó a hacer clic físico sobre «Cerrar». Por eso #779 no verificó el estado independiente posterior al bloqueo, el pago del gasto, el informe, el cierre definitivo ni la persistencia tras reiniciar. El éxito del diagnóstico Docker tampoco sustituye esa aceptación nativa.
- **Corrección en `main`:** si el texto aparece pero aún no hay un par visible/hit-testable, el helper espera 100 ms y reintenta dentro de su plazo de 15 segundos. La opacidad cero sigue excluyendo el clic; una vez que termina la transición, exige el mismo ancestro común, un único botón «Cerrar», hit-test en el centro y clic físico de Playwright. Al agotar el plazo, el error conserva el último diagnóstico DOM.
- Se agrega una regresión estática que prohíbe volver a fallar inmediatamente al detectar texto antes del fade-in. La nueva revisión debe completar los jobs nativos antes de aceptar otra vez el recorrido de gastos.
