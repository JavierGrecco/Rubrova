# Política de ramas e integración

**Revisión:** 26 de noviembre de 2026  
**Rama canónica:** `main`  
**Límite operativo:** una rama persistente (`main`) y como máximo una rama temporal activa para revisión.

## Objetivo

Mantener una línea principal fácil de revisar, probar, ejecutar localmente y recuperar. Ningún cambio de aplicación se considera integrado hasta que esté en `main`.

## Reglas

1. **`main` es la única fuente de verdad.** Las ramas temporales sólo existen para una revisión aislada y no sustituyen el estado de la aplicación.
2. **Una sola rama temporal activa.** Debe nacer del SHA actual de `main`, tener un alcance único y cerrarse al terminar.
3. **No apilar PR ni ramas de la misma funcionalidad.** Si un test falla, corregir el mismo PR salvo que se pruebe que la línea de trabajo ya no es recuperable.
4. **Integrar con evidencia del SHA exacto.** Revisar diff, preflight, Windows, compilación y smoke de runtime afectado.
5. **Después del merge, verificar `main` y eliminar la rama temporal.** No confiar en que GitHub lo haga automáticamente: la configuración actual `delete_branch_on_merge=false`.
6. **No revivir ramas antiguas.** Recuperar selectivamente sólo contenido que falte y compararlo con `main`.
7. **No confundir compilación verde con aceptación funcional.** Login, API autenticada, POS, ledgers, persistencia y backups son comprobaciones distintas.
8. **Mantener recuperación.** Los cambios de runtime/esquema requieren backup y evidencia de restore antes de considerarse listos.

## Convención de nombres

- `work/<area>-<objetivo>`: una funcionalidad o prueba aislada.
- `fix/<area>-<problema>`: un hotfix independiente y urgente; no abrirlo si puede corregirse en el PR activo.

## Puerta de aceptación

Para cambios del runtime o de MyCompany:

- validaciones estáticas y pruebas de contrato;
- suites Python y regresiones relacionadas;
- compilación del servidor, cliente GWT y lógica MyCompany desde fuentes fijadas;
- arranque, RMI, API y login autenticado;
- smoke nativo macOS ARM64 y Linux; Windows cuando el despliegue lo afecte;
- backup/restore y persistencia después del reinicio;
- evidencia con datos locales reales antes de declarar aceptación productiva.

Las fixtures sintéticas son regresión automatizada, no sustituyen una prueba con datos reales ni la homologación de pagos externos.

## Estado del repositorio — 26 de noviembre de 2026

Última consulta a GitHub después de fusionar PR #14 y del commit automático de fuentes:

- Ramas remotas: **2** — `main` y `work/stocktake-barcode-runtime-acceptance`.
- Pull requests abiertos: **0**.
- `main` incluye la integración funcional de stocktake `c38fad581f669bd7e1a2795123cc8ecca242e010` y la incorporación de fuentes `7d9e5bb80e866df87b51baad852c1e6256270dd1`.
- La rama `work/stocktake-barcode-runtime-acceptance` permanece en el remoto en el HEAD `12f29a47e7b89f6f162c85a7e3684e24f9fe793b`, pero PR #14 ya está fusionado. No es trabajo activo: debe borrarse.
- El run #462 terminó correctamente en su SHA. El run #463 valida el commit funcional `c38fad5`; prevalidación y Windows pasaron, build pendiente al corte.
- El run #24 incorporó la corrección a `vendor/mycompany/.../AdjustmentList.lsf`; la validación de árboles, licencias y rutas pasó, la compilación estaba en curso.
- PR #13 está cerrado como reemplazado; PR #15 y PR #14 están integrados.
- Las ramas antiguas de devoluciones y guardas ya no aparecen en el listado remoto y no deben recrearse.

### Protección de la rama principal

La lista de ramas informa `protected=false` para `main`. La consulta del endpoint detallado de protección no está disponible para la conexión actual. No se afirma que existan reglas obligatorias de revisión o checks hasta verificarlas. La administración de GitHub debe activar protección, impedir force-push y exigir checks.

### Borrado automático de ramas

La API del repositorio informa `delete_branch_on_merge=false`. La rama fuente del PR #14 no se eliminó automáticamente. La conexión actual no ofrece una acción para borrar referencias Git ni modificar ajustes administrativos.

Después de confirmar que `main` contiene el merge, borrar desde una terminal local la rama remota fusionada:

```bash
git push origin --delete work/stocktake-barcode-runtime-acceptance
git fetch origin --prune
git branch -r
```

El resultado esperado del último comando es que sólo aparezca `origin/main`. Desde GitHub Settings → General → Pull Requests se puede activar “Automatically delete head branches” para que los próximos merges no dejen ramas huérfanas.

## Rutina por hito

**Inicio:** actualizar `main`, confirmar árbol limpio, crear una rama temporal desde el SHA actual y definir la aceptación.

**Desarrollo:** mantener un único PR, ejecutar pruebas focalizadas y corregir sobre la misma rama.

**Cierre:** repetir validaciones completas, integrar por squash, verificar el SHA de `main`, borrar la rama fuente y refrescar este inventario. Si falla la aceptación, no abrir una segunda rama para el mismo trabajo.


## Estado del repositorio — 11 de diciembre de 2026

Consulta realizada después de la revisión de ramas y PRs:

- Ramas remotas: **5** — `main`, `work/cash-count-review-lock-integration`, `fix/cash-count-reviewer-identity`, `fix/cash-count-lock-after-review` y `work/retail-cash-reconciliation`.
- Pull requests abiertos: **1** — #23, borrador `fix(pos): integrate audited cash count review and quantity lock`.
- No se creó una rama de fidelización ni un PR paralelo. El único trabajo temporal activo sigue siendo `work/cash-count-review-lock-integration`.
- `fix/cash-count-reviewer-identity` no tiene contenido exclusivo frente a la rama activa; está contenida en su historial y puede retirarse después de integrar o descartar #23.
- `work/retail-cash-reconciliation` no tiene commits exclusivos respecto de `main`; está atrasada y debe retirarse.
- `fix/cash-count-lock-after-review` conserva 15 commits que no son ancestros directos de la rama activa, pero la revisión de declaraciones LSF, funciones Python y pruebas no encontró funciones ni casos de prueba exclusivos que no estén sustituidos por la rama de #23. No reactivar ni fusionar por separado; retirar después de aceptar e integrar #23.
- La rama de #23 sigue en borrador. **Workflow #1174:** build y diagnósticos previos pasaron; el smoke nativo alcanzó el POS del segundo usuario pero no pudo verificar el contexto exacto. La matriz RBAC pasó en runtime para los once usuarios de fixture.
- **Workflow #1182:** prevalidación, Windows, compilación lsFusion/GWT/MyCompany y diagnóstico Docker/Linux pasaron. El smoke nativo volvió a fallar al verificar el POS/turno del cajero. El log muestra que el contexto cajero llega al POS y tiene controles de turno visibles; la sonda de fixture se consultaba con credenciales del cajero y el helper dependía de un texto literal no estable.
- **Corrección por etapas:** `b8556834` consulta la fixture desde contexto administrador y compara la caja/turno con lo que muestra el POS del cajero. Después, `ec810107` repara la extracción de valores de inputs que faltaba en el helper y `596dd12e` agrega una regresión estática. Estos dos últimos commits siguen pendientes de ejecución CI/runtime. **Workflow #1185** sobre `b8556834d01b5aaf790bd4b8042f22718843cdc3`: prevalidación, Windows, compilación y diagnóstico Docker/Linux terminaron correctamente; el smoke Linux nativo llegó a iniciar el servidor, autenticar y abrir POS, pero falló por `NameError: text_inputs is not defined` en el helper Python al inspeccionar el selector de caja. Es un defecto del harness de prueba, no evidencia de fallo de compilación ni del servidor. Se corrigió en `ec810107e856edf9b99520e2985cd3778e951603` y se añadió la regresión estática en `596dd12e37bbca01e8f82f990d5171503d438ae5`. **No hay aún una ejecución CI/runtime confirmada sobre esos commits**; el conteo no está aceptado.
- **RBAC:** en #1174 y #1182 la matriz devolvió los once usuarios previstos y todas las condiciones de solicitud, denegación/aprobación y separación de funciones esperadas; `UI_CASH_COUNT_ROLE_MATRIX_VERIFIED=true`. Esto acredita esa matriz global en runtime, pero no constituye RBAC multiempresa/sucursal/caja/turno; esas asignaciones siguen pendientes en REP-195.
- **Documentación y fidelización:** #525, #530, #537 y #540 validaron con éxito el catálogo/inventario tras incorporar la investigación y el pasaporte de RubrovaLoyalty. `docs/` conserva 110 Markdown/118 recursos (actualización del catálogo de autoría). REP-196/197 especifican OFF/Draft por defecto, tres plantillas editables + hasta tres estrategias custom por local, experimentos medibles y Producto Pendiente anónimo; no hay todavía módulo LSF/fixture/runtime y no se creó rama paralela.
- **main #1179:** Windows, prevalidación, build y diagnóstico Docker/Linux pasaron, pero el smoke nativo también falló en la verificación del contexto POS anterior a la corrección. No usarlo como evidencia de la cabeza actual del PR.
- El conector disponible permite inspeccionar/actualizar archivos y consultar workflows, pero no borrar referencias Git. Se mantienen las cinco ramas; las tres históricas están clasificadas para retiro. La limpieza física debe hacerse después del merge/descartado de #23, sin force-push ni reescritura de `main`.

### Actualización — 11 de diciembre de 2026, después de REP-198

- `main` incorpora REP-198: motor de descuentos propios y determinísticos financiados por el comercio, sin recargo por ticket ni fondo aportado por clientes; reglas anónimas cuando no dependan de identidad; diseño nativo Rubrova y distinción legal explícita entre descuento cierto y premio sujeto a azar.
- README, ficha funcional, pasaporte RubrovaLoyalty, mapa de capacidades, modelo de dominio y diferenciales propios reflejan que el motor es **Planificado** y que aún no hay módulo LSF, fixture ni aceptación runtime. Se añadió autoría/dirección de producto a Javier Grecco, distinguiendo con precisión el código upstream de lsFusion/MyCompany.
- Validación documental del estado actualizado: workflow run `48820064201` terminó `success`; verificó YAML/workflows, 118 recursos de `docs/`, catálogo de 1.152 documentos, CLI de integración por módulo y generadores de inventarios.
- La corrección del helper de conteo se encuentra en la única rama temporal. Las consultas de estado del commit `ec810107e856edf9b99520e2985cd3778e951603` y `596dd12e37bbca01e8f82f990d5171503d438ae5` no muestran checks ni ejecución asociada todavía; no atribuirles aceptación automática.
- Inventario remoto: cinco ramas y un PR abierto. La rama activa continúa siendo la de #23; las tres históricas siguen clasificadas para retiro posterior. Ninguna referencia fue borrada.
- Comparación al 11/12/2026: la cabeza de #23 (`596dd12e37bbca01e8f82f990d5171503d438ae5`) está **126 commits adelante y 64 detrás de main**, con `mergeable=false`. La rama debe sincronizarse de forma controlada y revisarse antes de integrar; no usar force-push.
### Cierre de limpieza remota — 11 de diciembre de 2026

Verificación posterior a la limpieza y sincronización de referencias locales:

- Ramas remotas: **2** — `main` y `work/cash-count-review-lock-integration`.
- PR abierto: **#23**, todavía en borrador. Su rama es la única rama temporal activa.
- Ramas históricas eliminadas del remoto: `fix/cash-count-reviewer-identity`, `fix/cash-count-lock-after-review`, `work/retail-cash-reconciliation` y `work/pos-refund-cumulative-method-guard`.
- El seguimiento local se corrigió con `git remote set-branches origin '*'` y `git fetch origin --prune`; ahora reconoce ambas ramas remotas.
- La etiqueta `archive/cash-count-lock-after-review-20261211` no se creó: los SHA intentados no pudieron resolverse localmente. No se considera archivado ese commit mediante una etiqueta.
- La rama activa conserva los cambios de #23. La limpieza de ramas no equivale a aceptar ni fusionar el PR.

La limpieza deja una sola rama temporal activa. Una vez aceptado e integrado #23, el objetivo vuelve a ser mantener únicamente `main`.
