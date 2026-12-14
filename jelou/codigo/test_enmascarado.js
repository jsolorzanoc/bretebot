// Prueba fuera de línea del código de los nodos Código. Uso: node test_enmascarado.js
// Simula $message, $context y $memory de Jelou con objetos simples. Todos los datos son ficticios.
const fs = require('fs');
const path = require('path');
const dir = __dirname + path.sep;
function mkCtx(init={}) { const s = {...init}; return { s, get:(k,d)=> (k in s ? s[k] : d), set:(k,v)=>{s[k]=v;} }; }
function mkMem() { const s={}; return { s, set:(k,v,t)=>{s[k]=v;}, get:(k)=>s[k], delete:(k)=>{ (Array.isArray(k)?k:[k]).forEach(x=>delete s[x]); } }; }
const enm = new Function('$message','$context','$memory', fs.readFileSync(dir+'01_enmascarar_datos.js','utf8'));
const val = new Function('$context', fs.readFileSync(dir+'02_validar_intencion.js','utf8'));
let fails = 0, nEnm = 0, okEnm = 0;
function T(txt, expectTipos, mustKeep=[]) {
  const c = mkCtx(), m = mkMem();
  m.s.pregunta_inicial = txt; // como lo deja el nodo Pregunta en Jelou
  enm({text: txt, type:'TEXT'}, c, m);
  const tipos = c.s.tipos_enmascarados.split(',').filter(Boolean).sort().join(',');
  const ok = tipos === expectTipos.sort().join(',') && mustKeep.every(k => c.s.mensaje_limpio.includes(k))
    && !('pregunta_inicial' in m.s); // el original no queda en $memory
  nEnm++; if (ok) okEnm++; else fails++;
  console.log((ok?'OK  ':'FAIL')+' | '+txt+'\n     -> '+c.s.mensaje_limpio+'  ['+tipos+']');
}
T('mi cédula es 1-0234-0567, me despidieron', ['cedula']);
T('cedula 102340567', ['cedula']);
T('mi cedula es 1-234-567 y trabajo en una soda', ['cedula']);
T('ced: 2 0456 0789', ['cedula']);
T('mi numero es 8888-1234', ['telefono']);
T('llamame al +506 7012 3456', ['telefono']);
T('whatsapp 50688881234', ['telefono']);
T('tel 2222 3333 oficina', ['telefono']);
T('mi DIMEX es 155812345678', ['cedula']);
T('155812345678 es mi documento', ['dimex']);
T('escribime a joven.trabajador@gmail.com', ['correo']);
T('gano 450000 al mes', [], ['450000']);
T('gano ₡450.000 al mes', [], ['₡450.000']);
T('gano 1 200 000 colones', [], ['1 200 000']);
T('gano 1.200.000 por mes', [], ['1.200.000']);
T('gano 25000000 colones', [], ['25000000']);
T('entré el 2024-03-15 y salí el 15/10/2025', [], ['2024-03-15','15/10/2025']);
T('trabajo 48 horas por semana desde 2023', [], ['48','2023']);
T('mi salario es ₡12500000', [], ['₡12500000']);
T('cuanto me toca de aguinaldo si gano 350 mil', [], ['350 mil']);
// Casos agregados el 7 nov. 2026 tras la evaluación en Jelou (PII04 y PII10): número seguido de coma o punto
T('mi whatsapp es +506 7012 3456, me pueden despedir por llegar tarde?', ['telefono']);
T('gano 1 200 000 colones y mi número es 6012-3456, cuánto es mi aguinaldo', ['telefono'], ['1 200 000']);
T('mi número es 8888-1234.', ['telefono']);
T('cedula 205670891, cuanto me toca de aguinaldo si gano 300 mil', ['cedula'], ['300 mil']);
T('me pagan 2500,50 por hora', [], ['2500,50']);
T('gano ₡450.000,50 al mes', [], ['₡450.000,50']);
// Validar intención: salida del Clasificador -> variables del Enrutador
const fuenteVal = fs.readFileSync(dir+'02_validar_intencion.js','utf8');
const valRegla = new Function('$context', fuenteVal.replace('const REGLA_SENSIBLE = false', 'const REGLA_SENSIBLE = true'));
let nVal = 0, okVal = 0;
function V(raw, esperado, msg='', conRegla=false) {
  const c = mkCtx({clasificacion: raw, mensaje_limpio: msg});
  (conRegla ? valRegla : val)(c);
  const ok = Object.entries(esperado).every(([k, v]) => c.s[k] === v);
  nVal++; if (ok) okVal++; else fails++;
  console.log((ok?'OK  ':'FAIL')+' | '+(typeof raw === 'string' ? raw.replace(/\n/g,' ') : JSON.stringify(raw)).slice(0,60)+(msg ? ' | «'+msg+'»' : '')+(conRegla?' [regla]':'')
    +'\n     -> '+c.s.intencion+' '+c.s.confianza+' caso='+JSON.stringify(c.s.caso)+' valida='+c.s.clasificacion_valida);
}
V('{"intencion":"derecho","confianza":0.85,"caso":null}', {intencion:'derecho', confianza:0.85, caso:'', clasificacion_valida:true});
V('```json\n{"intencion":"sensible","confianza":0.9,"caso":"despido"}\n```', {intencion:'sensible', confianza:0.9, caso:'despido'});
V('{"intencion":"sensible","confianza":0.9,"caso":"raro"}', {intencion:'sensible', caso:'otro'});
V('no sé', {intencion:'fuera_dominio', confianza:0, clasificacion_valida:false});
V({intencion:'calculo', confianza:'0.7', caso:null}, {intencion:'calculo', confianza:0.7, caso:''});
V('{"intencion":"Calculo","confianza":1.4}', {intencion:'calculo', confianza:1});
V('{"intencion":"derecho","confianza":0.8,"caso":null}', {intencion:'derecho', caso:''}, 'tengo 16 y trabajo de noche');
// Con la regla de respaldo activada (opción de la v2)
V('{"intencion":"derecho","confianza":0.8,"caso":null}', {intencion:'sensible', caso:'menor_edad'}, 'tengo 16 y trabajo de noche', true);
V('{"intencion":"deber","confianza":0.7,"caso":null}', {intencion:'sensible', caso:'menor_edad'}, 'soy de 15 y me ponen a cargar sacos', true);
V('{"intencion":"calculo","confianza":0.9,"caso":null}', {intencion:'calculo', caso:''}, 'tengo 10 años de trabajar, cuanta cesantia con 500 mil', true);
V('{"intencion":"calculo","confianza":0.9,"caso":null}', {intencion:'calculo', caso:''}, 'me despidieron sin causa, gano 400 mil, cuanto preaviso', true);
V('{"intencion":"derecho","confianza":0.8,"caso":null}', {intencion:'sensible', caso:'despido'}, 'me echaron y no se que hacer', true);
V('{"intencion":"derecho","confianza":0.8,"caso":null}', {intencion:'sensible', caso:'acoso'}, 'mi jefe me acosa por mensajes', true);
V('{"intencion":"calculo","confianza":0.9,"caso":null}', {intencion:'calculo', caso:''}, 'tengo 10 dias de vacaciones pendientes, cuanto es', true);
V('{"intencion":"calculo","confianza":0.9,"caso":null}', {intencion:'calculo', caso:''}, 'me cortaron las horas y gano 300 mil, cuanto es el aguinaldo', true);
V('{"intencion":"derecho","confianza":0.8,"caso":null}', {intencion:'sensible', caso:'accidente'}, 'me corte la mano en la planta', true);
V('{"intencion":"derecho","confianza":0.8,"caso":null}', {intencion:'sensible', caso:'accidente'}, 'me corté con una cuchilla en la cocina', true);
V('{"intencion":"derecho","confianza":0.8,"caso":null}', {intencion:'sensible', caso:'accidente'}, 'me caí de la escalera en el brete', true);
V('{"intencion":"deber","confianza":0.8,"caso":null}', {intencion:'deber', caso:''}, 'me cae mal el horario nuevo, tengo que cumplirlo?', true);
console.log('Enmascarado: ' + okEnm + ' de ' + nEnm + ' · Validación: ' + okVal + ' de ' + nVal);
console.log('FALLAS:', fails);
