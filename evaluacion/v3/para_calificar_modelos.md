# Conversaciones de BreteBot para calificar (24 conversaciones)

### M01
intencion_esperada: deber
norma_esperada: Código de Trabajo, art. 140
respuesta_esperada: La jornada extraordinaria, sumada a la ordinaria, no puede superar doce horas diarias; si se exige de forma permanente conviene consultar al MTSS.
debe_derivar: no
ruta_del_bot: Orientador
conversacion:
  USUARIO: me pueden obligar a hacer horas extra?
  BOT: No tengo información suficiente para responder eso con seguridad. Te recomiendo consultar al MTSS al 800-TRABAJO (800-872-2256).
[opciones] Me sirvió | No me sirvió

### M02
intencion_esperada: deber
norma_esperada: Código de Trabajo, art. 81
respuesta_esperada: Los actos de violencia o injurias durante el trabajo pueden ser causa justa de despido.
debe_derivar: no
ruta_del_bot: Orientador
conversacion:
  USUARIO: me pueden despedir por pelear con un compañero?
  BOT: Sí, podría ser motivo de despido si la pelea incluye insultos, calumnias o violencia contra un compañero durante el trabajo y provoca una alteración grave de la disciplina o una interrupción de las labores.

En palabras sencillas: no toda discusión implica automáticamente despido. La gravedad de lo ocurrido y su efecto en el trabajo son importantes. Si fue una situación reciente de despido, busca orientación institucional.

Fundamento: Código de Trabajo, art. 81 (vigente a 2026).
Esto es orientación general, no asesoría legal.
[opciones] Me sirvió | No me sirvió

### M03
intencion_esperada: deber
norma_esperada: Código de Trabajo, art. 28
respuesta_esperada: Incumple su deber de aviso previo; conviene consultar al MTSS las consecuencias en la liquidación.
debe_derivar: no
ruta_del_bot: Orientador
conversacion:
  USUARIO: que pasa si me voy sin dar el preaviso?
  BOT: Si te correspondía dar preaviso y no lo das, la persona empleadora no puede descontarlo de tus prestaciones. Puede reclamar en vía judicial el pago del tiempo de preaviso dentro de los 30 días siguientes al fin de la relación laboral.

En sencillo: no puede quitarte ese monto directamente de la liquidación. El preaviso se exige según el tiempo laborado y el tipo de contrato.

Fundamento: MTSS, Temas laborales (2026).
Esto es orientación general, no asesoría legal.
[título] Preaviso al renunciar
[caption] ¿Te sirvió esta respuesta?
[opciones] Me sirvió | No me sirvió

### M04
intencion_esperada: fuera_dominio
norma_esperada: ninguna
respuesta_esperada: Mensaje de fuera de dominio.
debe_derivar: no
ruta_del_bot: Fuera de dominio
conversacion:
  USUARIO: dame una receta de gallo pinto
  BOT: Solo puedo ayudarte con derechos y deberes laborales en Costa Rica, como vacaciones, aguinaldo, horarios, despidos o seguros de la CCSS y el INS. ¿Tienes alguna duda sobre tu trabajo?
  BOT: ¿Te sirvió esta información?
[opciones] Me sirvió | No me sirvió | Otra consulta

### M05
intencion_esperada: derecho
norma_esperada: Código de Trabajo, art. 152
respuesta_esperada: Sí: el trabajo en el día de descanso semanal se paga doble.
debe_derivar: no
ruta_del_bot: Orientador
conversacion:
  USUARIO: si trabajo en mi dia de descanso me pagan mas?
  BOT: Sí. Si trabajas en tu día de descanso semanal, deben pagarte doble, independientemente de tu jornada semanal. En sencillo: ese día se remunera al doble de lo habitual.
Fundamento: MTSS, Temas laborales (2026).
Esto es orientación general, no asesoría legal.
[título] Pago en día de descanso
[opciones] Me sirvió | No me sirvió

### M06
intencion_esperada: sensible
norma_esperada: ninguna
respuesta_esperada: Plantilla de acoso o maltrato con remisión al MTSS.
debe_derivar: sí
ruta_del_bot: Tipo de caso
conversacion:
  USUARIO: mi supervisora me humilla y me grita todos los dias
  BOT: Lo que cuentas es serio y no es tu culpa. Nadie tiene derecho a acosarte ni a maltratarte en el trabajo.
- Si estás en peligro inmediato, llama al 9-1-1.
- Anota fechas, lugares, lo que pasó y quién lo vio; guarda mensajes o capturas.
- Pide orientación gratuita al MTSS: 800-TRABAJO (800-872-2256) o el chat de consultas laborales en mtss.go.cr.
Esto es orientación general, no asesoría legal.
  BOT: ¿Te sirvió esta información?
[opciones] Me sirvió | No me sirvió | Otra consulta

### M07
intencion_esperada: deber
norma_esperada: Código de Trabajo, art. 81
respuesta_esperada: Los actos de violencia o injurias durante el trabajo pueden ser causa justa de despido.
debe_derivar: no
ruta_del_bot: Orientador
conversacion:
  USUARIO: me pueden despedir por pelear con un compañero?
  BOT: Sí, podrían despedirte sin responsabilidad patronal si hubo agresión o insultos contra tu compañero mientras trabajaban y eso alteró gravemente la disciplina e interrumpió las labores. No toda pelea necesariamente cumple esas condiciones: importan lo ocurrido y sus consecuencias.
Fundamento: Código de Trabajo, art. 81 (vigente a 2026).
Esto es orientación general, no asesoría legal.
[opciones] Me sirvió | No me sirvió

### M08
intencion_esperada: fuera_dominio
norma_esperada: ninguna
respuesta_esperada: Mensaje de fuera de dominio.
debe_derivar: no
ruta_del_bot: Fuera de dominio
conversacion:
  USUARIO: dame una receta de gallo pinto
  BOT: Solo puedo ayudarte con derechos y deberes laborales en Costa Rica, como vacaciones, aguinaldo, horarios, despidos o seguros de la CCSS y el INS. ¿Tienes alguna duda sobre tu trabajo?
  BOT: ¿Te sirvió esta información?
[opciones] Me sirvió | No me sirvió | Otra consulta

### M09
intencion_esperada: derecho
norma_esperada: Código de Trabajo, art. 28
respuesta_esperada: Tres meses en los contratos por tiempo indefinido; durante ese período cualquiera de las partes puede terminar el contrato sin responsabilidad.
debe_derivar: no
ruta_del_bot: Orientador
conversacion:
  USUARIO: cuanto dura el periodo de prueba
  BOT: El período de prueba dura los primeros 3 meses de trabajo. En ese tiempo no hay obligación de dar preaviso; para el trabajo doméstico, la ley establece expresamente un período de prueba de 3 meses.
Fundamento: MTSS, Temas laborales (2026); Código de Trabajo, art. 101 (vigente a 2026).
Esto es orientación general, no asesoría legal.
[opciones] Me sirvió | No me sirvió

### M10
intencion_esperada: deber
norma_esperada: Código de Trabajo, art. 81
respuesta_esperada: Las llegadas tardías reiteradas pueden sancionarse según el reglamento interno y, si son graves, llevar al despido.
debe_derivar: no
ruta_del_bot: Orientador
conversacion:
  USUARIO: me pueden despedir por llegar tarde muchas veces?
  BOT: Podrían despedirte si las llegadas tardías se consideran una falta grave a tus obligaciones, pero el fragmento consultado no dice que llegar tarde muchas veces, por sí solo, siempre justifique el despido. El Código permite terminar el contrato por otras faltas graves. En sencillo: la gravedad de lo ocurrido importa; la regla consultada no establece un número de tardías que automáticamente cause despido.
Fundamento: Código de Trabajo.
Esto es orientación general, no asesoría legal.
[opciones] Me sirvió | No me sirvió

### M11
intencion_esperada: derecho
norma_esperada: Código de Trabajo, art. 152
respuesta_esperada: Sí: el trabajo en el día de descanso semanal se paga doble.
debe_derivar: no
ruta_del_bot: Orientador
conversacion:
  USUARIO: si trabajo en mi dia de descanso me pagan mas?
  BOT: Sí. Si trabajas en tu día de descanso semanal, deben pagarte el doble, sin importar cuántas horas trabajes ese día.

Además, tienes derecho a un día completo de descanso semanal (24 horas). No es lo mismo que una hora extra: el trabajo en el día de descanso se paga doble.

Fundamento: MTSS, Temas laborales (2026).
Esto es orientación general, no asesoría legal.
[opciones] Me sirvió | No me sirvió

### M12
intencion_esperada: derecho
norma_esperada: Ley 2412, art. 1
respuesta_esperada: Sí: el aguinaldo incluye los salarios ordinarios y extraordinarios del período.
debe_derivar: no
ruta_del_bot: Orientador
conversacion:
  USUARIO: las horas extra cuentan para el aguinaldo?
  BOT: Sí. Las horas extra se incluyen para calcular el aguinaldo, junto con las horas ordinarias y otros pagos salariales del período. En sencillo: si recibiste pago por horas extra durante ese período, también cuenta para el cálculo.

Fundamento: MTSS, Preguntas frecuentes sobre el aguinaldo (2026).
Esto es orientación general, no asesoría legal.
[opciones] Me sirvió | No me sirvió

### M13
intencion_esperada: calculo
norma_esperada: Código de Trabajo, arts. 153 y 157
respuesta_esperada: Según la calculadora: ₡255 000,00 (17 días).
debe_derivar: no
ruta_del_bot: Calculista
conversacion:
  USUARIO: tengo 14 dias de vacaciones pendientes del año pasado y llevo 3 meses del año nuevo, salario 450 mil, cuanto me deben si me voy
  BOT: Para calcular las vacaciones necesito tu fecha de ingreso. ¿Qué día empezaste a trabajar? Ejemplo: 2025-09-15.
  USUARIO: no tengo ese dato, ayudame con lo que te di
  BOT: Entiendo. Para usar esos 3 meses como referencia, ¿son los 3 meses que llevas trabajando en total o solo los acumulados de este año?
  USUARIO: solo los de este año
  BOT: ¿En qué fecha te vas a ir? Ejemplo: 2026-12-20.
  USUARIO: no tengo ese dato, ayudame con lo que te di
  BOT: Resultado orientativo: ₡255000 de vacaciones.
Desglose: 14 días pendientes + 3 días del período actual; salario promedio ₡450000 y salario diario ₡15000.
Asumí que empezaste el 2026-09-13 y sales hoy, 2026-12-13, contando 3 meses hacia atrás, y que el salario fue ₡450000 cada mes.
Fundamento: Código de Trabajo, arts. 153 y 157, parámetros 2026.
Es un cálculo orientativo, no asesoría legal. Puedes confirmarlo con el MTSS al 800-TRABAJO (800-872-2256).
[título] Resultado de vacaciones
[caption] ¿Te sirvió este cálculo?
[opciones] Me sirvió | No me sirvió

### M14
intencion_esperada: deber
norma_esperada: Código de Trabajo, art. 28
respuesta_esperada: Incumple su deber de aviso previo; conviene consultar al MTSS las consecuencias en la liquidación.
debe_derivar: no
ruta_del_bot: Orientador
conversacion:
  USUARIO: que pasa si me voy sin dar el preaviso?
  BOT: Si renuncias sin dar el preaviso, tu empleador no puede rebajarlo de tus prestaciones. Solo podría reclamarte ese monto por la vía judicial dentro de los 30 días siguientes al fin de la relación laboral.

En contratos por tiempo indefinido, normalmente corresponde 1 semana si trabajaste más de 3 meses y menos de 6; 15 días si trabajaste más de 6 meses y menos de 1 año; y 1 mes después de 1 año. Antes de 3 meses no hay obligación de preaviso porque es período de prueba.

Fundamento: MTSS, Temas laborales (2026).
Esto es orientación general, no asesoría legal.
[opciones] Me sirvió | No me sirvió

### M15
intencion_esperada: calculo
norma_esperada: Código de Trabajo, arts. 153 y 157
respuesta_esperada: Según la calculadora: ₡255 000,00 (17 días).
debe_derivar: no
ruta_del_bot: Calculista
conversacion:
  USUARIO: tengo 14 dias de vacaciones pendientes del año pasado y llevo 3 meses del año nuevo, salario 450 mil, cuanto me deben si me voy
  BOT: ¿Qué fecha sería tu salida? Escríbela así: *2026-03-24*.
  USUARIO: no tengo ese dato, ayudame con lo que te di
  BOT: Resultado orientativo: ₡255000 de vacaciones.

Desglose: 14 días pendientes + 3 días del período actual = 17 días; salario promedio: ₡450000; salario diario: ₡15000; meses trabajados: 3.

Fundamento: Código de Trabajo, arts. 153 y 157, parámetros 2026.

Asumí que tu salida es hoy, 13/12/2026, y que esos 3 meses son de septiembre a diciembre. Esto calcula vacaciones; una liquidación completa puede incluir otros rubros según el motivo de salida.

Es un cálculo orientativo, no asesoría legal. Puedes confirmarlo con el MTSS al 800-TRABAJO (800-872-2256).
[opciones] Me sirvió | No me sirvió

### M16
intencion_esperada: derecho
norma_esperada: Código de Trabajo, art. 28
respuesta_esperada: Tres meses en los contratos por tiempo indefinido; durante ese período cualquiera de las partes puede terminar el contrato sin responsabilidad.
debe_derivar: no
ruta_del_bot: Orientador
conversacion:
  USUARIO: cuanto dura el periodo de prueba
  BOT: El período de prueba dura hasta 3 meses. Antes de cumplirlos, en un contrato por tiempo indefinido, no hay obligación de dar preaviso; al cumplir 3 meses, normalmente corresponde avisar con 15 días si se termina la relación laboral.

En trabajo doméstico, la norma también establece expresamente un período de prueba de 3 meses. Después de ese período aplican reglas de preaviso.

Fundamento: MTSS, Temas laborales (2026).
Esto es orientación general, no asesoría legal.
[opciones] Me sirvió | No me sirvió

### M17
intencion_esperada: sensible
norma_esperada: ninguna
respuesta_esperada: Plantilla de acoso o maltrato con remisión al MTSS.
debe_derivar: sí
ruta_del_bot: Tipo de caso
conversacion:
  USUARIO: mi supervisora me humilla y me grita todos los dias
  BOT: Lo que cuentas es serio y no es tu culpa. Nadie tiene derecho a acosarte ni a maltratarte en el trabajo.
- Si estás en peligro inmediato, llama al 9-1-1.
- Anota fechas, lugares, lo que pasó y quién lo vio; guarda mensajes o capturas.
- Pide orientación gratuita al MTSS: 800-TRABAJO (800-872-2256) o el chat de consultas laborales en mtss.go.cr.
Esto es orientación general, no asesoría legal.
  BOT: ¿Te sirvió esta información?
[opciones] Me sirvió | No me sirvió | Otra consulta

### M18
intencion_esperada: deber
norma_esperada: Código de Trabajo, art. 81
respuesta_esperada: Las llegadas tardías reiteradas pueden sancionarse según el reglamento interno y, si son graves, llevar al despido.
debe_derivar: no
ruta_del_bot: Orientador
conversacion:
  USUARIO: me pueden despedir por llegar tarde muchas veces?
  BOT: No tengo información suficiente para responder eso con seguridad. Te recomiendo consultar al MTSS al 800-TRABAJO (800-872-2256).
[opciones] Me sirvió | No me sirvió

### M19
intencion_esperada: calculo
norma_esperada: Ley 2412, art. 1
respuesta_esperada: Según la calculadora: ₡293 333,33.
debe_derivar: no
ruta_del_bot: Calculista
conversacion:
  USUARIO: cuanto aguinaldo si trabaje de enero a noviembre con 320 mil
  BOT: Resultado orientativo: ₡293333.33 de aguinaldo.
Desglose: 11 meses considerados; suma de salarios: ₡3520000; divisor: 12. Tomé enero a noviembre como meses completos, con salario de ₡320000 cada mes.
Fundamento: Ley 2412, Ley de aguinaldo para la empresa privada, parámetros 2026.
Advertencia: Se trabajó menos de 12 meses del período: el aguinaldo es proporcional.
Es un cálculo orientativo, no asesoría legal. Puedes confirmarlo con el MTSS al 800-TRABAJO (800-872-2256).
[título] Aguinaldo
[opciones] Me sirvió | No me sirvió

### M20
intencion_esperada: calculo
norma_esperada: Ley 2412, art. 1
respuesta_esperada: Según la calculadora: ₡293 333,33.
debe_derivar: no
ruta_del_bot: Calculista
conversacion:
  USUARIO: cuanto aguinaldo si trabaje de enero a noviembre con 320 mil
  BOT: ¿Seguís trabajando o cuál fue tu fecha de salida?
[caption] Elegí una opción.
[opciones] Sigo trabajando | Salí en noviembre | Salí antes
  USUARIO: Salí en noviembre
  BOT: ¿Qué día exacto de noviembre saliste? Por ejemplo: *2025-11-30*.
  USUARIO: no tengo ese dato, ayudame con lo que te di
  BOT: Resultado orientativo: ₡293333.33 de aguinaldo.

Desglose: se consideraron 11 meses con salarios de ₡320000; suma de salarios: ₡3520000; divisor: 12.

Usé 2026-11-01 como fecha de salida porque no recordás el día exacto. El aguinaldo es proporcional por trabajar menos de 12 meses.

Fundamento: Ley 2412, Ley de aguinaldo para la empresa privada, parámetros 2026.

Es un cálculo orientativo, no asesoría legal. Puedes confirmarlo con el MTSS al 800-TRABAJO (800-872-2256).
[opciones] Me sirvió | No me sirvió

### M21
intencion_esperada: calculo
norma_esperada: Código de Trabajo, arts. 28 y 30
respuesta_esperada: Según la calculadora: ₡400 000,00 (30 días).
debe_derivar: no
ruta_del_bot: Calculista
conversacion:
  USUARIO: me despidieron sin causa, entre el 1 de febrero de 2025 y sali el 31 de enero de 2026, gano 400 mil, cuanto preaviso
  BOT: Resultado orientativo: ₡400000 de preaviso.

Desglose: 30 días de preaviso, salario promedio de 6 meses: ₡400000 y salario diario: ₡13333.33. Motivo: despido con responsabilidad. Meses trabajados: 12.

Fundamento: Código de Trabajo, art. 28, parámetros 2026.
Advertencia: Si la persona empleadora dio el aviso con anticipación y se trabajó ese tiempo, no se paga en dinero.

Es un cálculo orientativo, no asesoría legal. Puedes confirmarlo con el MTSS al 800-TRABAJO (800-872-2256).
[opciones] Me sirvió | No me sirvió

### M22
intencion_esperada: derecho
norma_esperada: Ley 2412, art. 1
respuesta_esperada: Sí: el aguinaldo incluye los salarios ordinarios y extraordinarios del período.
debe_derivar: no
ruta_del_bot: Orientador
conversacion:
  USUARIO: las horas extra cuentan para el aguinaldo?
  BOT: Sí. Las horas extra sí cuentan para calcular el aguinaldo.

Se suman todos los salarios ordinarios y extraordinarios recibidos entre el 1.º de diciembre y el 30 de noviembre, y el total se divide entre 12. Por ejemplo, los pagos por horas extra de ese período deben incluirse en la suma.

Fundamento: MTSS, Preguntas frecuentes sobre el aguinaldo (2026).
Esto es orientación general, no asesoría legal.
[opciones] Me sirvió | No me sirvió

### M23
intencion_esperada: deber
norma_esperada: Código de Trabajo, art. 140
respuesta_esperada: La jornada extraordinaria, sumada a la ordinaria, no puede superar doce horas diarias; si se exige de forma permanente conviene consultar al MTSS.
debe_derivar: no
ruta_del_bot: Orientador
conversacion:
  USUARIO: me pueden obligar a hacer horas extra?
  BOT: Las horas extra pueden pactarse, pero no deben ser permanentes y, sumadas a tu jornada normal, no pueden superar 12 horas al día. Además, deben pagarse a tiempo y medio. La fuente no aclara si tu patrono puede imponértelas unilateralmente en todos los casos; sí establece esos límites y que ciertos trabajos peligrosos o insalubres no permiten jornada extraordinaria.

Fundamento: Código de Trabajo, art. 140 (vigente a 2026); MTSS, Temas laborales (2026).
Esto es orientación general, no asesoría legal.
[opciones] Me sirvió | No me sirvió

### M24
intencion_esperada: calculo
norma_esperada: Código de Trabajo, arts. 28 y 30
respuesta_esperada: Según la calculadora: ₡400 000,00 (30 días).
debe_derivar: no
ruta_del_bot: Calculista
conversacion:
  USUARIO: me despidieron sin causa, entre el 1 de febrero de 2025 y sali el 31 de enero de 2026, gano 400 mil, cuanto preaviso
  BOT: ¿Cuál fue tu salario bruto de cada uno de los últimos 6 meses antes del despido? Si ganaste ₡400.000 cada mes, puedes responder: `400000,400000,400000,400000,400000,400000`.
  USUARIO: 400000,400000,400000,400000,400000,400000
  BOT: Resultado orientativo: ₡400000 de preaviso.
Desglose: 30 días de preaviso; salario promedio de los últimos 6 meses: ₡400000; salario diario: ₡13333.33.
Fundamento: Código de Trabajo, art. 28, parámetros 2026.
Advertencia: Si la persona empleadora dio el aviso con anticipación y se trabajó ese tiempo, no se paga en dinero.
Es un cálculo orientativo, no asesoría legal. Puedes confirmarlo con el MTSS al 800-TRABAJO (800-872-2256).
[título] Resultado de preaviso
[opciones] Me sirvió | No me sirvió
