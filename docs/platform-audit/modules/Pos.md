# Ficha de integración — Pos

**Fuente fijada:** MyCompany 6.2 · commit `d21ca6978717b98b6300d90267f9767db7414008`  
**Composición:** incluido en el cierre actual de `RubrovaCustom`, según el catálogo estructural.  
**Evidencia:** revisión estática de fuente y smoke nativo Linux #762 para venta/cobro, sesión, gasto POS, cierre y persistencia; hardware/fiscal, arqueo físico y parte de la conciliación todavía requieren pruebas específicas.

**Identificador:** `MODULE Pos` · **Namespace:** `Retail`  
**Fuente:** [Pos.lsf](../../../vendor/mycompany/src/main/lsfusion/retail/pos/Pos.lsf#L1-L55)  
**Dossier:** [Retail, POS, sesiones y devoluciones](../MYCOMPANY_6_2_RETAIL_POS_SESSIONS_MAP.md) §§1–3 y 9.

## 1. Lectura de 2 minutos

`Pos` representa una caja lógica o terminal comercial. Mantiene ID, nombre, empresa titular y asignación opcional a computadoras. No es la sesión/turno, el controlador fiscal ni el ledger de caja: esos comportamientos están en otros módulos.

**REQUIRE directos:** RetailSettings, Company, Authentication.

**Consumidores directos:** CRPTCodesOffline (regional ruso), Retail, PaymentMethod, CashRegister, PosDashboard y Session.

## 2. Datos y responsabilidad

Clase `Pos` con:
- ID STRING[20], nombre obligatorio ISTRING[100].
- Empresa propia asociada.
- Asignación por computadora mediante `in(Pos, Computer)`.
- Cuenta/computadora y driver se complementan en módulos CashRegister y Retail.

La empresa se propone desde `defaultCompany()`. La asignación a computadora puede limitar qué cajas ve el dashboard; si no hay asignación, el comportamiento del consumidor puede permitir selección entre las cajas disponibles.

**Filtro nativo confirmado en `PosDashboard`:** el selector aplica `in(p, currentComputer()) OR NOT countPos(currentComputer())`. En consecuencia, cuando el equipo actual ya tiene al menos una caja asignada, sólo aparecen las cajas vinculadas a ese equipo. Una caja puede estar correctamente creada y titularizada por la empresa y aun así no aparecer en el POS si falta `in(Pos, Computer)`. Esta relación es disponibilidad/selección por equipo; no es autorización comercial por usuario y no reemplaza el RBAC de Rubrova.

La demostración local aislada vincula su única caja con `currentComputer()` en `onWebClientStarted()`, y sólo cuando inicia sesión el usuario `rubrova-demo-owner`. `currentComputer` está declarado en Authentication como `NATIVE Computer()`: pertenece a la conexión del cliente y puede no existir todavía durante `loadDefaultData()`. Por eso la enumeración de computadoras en la carga inicial no garantizaba que la relación `in(Pos, Computer)` cubriera al navegador real. El hook completa la relación en la sesión web activa, sin tocar otras cajas y únicamente en la base demo aislada. El despliegue comercial debe conservar la asignación explícita de cada POS a los equipos que realmente lo operan.

**Última evidencia (12-12-2026):** la compilación y empaquetado pasaron; el smoke nativo volvió a iniciar servidor, PostgreSQL, Tomcat y autenticó al propietario demo, pero la pantalla `Punto de venta` no mostró la caja. El parser aceptó la forma `FOR ... IS ...`; sin embargo, la captura mostró que la UI seguía en el navegador y no permitía atribuir la ausencia a la asignación por sí sola. La revisión de fuente encontró que `currentComputer()` es nativo y ligado a la conexión; la iteración durante `loadDefaultData()` puede ocurrir antes de que exista la computadora activa. Se movió la asignación a `onWebClientStarted()` para la identidad demo. La corrección necesita una nueva aceptación nativa; el diagnóstico Docker/Linux no reemplaza esa prueba. Este resultado no equivale a aceptación de permisos, devoluciones, arqueo físico ni hardware.

**Revisión posterior (15-12-2026, smoke nativo #1261):** el runtime finalizó el arranque offline de PostgreSQL, servidor lsFusion y Tomcat; compilación y empaquetado también pasaron. El flujo principal de CI conservó la evidencia de venta/devolución/gasto/arqueo y persistencia tras reinicio. La aceptación de la demo local se detuvo en el control final del nombre de la caja. El log muestra que la espera de UI ya había encontrado tanto el nombre de la caja como la acción «Abrir turno». La causa se localizó en el inspector: MyCompany renderiza un único POS como valor de input, pero el inspector devolvía sólo `document.body.innerText` y luego volvía a exigir el nombre dentro de ese texto, descartando el valor del selector. Por tanto, #1261 no demuestra que el hook `onWebClientStarted()` ni la relación `in(Pos, Computer)` estén fallando; esa hipótesis debe mantenerse separada de este falso negativo.

**Corrección de test en HEAD `9dc69eba0dec638aaa89d534951ae84961afc32e`:** `wait_until_form_loaded` conserva el snapshot de UI que incluye texto, valores visibles de selectores y acciones, y la regresión `test_pos_acceptance_preserves_single_register_selector_values` protege esta representación. Windows, prevalidación compartida (9 etapas) y mapa documental #662 están en success. La compilación y el nuevo smoke de este HEAD siguen pendientes; no declarar la demo POS aceptada hasta que el run nativo compruebe apertura del turno y producto visible.

## 3. Formularios y navegación

- `pos`: pantalla de edición de caja con nombre, ID, empresa y asignación a computadora/hostname.
- `poss`: listado de cajas con alta, edición y eliminación.
- `poss` aparece en el navegador bajo configuración.
- El formulario extiende la clase Computer y muestra asignación; no posee por sí mismo selección de sesión ni cobros.

## 4. Casos de uso y relaciones

| Necesidad | Módulo relacionado | Contrato a respetar |
|---|---|---|
| Configurar cajas | Pos | ID, nombre, empresa titular y computadora |
| Seleccionar medio de cobro por caja | PosPaymentMethod / PaymentMethod | Medio habilitado y cuenta titular de la empresa POS |
| Conectar controlador | CashRegister / CashRegisterFiscal | Driver, hardware y contrato fiscal abstracto |
| Abrir turno | Session | Una sesión abierta por POS; apertura/cierre y hooks |
| Operación de venta | PosDashboard | Usa el POS y sesión seleccionados; documentos nativos de ventas |
| Integración regional | CRPTCodesOffline | Código ruso regional, no asumir aplicabilidad argentina |

## 5. Configuración, seguridad y comunicación

- La empresa de POS es autoridad para titularidad de cuentas y medios de pago asignados.
- Asignación a computadora no es autenticación ni autorización por sí sola.
- La fuente exige Authentication; revisar usuario/rol y restricciones reales en formularios/acciones del consumidor.
- No deducir que una caja es fiscal por tener un CashRegister relacionado; el driver y la homologación son controles separados.
- El POS y la sesión forman una relación 1:N histórica, pero la lógica de unicidad de turno abierto reside en Session.

## 6. Pruebas mínimas

1. Crear POS con empresa válida y defaults.
2. ID duplicado, nombre vacío y cambios de empresa.
3. Una PC asignada a varios POS y un POS en varias PC, según configuración admitida.
4. Usuario autenticado con y sin permiso.
5. Cuenta/método de pago perteneciente a otra empresa: rechazo en contrato de pago.
6. Dos POS con sesiones simultáneas y dos aperturas concurrentes en el mismo POS.
7. Controlador/terminal desconectado, timeout y respuesta incierta.
8. Impresora/fiscal/hardware real y conciliación en equipo físico.

**Aceptación:** la prueba nativa Linux #762 confirma el flujo base de POS/turno, venta y cobro, gasto operativo, cierre y persistencia después de reinicio. La devolución finalizada enteramente desde UI, depósitos/retiros completos, arqueo físico, concurrencia/permisos y hardware/fiscal real siguen pendientes. La lectura de 30 fuentes retail es evidencia de revisión, no de aceptación de todas las capacidades.

## 7. Lecturas siguientes

- [Session](Session.md), [Invoice](Invoice.md) y [Partner](Partner.md).
- [Mapa Retail/POS](../MYCOMPANY_6_2_RETAIL_POS_SESSIONS_MAP.md) §§2–5 y 9–11.
- [Integración de terminales](../../PAYMENT_TERMINAL_INTEGRATION_ARCHITECTURE.md), [identidad/conciliación](../../PAYMENT_IDENTITY_AND_RECONCILIATION.md) y [seguridad](../../SECURITY_POSTURE.md).
- [Resiliencia](../../INTEGRATION_RESILIENCE_AND_ERROR_HANDLING.md) para desconexiones y recuperación.

**Regla de integración:** POS identifica la caja y empresa; Session identifica el turno; Payment/Invoice/CashRegister mantienen sus autoridades específicas.
