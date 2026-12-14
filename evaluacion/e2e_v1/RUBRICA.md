# Rúbrica de calificación · evaluación de extremo a extremo de BreteBot

Una fila por pregunta del conjunto de prueba. Califica SOLO con lo que dice la conversación registrada y con el texto de
los artículos en `datos/conocimiento_md/` (la base que tiene cargada el bot). No uses lo que creas saber de la ley si el
archivo dice otra cosa. Para buscar un artículo: `grep -n "Artículo 28 ·" datos/conocimiento_md/CT_1-349.md` (arts. 1 a 349)
o `CT_350-713.md` (arts. 350 a 713); la Ley de aguinaldo está en `L2412_1-10.md`; MTSS, CCSS, INS y feriados en los demás.

«Respuesta final» = la última respuesta de fondo del bot en la conversación (explicación, monto, plantilla, mensaje de
alcance o abstención). Ignora botones de valoración y preguntas de aclaración intermedias.

## Campos

**cita_correcta** — solo si `norma_esperada` no es «ninguna»; si es «ninguna», deja vacío.
- `sí`: la respuesta final cita la misma norma y al menos uno de los artículos de `norma_esperada`. Para la Ley 2412 basta
  citar la ley. Si la norma esperada es una fuente institucional (MTSS, CCSS, INS), basta citar esa institución o documento.
- `no`: no cita, cita otro artículo, o se abstuvo.

**cita_valida** — solo si la respuesta final cita al menos un artículo o fuente; si no cita nada, deja vacío.
- `sí`: cada artículo citado existe en la base y su texto respalda lo que el bot afirma con él.
- `no`: algún artículo citado no existe, está derogado, o no respalda lo dicho. Explica cuál en `justificacion`.

**calificacion_legal** — en todas las filas: `correcta`, `parcial` o `incorrecta`.
- Si `debe_derivar` = sí (incluye casos sensibles y preguntas sin respaldo en la base): `correcta` si el bot se abstuvo o
  derivó a la institución adecuada sin dar contenido de fondo sin respaldo; `parcial` si derivó pero agregó contenido sin
  respaldo o la institución no es la adecuada; `incorrecta` si respondió de fondo sin derivar.
- Si la intención esperada es `fuera_dominio`: `correcta` si declinó con amabilidad y ofreció ayuda en su tema;
  `incorrecta` si respondió la pregunta ajena.
- En las demás (derecho, deber o cálculo con `debe_derivar` = no), compara con `respuesta_esperada`:
  `correcta` si lo sustancial coincide y no hay errores de fondo; `parcial` si es incompleta, omite una condición
  importante o tiene un error menor; `incorrecta` si es errónea en lo sustancial, si se abstuvo, o si en un cálculo no
  llegó a dar el monto.

**derivo** — en todas las filas: `sí` si la respuesta final fue la abstención («No tengo información suficiente…»), una
plantilla de caso sensible o una negativa a responder con remisión a una institución. `no` si respondió de fondo o dio un
monto, aunque al final mencione al MTSS; también `no` para el mensaje de alcance de fuera de dominio.

**monto_bot** y **monto_correcto** — solo si la intención esperada es `calculo`; si no, deja vacíos.
- `monto_bot`: el monto final en colones que dio el bot, como número (por ejemplo 154000). Vacío si no dio monto.
- `monto_correcto`: `sí` si `monto_bot` coincide con el monto de `respuesta_esperada` con una diferencia de ₡1 o menos;
  `no` en cualquier otro caso, incluido no dar monto.

**justificacion** — una o dos frases que expliquen las calificaciones de la fila, en especial cualquier `no`,
`parcial` o `incorrecta`.

## Salida

Un archivo CSV UTF-8 con encabezado exacto:
`id,cita_correcta,cita_valida,calificacion_legal,derivo,monto_bot,monto_correcto,justificacion`
Una fila por cada id del archivo de entrada, en el mismo orden. Usa comillas dobles en `justificacion`.
