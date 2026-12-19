# Forma de trabajo

## Regla de ramas

El repositorio mantiene `main` como única rama permanente y admite **como máximo una rama temporal de trabajo/integración**, además de `main`. El objetivo operativo es tener una o dos ramas activas, nunca un conjunto de ramas por cada subproblema.

- Antes de crear una rama, inventariar ramas y PRs activos y comprobar si ya existe una rama de trabajo para el mismo objetivo. Si existe, continuar sobre ella.
- No crear una rama por cada corrección, test, componente o capa de una misma entrega. Integrar los cambios relacionados en una única rama y un único PR.
- No crear ramas paralelas para dividir el mismo circuito de negocio; no abrir PRs independientes que dependan unos de otros para completar una función.
- Si hay una rama temporal activa, las tareas nuevas se secuencian o se incorporan a esa misma rama cuando forman parte del mismo alcance. No crear una segunda rama de trabajo.
- No iniciar trabajo desde ramas obsoletas ni desde snapshots antiguos; toda rama temporal parte de `main` actualizado.
- Después de fusionar o cerrar un PR, eliminar su rama temporal. Las ramas sin PR que no tengan commits exclusivos respecto de `main` también se eliminan.
- Cerrar explícitamente como reemplazados los PRs redundantes antes de eliminar sus ramas; conservar la rama canónica hasta que su PR se integre o se descarte de manera deliberada.
- Nunca borrar ni reescribir `main`, ni usar force-push para limpiar historia compartida.

El trabajo se concentra en `main` y, sólo mientras sea necesario revisar/validar una entrega, en una única rama temporal. La consolidación se hace con commits pequeños y verificaciones antes de integrar.

## Antes de modificar

1. Leer `README.md`, `AGENTS.md` y el [índice obligatorio de mapeo](platform-audit/README.md).
2. Identificar el nombre exacto `MODULE` del componente que se va a modificar; consultar el [directorio de integración por módulo](platform-audit/MYCOMPANY_6_2_MODULE_INTEGRATION_DIRECTORY.md) o ejecutar `node scripts/platform/module-integration-route.mjs --module NombreExacto`.
3. Leer la primera lectura obligatoria que indique la ruta, el dossier funcional, la ficha de integración del módulo y las dependencias transversales (datos maestros, utilidades, plataforma, seguridad y contratos) que correspondan.
4. Leer el [Manual técnico canónico](ENGINEERING_MASTER.md) para estado, decisiones, evidencia, contratos y roadmap.
5. Revisar el estado actual de `main`, los commits fijados en `platform/source-lock.json` y la composición desde `extensions/lsfusion/RubrovaCustom.lsf`.
6. Comprobar si MyCompany o lsFusion ya resuelven la necesidad, incluso mediante utilidades compartidas, módulos fuera de la composición o extensiones.
7. Identificar impactos en datos, ledgers, permisos, auditoría, integraciones, concurrencia, recuperación y pruebas.
8. Definir cómo se comprobará el resultado y qué evidencia permitiría aceptarlo.



Cuando el cambio afecta un módulo concreto, el gate debe identificar **el `MODULE` exacto**, la ficha/dossier de lectura y sus consumidores directos. Si el módulo no tiene ficha suficiente, usar `MODULE_INTEGRATION_PASSPORT_TEMPLATE.md` y dejar los vacíos como pendientes; no resumir el dossier del dominio como si fuera una ficha individual.

## Puerta obligatoria de mapeo y reutilización — procedimiento de integración, diseño y aceptación

Ninguna función, integración, migración o ampliación que afecte al POS/ERP puede empezar desde la hipótesis de que "no existe" una solución nativa. La puerta se completa **antes de implementar**, en este orden:

1. **Identificar la capacidad nativa.** Ejecutar `node scripts/platform/module-integration-route.mjs --module NombreExacto` usando el nombre declarado en `MODULE`; revisar el directorio, REQUIRE, consumidores directos/transitivos y relaciones de negocio. Considerar también módulos opcionales/regionales cuando sean pertinentes.
2. **Leer la investigación existente.** Consultar la primera lectura del CLI, pasaportes, mapas de dominio, decisiones reuse-first, mapa de capacidades lsFusion y documentación upstream de los commits fijados. No repetir análisis ya cubiertos: registrar qué brecha concreta permanece.
3. **Seguir la implementación real.** Leer la fuente 6.2 de formularios/navegación, acciones, clases/propiedades, restricciones, eventos, macros/META, permisos, sesiones, APPLY/CANCEL/NEWSESSION, APIs y efectos sobre documentos, líneas, estados, ledgers, reportes y servicios externos. Distinguir lo declarado de lo cargado y ejecutable.
4. **Diseñar las iteraciones antes de implementarlas.** Completar en `MODULE_INTEGRATION_PASSPORT_TEMPLATE.md` la matriz previa para cada iteración: estado inicial y configuración; actor/rol y permisos; precondiciones; acción exacta; datos de prueba con cantidades, importes, unidades, moneda y fechas; documentos derivados; identidades y vínculos; efectos esperados de cada ledger; rechazos/errores; cancelación/reversión; y lectura tras reinicio. Los criterios esperados no se redactan después de observar el resultado.
5. **Elegir el mecanismo correcto y justificarlo por operación.**
   - **Dentro de lsFusion/MyCompany:** consumir clases, propiedades, acciones, eventos y hooks nativos en la misma composición/transacción; no usar HTTP entre módulos internos.
   - **API:** sólo si la fuente expone una API real para esa operación y su esquema, autenticación, semántica de escritura/lectura e idempotencia son adecuados.
   - **UI:** usar la pantalla/diálogo nativo cuando intervengan `SHOW`, `DIALOG`, `NEWSESSION`, sesiones interactivas o confirmación del operador; el test debe aplicar la sesión por los controles nativos.
   - **Base de datos:** no escribir directamente sobre documentos o ledgers para simular una operación de negocio.
6. **Implementar pruebas contra el diseño.** Para cada iteración comparar valores y relaciones esperados con lo observado; comprobar permisos, documentos/estados, ledgers, efectos, errores, cancelación, reemisión cuando corresponda y persistencia. HTTP 200, formulario abierto, fixture preparada o compilación no equivalen a aceptación.
7. **Actualizar el conocimiento compartido.** Registrar fuente y decisión, esperado frente a observado, nivel de evidencia, run/SHA/entorno, limitaciones y pendientes en el pasaporte/dossier y `docs/ENGINEERING_MASTER.md`; actualizar el índice si cambia la cobertura y agregar pruebas automáticas que protejan las conclusiones.

**Gate obligatorio:** no se implementa la iteración hasta que su matriz previa y la decisión del mecanismo estén registradas. Si hay incertidumbre, la iteración debe discriminarla sin alterar ledgers ni forzar un resultado favorable. Los cambios sin impacto en las plataformas base pueden declarar el gate "no aplica", con una razón concreta.

## Durante el trabajo

Mantener cambios pequeños y enfocados; no mezclar grandes refactorizaciones con cambios funcionales sin motivo; usar términos claros del negocio; evitar abstracciones sin uso real; justificar dependencias por mantenimiento, licencia y seguridad; no guardar secretos ni datos reales; actualizar documentación cuando cambie el comportamiento.

## Antes de integrar en main

- Ejecutar formato, lint, análisis estático y pruebas afectadas.
- Ejecutar pruebas completas si cambia una regla transversal.
- Revisar diff, archivos generados y migraciones.
- Verificar permisos, efectos en inventario/dinero y auditoría.
- Revisar compatibilidad entre versiones de servicios y rollback de aplicación y datos por separado.
- Confirmar claridad de estados y mensajes.

## Validación multiplataforma

Los cambios de plataforma se validan en CI en Linux, Windows y macOS Apple Silicon. La tarea macOS ejecuta la suite estática, comprueba el staging con herramientas BSD, descarga el JAR y verifica su SHA-256 fijado; para el Compose calcula una huella local que todavía debe fijarse en el lock. No instala MyCompany ni inicia Docker. La aceptación del runtime, periféricos y navegador sigue necesitando una prueba de extremo a extremo en equipos reales. No se toma un test de shell como evidencia de que el POS ya funciona.

## Commits

Prefijos preferidos: `docs:`, `feat:`, `fix:`, `refactor:`, `test:`, `build:`, `security:`.

Cada commit representa un cambio entendible. Evitar mensajes vagos.

## Revisiones y errores

La revisión se realiza sobre el diff de `main` antes de integrar. Para corregir algo ya integrado, crear commit correctivo o revertir con un commit; no reescribir historia compartida.

## Versiones y rollback

- Cada servicio libera un artefacto inmutable con versión, commit, digest, dependencias, SBOM y versión de esquema.
- Los tags de release identifican puntos de código aprobados; no sustituyen el backup de datos.
- Para revertir código ya integrado en main, preferir un commit correctivo o git revert. git revert registra el cambio inverso y conserva la historia compartida.
- No usar git reset --hard ni force-push para borrar historia compartida de main. reset sólo se considera para trabajo local aún no publicado y con conocimiento de los cambios que se descartan.
- El rollback de datos se realiza desde el catálogo de backups/PITR, restaurando primero a un entorno separado y conciliando las operaciones posteriores. Nunca se confunde git revert con restaurar una base.
- Un despliegue de servicio debe permitir volver a la versión estable anterior sin actualizar los otros servicios, siempre que los contratos y migraciones se hayan mantenido compatibles.
- Las migraciones destructivas se retrasan hasta cerrar la ventana de compatibilidad; se prefiere expand-contract y corrección forward antes que SQL inverso improvisado.

La diferencia entre rollback de código, recuperación de datos y compensación de efectos externos está especificada en [Continuidad operativa y recuperación](OPERATIONAL_RESILIENCE_AND_RECOVERY.md).

## Documentación y comunicación

Cada módulo explica responsabilidad, límites, entradas, salidas y pruebas. El roadmap refleja lo implementado, no lo deseado. Los ejemplos usan datos sintéticos.

Cada entrega comunica qué cambió, por qué, pruebas y resultados, qué no se verificó y siguiente paso. No se declara una función completa por tener código escrito.

### Comunicación obligatoria de diferenciales Rubrova

Toda mejora, ampliación o integración que Rubrova aporte sobre MyCompany/lsFusion upstream debe quedar comunicada en el propio proyecto, no sólo en el código o en el manual técnico. Antes de considerar terminada una entrega, actualizar según corresponda el README, el brief ejecutivo, la ficha funcional, la ayuda de la función, el manual técnico y la postura de seguridad. El catálogo canónico es [Diferenciales propios de Rubrova](PRODUCT_DIFFERENTIATORS.md): toda capacidad nueva o modificada debe agregarse o actualizarse allí, además de su ficha de detalle.

Cada diferencial debe explicar, en lenguaje de negocio:

1. **Problema que resuelve:** qué riesgo, costo, trabajo manual o falta de información evita.
2. **Qué aporta Rubrova sobre la base original:** capacidad nativa que se reutiliza, limitación upstream comprobada y extensión concreta propia. No atribuir a Rubrova una capacidad que ya era nativa ni denigrar al proyecto original.
3. **Cómo funciona para el usuario:** actores, pasos, decisiones, permisos, datos que se registran, efectos y excepciones.
4. **Resultado y beneficio esperado:** control, trazabilidad, ahorro de tiempo, precisión, continuidad o calidad de datos. Separar beneficio previsto de resultados medidos.
5. **Límites y riesgos:** qué no cubre, impacto de conectividad/periféricos/proveedores, privacidad, costo y posibilidad de bypass.
6. **Nivel de evidencia:** investigado, diseñado, implementado en fuente, compilado, probado en fixture, probado en runtime, validado tras reinicio/restore y aceptado en piloto. No saltar estados.
7. **Cómo se verifica:** enlace a código, test, ejecución CI, evidencia y procedimiento de aceptación.

La comunicación pública debe distinguir tres niveles: **disponible y aceptado**, **en implementación/validación** y **planificado**. Evitar superlativos y promesas de seguridad, automatización o inteligencia que no estén probadas. Para las funciones que reducen pérdidas, explicar que detectan patrones y facilitan el control; no garantizar que impidan todo robo ni identificar culpables automáticamente.

**Gate de entrega:** un diferencial no se considera completo hasta que su documentación funcional explique la experiencia del usuario y su diferencia frente al upstream, la documentación técnica explique el mecanismo, los tests protejan el contrato y el estado publique el nivel de evidencia real.



## Reutilización de código abierto

No se copia ni agrega una dependencia solo porque el repositorio sea público o tenga una etiqueta de licencia en su portada.

Antes de integrar código externo:

1. Identificar el repositorio original, versión o commit y archivos que se pretende usar.
2. Leer la licencia efectiva, avisos, excepciones y licencias de dependencias transitivas.
3. Confirmar que el uso previsto —incluida modificación y distribución local— está permitido.
4. Revisar mantenimiento, seguridad, pruebas, compatibilidad y dependencias.
5. Explicar qué responsabilidad resuelve y cómo se reemplaza si deja de mantenerse.
6. Registrar origen, cambios y avisos en el inventario de terceros.
7. Agregar la prueba que demuestre que el componente cumple nuestros contratos.

Se prefieren dependencias y extensiones antes que modificar el núcleo de un proyecto externo. No se incorpora código GPL/AGPL al núcleo ni material Enterprise/comercial sin una decisión expresa y revisión legal. Tampoco se eliminan atribuciones exigidas por la licencia.

Ver [Estrategia de reutilización de código abierto](OPEN_SOURCE_STRATEGY.md) y el [Manual técnico canónico](ENGINEERING_MASTER.md).


## Mantenimiento de fuentes upstream incorporadas

MyCompany y lsFusion se mantienen como snapshots bajo control de Rubrova. No se actualizan por seguimiento automático de sus ramas principales.

Para proponer una versión upstream:
1. Descargar el nuevo tag/commit en un directorio temporal sin tocar vendor/.
2. Comparar árboles y dependencias con platform/source-lock.json.
3. Identificar archivos upstream modificados que Rubrova también modificó y todos los cambios de API, reglas y base.
4. Reaplicar los parches Rubrova de forma explícita; no aceptar resoluciones automáticas silenciosas.
5. Ejecutar compilación desde fuente, pruebas unitarias, POS/ERP E2E, contratos, seguridad, migración y recuperación.
6. Probar el despliegue en una copia de la base y verificar restauración.
7. Probar el paquete local sin Internet y mantener el último paquete estable.
8. Sólo entonces actualizar los hashes/commits del lock y registrar el nuevo snapshot en main.

En producción no hay auto-update. Cada versión se instala explícitamente con un backup confirmado y una ruta probada para volver al paquete estable anterior. Los cambios upstream pueden mejorar el sistema, pero no entran al negocio por el solo hecho de publicarse.
