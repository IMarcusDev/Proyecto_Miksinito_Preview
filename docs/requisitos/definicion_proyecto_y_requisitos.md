<!-- Conversión automática (pandoc) de Grupo6_Taller2_1.docx. Fuente de verdad de reglas: PROMPT_DESARROLLO.md, Apéndice A. -->

**PROYECTO DE SOFTWARE / DOCUMENTO DE CONTROL**

DEFINICIÓN DEL PROYECTO\
Y ESPECIFICACIÓN DE REQUISITOS

Documento integrado de la línea base del proyecto y del producto software

| **IDENTIFICACIÓN** | **VALOR A COMPLETAR** |
|----|----|
| Nombre del proyecto | ELKSINITO |
| Código del documento | 6GRUPO_36846 |
| Organización / cliente | Cliente académico: Mgtr. Mayra Isabel Álvarez Jiménez, Universidad de las Fuerzas Armadas ESPE |
| Fecha de emisión | 10/11/2026 |

<table style="width:99%;">
<colgroup>
<col style="width: 9%" />
<col style="width: 14%" />
<col style="width: 35%" />
<col style="width: 23%" />
<col style="width: 16%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Versión</strong></p></th>
<th><p><strong>Fecha</strong></p></th>
<th><p><strong>Cambio principal</strong></p></th>
<th><p><strong>Responsable</strong></p></th>
<th><p><strong>Estado</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>0.1</p></td>
<td><p>27/10/2026</p></td>
<td><p>Propuesta SI</p></td>
<td><p>Marcos Escobar</p>
<p>Mateo Sosa</p></td>
<td><p>Rectificar</p></td>
</tr>
<tr>
<td><p>1.0</p></td>
<td><p>10/11/2026</p></td>
<td><p>Formalización proyecto</p></td>
<td><p>Marcos Escobar</p>
<p>Mateo Sosa</p></td>
<td><p>Reemplazado</p></td>
</tr>
<tr>
<td><p>1.1</p></td>
<td><p>12/11/2026</p></td>
<td><p>Integración de anexos y correcciones de la docente</p></td>
<td><p>Marcos Escobar</p>
<p>Mateo Sosa</p></td>
<td><p>Por revisar</p></td>
</tr>
</tbody>
</table>

# A. Definición

## 1. Necesidad, problema y oportunidad

La empresa contratante es una casa de apuestas que opera en un establecimiento físico, y su proceso de atención al cliente sigue una secuencia observable. Cuando un usuario llega al local, un empleado registrador revisa su documento de identidad y confirma que sea mayor de edad, de modo que si el usuario no cumple estas condiciones se le niega la entrada. Una vez dentro, el usuario cambia dinero por fichas en caja y las utiliza en minijuegos de cartas y máquinas tragamonedas, cada uno con un costo fijo por partida y un premio para quien gana. Al terminar su sesión, el usuario devuelve las fichas en la caja y recibe el dinero equivalente.

Este proceso depende en su totalidad de la intervención manual de los empleados y no deja un registro centralizado por jugador. La verificación de identidad, la venta de fichas y el pago de premios se realizan sin un historial que permita reconstruir después las operaciones de cada cliente. Por ello, el establecimiento no sabe cuánto apostó, ganó o perdió cada jugador, ni cuántas veces visitó el local en un periodo determinado.

<span class="mark"><u>El problema central es la falta de trazabilidad y de control sobre las operaciones de cada jugador.</u></span> Como la verificación de edad depende del criterio del empleado registrador, no queda constancia consultable de quién ingresó ni de cómo se comprobó su edad. Del mismo modo, la compra y el canje de fichas se realizan sin un historial asociado al jugador, por lo que la conciliación entre el dinero y las fichas al cierre de cada jornada es manual. <span class="mark"><u>La causa de estas dificultades no es la modalidad física del negocio en sí, sino un proceso basado en operaciones manuales y en fichas físicas que carecen de un registro común.</u></span>

Este problema afecta a tres grupos de personas. <span class="mark"><u>Los jugadores no disponen de un registro de su propio gasto ni de mecanismos para limitarlo, lo que los expone al juego compulsivo, y ante un reclamo sobre un premio no existe un historial que respalde su versión.</u></span> Por su parte, los empleados registradores y de caja asumen la verificación de identidad y la conciliación manual, tareas en las que se concentra la posibilidad de error. Finalmente, <span class="mark"><u>los administradores carecen de información sobre la actividad de los jugadores y de los juegos, por lo que no pueden tomar decisiones basadas en datos ni detectar irregularidades.</u></span>

Las consecuencias de esta situación tienen alcance operativo y legal. El establecimiento no puede demostrar ante un control externo que verificó la edad de cada cliente, ni resolver con evidencia las discrepancias en el pago de premios. Tampoco puede fijar límites de juego por persona, ya que no conoce la actividad acumulada de cada jugador.

Frente a este escenario, <span class="mark"><u>la oportunidad no consiste en trasladar los juegos a un entorno digital, sino en resolver la falta de trazabilidad y de control del proceso actual.</u></span> Una aplicación web con fichas virtuales permite registrar la verificación de edad de cada jugador, asociar cada adquisición de fichas y cada apuesta a su cuenta, aplicar límites diarios de juego y conservar un historial de auditoría que no se puede modificar. <span class="mark"><u>Sin embargo, como digitalizar el proceso no garantiza por sí solo una mejora, el efecto</u></span> de la aplicación se evaluará con los resultados medibles definidos para cada objetivo específico, como el porcentaje de transacciones en las que el saldo coincide con el historial y el porcentaje de apuestas bloqueadas al superar el límite configurado.

| **Elemento** | **Descripción del proyecto** |
|----|----|
| Contexto y afectados | Casa de apuestas con atención presencial. El problema afecta a los jugadores, a los empleados registradores y de caja, y a los administradores del establecimiento. |
| Problema y causas | Falta de trazabilidad y de control sobre las operaciones de cada jugador. La causa es un proceso en el que la verificación de edad, la venta y el canje de fichas y el pago de premios se realizan de forma manual, sin un registro centralizado por jugador. |
| Alternativas actuales | Registro manual de clientes, tarjeta de jugador física y anotaciones de caja. Estas alternativas no permiten conciliar saldos, fijar límites por persona ni auditar las operaciones. |
| Oportunidad / valor | Aplicación web con fichas virtuales que registra cada verificación, compra, apuesta y canje, aplica límites de juego responsable y conserva una auditoría que no se puede modificar. El valor se medirá con los indicadores de la sección 10. |

## 2. Objetivos y resultados medibles

### Objetivo General

Desarrollar una aplicación web de casino virtual con fichas virtuales, mediante la metodología XP y una arquitectura de microservicios, para ofrecer una alternativa de entretenimiento accesible y trazable con las operaciones del negocio.

### Objetivos Específicos

1.  Implementar el registro y la autenticación de jugadores, con verificación de la mayoría de edad y control de cuentas duplicadas.

2.  Desarrollar una billetera virtual que gestione la adquisición de fichas virtuales y registre cada transacción de entrada o salida de fichas.

3.  Implementar tres juegos de casino (tragamonedas, ruleta y cartas) que validen los rangos de apuesta y calculen el premio de forma automática.

4.  Incorporar límites de juego responsable que restrinjan las apuestas y recargas diarias de fichas virtuales.

5.  Desarrollar un módulo de auditoría y un panel de administración para el seguimiento de las operaciones del sistema.

| **ID** | **Objetivo / resultado esperado** | **Indicador y criterio de éxito** | **Fuente de comprobación** |
|----|----|----|----|
| OBJ-01 | Registro y autenticación de jugadores con verificación de la mayoría de edad y control de cuentas duplicadas. | Porcentaje de registros de menores de edad y de cuentas duplicadas (misma cédula o correo) rechazados. Meta: 100 %. | Casos de prueba de aceptación de la historia de registro. |
| OBJ-02 | Billetera virtual que gestiona la adquisición de fichas virtuales y registra cada transacción de entrada o salida de fichas. | Porcentaje de transacciones en las que el saldo final coincide con el historial de entradas y salidas. Meta: 100 %. | Pruebas unitarias y de integración de la billetera, y conciliación del saldo contra el historial de transacciones. |
| OBJ-03 | Tres juegos de casino (tragamonedas, ruleta y cartas) que validan los rangos de apuesta y calculan el premio de forma automática. | Juegos operativos: 3 de 3. Porcentaje de apuestas fuera de rango rechazadas y de premios calculados correctamente. Meta: 100 %. | Pruebas de aceptación de cada juego y reporte de pruebas automatizadas. |
| OBJ-04 | Límites de juego responsable que restringen las apuestas y recargas diarias de fichas virtuales. | Porcentaje de apuestas y recargas bloqueadas al superar el límite diario configurado. Meta: 100 %. | Casos de prueba con límites alcanzados y revisión de los eventos de bloqueo en el registro de auditoría. |
| OBJ-05 | Módulo de auditoría y panel de administración para el seguimiento de las operaciones del sistema. | Porcentaje de operaciones críticas (inicio de sesión, recargas, apuestas y cambios administrativos) registradas. Meta: 100 %, sin registros modificables. | Prueba de intento de edición o eliminación de registros y prueba de aceptación del panel de administración. |

## 3. Alcance, exclusiones y entregables

La versión comprometida corresponde a una aplicación web funcional, construida en cuatro iteraciones de desarrollo. La tabla siguiente define sus límites verificables. Ninguna exclusión afecta a un objetivo específico, ya que la compra, el canje y la verificación de identidad se cumplen mediante servicios simulados.

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Categoría</strong></p></th>
<th><p><strong>Definición</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>Incluido</p></td>
<td><p>Aplicación web de tipo SPA para tres roles (jugador, administrador y auditor de cumplimiento), organizada en siete módulos: usuarios y billetera, orquestador de juegos, tragamonedas, ruleta, blackjack, auditoría y estadísticas.</p>
<p>Procesos: registro con verificación de identidad y mayoría de edad, activación de la cuenta por correo, compra y canje de fichas con dinero simulado, apuestas con actualización del saldo, límites de juego responsable, gestión de usuarios, configuración de juegos y consulta de auditoría.</p>
<p>Datos: nombre, cédula, fecha de nacimiento, correo, saldo, transacciones, partidas y eventos de auditoría.</p>
<p>Condición operativa: despliegue local, en español, validado en Google Chrome.</p></td>
</tr>
<tr>
<td><p>Excluido</p></td>
<td><p>Pagos y retiros con dinero real, e integración con pasarelas de pago: la compra y el canje usan dinero simulado.</p>
<p>Consulta real al Registro Civil: se reemplaza por un servicio de verificación de identidad simulado.</p>
<p>Despliegue en producción, aplicaciones móviles nativas, partidas multijugador, más de tres juegos e inteligencia artificial.</p></td>
</tr>
<tr>
<td><p>Entrega y resultado</p></td>
<td><p>Aplicación ejecutable en un entorno local.</p>
<p>Código fuente en GitHub, con una versión etiquetada por iteración.</p>
<p>Este documento de definición y especificación.</p>
<p>Casos de prueba y reporte de resultados.</p>
<p>Prototipo de interfaces (Figma y exportación de pantallas).</p>
<p>Manual de usuario y manuales de administración y de auditoría.</p></td>
</tr>
<tr>
<td><p>Criterio global de aceptación</p></td>
<td><p>El cliente académico aprueba la entrega final cuando se cumplen cuatro condiciones: el 100 % de las historias de prioridad Must aprueba sus pruebas de aceptación; no existen defectos críticos abiertos; el flujo de registro, verificación, compra, partida, actualización del saldo y canje se ejecuta completo en la demostración; y el 100 % de las operaciones críticas queda registrado en auditoría.</p></td>
</tr>
</tbody>
</table>

## 3.1 Restricciones, supuestos y limitaciones

<span class="mark"><u>Las restricciones son condiciones impuestas al proyecto que el equipo no puede modificar, mientras que los supuestos son condiciones que se consideran ciertas para planificar y que deben comprobarse durante la ejecución.</u></span> <span class="mark"><u>Las limitaciones, por su parte, describen aspectos que reducen el alcance de la validación, como la ausencia de interesados externos reales.</u></span>

| **ID** | **Tipo** | **Enunciado** |
|----|----|----|
| RES-01 | Restricción | El proyecto debe completarse en 12 semanas (del 26/10/2026 al 15/01/2027), equivalentes a 55 días hábiles. |
| RES-02 | Restricción | El equipo está conformado por dos integrantes con dedicación parcial, compartida con otras asignaturas. |
| RES-03 | Restricción | La compra y el canje de fichas solo pueden usar dinero simulado, ya que la consulta popular de 2011 prohibió en Ecuador los negocios dedicados a juegos de azar (Meléndez, 2022). |
| RES-04 | Restricción | <span class="mark"><u>El registro solicita datos personales (cédula, fecha de nacimiento y correo), por lo que su tratamiento debe cumplir la Ley Orgánica de Protección de Datos Personales (LOPDP; Asamblea Nacional del Ecuador, 2021)</u></span>. |
| RES-05 | Restricción | La aplicación se despliega solo en un entorno local y se valida en el navegador Google Chrome. |
| RES-06 | Restricción | Solo se utilizan herramientas y servicios gratuitos o con licencia académica. |
| SUP-01 | Supuesto | El docente está disponible para revisar el repositorio y la demostración al cierre de cada iteración. |
| SUP-02 | Supuesto | Los usuarios de prueba son personas mayores de 18 años que aceptan participar en las pruebas de usabilidad. |
| SUP-03 | Supuesto | El servicio de verificación de identidad simulado responde con un conjunto de cédulas de prueba con fechas de nacimiento conocidas. |
| SUP-04 | Supuesto | Un servicio de correo de pruebas permite enviar los códigos de activación durante el desarrollo. |
| SUP-05 | Supuesto | Los jugadores cuentan con acceso a internet y con conocimientos básicos de navegación web. |
| SUP-06 | Supuesto | El valor de la ficha, la tabla de pagos y los límites por defecto no cambian durante una iteración en curso. |
| LIM-01 | Limitación | <span class="mark"><u>No existe comunicación con interesados externos reales (una casa de apuestas o sus clientes). La validación la realiza el docente como cliente académico y se complementa con usuarios de prueba</u></span>, por lo que las reglas de negocio no se contrastan con una operación real. |
| LIM-02 | Limitación | El servicio de verificación de identidad es simulado, por lo que no comprueba la vigencia real del documento. |

# B. Análisis y especificación

## 4. Procesos de negocio y reglas

El proceso actual (AS-IS) depende de la intervención manual del recepcionista, del cajero y del crupier (Figura 1). <span class="mark"><u>El proceso propuesto (TO-BE) traslada esos controles a la aplicación y se divide en cuatro procesos: registro y verificación (Figura 2), compra de fichas y partida (Figura 3), canje de fichas (Figura 4) y supervisión por parte del administrador y del auditor de cumplimiento.</u></span>

<table style="width:99%;">
<colgroup>
<col style="width: 21%" />
<col style="width: 51%" />
<col style="width: 26%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Proceso</strong></p></th>
<th><p><strong>Problema / cambio propuesto</strong></p></th>
<th><p><strong>Responsable y evidencia</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>PR-01: Registro y verificación del jugador</p></td>
<td><p>Hoy: el recepcionista revisa el documento, transcribe los datos y emite una tarjeta física, sin control del bono de bienvenida.</p>
<p><mark><u>Con el sistema: registro en línea con validación de cédula, edad y unicidad, consulta al servicio de identidad, activación por código al correo y bono único automático.</u></mark></p></td>
<td><p>Jugador y sistema. Salida: cuenta activa. Evidencia: Figura 2, PA-01 y PA-02.</p></td>
</tr>
<tr>
<td><p>PR-02: Compra de fichas</p></td>
<td><p>Hoy: la compra se concentra en un único punto de caja y se anota de forma manual.</p>
<p>Con el sistema: compra en la billetera con dinero simulado, validación del límite diario de compras y registro automático de cada transacción.</p></td>
<td><p>Jugador y sistema. Salida: fichas acreditadas. Evidencia: Figura 3 y PA-03.</p></td>
</tr>
<tr>
<td><p>PR-03: Apuesta y actualización del saldo</p></td>
<td><p>Hoy: el crupier valida el rango de la apuesta a simple vista y calcula el premio a mano.</p>
<p>Con el sistema: validación automática de rango, saldo y límite; resultado aleatorio generado en el servidor; cálculo del premio con la tabla de pagos y actualización inmediata del saldo.</p></td>
<td><p>Sistema. Salida: saldo actualizado y evento de auditoría. Evidencia: Figura 3, PA-04 y PA-05.</p></td>
</tr>
<tr>
<td><p>PR-04: Canje de fichas</p></td>
<td><p>Hoy: el cajero cuenta las fichas y verifica a mano que no sean promocionales.</p>
<p>Con el sistema: canje solo de fichas regulares, al mismo valor de compra, con comprobante y registro.</p></td>
<td><p>Jugador y sistema. Salida: dinero simulado acreditado. Evidencia: Figura 4 y PA-06.</p></td>
</tr>
<tr>
<td><p>PR-05: Supervisión y configuración</p></td>
<td><p>Hoy: no existe un registro que permita supervisar la actividad de los jugadores ni de los juegos.</p>
<p>Con el sistema: el administrador gestiona usuarios, configura juegos y consulta estadísticas; el auditor de cumplimiento revisa la auditoría, incluidas las acciones del administrador, y los casos de juego responsable.</p></td>
<td><p>Administrador y auditor de cumplimiento. Salida: configuración vigente, reportes y revisiones. Evidencia: pantallas A01 a A04, PA-08 y PA-09.</p></td>
</tr>
</tbody>
</table>

Con el proceso TO-BE se eliminan la transcripción manual de datos, la tarjeta física de jugador y el conteo de fichas en caja. Se automatizan la verificación de edad, la validación de apuestas, el cálculo de premios, la actualización del saldo y el registro de cada transacción. Permanecen como actividades manuales la configuración de juegos y de límites por defecto, a cargo del administrador, y la atención de reclamos, que el auditor de cumplimiento resuelve con la consulta de la auditoría. <span class="mark"><u>Los resultados de los procesos los valida el docente, en su rol de cliente académico, mediante las pruebas de aceptación de cada iteración (sección 9).</u></span>

<figure>
*(Figura image1 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*
<figcaption><p>Figura 1. Proceso AS-IS: apostar en un casino físico.</p></figcaption>
</figure>

<figure>
*(Figura image2 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*
<figcaption><p>Figura 2. Proceso TO-BE PR-01: registro, verificación y activación de la cuenta.</p></figcaption>
</figure>

<figure>
*(Figura image3 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*
<figcaption><p>Figura 3. Proceso TO-BE PR-02 y PR-03: compra de fichas, partida y actualización del saldo.</p></figcaption>
</figure>

<figure>
*(Figura image4 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*
<figcaption><p>Figura 4. Proceso TO-BE PR-04: canje de fichas.</p></figcaption>
</figure>

## 4.1 Reglas de negocio y situaciones excepcionales

<span class="mark"><u>Las reglas siguientes reemplazan a las reglas del proceso físico actual y gobiernan la verificación de edad, el valor de las fichas, las compras, los límites, los premios, las pérdidas y el canje.</u></span> Cada regla indica la acción del sistema cuando la condición no se cumple. Las decisiones técnicas, como la generación aleatoria en el servidor o el cifrado de contraseñas, no se registran como reglas de negocio, sino en los requisitos no funcionales (sección 7) y en los controles de seguridad (sección 10).

| **ID** | **Regla o condición** | **Excepción / acción** | **Validación** |
|----|----|----|----|
| RN-01 | <span class="mark"><u>Solo pueden crear una cuenta personas de 18 años o más, según la fecha de nacimiento registrada.</u></span> | Se rechaza el registro y se informa el motivo. El intento queda en auditoría. | Sistema (módulo de usuarios) |
| RN-02 | <span class="mark"><u>La cédula debe tener 10 dígitos y un dígito verificador válido, y el servicio de verificación de identidad debe confirmarla con una fecha de nacimiento coincidente.</u></span> | Se rechaza el registro. Si el servicio no responde, el registro queda pendiente y la cuenta no se activa. | Sistema y servicio de verificación de identidad |
| RN-03 | <span class="mark"><u>Una cédula y un correo solo pueden asociarse a una cuenta.</u></span> | Se rechaza el registro por cuenta duplicada. | Sistema |
| RN-04 | <span class="mark"><u>La cuenta se activa con un código de 6 dígitos enviado al correo, válido durante 15 minutos y con un máximo de 5 intentos.</u></span> | El jugador puede solicitar un nuevo código. Una cuenta inactiva no puede comprar fichas ni jugar. | Sistema y servicio de correo |
| RN-05 | <span class="mark"><u>Al activar la cuenta se acreditan 150 fichas promocionales de bienvenida, una sola vez por cédula.</u></span> | Si la cédula ya recibió el bono, no se acredita de nuevo. | Sistema |
| RN-06 | Las fichas promocionales solo sirven para apostar y se consumen antes que las regulares. Los premios obtenidos con ellas se acreditan como fichas promocionales. | Las fichas promocionales no se pueden canjear. | Sistema (billetera) |
| RN-07 | <span class="mark"><u>Una ficha equivale a USD 0,10 de dinero simulado, tanto en la compra como en el canje.</u></span> | No aplica. | Sistema (billetera) |
| RN-08 | <span class="mark"><u>Las fichas se compran en paquetes de 500, 1.000, 2.500 o 5.000 fichas.</u></span> | No se aceptan montos distintos a los paquetes definidos. | Sistema (billetera) |
| RN-09 | <span class="mark"><u>El jugador define su límite diario de compras entre 1 y 5 (valor por defecto: 3).</u></span> | <span class="mark"><u>Al alcanzar el límite, nuevas compras se bloquean hasta las 00:00.</u></span> | Sistema (billetera) |
| RN-10 | El jugador define su límite diario de apuestas entre 100 y 5.000 fichas (por defecto: 2.000) y su tiempo máximo de sesión entre 30 y 240 minutos (por defecto: 120). | Valores fuera de rango se rechazan. | Sistema (orquestador) |
| RN-11 | <span class="mark"><u>Al llegar al 80 % de un límite, el sistema muestra una alerta. Al llegar al 100 %, bloquea nuevas apuestas o compras hasta las 00:00 (hora de Ecuador) o cierra la sesión de juego si el límite es de tiempo.</u></span> | Durante el bloqueo, el jugador solo puede consultar su saldo y canjear fichas regulares. | Sistema (orquestador) |
| RN-12 | La reducción de un límite se aplica de inmediato; el aumento se aplica 24 horas después de la solicitud. | No aplica. | Sistema |
| RN-13 | El jugador puede pausar su cuenta durante 24 horas, 7 días o 30 días. | Durante la pausa no puede comprar fichas ni jugar, y la pausa no se puede anular antes de su vencimiento. | Sistema |
| RN-14 | Cada apuesta debe estar entre el mínimo y el máximo del juego y no superar el saldo disponible ni el límite diario. | La apuesta se rechaza y se informa el motivo. | Sistema (orquestador) |
| RN-15 | El resultado de cada partida se determina de forma aleatoria en el servidor, y el premio se calcula con la tabla de pagos publicada. | No aplica. | Sistema (módulo del juego) |
| RN-16 | <span class="mark"><u>Al cerrar cada partida se descuenta la apuesta y, si el jugador gana, se acredita el premio. En los pagos expresados como "a 1" también se devuelve la apuesta.</u></span> | Si la partida se interrumpe, se anula y se devuelve la apuesta. | Sistema (billetera) |
| RN-17 | Solo se canjean fichas regulares, con un mínimo de 100 fichas y sin partidas en curso. | El canje se rechaza y se informa el motivo. | Sistema (billetera) |
| RN-18 | <span class="mark"><u>El administrador puede modificar los rangos de apuesta y la tabla de pagos solo de forma anticipada: los cambios se publican al jugador y se aplican a partidas nuevas.</u></span> | Las partidas en curso conservan las condiciones con las que empezaron. | Administrador y sistema |
| RN-19 | El administrador puede suspender o reactivar cuentas, pero no puede modificar saldos ni resultados. | No aplica. | Sistema |
| RN-20 | <span class="mark"><u>Toda operación crítica (acceso, compra, canje, apuesta, resultado, alerta o bloqueo por límite, suspensión y cambio de configuración) se registra en auditoría con fecha, hora, usuario, IP y detalle.</u></span> | Los registros no se pueden editar ni eliminar. | Sistema (auditoría) |
| RN-21 | El auditor de cumplimiento tiene acceso de solo lectura a la auditoría, a las estadísticas y a los casos de juego responsable, y revisa los cambios de configuración realizados por el administrador. | No puede modificar cuentas, configuraciones ni saldos; cualquier intento se rechaza y queda en auditoría. | Sistema (control de acceso) |

### Tabla de pagos

<span class="mark"><u>La tabla de pagos define las condiciones para otorgar premios en cada juego</u></span> y es la referencia de las reglas RN-15 y RN-16.

| **Juego** | **Combinación o apuesta** | **Pago** |
|----|----|----|
| Tragamonedas | Tres 7 | 50 veces la apuesta |
| Tragamonedas | Tres BAR | 20 veces la apuesta |
| Tragamonedas | Tres A o tres K | 10 veces la apuesta |
| Tragamonedas | Dos símbolos iguales | 2 veces la apuesta |
| Tragamonedas | Sin coincidencias | Se pierde la apuesta |
| Ruleta europea (0 a 36) | Pleno (un número) | 35 a 1 |
| Ruleta europea (0 a 36) | Docena o columna | 2 a 1 |
| Ruleta europea (0 a 36) | Rojo o negro, par o impar, 1-18 o 19-36 | 1 a 1 |
| Ruleta europea (0 a 36) | Sale el 0 | Se pierden las apuestas externas |
| Blackjack | Mano ganadora frente a la banca | 1 a 1 |
| Blackjack | Blackjack natural (As y carta de valor 10) | 3 a 2 |
| Blackjack | Empate con la banca | Se devuelve la apuesta |
| Blackjack | Mano mayor que 21 o inferior a la de la banca | Se pierde la apuesta |

## 5. Interesados, usuarios, actores y permisos

Los interesados se clasificaron según su poder y su interés en el proyecto. <span class="mark"><u>El docente asume el rol de cliente académico, mientras que no existen interesados externos reales (LIM-01); por ello, la validación se complementa con usuarios de prueba.</u></span>

| **Interesado / actor** | **Interés / poder** | **Participación o aprobación** |
|----|----|----|
| Mgtr. Mayra Álvarez (docente, cliente académico) | Alto / Alto | <span class="mark"><u>Prioriza las historias de usuario, valida las reglas de negocio y acepta cada incremento al cierre de la iteración, mediante la revisión del repositorio en GitHub y la demostración.</u></span> |
| Equipo de desarrollo (Marcos Escobar y Mateo Sosa) | Alto / Alto | Construye y verifica el sistema. Un integrante actúa como representante del cliente entre revisiones. |
| Usuarios de prueba (estudiantes mayores de edad) | Medio / Bajo | Representan al jugador y participan en las pruebas de usabilidad de las iteraciones 3 y 4. |
| Administrador del casino (rol representado por el docente) | Alto / Medio | Valida el panel de administración, la gestión de usuarios y la configuración de juegos. |
| Auditor de cumplimiento (rol representado por un usuario de prueba) | Alto / Medio | Valida la consulta de auditoría, la exportación de reportes y la revisión de los casos de juego responsable. |
| Autoridad de protección de datos personales | Bajo / Alto | No participa en el proyecto. Sus exigencias se traducen en RES-04, RN-02 y RNF-04. |

La Figura 5 ubica a cada interesado en la matriz de interés y poder, según los niveles asignados en la tabla anterior. El docente y el equipo de desarrollo se gestionan de cerca, ya que combinan un interés y un poder altos, y en el mismo cuadrante se ubicaron los roles de administrador y de auditor de cumplimiento, cuyo poder medio se debe a que validan funciones del sistema en cada iteración. Por otro lado, los usuarios de prueba se mantienen informados sobre las pruebas de usabilidad, mientras que la autoridad de protección de datos personales se mantiene satisfecha mediante el cumplimiento de RES-04, RN-02 y RNF-04.

<figure>
*(Figura image5 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*
<figcaption><p>Figura 5. Matriz de interés y poder de los interesados del Casino Virtual.</p></figcaption>
</figure>

<span class="mark"><u>Los actores del diagrama UML de casos de uso (Figura 6) son únicamente entidades externas que interactúan con el sistema</u></span>: el jugador, el administrador y el auditor de cumplimiento, como actores humanos, y el servicio de verificación de identidad y el servicio de correo, como sistemas externos. <span class="mark"><u>La base de datos es un componente interno de la solución, por lo que no se representa como actor.</u></span> El administrador opera la plataforma y el auditor de cumplimiento revisa sus acciones, de modo que ninguna persona controla su propio trabajo. La tabla siguiente define los permisos de cada rol.

| **Rol o actor** | **Ver** | **Crear / ejecutar** | **Modificar / aprobar** | **Observaciones** |
|----|----|----|----|----|
| Visitante | Página de inicio y tabla de pagos. | Registro de una cuenta. | Ninguno. | No puede comprar fichas ni jugar. |
| Jugador | Su perfil, saldo, movimientos, historial de partidas y límites. | Comprar y canjear fichas, apostar, configurar límites y pausar la cuenta. | Correo, contraseña y reducción inmediata de sus límites. | No accede a datos de otros jugadores ni a la auditoría. No elimina su historial. |
| Administrador | Usuarios (cédula enmascarada) y estadísticas. | Configuración de juegos y de límites por defecto. | Suspender o reactivar cuentas; modificar rangos de apuesta y tabla de pagos según RN-18. | No modifica saldos ni resultados. No consulta, edita ni elimina la auditoría. Requiere segundo factor. |
| Auditor de cumplimiento | Auditoría completa, incluidas las acciones del administrador; estadísticas; alertas, bloqueos y pausas de juego responsable. | Exportar reportes de auditoría y registrar observaciones de revisión. | Ninguno. | Solo lectura. No gestiona usuarios ni configura juegos. Sus consultas y exportaciones también quedan en auditoría. Requiere segundo factor. |
| Servicio de verificación de identidad | No aplica. | Responde la consulta de cédula y fecha de nacimiento. | Ninguno. | Sistema externo simulado; no almacena datos. |
| Servicio de correo | No aplica. | Envía el código de activación. | Ninguno. | Solo recibe el correo y el código. |

<figure>
*(Figura image6 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*
<figcaption><p>Figura 6. Diagrama UML de casos de uso del Casino Virtual elaborado en PowerDesigner.</p></figcaption>
</figure>

La Figura 6 corresponde al diagrama elaborado en PowerDesigner y se conserva como evidencia del modelado en la herramienta. Para facilitar su lectura, la Figura 7 presenta el mismo modelo en dos vistas: la del jugador, con los servicios externos que intervienen en el registro, y la del administrador y del auditor de cumplimiento. Ambas figuras contienen los mismos actores, casos de uso y relaciones; el caso Iniciar sesión aparece en las dos vistas porque lo utilizan los tres actores, y los colores identifican el módulo al que pertenece cada caso de uso.

<figure>
*(Figura image22 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*
<figcaption><p>Figura 7. Vista alterna del diagrama de casos de uso, organizada por actor.</p></figcaption>
</figure>

## 6. Requisitos funcionales y criterios de aceptación

El catálogo reúne los requisitos funcionales priorizados con el método MoSCoW. Cada uno se vincula con un objetivo específico, un proceso o una regla de negocio, y se especifica en su ficha individual (sección 6.1). <span class="mark"><u>Los requisitos RF-07, RF-12, RF-13 y RF-14 cubren los límites de juego, la administración de usuarios, la configuración de juegos y la auditoría, mientras que el RF-17</u></span> incorpora el rol de auditor de cumplimiento.

<table>
<colgroup>
<col style="width: 9%" />
<col style="width: 36%" />
<col style="width: 0%" />
<col style="width: 16%" />
<col style="width: 36%" />
</colgroup>
<thead>
<tr>
<th><strong>ID</strong></th>
<th colspan="2"><strong>Enunciado resumido</strong></th>
<th><strong>Prioridad</strong></th>
<th><strong>Justificación</strong></th>
</tr>
</thead>
<tbody>
<tr>
<td>RF-01</td>
<td>El sistema debe permitir el registro de un jugador con nombre, cédula, fecha de nacimiento, correo y contraseña.</td>
<td colspan="2">Must</td>
<td>Se observó que los datos del jugador se transcriben a mano en la recepción, por lo que el registro en línea elimina esa tarea y responde al OBJ-01 y al proceso PR-01.</td>
</tr>
<tr>
<td>RF-02</td>
<td>El sistema debe verificar la cédula, la mayoría de edad y la unicidad de la cuenta antes de crearla.</td>
<td colspan="2">Must</td>
<td>Se identificó que la verificación de edad depende del criterio del empleado y no deja constancia, por lo que este requisito aplica las reglas RN-01 a RN-03 en función del OBJ-01.</td>
</tr>
<tr>
<td>RF-03</td>
<td>El sistema debe activar la cuenta solo después de validar el código enviado al correo.</td>
<td colspan="2">Must</td>
<td>Se observó que, sin una confirmación del correo, pueden crearse cuentas falsas, de modo que la activación por código aplica las reglas RN-04 y RN-05 del OBJ-01.</td>
</tr>
<tr>
<td>RF-04</td>
<td>El sistema debe autenticar a jugadores, administradores y auditores y bloquear la cuenta tras 3 intentos fallidos.</td>
<td colspan="2">Must</td>
<td>Se identificó que, sin un control de acceso, las cuentas quedan expuestas al robo de credenciales, por lo que la autenticación cumple el OBJ-01 con las condiciones del RNF-02.</td>
</tr>
<tr>
<td>RF-05</td>
<td>El sistema debe permitir la compra de paquetes de fichas con dinero simulado y registrar cada transacción.</td>
<td colspan="2">Must</td>
<td>Se observó que la compra de fichas se concentra en un único punto de caja y se anota a mano, por lo que la compra en línea, regida por las reglas RN-07 a RN-09, atiende el OBJ-02.</td>
</tr>
<tr>
<td>RF-06</td>
<td>El sistema debe permitir el canje de fichas regulares por dinero simulado.</td>
<td colspan="2">Should</td>
<td>Se constató que el canje depende del conteo manual de fichas en caja, de modo que el canje en línea, sujeto a la regla RN-17, responde al OBJ-02.</td>
</tr>
<tr>
<td>RF-07</td>
<td><mark><u>El sistema debe aplicar los límites de juego responsable, con alerta al 80 % y bloqueo al 100 %.</u></mark></td>
<td colspan="2">Must</td>
<td>Se identificó que el establecimiento no puede fijar límites de juego por persona, lo que expone a los jugadores al juego compulsivo; las reglas RN-09 a RN-13 concretan el OBJ-04.</td>
</tr>
<tr>
<td>RF-08</td>
<td>El sistema debe ejecutar partidas de tragamonedas con validación de la apuesta y cálculo del premio.</td>
<td colspan="2">Must</td>
<td>Se observó que la validación de apuestas y el cálculo de premios se realizan de forma visual y manual, por lo que este juego aplica las reglas RN-14 a RN-16 del OBJ-03.</td>
</tr>
<tr>
<td>RF-09</td>
<td>El sistema debe ejecutar partidas de ruleta europea con validación de las apuestas y cálculo de los premios.</td>
<td colspan="2">Must</td>
<td>Se observó que la liquidación manual de apuestas múltiples es propensa a errores, de modo que la ruleta aplica las reglas RN-14 a RN-16 del OBJ-03.</td>
</tr>
<tr>
<td>RF-10</td>
<td>El sistema debe ejecutar manos de blackjack contra la banca con validación de la apuesta y cálculo del premio.</td>
<td colspan="2">Must</td>
<td>Se identificó la necesidad de un juego de cartas con reglas definidas para la banca, que aplica las reglas RN-14 a RN-16 y completa los tres juegos del OBJ-03.</td>
</tr>
<tr>
<td>RF-11</td>
<td>El sistema debe actualizar el saldo al cierre de cada operación y mostrar el historial de movimientos.</td>
<td colspan="2">Must</td>
<td>Se constató que no existe un historial por jugador que respalde los reclamos, por lo que la actualización del saldo, regida por la regla RN-16, atiende el OBJ-02 y el OBJ-03.</td>
</tr>
<tr>
<td>RF-12</td>
<td><mark><u>El sistema debe permitir al administrador consultar, suspender y reactivar cuentas de jugadores.</u></mark></td>
<td colspan="2">Must</td>
<td>Se identificó que los administradores carecen de medios para controlar las cuentas de los jugadores, por lo que este requisito aplica la regla RN-19 del OBJ-05.</td>
</tr>
<tr>
<td>RF-13</td>
<td><mark><u>El sistema debe permitir al administrador configurar los rangos de apuesta y la tabla de pagos de cada juego.</u></mark></td>
<td colspan="2">Must</td>
<td><mark><u>Se observó que los cambios en las ganancias requieren reglas definidas y transparentes, de modo que la configuración de juegos, regida por la regla RN-18, atiende el OBJ-05.</u></mark></td>
</tr>
<tr>
<td>RF-14</td>
<td><mark><u>El sistema debe registrar en auditoría cada operación crítica sin permitir su modificación.</u></mark></td>
<td colspan="2">Must</td>
<td>Se constató que el proceso actual no deja evidencia de las operaciones, por lo que la auditoría inalterable, regida por la regla RN-20, garantiza el no repudio dentro del OBJ-05.</td>
</tr>
<tr>
<td>RF-15</td>
<td>El sistema debe mostrar al administrador y al auditor estadísticas de usuarios, partidas y fichas por juego.</td>
<td colspan="2">Should</td>
<td>Se identificó que el proceso actual no genera información para la toma de decisiones, por lo que las estadísticas del proceso PR-05 atienden el OBJ-05.</td>
</tr>
<tr>
<td>RF-16</td>
<td>El sistema debe permitir al jugador actualizar su correo y su contraseña.</td>
<td colspan="2">Could</td>
<td>Se identificó que el jugador necesita mantener actualizados sus datos de acceso sin depender del administrador.</td>
</tr>
<tr>
<td>RF-17</td>
<td>El sistema debe permitir al auditor de cumplimiento consultar y exportar la auditoría y revisar los casos de juego responsable, sin capacidad de modificación.</td>
<td colspan="2">Should</td>
<td>Se observó la necesidad de separar la operación del administrador de la revisión del auditor, por lo que este requisito aplica la regla RN-21 del OBJ-05.</td>
</tr>
</tbody>
</table>

## 6.1 Ficha individual de requisito (obligatoria para cada RF y RNF)

Cada ficha especifica un requisito con su condición, su comportamiento ante fallas, sus criterios de aceptación en formato Dado, Cuando, Entonces y su trazabilidad hacia procesos, casos de uso, pantallas del prototipo (PRT) y casos de prueba (CP). Todos los requisitos se encuentran en estado Propuesto hasta su validación con el cliente académico.

### RF-01: Registrar jugador

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RF-01, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe permitir que un visitante cree una cuenta de jugador con nombre completo, cédula, fecha de nacimiento, correo, contraseña y aceptación del tratamiento de datos.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-01 y PR-01. Sustituye la transcripción manual de datos en recepción y crea la base de la trazabilidad por jugador.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RF-02, RF-03, RN-01 a RN-03.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Actor: visitante sin sesión.</p>
<p>Entradas: datos del formulario.</p>
<p>Comportamiento: valida campos obligatorios y formatos, y envía los datos a la verificación (RF-02). Salida: cuenta en estado pendiente.</p>
<p>Falla: los campos vacíos o con formato inválido se marcan y el formulario no se envía.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dado un visitante con datos completos y válidos, cuando envía el formulario, entonces la cuenta queda pendiente de verificación.</p>
<p>Dado un formulario sin aceptación del tratamiento de datos, cuando se envía, entonces el sistema impide el registro e indica el campo faltante.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-01. Resultado esperado: cuenta pendiente y mensaje de error en el caso de excepción. Evidencia: capturas y registro de auditoría.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 1 (19/11/2026), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>PR-01, RN-01, CU Registrarse, PRT J02, CP-01. Responsable: Marcos Escobar.</p></td>
</tr>
</tbody>
</table>

### RF-02: Verificar identidad y mayoría de edad

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RF-02, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p><mark><u>El sistema debe validar el dígito verificador de la cédula, confirmarla con el servicio de verificación de identidad, comprobar que el aspirante tenga 18 años o más y que la cédula y el correo no estén registrados.</u></mark></p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-01 y PR-01. Resuelve la verificación manual de edad, que no deja constancia.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RF-01, RN-01 a RN-03, servicio de verificación de identidad.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Actor: sistema, con el servicio externo.</p>
<p>Entradas: cédula, fecha de nacimiento y correo.</p>
<p>Comportamiento: aplica las validaciones en orden y consulta el servicio. Salida: verificación aprobada o rechazo con motivo.</p>
<p>Falla: si el servicio no responde en 10 segundos, el registro queda pendiente y se reintenta; la cuenta no se activa sin verificación.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dado un aspirante de 20 años con cédula válida y no registrada, cuando se procesa el registro, entonces la verificación se aprueba.</p>
<p>Dado un aspirante de 17 años, cuando se procesa el registro, entonces se rechaza con el motivo y el intento queda en auditoría.</p>
<p>Dada una cédula ya registrada, cuando se procesa, entonces se rechaza por cuenta duplicada.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-02. Casos: menor de edad, cédula inválida, cédula duplicada y servicio sin respuesta.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 1 (19/11/2026), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>PR-01, RN-01 a RN-03, CU Verificar identidad y mayoría de edad, PRT J02b, CP-02. Responsable: Marcos Escobar.</p></td>
</tr>
</tbody>
</table>

### RF-03: Activar la cuenta por correo

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RF-03, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe enviar un código de 6 dígitos al correo registrado y activar la cuenta solo cuando el jugador ingresa el código correcto dentro de 15 minutos.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-01 y PR-01. Confirma que el correo pertenece al jugador y evita cuentas falsas.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RF-02, RN-04, RN-05, servicio de correo.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Actores: jugador y servicio de correo.</p>
<p>Entrada: código.</p>
<p>Comportamiento: compara el código y su vigencia. Salida: cuenta activa y 150 fichas promocionales acreditadas.</p>
<p>Falla: código incorrecto o vencido; tras 5 intentos fallidos se exige un código nuevo.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dado un código vigente y correcto, cuando el jugador lo ingresa, entonces la cuenta se activa con 150 fichas promocionales.</p>
<p>Dado un código vencido, cuando el jugador lo ingresa, entonces el sistema lo rechaza y ofrece enviar uno nuevo.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-03. Evidencia: estado de la cuenta y saldo promocional antes y después de la activación.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 1 (19/11/2026), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>PR-01, RN-04, RN-05, CU Activar cuenta con código, PRT J02b, CP-03. Responsable: Marcos Escobar.</p></td>
</tr>
</tbody>
</table>

### RF-04: Autenticar usuarios

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RF-04, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe autenticar a jugadores, administradores y auditores con correo y contraseña, bloquear la cuenta durante 15 minutos después de 3 intentos fallidos y cerrar la sesión tras 30 minutos de inactividad.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-01 y política mínima de seguridad. Protege las cuentas frente al robo de credenciales.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RF-03, RNF-02.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Actores: jugador, administrador o auditor.</p>
<p>Entradas: correo, contraseña y segundo factor en el caso del administrador y del auditor.</p>
<p>Comportamiento: valida las credenciales y el estado de la cuenta. Salida: sesión con su rol.</p>
<p>Falla: credenciales incorrectas o cuenta inactiva, suspendida o bloqueada.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dado un jugador activo con credenciales correctas, cuando inicia sesión, entonces accede al lobby.</p>
<p>Dado un tercer intento fallido, cuando se envía, entonces la cuenta se bloquea 15 minutos y el evento queda en auditoría.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-04. Evidencia: registro de los intentos en auditoría.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 1 (19/11/2026), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>PR-01, CU Iniciar sesión, PRT J01, CP-04. Responsable: Marcos Escobar.</p></td>
</tr>
</tbody>
</table>

### RF-05: Comprar fichas

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RF-05, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe permitir que el jugador compre paquetes de 500, 1.000, 2.500 o 5.000 fichas con dinero simulado, a razón de USD 0,10 por ficha, y registrar cada compra.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-02 y PR-02. Elimina la compra en un único punto de caja y la anotación manual.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RN-07 a RN-09, RF-07, RF-14.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Actor: jugador con cuenta activa.</p>
<p>Entrada: paquete seleccionado.</p>
<p>Comportamiento: valida el límite diario de compras, acredita fichas regulares y registra la transacción. Salida: saldo actualizado y comprobante.</p>
<p>Falla: límite alcanzado o cuenta en pausa.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dado un jugador con 12.500 fichas y 1 de 3 compras usadas, cuando compra 2.500 fichas, entonces su saldo es 15.000 y la transacción muestra USD 250,00 simulados.</p>
<p>Dado un jugador con 3 de 3 compras usadas, cuando intenta comprar, entonces la operación se bloquea hasta las 00:00.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-05. Incluye la conciliación del saldo contra el historial de transacciones.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 1 (19/11/2026), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>PR-02, RN-07 a RN-09, CU Comprar fichas, PRT J04, CP-05. Responsable: Marcos Escobar.</p></td>
</tr>
</tbody>
</table>

### RF-06: Canjear fichas

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RF-06, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe permitir que el jugador canjee fichas regulares por dinero simulado al mismo valor de compra, con un mínimo de 100 fichas.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-02 y PR-04. Sustituye el conteo manual de fichas en caja y la verificación manual de fichas promocionales.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Should. Dependencias: RN-06, RN-07, RN-17, RF-14.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Actor: jugador.</p>
<p>Entrada: cantidad de fichas.</p>
<p>Comportamiento: verifica el saldo regular, el mínimo y la ausencia de partidas en curso. Salida: fichas descontadas, dinero simulado acreditado y comprobante.</p>
<p>Falla: saldo regular insuficiente, cantidad menor al mínimo o partida en curso.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dado un jugador con 14.800 fichas regulares, cuando canjea 5.000, entonces su saldo regular queda en 9.800 y recibe USD 500,00 simulados.</p>
<p>Dado un intento de canjear fichas promocionales, cuando se envía, entonces el sistema rechaza el canje.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-06. Evidencia: comprobante de canje y evento de auditoría.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 4 (08/01/2027), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>PR-04, RN-17, CU Canjear fichas, PRT J04b, CP-06. Responsable: Marcos Escobar.</p></td>
</tr>
</tbody>
</table>

### RF-07: Aplicar límites de juego responsable

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RF-07, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe permitir que el jugador configure sus límites diarios de apuestas y de compras, su tiempo máximo de sesión y una pausa voluntaria; <mark><u>además, debe alertar al 80 % de cada límite y bloquear la operación al 100 %.</u></mark></p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-04. <mark><u>Además de alertar al jugador, define la acción del sistema al alcanzar cada límite.</u></mark></p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RN-09 a RN-13, RF-05, RF-08 a RF-10.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Actor: jugador; el orquestador aplica los límites.</p>
<p>Entradas: valores dentro de los rangos de RN-09 y RN-10.</p>
<p>Comportamiento: guarda los límites (reducción inmediata y aumento a las 24 horas) y los evalúa antes de cada compra o apuesta. Salida: alerta, bloqueo hasta las 00:00 o cierre de la sesión de juego.</p>
<p>Falla: los valores fuera de rango se rechazan.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dado un límite de 2.000 fichas con 1.600 apostadas, cuando el jugador apuesta, entonces recibe una alerta del 80 %.</p>
<p>Dado el límite alcanzado, cuando intenta apostar, entonces la apuesta se bloquea hasta las 00:00 y el evento queda en auditoría.</p>
<p>Dado un aumento del límite, cuando se guarda, entonces se aplica 24 horas después.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-07. Evidencia: alerta, mensaje de bloqueo y eventos de auditoría.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 4 (08/01/2027), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>RN-09 a RN-13, CU Configurar límites, CU Validar límites, PRT J05, PRT J09, CP-07. Responsable: Mateo Sosa.</p></td>
</tr>
</tbody>
</table>

### RF-08: Jugar tragamonedas

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RF-08, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe ejecutar partidas de tragamonedas de tres rodillos, validar la apuesta (de 10 a 500 fichas) y calcular el premio con la tabla de pagos.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-03 y PR-03. Reemplaza la validación visual y el cálculo manual de premios.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RN-14 a RN-16, RF-07, RF-11.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Actor: jugador.</p>
<p>Entrada: monto de la apuesta.</p>
<p>Comportamiento: el orquestador valida la apuesta; el servidor genera los símbolos y calcula el premio. Salida: símbolos, premio y saldo actualizado.</p>
<p>Falla: apuesta fuera de rango, saldo insuficiente o límite alcanzado.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dada una apuesta de 50 fichas, cuando salen tres 7, entonces se acreditan 2.500 fichas y el saldo aumenta en 2.450.</p>
<p>Dada una apuesta de 600 fichas, cuando se envía, entonces se rechaza por superar el máximo.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-08. Incluye una prueba de frecuencia de los símbolos generados.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 2 (04/12/2026), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>PR-03, RN-14 a RN-16, CU Jugar tragamonedas, PRT J06, CP-08. Responsable: Mateo Sosa.</p></td>
</tr>
</tbody>
</table>

### RF-09: Jugar ruleta

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RF-09, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe ejecutar partidas de ruleta europea (números del 0 al 36), aceptar apuestas a pleno, docena, columna, color, paridad y mitad, con un total de 20 a 1.000 fichas, y pagar según la tabla de pagos.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-03 y PR-03. Automatiza la liquidación de apuestas múltiples, propensa a errores en el proceso manual.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RN-14 a RN-16, RF-11.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Actor: jugador.</p>
<p>Entradas: apuestas colocadas.</p>
<p>Comportamiento: valida las apuestas, genera el número en el servidor y liquida cada apuesta. Salida: número ganador, premio por apuesta y saldo.</p>
<p>Falla: apuesta fuera de rango o saldo insuficiente.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dadas apuestas de 25 fichas al 17 y de 50 al rojo, cuando sale el 17 rojo, entonces se acreditan 1.000 fichas y el saldo aumenta en 925.</p>
<p>Dado el resultado 0, cuando se liquida, entonces las apuestas externas se pierden.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-09. Evidencia: detalle de la liquidación por apuesta.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 3 (18/12/2026), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>PR-03, RN-14 a RN-16, CU Jugar ruleta, PRT J07, CP-09. Responsable: Mateo Sosa.</p></td>
</tr>
</tbody>
</table>

### RF-10: Jugar blackjack

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RF-10, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe ejecutar manos de blackjack contra la banca, con apuestas de 25 a 800 fichas y las acciones pedir carta y plantarse; la banca pide carta hasta 16 y se planta con 17.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-03 y PR-03. Define la modalidad del juego de cartas.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RN-14 a RN-16, RF-11.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Actor: jugador.</p>
<p>Entradas: apuesta y acciones.</p>
<p>Comportamiento: reparte con una baraja mezclada en el servidor, aplica las reglas de la banca y liquida la mano. Salida: resultado, premio y saldo.</p>
<p>Falla: apuesta inválida; si la sesión se interrumpe, la mano se anula y se devuelve la apuesta.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dada una apuesta de 100 fichas, cuando el jugador obtiene blackjack natural, entonces se acreditan 250 fichas.</p>
<p>Dado un empate, cuando se liquida, entonces se devuelve la apuesta.</p>
<p>Dado un puntaje mayor que 21, cuando se liquida, entonces se pierde la apuesta.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-10. Evidencia: secuencia de cartas y liquidación de la mano.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 3 (18/12/2026), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>PR-03, RN-14 a RN-16, CU Jugar blackjack, PRT J08, CP-10. Responsable: Marcos Escobar.</p></td>
</tr>
</tbody>
</table>

### RF-11: Actualizar el saldo y el historial

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RF-11, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe actualizar el saldo al cierre de cada partida, compra o canje en una única transacción y mostrar el historial de movimientos con fecha, tipo, monto y saldo resultante.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-02, OBJ-03 y PR-03. Resuelve la falta de historial por jugador y permite atender reclamos con evidencia.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RN-16, RF-05, RF-06, RF-08 a RF-10, RNF-03.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Actor: sistema; el jugador consulta el historial.</p>
<p>Entrada: resultado de la operación.</p>
<p>Comportamiento: descuenta y acredita de forma atómica y registra el movimiento. Salida: saldo actualizado.</p>
<p>Falla: si una parte de la transacción falla, se revierte completa.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dadas dos apuestas simultáneas que superan el saldo, cuando se procesan, entonces solo una se acepta y el saldo nunca queda negativo.</p>
<p>Dada cualquier secuencia de operaciones, cuando se consulta el historial, entonces el saldo coincide con la suma de los movimientos.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba de concurrencia y conciliación CP-11.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 2 (04/12/2026), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>PR-03, RN-16, CU Actualizar saldo, CU Consultar saldo y movimientos, PRT J06, CP-11. Responsable: Marcos Escobar.</p></td>
</tr>
</tbody>
</table>

### RF-12: Gestionar usuarios

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RF-12, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe permitir al administrador buscar jugadores, consultar sus datos con la cédula enmascarada y suspender o reactivar cuentas con un motivo.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-05 y PR-05. Responde a la observación docente sobre la administración de usuarios.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RN-19, RF-14.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Actor: administrador.</p>
<p>Entradas: criterio de búsqueda, acción y motivo. Salida: estado de la cuenta actualizado.</p>
<p>Falla: un jugador suspendido con sesión activa es desconectado; el panel no ofrece la modificación de saldos.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dado un jugador activo, cuando el administrador lo suspende con un motivo, entonces el jugador no puede iniciar sesión y la acción queda en auditoría.</p>
<p>Dado el panel de usuarios, cuando se revisan las acciones disponibles, entonces no existe una opción para modificar saldos.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-12. Evidencia: estado de la cuenta y evento de auditoría.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 4 (08/01/2027), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>PR-05, RN-19, CU Gestionar usuarios, PRT A02, CP-12. Responsable: Marcos Escobar.</p></td>
</tr>
</tbody>
</table>

### RF-13: Configurar juegos

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RF-13, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe permitir al administrador habilitar o deshabilitar cada juego y modificar sus rangos de apuesta y su tabla de pagos, con aplicación solo a partidas nuevas.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-05 y PR-05. Responde a la observación docente de evitar cambios de ganancias sin reglas definidas y transparentes.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RN-18, RF-14.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Actor: administrador.</p>
<p>Entradas: valores de configuración.</p>
<p>Comportamiento: valida los rangos (mínimo menor que máximo y multiplicadores positivos), publica el cambio al jugador y registra el valor anterior y el nuevo.</p>
<p>Falla: los valores inválidos se rechazan.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dado un cambio de la apuesta máxima de la ruleta, cuando se guarda, entonces se aplica a partidas nuevas y queda en auditoría con ambos valores.</p>
<p>Dado un mínimo mayor que el máximo, cuando se guarda, entonces se rechaza.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-13. Evidencia: configuración publicada y evento de auditoría.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 4 (08/01/2027), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>PR-05, RN-18, CU Configurar juegos y tabla de pagos, PRT A03, CP-13. Responsable: Marcos Escobar.</p></td>
</tr>
</tbody>
</table>

### RF-14: Registrar la auditoría

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RF-14, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p><mark><u>El sistema debe registrar cada inicio de sesión exitoso o fallido, compra, canje, apuesta, resultado de partida, movimiento de saldo, alerta o bloqueo por límite, suspensión de cuenta y cambio de configuración, con fecha, hora, usuario, dirección IP, tipo de evento y detalle.</u></mark></p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-05 y observación docente sobre la información de auditoría. Garantiza el no repudio de las operaciones.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RN-20, RNF-05.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Actor: sistema; el auditor de cumplimiento consulta en solo lectura.</p>
<p>Comportamiento: inserta el evento en el mismo momento de la operación.</p>
<p>Falla: si el registro del evento falla, la operación se revierte.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dada una compra de fichas, cuando finaliza, entonces existe un evento con usuario, fecha, hora, IP y monto.</p>
<p>Dado un intento de editar o eliminar un evento, cuando lo realiza cualquier rol, entonces el sistema lo impide.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-14. Evidencia: consulta de la auditoría e intento de modificación rechazado.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 1 (19/11/2026), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>RN-20, CU Consultar auditoría, PRT A04, CP-14. Responsable: Mateo Sosa.</p></td>
</tr>
</tbody>
</table>

### RF-15: Consultar estadísticas

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RF-15, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe mostrar al administrador y al auditor de cumplimiento el número de usuarios registrados, las partidas por juego y por día, y las fichas compradas, apostadas y pagadas, con filtros de hoy, 7 días y 30 días.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-05 y PR-05. Entrega a los administradores información para decidir, que el proceso actual no genera.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Should. Dependencias: RF-14.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Actores: administrador y auditor de cumplimiento.</p>
<p>Entrada: período. Salida: indicadores y gráficos.</p>
<p>Falla: si no hay datos en el período, se muestra un mensaje.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dadas 10 partidas de prueba en el día, cuando se consulta el filtro Hoy, entonces el total coincide con los registros.</p>
<p>Dado un período sin actividad, cuando se consulta, entonces se muestra el mensaje "Sin datos".</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-15. Evidencia: comparación de los totales con la base de datos.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 4 (08/01/2027), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>PR-05, CU Consultar estadísticas, PRT A01, CP-15. Responsable: Mateo Sosa.</p></td>
</tr>
</tbody>
</table>

### RF-16: Actualizar datos de la cuenta

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RF-16, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe permitir que el jugador cambie su correo y su contraseña, con confirmación por código en el caso del correo.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>Mantenimiento de los datos de acceso de la cuenta por parte del jugador.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Could. Dependencias: RF-03, RF-04.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Actor: jugador.</p>
<p>Entradas: nuevo correo, o contraseña actual y nueva.</p>
<p>Falla: correo ya registrado o contraseña que no cumple la política.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dado un correo nuevo y válido, cuando el jugador confirma el código, entonces el correo se actualiza.</p>
<p>Dada una contraseña de menos de 10 caracteres, cuando se guarda, entonces se rechaza.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-16.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 4 (08/01/2027), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>CP-16 (sin caso de uso asociado por ser un requisito Could). Responsable: Marcos Escobar.</p></td>
</tr>
</tbody>
</table>

### RF-17: Auditar operaciones y juego responsable

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RF-17, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe permitir al auditor de cumplimiento filtrar la auditoría por usuario, evento y fecha, exportar reportes y revisar las alertas, bloqueos y pausas de juego responsable, sin capacidad de modificar ningún dato.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-05 y PR-05. Separa la operación (administrador) de la revisión (auditor) y permite atender reclamos con evidencia.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Should. Dependencias: RF-14, RN-20, RN-21.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Actor: auditor de cumplimiento.</p>
<p>Entradas: filtros y formato del reporte.</p>
<p>Comportamiento: consulta los eventos en solo lectura y genera el reporte. Salida: listado filtrado y archivo exportado.</p>
<p>Falla: un intento de modificación se rechaza y queda registrado.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dado un auditor autenticado, cuando filtra los eventos de un jugador y exporta el reporte, entonces el archivo contiene todos los eventos del filtro.</p>
<p>Dado un auditor que intenta suspender una cuenta o editar un evento, cuando envía la acción, entonces el sistema la rechaza y la registra.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-17. Evidencia: reporte exportado e intento rechazado en la auditoría.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 4 (08/01/2027), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>PR-05, RN-21, CU Consultar auditoría, CU Revisar casos de juego responsable, PRT A04, CP-17. Responsable: Mateo Sosa.</p></td>
</tr>
</tbody>
</table>

## 7. Requisitos no funcionales y condiciones de calidad

Los requisitos no funcionales fijan una magnitud y un escenario de medición, mientras que las exigencias de seguridad retoman la política mínima de seguridad y las de privacidad responden a la LOPDP.

| **ID / categoría** | **Exigencia cuantificada** | **Escenario de evaluación** |
|----|----|----|
| RNF-01: Rendimiento | Resultado de la partida y saldo actualizado en 2 s o menos en el 95 % de las solicitudes; carga inicial en 3 s o menos. | Con 50 usuarios simultáneos simulados, despliegue local y Google Chrome. |
| RNF-02: Seguridad (autenticación) | Contraseñas de 10 o más caracteres con letras y números, almacenadas con hash y sal (bcrypt); bloqueo de 15 min tras 3 intentos; expiración a los 30 min de inactividad; segundo factor para el administrador y el auditor. | Ataque de fuerza bruta simulado y revisión de la base de datos: 0 contraseñas en texto plano. |
| RNF-03: Seguridad (integridad) | Resultados, premios y saldos se calculan solo en el servidor: 0 peticiones manipuladas aceptadas y 0 saldos negativos. | Peticiones alteradas (monto, resultado o identificador de otro usuario) y 100 apuestas concurrentes. |
| RNF-04: Privacidad | Cédula y fecha de nacimiento cifradas en reposo; cédula enmascarada (últimos 4 dígitos) en el panel; consentimiento explícito en el registro; tráfico por HTTPS. | Inspección de la base de datos y del panel, y captura del tráfico de red. |
| RNF-05: Auditabilidad | 100 % de las operaciones críticas registradas y 0 registros modificables o eliminables. | Ejecución de las operaciones de CP-14 e intento de edición desde cada rol y desde la base de datos con el usuario de la aplicación. |
| RNF-06: Usabilidad | Al menos el 80 % de los usuarios de prueba completa el registro, una compra y la primera partida en 5 min o menos, sin ayuda. | 5 estudiantes mayores de edad sin experiencia previa con la aplicación, en las iteraciones 3 y 4. |
| RNF-07: Compatibilidad | Interfaz funcional y sin elementos superpuestos entre 360 px y 1920 px de ancho. | Google Chrome (última versión estable) en escritorio y en vista móvil. |
| RNF-08: Mantenibilidad | Cobertura de pruebas unitarias de al menos 80 % en billetera, juegos y auditoría; un juego nuevo se integra sin modificar los demás módulos. | Reporte de cobertura en cada integración continua y revisión del cambio al agregar un juego de prueba. |

### RNF-01: Rendimiento

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RNF-01, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe mostrar el resultado de la partida y el saldo actualizado en 2 segundos o menos en el 95 % de las solicitudes, y cargar la página inicial en 3 segundos o menos.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-03. Experiencia del jugador durante la partida.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RF-08 a RF-11.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Escenario: 50 usuarios simultáneos generados con una herramienta de carga, despliegue local y Google Chrome.</p>
<p>Umbral: percentil 95 menor o igual a 2 s.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dada una carga de 50 usuarios simultáneos, cuando cada uno juega 20 partidas, entonces el percentil 95 del tiempo de respuesta es de 2 s o menos.</p>
<p>Dado un tiempo mayor, cuando se analiza el reporte, entonces se registra un defecto.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba de carga CP-R01. Evidencia: reporte de la herramienta de carga.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 2 (04/12/2026), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>RF-08 a RF-11, CP-R01. Responsable: Mateo Sosa.</p></td>
</tr>
</tbody>
</table>

### RNF-02: Seguridad (autenticación)

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RNF-02, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe almacenar las contraseñas con hash y sal (bcrypt), exigir 10 o más caracteres con letras y números, bloquear la cuenta 15 minutos tras 3 intentos fallidos, cerrar la sesión a los 30 minutos de inactividad y exigir un segundo factor al administrador y al auditor.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>Política mínima de seguridad. Vulnerabilidad de contraseñas débiles y sesiones sin expiración.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RF-04.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Escenario: ataque de fuerza bruta simulado sobre una cuenta de prueba y revisión directa de la base de datos.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dados 3 intentos fallidos, cuando se envía el cuarto, entonces la cuenta está bloqueada.</p>
<p>Dada la tabla de usuarios, cuando se inspecciona, entonces no existen contraseñas en texto plano.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba e inspección CP-R02.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 1 (19/11/2026), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>RF-04, CP-R02. Responsable: Marcos Escobar.</p></td>
</tr>
</tbody>
</table>

### RNF-03: Seguridad (integridad)

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RNF-03, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe calcular resultados, premios y saldos solo en el servidor y validar en cada petición el rol y la pertenencia del recurso, sin aceptar peticiones manipuladas ni permitir saldos negativos.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>Política mínima de seguridad. Vulnerabilidades de lógica en el cliente, control de acceso roto y condición de carrera.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RF-08 a RF-11.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Escenario: peticiones alteradas en monto, resultado o identificador de otro usuario, y 100 apuestas concurrentes sobre la misma cuenta.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dada una petición con un premio alterado, cuando llega al servidor, entonces se rechaza.</p>
<p>Dadas 100 apuestas concurrentes, cuando se procesan, entonces el saldo final coincide con el historial y nunca es negativo.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-R03.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 2 (04/12/2026), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>RF-08 a RF-11, CP-R03. Responsable: Marcos Escobar.</p></td>
</tr>
</tbody>
</table>

### RNF-04: Privacidad

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RNF-04, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe cifrar en reposo la cédula y la fecha de nacimiento, mostrar la cédula enmascarada en el panel, solicitar consentimiento explícito en el registro y cifrar el tráfico con HTTPS.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>RES-04, LOPDP y observación docente sobre el manejo de datos personales sensibles.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RF-01, RF-12.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Escenario: inspección de la base de datos, revisión del panel de usuarios y captura del tráfico de red.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dada la tabla de jugadores, cuando se inspecciona, entonces la cédula no aparece en texto plano.</p>
<p>Dado el panel de usuarios, cuando se consulta, entonces solo se muestran los últimos 4 dígitos.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Inspección CP-R04.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 1 (19/11/2026), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>RES-04, RF-01, RF-12, CP-R04. Responsable: Mateo Sosa.</p></td>
</tr>
</tbody>
</table>

### RNF-05: Auditabilidad

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RNF-05, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe registrar el 100 % de las operaciones críticas e impedir que cualquier rol, incluido el administrador, edite o elimine los registros.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-05 y RN-20. No repudio.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Must. Dependencias: RF-14.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Escenario: ejecución de las operaciones de CP-14 e intento de edición desde cada rol y desde la base de datos con el usuario de la aplicación.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dadas 20 operaciones críticas, cuando se consulta la auditoría, entonces existen 20 eventos.</p>
<p>Dado un intento de modificación, cuando se ejecuta, entonces se rechaza.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba CP-R05.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 1 (19/11/2026), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>RF-14, CP-R05. Responsable: Mateo Sosa.</p></td>
</tr>
</tbody>
</table>

### RNF-06: Usabilidad

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RNF-06, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe permitir que al menos el 80 % de los usuarios de prueba complete el registro, una compra y la primera partida en 5 minutos o menos, sin ayuda.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>OBJ-01 a OBJ-03. Valor percibido por el jugador.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Should. Dependencias: RF-01 a RF-05, RF-08.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Escenario: 5 estudiantes mayores de edad, sin experiencia previa con la aplicación, en las iteraciones 3 y 4.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dados 5 usuarios de prueba, cuando realizan la tarea, entonces al menos 4 la completan en 5 minutos o menos.</p>
<p>Dado un resultado menor, cuando se analiza, entonces se registran mejoras de interfaz para la siguiente iteración.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Prueba de usabilidad CP-R06. Evidencia: tiempos y observaciones.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 3 (18/12/2026), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>RF-01 a RF-08, CP-R06. Responsable: Mateo Sosa.</p></td>
</tr>
</tbody>
</table>

### RNF-07: Compatibilidad

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RNF-07, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe funcionar sin elementos superpuestos en Google Chrome entre 360 px y 1920 px de ancho.</p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>RES-05. Acceso del jugador desde escritorio y móvil.</p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Should. Dependencias: todas las pantallas.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Escenario: Google Chrome (última versión estable) en escritorio y en la vista móvil de sus herramientas de desarrollo.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dada cada pantalla del prototipo, cuando se revisa en 360, 1366 y 1920 px, entonces no existen elementos superpuestos.</p>
<p>Dado un defecto visual, cuando se detecta, entonces se registra para su corrección.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Inspección CP-R07.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 4 (08/01/2027), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>PRT J01 a A04, CP-R07. Responsable: Marcos Escobar.</p></td>
</tr>
</tbody>
</table>

### RNF-08: Mantenibilidad

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Atributo</strong></p></th>
<th><p><strong>Contenido</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>ID / versión / estado</p></td>
<td><p>RNF-08, versión 1.0, estado Propuesto</p></td>
</tr>
<tr>
<td><p>Enunciado preciso</p></td>
<td><p>El sistema debe mantener una cobertura de pruebas unitarias de al menos 80 % en billetera, juegos y auditoría, y <mark><u>permitir integrar un juego nuevo sin modificar los demás módulos.</u></mark></p></td>
</tr>
<tr>
<td><p>Origen y justificación</p></td>
<td><p>Arquitectura con orquestador y <mark><u>observación docente sobre el enfoque de mantenimiento (correcciones, actualizaciones y mejoras).</u></mark></p></td>
</tr>
<tr>
<td><p>Prioridad y dependencias</p></td>
<td><p>Should. Dependencias: RF-08 a RF-14.</p></td>
</tr>
<tr>
<td><p>Contexto, entradas y salidas</p></td>
<td><p>Escenario: reporte de cobertura en cada integración continua y revisión del cambio al agregar un juego de prueba.</p></td>
</tr>
<tr>
<td><p>Criterios de aceptación</p></td>
<td><p>Dada una integración, cuando la cobertura de un módulo crítico baja del 80 %, entonces el cambio no se integra.</p>
<p>Dado un juego de prueba nuevo, cuando se integra, entonces ningún otro módulo cambia.</p></td>
</tr>
<tr>
<td><p>Verificación y evidencia</p></td>
<td><p>Análisis CP-R08. Evidencia: reporte de cobertura.</p></td>
</tr>
<tr>
<td><p>Validación con interesado</p></td>
<td><p>Mgtr. Mayra Álvarez (cliente académico), al cierre de la iteración 2 (04/12/2026), mediante demostración y revisión del repositorio. Pendiente de confirmación.</p></td>
</tr>
<tr>
<td><p>Trazabilidad y responsable</p></td>
<td><p>RF-08 a RF-14, CP-R08. Responsable: Mateo Sosa.</p></td>
</tr>
</tbody>
</table>

## 7.1 Verificación y validación de requisitos (actividades distintas)

La verificación revisa la calidad de la especificación y la validación confirma con el cliente académico que lo especificado responde a la necesidad, y ambas actividades se registran en el repositorio del proyecto.

| **Actividad** | **Qué comprobar y cómo registrar** | **Evidencia / estado** |
|----|----|----|
| Verificación de requisitos | Revisión cruzada entre integrantes con una lista de control: necesario, claro, singular, factible, consistente, trazable y comprobable. Cada hallazgo se registra como incidencia en GitHub con la etiqueta "requisito". | Revisión de RF-01 a RF-17 y RNF-01 a RNF-08 a cargo de Marcos Escobar y Mateo Sosa, programada al publicar la versión 1.1. Estado: por registrar. |
| Validación con interesado | Presentación de escenarios, reglas de negocio y criterios de aceptación a la Mgtr. Álvarez, como cliente académico, en la revisión de cada iteración. La decisión se registra en un acta breve en el repositorio. | Mgtr. Mayra Álvarez, al cierre de cada iteración. Estado: pendiente (requisitos en estado Propuesto). |
| Pendientes de validación | No existe una organización real que valide el valor de la ficha, la tabla de pagos ni los límites por defecto (LIM-01). Estas decisiones quedan condicionadas a la aprobación del cliente académico. | Responsable: Marcos Escobar. Fecha prevista: 19/11/2026. Riesgo asociado: RSK-06. |

## 8. Solución conceptual, interfaces y dependencias

La solución se organiza en módulos independientes coordinados por un orquestador de juegos. La tabla siguiente describe sus responsabilidades y dependencias sin fijar tecnologías concretas, y <span class="mark"><u>las pantallas del prototipo (Figura 8) permiten recorrer el proceso completo de cada actor.</u></span>

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Elemento</strong></p></th>
<th><p><strong>Definición / evidencia</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>Componentes principales</p></td>
<td><p>Aplicación SPA: presenta la interfaz y envía solicitudes, sin lógica de negocio.</p>
<p>Usuarios y billetera: registro, verificación, autenticación, roles, saldo, compras y canjes.</p>
<p>Orquestador de juegos: punto de entrada a los juegos; valida sesión, saldo y límites antes de cada apuesta.</p>
<p>Tragamonedas, ruleta y blackjack: reglas, generación aleatoria y cálculo del premio.</p>
<p>Auditoría: registro de solo inserción.</p>
<p>Estadísticas: consolida partidas y transacciones para el administrador y el auditor.</p>
<p>Comunicación conceptual: la SPA llama a usuarios y al orquestador; el orquestador llama al juego y a la billetera; cada módulo envía sus eventos a auditoría.</p></td>
</tr>
<tr>
<td><p>Prototipo / flujos</p></td>
<td><p>Prototipo en Figma: https://www.figma.com/design/bW1Zl1KDjMtWXllpRFWHOI/FIGMA_CasaApuestas.fig?node-id=1-2&amp;t=aMKm6OiHU1FwR2Y5-1</p>
<p>Versión 2 de las pantallas (12/11/2026), exportadas en la carpeta Anexos/Prototipo_v2.</p>
<p>Flujo del jugador: el recorrido parte de J01 y continúa por J02, J02b, J03 y J04; luego pasa a J06, J07 o J08, según el juego elegido, y concluye en J09, J05 y J04b.</p>
<p>Flujo del administrador: J01, A01, A02 y A03, en ese orden. Flujo del auditor de cumplimiento: J01, A04 y A01, en ese orden.</p></td>
</tr>
<tr>
<td><p>Dependencias e integraciones</p></td>
<td><p>Servicio de verificación de identidad (simulado): recibe cédula y fecha de nacimiento y responde si coinciden. Contingencia: reintento y registro pendiente.</p>
<p>Servicio de correo: recibe el correo y el código de activación. Contingencia: reenvío del código y cola de reintentos.</p>
<p>GitHub con integración continua: aloja el código y ejecuta las pruebas. Contingencia: copias locales del repositorio.</p></td>
</tr>
<tr>
<td><p>Decisiones pendientes</p></td>
<td><p>Tecnologías de cada módulo: equipo, al cierre de las soluciones spike (19/11/2026).</p>
<p>Proveedor del servicio de correo de pruebas: Marcos Escobar, 19/11/2026.</p>
<p>Aprobación del valor de la ficha y de la tabla de pagos: cliente académico, 19/11/2026.</p></td>
</tr>
</tbody>
</table>

La tabla siguiente relaciona cada pantalla del prototipo con el actor, el paso del flujo y los requisitos que evidencia. <span class="mark"><u>El saldo actualizado después de cada partida se observa en J06, J07 y J08, y la aplicación de los límites en J05 y J09.</u></span>

| **Pantalla** | **Actor y paso del flujo** | **Requisitos** |
|----|----|----|
| J01: Inicio de sesión | Jugador, administrador y auditor: acceso con bloqueo por intentos | RF-04 |
| J02: Registro | Jugador: datos, cédula, fecha de nacimiento y consentimiento | RF-01, RF-02 |
| J02b: Verificación de cuenta | Jugador: estado de la verificación y código de activación | RF-02, RF-03 |
| J03: Lobby | Jugador: saldo, juegos y consumo de límites | RF-07, RF-11 |
| J04: Compra de fichas en la billetera | Jugador: paquetes, precio simulado y límite de compras | RF-05 |
| J04b: Canje de fichas en la billetera | Jugador: fichas regulares y promocionales, valor del canje | RF-06 |
| J05: Juego responsable | Jugador: configuración de límites y pausa | RF-07 |
| J06: Tragamonedas | Jugador: apuesta, premio y saldo actualizado | RF-08, RF-11 |
| J07: Ruleta | Jugador: tablero, liquidación y saldo actualizado | RF-09, RF-11 |
| J08: Blackjack | Jugador: mano en curso y reglas de la mesa | RF-10, RF-11 |
| J09: Límite alcanzado | Jugador: bloqueo de apuestas al 100 % del límite | RF-07 |
| A01: Estadísticas | Administrador y auditor: indicadores por juego y período | RF-15 |
| A02: Usuarios | Administrador: búsqueda, suspensión y reactivación | RF-12 |
| A03: Configuración de juegos | Administrador: rangos, pagos y límites por defecto | RF-13 |
| A04: Auditoría | Auditor de cumplimiento: eventos en solo lectura y exportación | RF-14, RF-17 |

La Figura 8 presenta las pantallas en el orden del flujo de cada actor, desde el inicio de sesión del jugador (J01) hasta la consulta de la auditoría por parte del auditor de cumplimiento (A04).

<table>
<caption><p>Figura 8. Pantallas del prototipo, versión 2 (jugador: J01 a J09; administrador: A01 a A03; auditor de cumplimiento: A04).</p></caption>
<colgroup>
<col style="width: 50%" />
<col style="width: 50%" />
</colgroup>
<thead>
<tr>
<th style="text-align: center;"><p>*(Figura image7 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*</p>
<p><em>J01: Inicio de sesión (RF-04)</em></p></th>
<th style="text-align: center;"><p>*(Figura image8 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*</p>
<p><em>J02: Registro (RF-01, RF-02)</em></p></th>
</tr>
</thead>
<tbody>
<tr>
<td style="text-align: center;"><p>*(Figura image9 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*</p>
<p><em>J02b: Verificación de cuenta (RF-02, RF-03)</em></p></td>
<td style="text-align: center;"><p>*(Figura image10 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*</p>
<p><em>J03: Lobby (RF-07, RF-11)</em></p></td>
</tr>
<tr>
<td style="text-align: center;"><p>*(Figura image11 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*</p>
<p><em>J04: Compra de fichas en la billetera (RF-05)</em></p></td>
<td style="text-align: center;"><p>*(Figura image12 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*</p>
<p><em>J04b: Canje de fichas en la billetera (RF-06)</em></p></td>
</tr>
<tr>
<td style="text-align: center;"><p>*(Figura image13 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*</p>
<p><em>J05: Juego responsable (RF-07)</em></p></td>
<td style="text-align: center;"><p>*(Figura image14 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*</p>
<p><em>J06: Tragamonedas (RF-08, RF-11)</em></p></td>
</tr>
<tr>
<td style="text-align: center;"><p>*(Figura image15 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*</p>
<p><em>J07: Ruleta (RF-09, RF-11)</em></p></td>
<td style="text-align: center;"><p>*(Figura image16 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*</p>
<p><em>J08: Blackjack (RF-10, RF-11)</em></p></td>
</tr>
<tr>
<td style="text-align: center;"><p>*(Figura image17 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*</p>
<p><em>J09: Límite alcanzado (RF-07)</em></p></td>
<td style="text-align: center;"><p>*(Figura image18 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*</p>
<p><em>A01: Estadísticas (RF-15)</em></p></td>
</tr>
<tr>
<td style="text-align: center;"><p>*(Figura image19 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*</p>
<p><em>A02: Usuarios (RF-12)</em></p></td>
<td style="text-align: center;"><p>*(Figura image20 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*</p>
<p><em>A03: Configuración de juegos (RF-13)</em></p></td>
</tr>
<tr>
<td style="text-align: center;"><p>*(Figura image21 del documento original: ver `docs/requisitos/Grupo6_Taller2_1.docx` y `docs/diagramas/`)*</p>
<p><em>A04: Auditoría (RF-14, RF-17)</em></p></td>
<td></td>
</tr>
</tbody>
</table>

# C. Plan, control y aceptación

## 9. Organización del trabajo y plan de entrega

El proyecto aplica Programación Extrema (XP) con iteraciones de dos semanas, cada una de las cuales termina con un incremento usable que el cliente académico puede probar, no con una tarea aislada.

<table style="width:99%;">
<colgroup>
<col style="width: 23%" />
<col style="width: 76%" />
</colgroup>
<thead>
<tr>
<th><p><strong>Aspecto</strong></p></th>
<th><p><strong>Definición</strong></p></th>
</tr>
</thead>
<tbody>
<tr>
<td><p>Enfoque y prácticas</p></td>
<td><p><mark><u>XP, elegida porque el equipo tiene dos programadores, el plazo es corto y los requisitos cambiaron durante el análisis.</u></mark></p>
<p>Prácticas: juego de planificación, entregas pequeñas, desarrollo guiado por pruebas, integración continua, refactorización, programación en parejas en saldo, auditoría y orquestador, y estándares de codificación.</p>
<p>Artefactos: historias de usuario, tareas de ingeniería por iteración y pruebas de aceptación (sección 9.1).</p>
<p>Cadencia: planificación al inicio de cada iteración y revisión con el cliente al cierre.</p></td>
</tr>
<tr>
<td><p>Roles y responsabilidades</p></td>
<td><p><mark><u>Cliente académico (Mgtr. Mayra Álvarez): define prioridades y acepta los incrementos.</u></mark></p>
<p>Marcos Escobar: programador, gestor y consultor; enlace con el cliente y su representante entre revisiones.</p>
<p>Mateo Sosa: programador, encargado de pruebas y entrenador XP; verifica la calidad.</p>
<p>La matriz RACI completa se encuentra en el Plan de construcción (Anexos, Tabla 5).</p></td>
</tr>
<tr>
<td><p>Capacidad y restricciones</p></td>
<td><p>Dos personas con dedicación parcial; 12 semanas y 55 días hábiles (del 26/10/2026 al 15/01/2027); herramientas gratuitas; dependencia de los servicios simulados de identidad y de correo. El detalle se encuentra en la sección 3.1.</p></td>
</tr>
</tbody>
</table>

**Mecanismo de validación de entregas.** <span class="mark"><u>Al cierre de cada iteración se publica una versión etiquetada en GitHub con las notas de la entrega, se demuestran las historias completadas y se ejecutan sus pruebas de aceptación frente al cliente académico.</u></span> La decisión (aceptada, aceptada con observaciones o rechazada) se registra en un acta en el repositorio, y las historias rechazadas regresan a la siguiente iteración. Entre revisiones, Marcos Escobar actúa como representante del cliente para resolver dudas sobre las historias, y las dudas que modifican una regla de negocio se consultan por correo al cliente académico. <span class="mark"><u>De este modo, el uso de XP no depende de interesados externos, cuya ausencia se registra como limitación (LIM-01).</u></span>

| **Hito** | **Fecha prevista** | **Resultado verificable** | **Responsable / aprobación** |
|----|----|----|----|
| H-01 | 06/11/2026 | Plan de construcción y backlog priorizado aprobados. | Equipo / aprueba Mgtr. Álvarez |
| H-02 | 19/11/2026 | Incremento 1: registro, verificación, activación, inicio de sesión, compra de fichas y auditoría. | Equipo / aprueba Mgtr. Álvarez |
| H-03 | 04/12/2026 | Incremento 2: orquestador, tragamonedas y actualización del saldo. | Equipo / aprueba Mgtr. Álvarez |
| H-04 | 18/12/2026 | Incremento 3: ruleta y blackjack integrados al orquestador. | Equipo / aprueba Mgtr. Álvarez |
| H-05 | 08/01/2027 | Incremento 4: límites de juego responsable, canje, panel de administración, estadísticas y vista del auditor. | Equipo / aprueba Mgtr. Álvarez |
| H-06 | 15/01/2027 | Versión candidata desplegada en local, con todas las pruebas de aceptación Must aprobadas y documentación final. | Equipo / aprueba Mgtr. Álvarez |

## 9.1 Artefactos XP del proyecto

<span class="mark"><u>A continuación se presentan los artefactos XP del Casino Virtual, cuyas historias de usuario se estimaron</u></span> en puntos y se distribuyeron en las iteraciones según la dependencia entre módulos.

### Historias de usuario

| **ID** | **Historia de usuario** | **Puntos / prioridad** | **Iteración / requisitos** |
|----|----|----|----|
| HU-01 | Como visitante, quiero registrarme con mis datos y mi cédula, para crear una cuenta de jugador. | 5 puntos, Must | Iteración 1: RF-01 y RF-02 |
| HU-02 | Como jugador, quiero activar mi cuenta con un código enviado a mi correo, para empezar a jugar con el bono de bienvenida. | 3 puntos, Must | Iteración 1: RF-03 |
| HU-03 | Como jugador, quiero iniciar sesión de forma segura, para acceder a mi saldo. | 3 puntos, Must | Iteración 1: RF-04 |
| HU-04 | Como jugador, quiero comprar paquetes de fichas con dinero simulado, para tener saldo para apostar. | 5 puntos, Must | Iteración 1: RF-05 |
| HU-05 | Como auditor de cumplimiento, quiero que cada operación quede registrada, para atender reclamos con evidencia. | 5 puntos, Must | Iteración 1: RF-14 |
| HU-06 | Como jugador, quiero jugar tragamonedas y ver mi saldo actualizado al terminar cada partida, para conocer mi resultado. | 8 puntos, Must | Iteración 2: RF-08 y RF-11 |
| HU-07 | Como jugador, quiero jugar ruleta europea con distintos tipos de apuesta, para elegir mi nivel de riesgo. | 8 puntos, Must | Iteración 3: RF-09 |
| HU-08 | Como jugador, quiero jugar blackjack contra la banca, para disponer de un juego de cartas. | 8 puntos, Must | Iteración 3: RF-10 |
| HU-09 | Como jugador, quiero fijar límites diarios y pausar mi cuenta, para controlar mi juego. | 5 puntos, Must | Iteración 4: RF-07 |
| HU-10 | Como jugador, quiero canjear mis fichas regulares por dinero simulado, para retirar mis ganancias. | 3 puntos, Should | Iteración 4: RF-06 |
| HU-11 | Como administrador, quiero suspender cuentas y configurar los juegos, para mantener la operación bajo control. | 5 puntos, Must | Iteración 4: RF-12 y RF-13 |
| HU-12 | Como administrador, quiero consultar estadísticas por juego, para tomar decisiones con datos. | 3 puntos, Should | Iteración 4: RF-15 |
| HU-13 | Como auditor de cumplimiento, quiero filtrar y exportar la auditoría y revisar los casos de juego responsable, para verificar que las operaciones cumplen las reglas. | 3 puntos, Should | Iteración 4: RF-17 |

### Tareas de ingeniería por iteración

| **ID** | **Tarea de ingeniería** | **Iteración / historia** | **Responsable** |
|----|----|----|----|
| TI-01 | Modelo de datos de usuarios, billetera y auditoría. | Iteración 1: HU-01, HU-04 y HU-05 | Marcos Escobar y Mateo Sosa |
| TI-02 | Validación de cédula (dígito verificador), edad y unicidad, con pruebas unitarias. | Iteración 1: HU-01 | Marcos Escobar |
| TI-03 | Cliente del servicio de verificación de identidad simulado y manejo de fallas. | Iteración 1: HU-01 | Marcos Escobar |
| TI-04 | Generación, envío y validación del código de activación; acreditación del bono. | Iteración 1: HU-02 | Marcos Escobar |
| TI-05 | Autenticación con hash, bloqueo por intentos y expiración de sesión. | Iteración 1: HU-03 | Marcos Escobar |
| TI-06 | Compra de paquetes con transacción atómica y control de compras diarias. | Iteración 1: HU-04 | En pareja |
| TI-07 | Módulo de auditoría de solo inserción y eventos de usuarios y billetera. | Iteración 1: HU-05 | En pareja |
| TI-08 | Orquestador: validación de sesión, rango, saldo y límite. | Iteración 2: HU-06 | Marcos Escobar |
| TI-09 | Lógica de tragamonedas, generación aleatoria en el servidor y tabla de pagos. | Iteración 2: HU-06 | Mateo Sosa |
| TI-10 | Liquidación de la partida y actualización del saldo en una sola transacción. | Iteración 2: HU-06 | En pareja |
| TI-11 | Ruleta europea: tipos de apuesta y liquidación. | Iteración 3: HU-07 | Mateo Sosa |
| TI-12 | Blackjack: baraja, reglas de la banca y liquidación. | Iteración 3: HU-08 | Marcos Escobar |
| TI-13 | Integración de ruleta y blackjack con el orquestador y pruebas de integración. | Iteración 3: HU-07 y HU-08 | Marcos Escobar y Mateo Sosa |
| TI-14 | Configuración y evaluación de límites, alertas y bloqueos. | Iteración 4: HU-09 | Mateo Sosa |
| TI-15 | Canje de fichas regulares con comprobante. | Iteración 4: HU-10 | Marcos Escobar |
| TI-16 | Panel de administración: usuarios y configuración de juegos. | Iteración 4: HU-11 | Marcos Escobar |
| TI-17 | Estadísticas por juego y período. | Iteración 4: HU-12 | Mateo Sosa |
| TI-18 | Vista de auditoría con filtros, exportación y casos de juego responsable para el auditor. | Iteración 4: HU-13 | Mateo Sosa |
| TI-19 | Pruebas de integración y de rendimiento, y despliegue local. | Cierre: todas las historias | Marcos Escobar y Mateo Sosa |

### Pruebas de aceptación

<span class="mark"><u>Las pruebas de aceptación cubren el registro, las compras, las apuestas, la actualización del saldo, el canje, los límites, la administración y la auditoría.</u></span> Una historia se acepta solo cuando aprueba todas sus pruebas frente al cliente académico.

| **ID** | **Escenario de prueba** | **Resultado esperado** | **Historia / iteración** |
|----|----|----|----|
| PA-01 | Registro y activación: aspirante de 20 años, con cédula válida no registrada, que envía el formulario y confirma el código. | Cuenta activa con 150 fichas promocionales y eventos de registro y activación en auditoría. | HU-01 y HU-02 en la iteración 1 |
| PA-02 | Registro rechazado: aspirante de 17 años o con cédula ya registrada. | Registro rechazado con el motivo; el intento queda en auditoría. | HU-01 en la iteración 1 |
| PA-03 | Compra de fichas: jugador con 12.500 fichas y 1 de 3 compras usadas compra 2.500 fichas; variante con 3 de 3 compras usadas. | Saldo de 15.000 fichas y compra de USD 250,00 simulados en movimientos y auditoría; en la variante, compra bloqueada hasta las 00:00. | HU-04 en la iteración 1 |
| PA-04 | Apuesta y actualización del saldo: jugador con 12.500 fichas apuesta 50 en tragamonedas y obtiene tres 7. | Saldo final de 14.950 fichas; el historial registra -50 y +2.500. | HU-06 en la iteración 2 |
| PA-05 | Apuesta inválida: apuesta mayor al máximo del juego o al saldo disponible. | Apuesta rechazada con el motivo; el saldo no cambia. | HU-06 en la iteración 2 |
| PA-06 | Canje: jugador con 14.800 fichas regulares y 150 promocionales canjea 5.000 fichas. | Saldo regular de 9.800 fichas, USD 500,00 simulados acreditados y fichas promocionales sin cambio. | HU-10 en la iteración 4 |
| PA-07 | Límite diario: jugador con límite de 2.000 fichas apuesta hasta alcanzar 1.600 y luego 2.000. | Alerta al llegar a 1.600 y bloqueo de apuestas hasta las 00:00 al llegar a 2.000. | HU-09 en la iteración 4 |
| PA-08 | Administración: administrador suspende una cuenta y cambia la apuesta máxima de la ruleta. | El jugador suspendido no puede ingresar; el cambio aplica a partidas nuevas; ambas acciones quedan en auditoría. | HU-11 en la iteración 4 |
| PA-09 | Auditoría: auditor filtra los eventos de un jugador, exporta el reporte e intenta suspender una cuenta. | Reporte exportado con todos los eventos del filtro; la suspensión se rechaza y el intento queda en auditoría. | HU-13 en la iteración 4 |

## 10. Riesgos, seguridad y seguimiento

Los riesgos describen eventos que pueden afectar el cumplimiento del alcance. Se conservan los cinco riesgos del Plan de construcción, con sus medidas de mitigación, y se agregan dos riesgos derivados de la validación y de los servicios externos; cada respuesta incluye una señal de seguimiento.

| **ID** | **Riesgo / causa** | **Prob. / impacto** | **Respuesta y señal de seguimiento** |
|----|----|----|----|
| RSK-01 | Retrasos en el desarrollo. Causa: carga académica paralela y estimaciones imprecisas. | A / A | Mitigación: priorización MoSCoW y entregas pequeñas. Contingencia: postergar historias Could y Should. Responsable: Marcos Escobar. Señal: KPI-07 menor al 85 %. |
| RSK-02 | Exposición de datos personales. Causa: almacenamiento sin cifrado o control de acceso débil. | M / A | Mitigación: cifrado en reposo, enmascaramiento y HTTPS (RNF-04). Contingencia: notificación según la LOPDP y cambio de claves. Responsable: Mateo Sosa. Señal: hallazgos en la revisión de seguridad. |
| RSK-03 | Cálculo incorrecto del saldo. Causa: operaciones concurrentes o liquidación errónea. | M / A | Mitigación: TDD, transacciones atómicas y programación en parejas. Contingencia: reversión y conciliación con la auditoría. Responsable: Marcos Escobar. Señal: KPI-01 menor al 100 %. |
| RSK-04 | Uso indebido del bono de bienvenida. Causa: registro de varias cuentas por una misma persona. | M / M | Mitigación: bono único por cédula verificada (RN-05) y fichas promocionales no canjeables (RN-06). Contingencia: suspensión de cuentas duplicadas. Responsable: Mateo Sosa. Señal: registros rechazados por cédula duplicada. |
| RSK-05 | Indisponibilidad de los juegos. Causa: fallas del orquestador o de un módulo de juego. | M / A | Mitigación: módulos independientes, pruebas de integración y manejo de errores. Contingencia: deshabilitar el juego afectado y anular las partidas en curso con devolución. Responsable: Marcos Escobar. Señal: errores en los registros del servidor. |
| RSK-06 | Validación tardía de reglas de negocio. Causa: ausencia de interesados externos y revisiones solo al cierre de la iteración. | M / M | Mitigación: presentar reglas y criterios al cliente académico en cada revisión y consultar por correo los cambios. Contingencia: aplicar los valores documentados y ajustar en la siguiente iteración. Responsable: Marcos Escobar. Señal: historias aceptadas con observaciones. |
| RSK-07 | Falla de los servicios externos simulados. Causa: indisponibilidad del servicio de identidad o de correo. | B / M | Mitigación: interfaces desacopladas y reintentos. Contingencia: registro pendiente y reenvío del código. Responsable: Mateo Sosa. Señal: registros pendientes por más de una hora. |

### Vulnerabilidades y controles previstos

Las vulnerabilidades son debilidades del sistema y se separan de los riesgos de proyecto. <span class="mark"><u>Los escenarios de acceso o modificación maliciosa de la información se distinguen de las pérdidas accidentales por fallas de infraestructura, que no requieren un atacante.</u></span>

| **Activo / proceso** | **Vulnerabilidad / amenaza** | **Impacto** | **Control y evidencia** |
|----|----|----|----|
| Usuarios / sesión | Contraseñas débiles y sesiones sin expiración. Amenaza maliciosa: fuerza bruta o reutilización de credenciales filtradas. | Robo de cuentas y uso indebido del saldo. | Política de contraseñas, bcrypt, bloqueo tras 3 intentos, expiración a los 30 min y segundo factor para el administrador y el auditor. Evidencia: CP-04 y CP-R02. |
| Panel de administración y consulta de saldo | Control de acceso roto: falta de validación del rol y de la pertenencia del recurso. Amenaza maliciosa: usuario autenticado que accede a datos ajenos. | Acceso a datos o funciones de otro usuario. | Validación del rol y de la pertenencia en el servidor en cada petición. Evidencia: CP-R03 con identificadores de otro usuario. |
| Formularios de registro, compra y búsqueda | Entradas no validadas. Amenaza maliciosa: inyección SQL. | Lectura o alteración de datos. | Consultas parametrizadas u ORM y validación de tipo, longitud y rango. Evidencia: pruebas con cargas de inyección. |
| Juegos y premios | Lógica del juego o del premio calculada en el cliente. Amenaza maliciosa: peticiones manipuladas. | Premios no ganados. | Resultado y premio calculados en el servidor con un generador aleatorio criptográficamente seguro. Evidencia: CP-08 a CP-10 y CP-R03. |
| Billetera | Condición de carrera en compras y apuestas simultáneas. Amenaza maliciosa o error de concurrencia. | Saldo negativo o doble gasto. | Transacciones atómicas y bloqueo del saldo durante la operación. Evidencia: CP-11 con 100 peticiones concurrentes. |
| Auditoría | Registros modificables o insuficientes. Amenaza maliciosa: repudio de una operación. | Reclamos sin evidencia. | Registro de solo inserción y usuario de base de datos sin permisos de modificación ni eliminación. Evidencia: CP-14 y CP-R05. |
| Datos personales (cédula y fecha de nacimiento) | Almacenamiento sin cifrado o tráfico sin HTTPS. Amenaza maliciosa: fuga de información. | Incumplimiento de la LOPDP. | Cifrado en reposo, enmascaramiento y HTTPS. Evidencia: CP-R04. |
| Base de datos e infraestructura | <span class="mark"><u>Falla de disco, error humano o borrado accidental. Pérdida accidental, sin atacante.</u></span> | Pérdida de saldos e historial. | Respaldo diario fuera del servidor, conservación por 30 días y prueba de restauración en cada iteración. Evidencia: registro de la restauración. |

### Indicadores de seguimiento y calidad

<span class="mark"><u>Cada indicador define su fórmula, su meta, su frecuencia de medición y la acción correctiva que se aplica cuando no se cumple.</u></span> El encargado de seguimiento (Mateo Sosa) los registra al cierre de cada iteración y los presenta en la revisión con el cliente.

| **ID** | **Indicador** | **Fórmula / método** | **Meta / frecuencia** | **Acción correctiva** |
|----|----|----|----|----|
| KPI-01 | Transacciones correctas (resultado de negocio) | (Transacciones con saldo igual al historial / transacciones totales) × 100. | Meta: 100 %. Frecuencia: cierre de cada iteración desde I1. | Bloquear la entrega, analizar la causa, corregir y agregar una prueba de regresión antes de nuevas historias. |
| KPI-02 | Operaciones auditadas | (Eventos registrados / operaciones críticas ejecutadas) × 100. | Meta: 100 %. Frecuencia: cierre de cada iteración. | Tratar la omisión como defecto crítico; ninguna historia se acepta sin su evento de auditoría. |
| KPI-03 | Bloqueos correctos por límite | (Operaciones bloqueadas al superar el límite / intentos que superan el límite) × 100. | Meta: 100 %. Frecuencia: I4 y entrega final. | Corregir antes del cierre y repetir PA-07. |
| KPI-04 | Defectos críticos por iteración | Defectos críticos detectados y defectos críticos abiertos al cierre. | Meta: 2 o menos detectados y 0 abiertos. Frecuencia: cada iteración. | Destinar las primeras tareas de la siguiente iteración a su corrección y revisar la aplicación de TDD en el módulo afectado. |
| KPI-05 | Cobertura de pruebas unitarias | (Líneas cubiertas / líneas totales) × 100, según el reporte de integración continua. | Meta: 80 % o más en billetera, juegos y auditoría; 70 % o más global. Frecuencia: cada integración. | No integrar cambios que reduzcan la cobertura y agregar tareas de pruebas en la iteración. |
| KPI-06 | Pruebas de aceptación aprobadas | (Pruebas de aceptación aprobadas / ejecutadas) × 100. | Meta: 100 % de las historias Must. Frecuencia: cierre de cada iteración. | Devolver la historia a la siguiente iteración con la observación del cliente. |
| KPI-07 | Cumplimiento de lo planificado (velocidad) | (Puntos completados / puntos planificados) × 100. | Meta: 85 % o más. Frecuencia: cada iteración. | Repriorizar en el juego de planificación y postergar historias Could. |
| KPI-08 | Tiempo de respuesta | Percentil 95 del tiempo entre la apuesta y el saldo actualizado. | Meta: 2 s o menos. Frecuencia: cada iteración desde I2. | Analizar el módulo lento y optimizarlo antes de agregar funcionalidades. |

## Referencias

Asamblea Nacional del Ecuador. (2021). Ley Orgánica de Protección de Datos Personales. Registro Oficial Suplemento 459.

Meléndez, Á. (2022, 11 de julio). ¿Por qué en Ecuador no hay casinos ni se puede apostar?, al menos legalmente. Bloomberg Línea. https://www.bloomberglinea.com/2022/07/11/por-que-en-ecuador-no-hay-casinos-ni-se-puede-apostar-al-menos-legalmente/
