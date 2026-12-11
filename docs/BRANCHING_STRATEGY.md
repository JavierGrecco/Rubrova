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
- La rama de #23 sigue en borrador. **Workflow #1174:** prevalidación, Windows, compilación y diagnóstico Docker/Linux pasaron; el smoke nativo Linux falló después de que el cajero llegara al POS, porque el helper exigía un selector que no se muestra cuando la caja ya viene preseleccionada. La matriz RBAC sí pasó en runtime (`UI_CASH_COUNT_ROLE_MATRIX_VERIFIED=true` para los once usuarios de fixture y las condiciones esperadas).
- **Corrección en la rama activa:** HEAD `99c7977342d0927324c8a98c56c77e7d9d2668d2` expone `fixturePosName`/`openedPosName` en la API de lectura y sólo acepta POS preseleccionado si caja, turno abierto y vínculo de fixture coinciden exactamente. Conserva selección por input/radio cuando exista. Se agregó regresión estática; todavía requiere nuevo smoke nativo en runtime antes de aceptar #23.
- **Validación documental:** #521 falló por conteos obsoletos (107/115). Se corrigieron inventario, rutas completas y pruebas a 109 documentos Markdown / 117 recursos en `docs/`; el workflow #525 terminó success. En el workflow #1179 de `main`, Windows y prevalidación pasaron; el build del fork estaba en ejecución al último corte.
- No se creó rama de fidelización ni PR paralelo. El diseño de RubrovaLoyalty está en `docs/RETAIL_LOYALTY_AND_CASHBACK.md` y su pasaporte previo; el desarrollo LSF debe esperar a que #23 deje libre la única rama temporal.


### Limpieza física pendiente después del merge o descarte de #23

Ejecutar desde una terminal con permiso de escritura al remoto sólo después de comprobar que el contenido definitivo está en `main`:

```bash
git push origin --delete fix/cash-count-reviewer-identity
git push origin --delete work/retail-cash-reconciliation
git push origin --delete fix/cash-count-lock-after-review
git push origin --delete work/cash-count-review-lock-integration
git fetch origin --prune
git branch -r
```

Resultado esperado: únicamente `origin/main`. No borrar la rama activa antes de cerrar/integrar #23. Activar también la opción de GitHub “Automatically delete head branches” para evitar referencias temporales huérfanas en los próximos merges. No usar force-push ni reescribir la historia de `main`.

