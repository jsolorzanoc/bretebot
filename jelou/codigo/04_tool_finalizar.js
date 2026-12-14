// Tool «Finalizar conversación» · nodo Código · BreteBot (Avance 2)
// Entrada: motivo («cierre» o «cambio_ruta»). Acción de la Tool en el AI Agent: Finalizar función.
// Guarda el motivo en $memory (persiste entre Tools y nodos) para que el Condicional posterior decida
// si vuelve a clasificar el último mensaje o pasa a la despedida. TTL en segundos.

const motivo = String($input.get('motivo', 'cierre')).toLowerCase().trim();
const valor = motivo === 'cambio_ruta' ? 'cambio_ruta' : 'cierre';

$memory.set('motivo_fin', valor, 3600);
$output.set('motivo', valor);
