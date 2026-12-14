// Nodo Código «Validar intención» · BreteBot (Avance 2)
// Lee la salida del Clasificador ($context.clasificacion), la valida y deja variables limpias
// para el Enrutador: $context.intencion, $context.confianza, $context.caso, $context.clasificacion_valida.

const PERMITIDAS = ['derecho', 'deber', 'calculo', 'sensible', 'fuera_dominio'];
const CASOS = ['despido', 'acoso', 'accidente', 'menor_edad', 'otro'];
const REGLA_SENSIBLE = false; // v1: false. Activar en v2 solo si el recall de «sensible» queda bajo 0,95

let r = {};
try {
  const crudo = $context.get('clasificacion', '');
  if (crudo && typeof crudo === 'object') {
    r = crudo;
  } else {
    const s = String(crudo).replace(/```(?:json)?/gi, '').trim();
    const m = s.match(/\{[\s\S]*\}/);
    r = JSON.parse(m ? m[0] : s);
  }
} catch (e) {
  r = {};
}

let intencion = String(r.intencion || '').toLowerCase().trim();
let confianza = Number(r.confianza);
let caso = r.caso ? String(r.caso).toLowerCase().trim() : '';
const valida = PERMITIDAS.includes(intencion) && Number.isFinite(confianza);

if (!valida) {          // salida mal formada: se manda a Aclaración por baja confianza
  intencion = 'fuera_dominio';
  confianza = 0;
}
confianza = Math.min(1, Math.max(0, confianza));

// Regla de respaldo opcional: palabras clave que fuerzan «sensible» si el Clasificador no lo marcó.
// El despido no se fuerza cuando la intención es «calculo», porque ahí el despido es un dato del cálculo.
if (REGLA_SENSIBLE && intencion !== 'sensible') {
  const t = String($context.get('mensaje_limpio', '')).toLowerCase();
  const EDAD = '(1[0-7]|[89])';
  const NO_ANTIGUEDAD = '(?! (de (trabajar|laborar|servicio|experiencia|cotizar)|en (la|el|esta|este|mi|una|un)\\b|trabajando|laborando|cotizando))';
  const patrones = [
    ['acoso', /\bacos|hostig|manose|toquete/],
    ['accidente', /accident|\bme (cort[eé]|quem[eé]|ca[ií](go)?)(?![a-záéíóúñ])|lesion|lesión/],
    ['menor_edad', new RegExp('\\bsoy menor\\b|\\bsoy de ' + EDAD + '\\b|\\btengo ' + EDAD + ' y (trabajo|me)\\b|\\btengo ' + EDAD + ' a[nñ]os' + NO_ANTIGUEDAD)],
    ['despido', /me (echaron|despidieron|botaron|corrieron)/],
  ];
  for (const [c, re] of patrones) {
    if (c === 'despido' && intencion === 'calculo') continue;
    if (re.test(t)) { intencion = 'sensible'; caso = c; confianza = Math.max(confianza, 0.6); break; }
  }
}

if (intencion === 'sensible') {
  if (!CASOS.includes(caso)) caso = 'otro';
} else {
  caso = '';
}

$context.set('intencion', intencion);
$context.set('confianza', confianza);
$context.set('caso', caso);
$context.set('clasificacion_valida', valida);
