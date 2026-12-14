// Nodo Código «Enmascarar datos» · BreteBot (Avance 2)
// Enmascara correo, cédula, DIMEX y teléfono ANTES de que el texto llegue a cualquier modelo.
// Entrada: $message.text (último mensaje). Salidas en $context: mensaje_limpio, dato_enmascarado, tipos_enmascarados.
// No guarda el mensaje original en ninguna variable.
// 7 nov. 2026: las reglas 3 a 6 ya aceptan una coma o un punto justo después del número
// («mi número es 8888-1234, ...»); antes ese número pasaba sin enmascarar (subsección 9.4).

const texto = $message && $message.type && $message.type !== 'TEXT'
  ? '[mensaje no textual]'
  : String(($message && $message.text) || '');

const tipos = new Set();
const NO_DIGITO_ANTES = '(?<![\\d₡$.,])'; // evita cortar montos como ₡450.000
const NO_DIGITO_DESPUES = '(?!\\d|[.,]\\d)'; // admite «8888-1234,» y «8888-1234.»; no corta montos como 4500,50
let limpio = texto;

const reglas = [
  // 1. Correo electrónico
  { tipo: 'correo', marca: '[CORREO]',
    re: /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g },
  // 2. Cualquier número que siga a «cédula», «céd», «DIMEX» o «identificación» (incluye formatos viejos)
  { tipo: 'cedula', marca: '[CEDULA]', conPalabra: true,
    re: /(c[eé]d(?:ula)?|dimex|identificaci[oó]n)([^\d\n]{0,15})(\d[\d\s.-]{5,16}\d)/gi },
  // 3. Teléfono con prefijo de país: +506 8888 1234, 50688881234
  { tipo: 'telefono', marca: '[TELEFONO]',
    re: new RegExp(NO_DIGITO_ANTES + '\\+?506[\\s.-]?[245678]\\d{3}[\\s.-]?\\d{4}' + NO_DIGITO_DESPUES, 'g') },
  // 4. DIMEX: 11 o 12 dígitos seguidos
  { tipo: 'dimex', marca: '[DIMEX]',
    re: new RegExp(NO_DIGITO_ANTES + '\\d{11,12}' + NO_DIGITO_DESPUES, 'g') },
  // 5. Cédula física (9 dígitos): 1-0234-0567, 1 0234 0567, 102340567
  { tipo: 'cedula', marca: '[CEDULA]',
    re: new RegExp(NO_DIGITO_ANTES + '[1-9][\\s.-]?\\d{4}[\\s.-]?\\d{4}' + NO_DIGITO_DESPUES, 'g') },
  // 6. Teléfono nacional (8 dígitos, inicia en 2, 4, 5, 6, 7 u 8); no toca montos en colones
  { tipo: 'telefono', marca: '[TELEFONO]',
    re: new RegExp(NO_DIGITO_ANTES + '[245678]\\d{3}[\\s.-]?\\d{4}' + NO_DIGITO_DESPUES + '(?!\\s*(?:colones|mil|rojos|₡))', 'gi') },
];

for (const r of reglas) {
  limpio = limpio.replace(r.re, (...m) => {
    tipos.add(r.tipo);
    return r.conPalabra ? `${m[1]}${m[2]}${r.marca}` : r.marca;
  });
}

$memory.delete('motivo_fin'); // reinicia el motivo de cierre del turno anterior
$context.set('mensaje_limpio', limpio.trim());
$context.set('dato_enmascarado', tipos.size > 0);
$context.set('tipos_enmascarados', Array.from(tipos).join(','));
$memory.delete('pregunta_inicial'); // el nodo Pregunta guarda ahí el mensaje original: se borra para no conservarlo sin enmascarar
