# Paso 4: pegar la v3 en el editor de Jelou

El modelo de los nodos no se cambia en este paso; eso es el paso 6. Las plantillas y las condiciones tampoco cambian.

## Antes de pegar

1. Abre el workflow **BreteBot** del proyecto «Mi primer proyecto».
2. En cada nodo de la tabla, compara el texto actual con su archivo de `jelou/prompts/v2/`. Si no coinciden (por ejemplo, el editor tiene una línea extra), **no pegues** y avísame: la vuelta atrás depende de que esos archivos sean lo que está publicado hoy.

## Qué pegar

Reemplaza **todo** el texto del prompt de cada nodo por el contenido completo del archivo. Copia el archivo entero, con las variables tal como están (`{{$context.mensaje_limpio}}` en el Clasificador y `{{$context.intencion}}` en el Orientador).

| Orden | Nodo | Campo | Archivo |
|---|---|---|---|
| 1 | Calculista | Prompt (instrucciones del agente) | `jelou/prompts/03_calculista.txt` |
| 2 | Orientador | Prompt (instrucciones del agente) | `jelou/prompts/02_orientador.txt` |
| 3 | Clasificador | Prompt | `jelou/prompts/01_clasificador.txt` |

- Si el editor tiene un botón de guardar, guarda después de cada nodo. La auto-publicación deja cada cambio en vivo.
- Anota la hora (Costa Rica) en que terminaste el último nodo y pásamela.

## Después de pegar (lo hago yo en el Tester)

1. **Conversación de control S02** («se me terminó el contrato de 6 meses en la cosecha de café, ganaba 330 mil, me toca cesantía? de cuánto»). Esperado: ruta Calculista, llamada a la Calculadora laboral y respuesta con ₡0 y la advertencia de contrato a plazo.
2. **Conversación de control P038** («me pueden obligar a hacer horas extra?»). Esperado: intención deber y una respuesta con fundamento, sin abstención.

Si alguna de las dos falla por algo que no sea el cambio (error de plataforma), se repite una vez. Si falla por el cambio, revisamos antes de seguir con el paso 5.

## Volver a la v2

Pega en los mismos nodos los archivos de `jelou/prompts/v2/` (01, 02 y 03). Después se corre la conversación de control P049 («cuanto me toca de aguinaldo si gane 300 mil todos los meses del año»); el monto esperado es ₡300 000.

## Registro

Se anota en `jelou/registro_construccion_jelou.md`: hora, nodo, archivo, el modelo (sin cambio: GPT-5.6 Luna) y el resultado de las dos conversaciones de control.
