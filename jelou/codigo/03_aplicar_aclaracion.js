// Nodo Código «Aplicar aclaración» · BreteBot (Avance 2)
// Toma la opción elegida en la Lista de Aclaración y la convierte en intención con confianza 1,
// para que el Enrutador la envíe a su ruta sin volver a preguntar.
// [VERIFICAR EN JELOU] nombre de la variable donde la Lista guarda la opción elegida.

const PERMITIDAS = ['derecho', 'deber', 'calculo', 'sensible', 'fuera_dominio'];
const elegida = String($context.get('intencion_elegida', '')).toLowerCase().trim();
const intencion = PERMITIDAS.includes(elegida) ? elegida : 'fuera_dominio';

$context.set('intencion', intencion);
$context.set('confianza', 1);
$context.set('caso', intencion === 'sensible' ? 'otro' : '');
