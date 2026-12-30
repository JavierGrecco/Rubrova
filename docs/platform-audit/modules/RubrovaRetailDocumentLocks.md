# Ficha de integración — RubrovaRetailDocumentLocks

**Tipo:** extensión propia, acotada al ciclo documental de inventario.  
**Namespace:** Inventory  
**Fuente:** `extensions/lsfusion/RubrovaRetailDocumentLocks.lsf`  
**Dependencia nativa:** `ReceiptDone` y `SystemEvents`.  
**Composición:** `RubrovaCustom`.  
**Estado:** implementación incorporada; aceptación de compilación/runtime pendiente.

## Objetivo

Asegurar que una recepción que ya fue completada no vuelva a ser editable ni permita adjuntar archivos, reutilizando la propiedad `Doc.dataReadonly` de MyCompany 6.2. No crea una clase ni un estado documental paralelo y no parchea el módulo upstream.

## Contrato nativo reutilizado

`Doc.defineDocStatus` define:

- `readonly(Receipt)`, derivado del bloqueo configurable del estado.
- `dataReadonly(Receipt)`, bloqueo a nivel de documento.
- `readonly(Receipt)` también queda verdadero cuando `dataReadonly(Receipt)` es verdadero.

`ReceiptDone.validate()` confirma el documento mediante la transición nativa `done(Receipt)`. La fuente upstream no fuerza por sí misma `dataReadonly` al confirmar; Rubrova completa ese comportamiento en una extensión.

## Comportamiento incorporado

1. Cuando `done(Receipt)` cambia a verdadero, se asigna `dataReadonly(Receipt) = TRUE`.
2. En el arranque, las recepciones Done existentes que todavía no estén bloqueadas se migran a `dataReadonly = TRUE`.
3. Una constraint impide retirar `dataReadonly` de una recepción que siga Done.
4. No se deshabilita la acción nativa `Cancel`: la inmutabilidad de los datos no debe anular la transición de cancelación/compensación.

## FileUtils

El formulario nativo Receipt incluye `@defineObjectFiles(receipt, r, ...)`, que genera la clase `ReceiptFile` y dos caminos de carga: el componente `inputFile` (JSON/Base64, condicionado por `NOT readonly`) y la acción `newFile` (NAMEDFILE, cuya fuente sólo declara `READONLYIF` en la presentación). Rubrova agrega una constraint server-side sobre `CHANGED(receipt(ReceiptFile f))` y `readonly(receipt(f))`, que valida la asignación de la relación propietaria que necesita toda carga; no depende del control visual.

## Pruebas de aceptación

- Compilar el fork lsFusion 6.2 + MyCompany 6.2.
- Crear/confirmar una orden y completar Receipt desde el formulario nativo.
- Verificar por consulta independiente `done = TRUE`, `dataReadonly = TRUE` y `readonly = TRUE`.
- Inspeccionar el contenedor de la propiedad CUSTOM `inputFile` sin asumir que exista un `input[type=file]` estático.
- Ejecutar una prueba server-side que replica el guard upstream `IF NOT readonly(fobj) THEN NEW ReceiptFile`; exigir respuesta JSON correcta con `inputFileGuardBlocked = 1` y verificar que no se crea el objeto.
- Invocar directamente la creación/asignación de `ReceiptFile` para cubrir el camino `newFile(NAMEDFILE)`; exigir que el probe capture en `applyMessage()` el texto exacto de la constraint server-side, que el intento no complete y que el total global de objetos no aumente respecto del valor inicial (puede haber adjuntos históricos pertenecientes a otros documentos).
- Intentar quitar `dataReadonly` en un documento Done y comprobar el rechazo del servidor.
- Confirmar que la acción nativa de Cancel continúa visible/ejecutable con las autorizaciones comerciales correspondientes.
- Reiniciar el servidor y comprobar que las recepciones Done preexistentes permanecen bloqueadas.

**Limitación:** la prueba negativa de FileUtils ya está cableada al smoke de compras, pero no se considera aceptada hasta observar el resultado del smoke nativo en CI. La protección del runtime debe probarse; la lectura estática de la macro no alcanza.
