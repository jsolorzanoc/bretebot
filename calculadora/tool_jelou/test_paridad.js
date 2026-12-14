// Prueba de paridad: corre en Node.js los mismos casos de casos_prueba.json que usa pytest.
// Uso: node test_paridad.js   (desde calculadora/tool_jelou)
const path = require('path');
const fs = require('fs');
const { calcular } = require('./calculadora_laboral.js');

const datos = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'casos_prueba.json'), 'utf8'));
let ok = 0, fallas = 0;
const filas = [];
for (const c of datos.casos) {
  const r = calcular({ tipo_calculo: c.tipo, ...c.entrada });
  const bienMonto = Math.abs(r.monto - c.esperado.monto) < 0.005;
  const bienDias = !('dias' in c.esperado) || Math.abs(r.dias - c.esperado.dias) < 0.005;
  const paso = bienMonto && bienDias;
  paso ? ok++ : fallas++;
  filas.push(`${paso ? 'PASA ' : 'FALLA'} ${c.id.padEnd(4)} ${c.tipo.padEnd(20)} esperado=${c.esperado.monto.toFixed(2).padStart(12)} obtenido=${r.monto.toFixed(2).padStart(12)}`);
}
for (const e of datos.errores_esperados) {
  let lanzo = false;
  try { calcular({ tipo_calculo: e.tipo, ...e.entrada }); } catch (err) { lanzo = true; }
  lanzo ? ok++ : fallas++;
  filas.push(`${lanzo ? 'PASA ' : 'FALLA'} ${e.id.padEnd(4)} error esperado: ${e.descripcion}`);
}
console.log(filas.join('\n'));
console.log(`\nResultado: ${ok} pasan, ${fallas} fallan (Node.js ${process.version})`);
process.exit(fallas ? 1 : 0);
