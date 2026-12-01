# Política de validación del runtime

**Vigencia:** 1 de diciembre de 2026  
**Workflow:** [platform-extension.yml](../../.github/workflows/platform-extension.yml)

## Objetivo

Separar la aceptación funcional del producto de la disponibilidad puntual de una arquitectura de runner. La compilación y la prevalidación no demuestran que el servidor cargue la lógica, que el cliente web autentique ni que los flujos POS funcionen.

## Gates automáticos por push y pull request

1. **Prevalidación compartida:** contratos, tests estáticos, scripts, inventario de módulos y documentación.
2. **Compilación completa:** lsFusion 6.2, GWT y MyCompany 6.2; publicación de `server.jar`, `logics.jar` y `client.war` desde el mismo SHA.
3. **Smoke nativo Linux x86_64:** obligatorio y bloqueante. Usa Java 21, PostgreSQL 18 y Chromium sobre `ubuntu-24.04`, sin Docker. Ejecuta el mismo `scripts/platform/test-runtime-native-smoke.sh` que la ruta macOS: arranque del runtime, login UI, recorridos POS, comprobaciones de estado/datos, reinicio y persistencia, y entorno de demostración aislado.
4. **Sintaxis Windows:** valida los scripts PowerShell.

El smoke Linux no se considera aprobado sólo por recibir HTTP 200: sus contratos y marcadores funcionales deben terminar correctamente. El artefacto debe corresponder al SHA exacto del workflow.

## Verificación específica de Apple Silicon

El job **Smoke de servidor nativo sin Docker (macOS ARM64)** se conserva con `macos-26`, comprobación explícita `uname -m = arm64`, Java/PostgreSQL/Chromium nativos y el mismo script de aceptación. Se ejecuta mediante `workflow_dispatch`, no en cada push/PR.

La razón es operativa: durante diciembre de 2026 se reportan fallos intermitentes de provisión en runners macOS hospedados, donde una máquina puede ser asignada pero no llegar a conectarse. En ese estado no se ejecuta ningún paso del repositorio. `timeout-minutes` controla la duración del job una vez que existe runner; no corrige el tiempo de adquisición de la máquina.

Esta separación evita que una cola de infraestructura impida validar continuamente las funciones del Retail. **No convierte la omisión del job macOS en éxito de Apple Silicon:** un job omitido no es evidencia de runtime macOS. Cuando se necesite validar la arquitectura objetivo, se despacha el workflow y se revisa el job macOS por separado.

## Diagnóstico Docker/Linux

El smoke Docker permanece como diagnóstico manual y separado. No reemplaza el smoke nativo obligatorio ni puede convertir un fallo funcional nativo en éxito.

## Regla de lectura de resultados

| Resultado | Qué demuestra |
|---|---|
| Prevalidación aprobada | Contratos estáticos y scripts coherentes |
| Build aprobado | Los artefactos se compilaron y empaquetaron |
| Smoke nativo Linux aprobado | Runtime y recorridos del smoke validados en Linux x86_64 |
| Smoke macOS ARM64 aprobado | Runtime y recorridos validados específicamente en Apple Silicon |
| Job macOS omitido | No hubo verificación macOS en esa ejecución |
| Job cancelado antes de ejecutar pasos | No demuestra defecto del código ni aceptación funcional; registrar como infraestructura/cancelación |
| Smoke que comienza y falla | Fallo real que debe diagnosticarse; no se reintenta como si fuera una cola |

No se configura un reintento ciego del smoke: GitHub no expone de forma inequívoca si una cancelación sin pasos fue manual o por provisión del runner. La automatización que no pueda distinguir ambas causas podría revivir una ejecución que un operador decidió cancelar.

## Evidencia que debe acompañar cada cambio

- SHA probado y URL del workflow.
- Resultado separado de prevalidación, compilación y runtime.
- Sistema operativo y arquitectura del runner.
- Marcadores funcionales y lecturas independientes.
- Capturas y logs conservados como artefactos.
- Fallos, jobs omitidos y escenarios no alcanzados explicitados; no se elevan a éxito por un test posterior de otra capa.
