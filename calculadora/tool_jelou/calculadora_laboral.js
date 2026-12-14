// Tool «Calculadora laboral» · nodo Código (JavaScript) · BreteBot Avance 2
// Misma lógica que calculadora/calculadora.py. Entradas ($input): tipo_calculo, salarios,
// fecha_ingreso, fecha_salida, motivo_salida, dias_pendientes, horas_extra, jornada,
// horas_diarias, dias_trabajados.
// Salida ($output): resultado, un texto JSON con monto, dias, desglose, articulo, anio_parametros,
// advertencias y error (Jelou espera una sola salida principal por Tool).
// Los parámetros legales van dentro de la Tool (copia de parametros_2026.json).

const PARAMS = {
  anio: 2026,
  divisorMensual: 30,
  aguinaldo: { divisor: 12, mesesMaximos: 12, articulo: 'Ley 2412, Ley de aguinaldo para la empresa privada' },
  preaviso: { dias: [7, 15, 30], articulo: 'Código de Trabajo, art. 28' },
  cesantia: {
    dias3a6: 7, dias6a12: 14, fraccionMeses: 6, topeAnios: 8, articulo: 'Código de Trabajo, art. 29',
    tabla: { 1: 19.5, 2: 20, 3: 20.5, 4: 21, 5: 21.24, 6: 21.5, 7: 22, 8: 22, 9: 22, 10: 21.5, 11: 21, 12: 20.5, 13: 20 },
  },
  baseMeses: 6,
  vacaciones: { semanasPeriodo: 50, diasPeriodoCompleto: 14, diasPorMes: 1, mesesPromedio: 12, articulo: 'Código de Trabajo, arts. 153 y 157' },
  jornadas: { horasDiarias: { diurna: 8, mixta: 7, nocturna: 6 }, horasMaximas: 12 },
  salarioHora: { articulo: 'Código de Trabajo, arts. 136 y 138; MTSS, salario diario = mensual / 30' },
  horasExtra: { recargo: 0.5, articulo: 'Código de Trabajo, arts. 139 y 140' },
  salarioProporcional: { articulo: 'MTSS, Temas laborales: salario diario = salario mensual / 30' },
};
const MOTIVOS = ['despido_con_responsabilidad', 'despido_sin_responsabilidad', 'renuncia', 'fin_contrato', 'sigue_trabajando'];
const DIA_MS = 86400000;

const redondear = (x) => Math.round((x + Number.EPSILON) * 100) / 100;

function aFecha(texto) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(texto || '').trim());
  if (!m) throw new Error('Fecha inválida (use AAAA-MM-DD): ' + texto);
  return Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3]));
}

function sumarMeses(ms, n) {
  const d = new Date(ms);
  const total = d.getUTCMonth() + n;
  const anio = d.getUTCFullYear() + Math.floor(total / 12);
  const mes = ((total % 12) + 12) % 12;
  const ultimo = new Date(Date.UTC(anio, mes + 1, 0)).getUTCDate();
  return Date.UTC(anio, mes, Math.min(d.getUTCDate(), ultimo));
}

function antiguedad(fechaIngreso, fechaSalida) {
  const ini = aFecha(fechaIngreso);
  const fin = aFecha(fechaSalida) + DIA_MS; // la fecha de salida cuenta completa
  if (fin <= ini) throw new Error('La fecha de salida no puede ser anterior a la de ingreso.');
  const a = new Date(ini), b = new Date(fin);
  let meses = (b.getUTCFullYear() - a.getUTCFullYear()) * 12 + (b.getUTCMonth() - a.getUTCMonth());
  while (meses > 0 && sumarMeses(ini, meses) > fin) meses -= 1;
  const anios = Math.floor(meses / 12);
  return {
    mesesTotales: meses, anios, mesesResto: meses % 12,
    diasResto: Math.round((fin - sumarMeses(ini, meses)) / DIA_MS),
    diasTotales: Math.round((fin - ini) / DIA_MS),
    inicioPeriodoActual: sumarMeses(ini, anios * 12), fin,
  };
}

function leerSalarios(valor) {
  if (valor === null || valor === undefined || valor === '') return [];
  let lista = valor;
  if (typeof valor === 'string') {
    lista = valor.split(/[;,|]/).filter((t) => t.trim() !== '')
      .map((t) => t.replace(/[₡¢\s]/g, '').replace(/\.(?=\d{3}(\D|$))/g, ''));
  }
  const nums = lista.map(Number);
  if (nums.some((n) => !Number.isFinite(n))) throw new Error('Hay un salario que no es un número.');
  if (nums.some((n) => n < 0)) throw new Error('Los salarios no pueden ser negativos.');
  return nums;
}

function promedioUltimos(salarios, n) {
  if (!salarios.length) throw new Error('Se necesita al menos un salario para calcular el promedio.');
  const ult = salarios.slice(-n);
  return ult.reduce((s, x) => s + x, 0) / ult.length;
}

function validarMotivo(m) {
  const v = String(m || '').trim().toLowerCase();
  if (!MOTIVOS.includes(v)) throw new Error('Motivo de salida no reconocido: ' + m);
  return v;
}

const resultado = (tipo, monto, dias, desglose, articulo, advertencias) => ({
  tipo_calculo: tipo, monto: redondear(monto), dias: dias === null ? null : redondear(dias),
  desglose, articulo, anio_parametros: PARAMS.anio, advertencias,
});

function aguinaldo(salarios) {
  const c = PARAMS.aguinaldo, sal = leerSalarios(salarios), adv = [];
  if (sal.length > c.mesesMaximos) throw new Error('El aguinaldo usa como máximo 12 salarios.');
  const total = sal.reduce((s, x) => s + x, 0);
  if (!sal.length) adv.push('No se indicaron salarios del período; el aguinaldo calculado es cero.');
  else if (sal.length < c.mesesMaximos) adv.push('Se trabajó menos de 12 meses del período: el aguinaldo es proporcional.');
  return resultado('aguinaldo', total / c.divisor, null,
    { meses_considerados: sal.length, suma_salarios: redondear(total), divisor: c.divisor }, c.articulo, adv);
}

function vacaciones(fechaIngreso, fechaSalida, salarios, diasPendientes) {
  const c = PARAMS.vacaciones, sal = leerSalarios(salarios), a = antiguedad(fechaIngreso, fechaSalida), adv = [];
  const pend = Number(diasPendientes || 0);
  if (pend < 0) throw new Error('Los días pendientes no pueden ser negativos.');
  const semanasActual = (a.fin - a.inicioPeriodoActual) / DIA_MS / 7;
  const diasAuto = semanasActual >= c.semanasPeriodo ? c.diasPeriodoCompleto : a.mesesResto * c.diasPorMes;
  if (a.anios >= 1 && pend === 0) adv.push('Se asumió que ya disfrutaste las vacaciones de los períodos completos anteriores; si no, indica los días pendientes (un período completo equivale a 14 días).');
  if (a.mesesTotales === 0 && a.diasTotales / 7 < c.semanasPeriodo) adv.push('Con menos de un mes completo no se acumulan días de vacaciones proporcionales.');
  const dias = diasAuto + pend, prom = promedioUltimos(sal, c.mesesPromedio);
  return resultado('vacaciones', prom * dias / PARAMS.divisorMensual, dias,
    { dias_periodo_actual: diasAuto, dias_pendientes: pend, salario_promedio: redondear(prom),
      salario_diario: redondear(prom / PARAMS.divisorMensual), meses_trabajados: a.mesesTotales }, c.articulo, adv);
}

function diasPreaviso(a) {
  const d = PARAMS.preaviso.dias;
  if (a.mesesTotales < 3) return 0;
  if (a.mesesTotales < 6 || (a.mesesTotales === 6 && a.diasResto === 0)) return d[0];
  if (a.mesesTotales < 12) return d[1];
  return d[2];
}

function preaviso(fechaIngreso, fechaSalida, salarios, motivoSalida) {
  const motivo = validarMotivo(motivoSalida), sal = leerSalarios(salarios), a = antiguedad(fechaIngreso, fechaSalida), adv = [];
  const dias = diasPreaviso(a), prom = promedioUltimos(sal, PARAMS.baseMeses);
  if (dias === 0) adv.push('Con menos de tres meses de trabajo no corresponde preaviso (período de prueba).');
  let monto = 0;
  if (motivo === 'despido_con_responsabilidad') {
    monto = prom * dias / PARAMS.divisorMensual;
    adv.push('Si la persona empleadora dio el aviso con anticipación y se trabajó ese tiempo, no se paga en dinero.');
  } else if (motivo === 'renuncia' && dias > 0) adv.push('Al renunciar, la persona trabajadora debe avisar con ' + dias + ' días de anticipación (art. 28).');
  else if (motivo === 'despido_sin_responsabilidad') adv.push('En un despido con justa causa no corresponde pagar preaviso.');
  else if (motivo === 'fin_contrato') adv.push('El preaviso solo aplica a contratos por tiempo indefinido.');
  else if (motivo === 'sigue_trabajando') adv.push('Cálculo informativo: el preaviso se paga solo si termina la relación con responsabilidad patronal.');
  return resultado('preaviso', monto, dias,
    { dias_preaviso: dias, salario_promedio_6_meses: redondear(prom), salario_diario: redondear(prom / PARAMS.divisorMensual),
      motivo_salida: motivo, meses_trabajados: a.mesesTotales }, PARAMS.preaviso.articulo, adv);
}

function diasCesantia(a) {
  const c = PARAMS.cesantia;
  if (a.mesesTotales < 3) return { dias: 0, comp: 0, pag: 0 };
  if (a.mesesTotales < 6 || (a.mesesTotales === 6 && a.diasResto === 0)) return { dias: c.dias3a6, comp: 0, pag: 0 };
  if (a.mesesTotales < 12) return { dias: c.dias6a12, comp: 0, pag: 0 };
  const fraccion = a.mesesResto > c.fraccionMeses || (a.mesesResto === c.fraccionMeses && a.diasResto > 0);
  const comp = a.anios + (fraccion ? 1 : 0);
  const pag = Math.min(comp, c.topeAnios);
  return { dias: c.tabla[Math.min(comp, 13)] * pag, comp, pag };
}

function cesantia(fechaIngreso, fechaSalida, salarios, motivoSalida) {
  const c = PARAMS.cesantia, motivo = validarMotivo(motivoSalida), sal = leerSalarios(salarios);
  const a = antiguedad(fechaIngreso, fechaSalida), adv = [], r = diasCesantia(a), prom = promedioUltimos(sal, PARAMS.baseMeses);
  if (a.mesesTotales < 3) adv.push('Con menos de tres meses de trabajo no corresponde cesantía.');
  if (r.comp > c.topeAnios) adv.push('La cesantía solo indemniza los últimos ocho años de relación laboral.');
  let monto = 0;
  if (motivo === 'despido_con_responsabilidad') monto = prom * r.dias / PARAMS.divisorMensual;
  else if (motivo === 'renuncia') adv.push('Por regla general, la renuncia no da derecho a cesantía; hay excepciones que conviene consultar al MTSS.');
  else if (motivo === 'despido_sin_responsabilidad') adv.push('En un despido con justa causa no corresponde cesantía.');
  else if (motivo === 'fin_contrato') adv.push('La cesantía de este cálculo aplica a contratos por tiempo indefinido.');
  else if (motivo === 'sigue_trabajando') adv.push('Cálculo informativo: la cesantía se paga solo si termina la relación con responsabilidad patronal.');
  return resultado('cesantia', monto, r.dias,
    { dias_cesantia: r.dias, anios_computables: r.comp, anios_pagados: r.pag, salario_promedio_6_meses: redondear(prom),
      salario_diario: redondear(prom / PARAMS.divisorMensual), motivo_salida: motivo, meses_trabajados: a.mesesTotales }, c.articulo, adv);
}

// ---- Salario por hora, horas extra y salario proporcional (propuestos en la Parte 3) ----
function leerNumero(valor, nombre, obligatorio = true) {
  if (valor === null || valor === undefined || (typeof valor === 'string' && valor.trim() === '')) {
    if (obligatorio) throw new Error('Falta el dato: ' + nombre + '.');
    return null;
  }
  const n = Number(String(valor).trim().replace(',', '.'));
  if (!Number.isFinite(n)) throw new Error('El dato ' + nombre + ' no es un número: ' + valor);
  if (n < 0) throw new Error('El dato ' + nombre + ' no puede ser negativo.');
  return n;
}

function salarioMensual(salarios, adv) {
  const sal = leerSalarios(salarios);
  if (!sal.length) throw new Error('Falta el dato: salario mensual.');
  if (sal.length > 1) adv.push('Se usó el salario mensual más reciente.');
  return sal[sal.length - 1];
}

function horasJornada(jornada, horasDiarias, adv) {
  const c = PARAMS.jornadas;
  let nombre = String(jornada || '').trim().toLowerCase();
  const sinPactadas = horasDiarias === null || horasDiarias === undefined || horasDiarias === '';
  if (!nombre) {
    nombre = 'diurna';
    if (sinPactadas) adv.push('No se indicó la jornada: se asumió jornada diurna de 8 horas.');
  }
  if (!(nombre in c.horasDiarias)) throw new Error('Jornada no reconocida: ' + jornada);
  const maximo = c.horasDiarias[nombre];
  const pactadas = leerNumero(horasDiarias, 'horas diarias', false);
  if (pactadas === null) return { nombre, horas: maximo };
  if (pactadas === 0 || pactadas > c.horasMaximas) throw new Error('Las horas diarias deben ser mayores que 0 y no pasar de 12.');
  if (pactadas > maximo) adv.push(pactadas + ' horas superan la jornada ' + nombre + ' ordinaria de ' + maximo + ' horas (arts. 136 y 138): las horas de más podrían ser extraordinarias.');
  else adv.push('Se usó la jornada pactada de ' + pactadas + ' horas por día.');
  return { nombre, horas: pactadas };
}

function salarioHora(salarios, jornada, horasDiarias) {
  const adv = [], mensual = salarioMensual(salarios, adv), j = horasJornada(jornada, horasDiarias, adv);
  const div = PARAMS.divisorMensual;
  return resultado('salario_hora', mensual / (div * j.horas), null,
    { salario_mensual: redondear(mensual), divisor_mensual: div, salario_diario: redondear(mensual / div),
      jornada: j.nombre, horas_por_dia: j.horas }, PARAMS.salarioHora.articulo, adv);
}

function horasExtra(salarios, horas, jornada, horasDiarias) {
  const adv = [], horasExt = leerNumero(horas, 'horas extra');
  if (horasExt === 0) throw new Error('Las horas extra deben ser mayores que 0.');
  const mensual = salarioMensual(salarios, adv), j = horasJornada(jornada, horasDiarias, adv);
  const div = PARAMS.divisorMensual, factor = 1 + PARAMS.horasExtra.recargo;
  adv.push('La jornada ordinaria más la extraordinaria no puede pasar de 12 horas en un día (art. 140).');
  adv.push('Si alguna de esas horas fue en un día feriado, se paga doble y no a tiempo y medio.');
  return resultado('horas_extra', (mensual * factor * horasExt) / (div * j.horas), null,
    { salario_mensual: redondear(mensual), jornada: j.nombre, horas_por_dia: j.horas,
      salario_hora: redondear(mensual / (div * j.horas)), factor,
      valor_hora_extra: redondear((mensual * factor) / (div * j.horas)), horas_extra: horasExt },
    PARAMS.horasExtra.articulo, adv);
}

function salarioProporcional(salarios, diasTrabajados) {
  const adv = [], dias = leerNumero(diasTrabajados, 'días trabajados');
  if (dias === 0) throw new Error('Los días trabajados deben ser mayores que 0.');
  const mensual = salarioMensual(salarios, adv), div = PARAMS.divisorMensual;
  if (dias > div) adv.push('Más de 30 días: el cálculo supone el mismo salario mensual en todo el período.');
  return resultado('salario_proporcional', (mensual * dias) / div, dias,
    { salario_mensual: redondear(mensual), divisor_mensual: div, salario_diario: redondear(mensual / div),
      dias_trabajados: dias }, PARAMS.salarioProporcional.articulo, adv);
}

function calcular(e) {
  const tipo = String(e.tipo_calculo || '').trim().toLowerCase();
  const motivo = e.motivo_salida || 'despido_con_responsabilidad';
  if (tipo === 'aguinaldo') return aguinaldo(e.salarios);
  if (tipo === 'vacaciones') return vacaciones(e.fecha_ingreso, e.fecha_salida, e.salarios, e.dias_pendientes);
  if (tipo === 'preaviso') return preaviso(e.fecha_ingreso, e.fecha_salida, e.salarios, motivo);
  if (tipo === 'cesantia') return cesantia(e.fecha_ingreso, e.fecha_salida, e.salarios, motivo);
  if (tipo === 'salario_hora') return salarioHora(e.salarios, e.jornada, e.horas_diarias);
  if (tipo === 'horas_extra') return horasExtra(e.salarios, e.horas_extra, e.jornada, e.horas_diarias);
  if (tipo === 'salario_proporcional') return salarioProporcional(e.salarios, e.dias_trabajados);
  throw new Error('Tipo de cálculo no reconocido: ' + e.tipo_calculo);
}

// ---- Ejecución dentro de Jelou (en Node.js este bloque no corre) ----
if (typeof $input !== 'undefined' && typeof $output !== 'undefined') {
  let salida;
  try {
    const r = calcular({
      tipo_calculo: $input.get('tipo_calculo', ''),
      salarios: $input.get('salarios', ''),
      fecha_ingreso: $input.get('fecha_ingreso', ''),
      fecha_salida: $input.get('fecha_salida', ''),
      motivo_salida: $input.get('motivo_salida', 'despido_con_responsabilidad'),
      dias_pendientes: $input.get('dias_pendientes', 0),
      horas_extra: $input.get('horas_extra', ''),
      jornada: $input.get('jornada', ''),
      horas_diarias: $input.get('horas_diarias', ''),
      dias_trabajados: $input.get('dias_trabajados', ''),
    });
    salida = { monto: r.monto, dias: r.dias, desglose: r.desglose, articulo: r.articulo,
      anio_parametros: r.anio_parametros, advertencias: r.advertencias.join(' '), error: '' };
  } catch (err) {
    salida = { monto: null, dias: null, desglose: null, articulo: '', anio_parametros: PARAMS.anio,
      advertencias: '', error: String((err && err.message) || err) };
  }
  $output.set('resultado', JSON.stringify(salida));
}

if (typeof module !== 'undefined' && module.exports) module.exports = { calcular, antiguedad, sumarMeses, leerSalarios };
