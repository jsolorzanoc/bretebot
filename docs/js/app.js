// Interfaz de la página de BreteBot. La lógica de cálculo vive en calculadora_laboral.js,
// copia exacta de calculadora/tool_jelou/calculadora_laboral.js (la Tool del bot en Jelou).
(function () {
  'use strict';

  var NUMERO_WHATSAPP = '13239183195';
  var EJEMPLOS = [
    'cuantos dias de vacaciones me tocan si tengo un año?',
    'cuanto me toca de aguinaldo si gane 300 mil todo el año',
    'si renuncio tengo que avisar con tiempo?',
    'a cuanto me deben pagar la hora extra',
    'me pueden pagar menos del salario minimo?',
    'me despidieron sin explicacion, que hago?',
  ];

  var NOMBRES = {
    aguinaldo: 'Aguinaldo', vacaciones: 'Vacaciones', preaviso: 'Preaviso', cesantia: 'Cesantía',
    horas_extra: 'Horas extra', salario_hora: 'Salario por hora', salario_proporcional: 'Salario por días trabajados',
  };
  var ETIQUETAS = {
    meses_considerados: 'Meses considerados', suma_salarios: 'Suma de salarios', divisor: 'Divisor',
    dias_periodo_actual: 'Días del período actual', dias_pendientes: 'Días pendientes', salario_promedio: 'Salario promedio',
    salario_diario: 'Salario diario', meses_trabajados: 'Meses trabajados', dias_preaviso: 'Días de preaviso',
    salario_promedio_6_meses: 'Promedio de los últimos 6 meses', motivo_salida: 'Motivo de salida',
    dias_cesantia: 'Días de cesantía', anios_computables: 'Años computables', anios_pagados: 'Años pagados',
    salario_mensual: 'Salario mensual', divisor_mensual: 'Divisor mensual', jornada: 'Jornada', horas_por_dia: 'Horas por día',
    salario_hora: 'Salario por hora', factor: 'Factor', valor_hora_extra: 'Valor de la hora extra', horas_extra: 'Horas extra',
    dias_trabajados: 'Días trabajados',
  };
  var MONEDA = ['suma_salarios', 'salario_promedio', 'salario_diario', 'salario_promedio_6_meses', 'salario_mensual',
    'salario_hora', 'valor_hora_extra'];

  var colones = new Intl.NumberFormat('es-CR', { style: 'currency', currency: 'CRC', minimumFractionDigits: 2 });

  function enlaceWhatsapp(texto) {
    return 'https://wa.me/' + NUMERO_WHATSAPP + '?text=' + encodeURIComponent(texto);
  }

  function pintarEjemplos() {
    var lista = document.getElementById('lista-ejemplos');
    EJEMPLOS.forEach(function (texto) {
      var li = document.createElement('li');
      var a = document.createElement('a');
      a.href = enlaceWhatsapp(texto);
      a.target = '_blank';
      a.rel = 'noopener';
      a.textContent = texto;
      li.appendChild(a);
      lista.appendChild(li);
    });
  }

  function mostrarCampos() {
    var tipo = document.getElementById('tipo').value;
    document.querySelectorAll('[data-para]').forEach(function (el) {
      el.hidden = el.getAttribute('data-para').split(' ').indexOf(tipo) === -1;
    });
    var ayuda = document.getElementById('ayuda-salarios');
    ayuda.textContent = {
      aguinaldo: 'Escribe el salario de cada mes del período (diciembre a noviembre) separado por comas, o usa el atajo de abajo.',
      vacaciones: 'Si tu salario cambió, escribe los de los últimos meses separados por comas: se promedian hasta 12.',
      preaviso: 'Si tu salario cambió, escribe los de los últimos meses separados por comas: se promedian los últimos 6.',
      cesantia: 'Si tu salario cambió, escribe los de los últimos meses separados por comas: se promedian los últimos 6.',
    }[tipo] || 'Un solo monto: tu salario mensual bruto.';
    document.getElementById('resultado').hidden = true;
  }

  function rellenarSalarios() {
    var campo = document.getElementById('salarios');
    var base = campo.value.split(/[;,|]/)[0].trim();
    var n = Math.max(1, Math.min(12, parseInt(document.getElementById('meses-iguales').value, 10) || 12));
    if (!base) { campo.focus(); return; }
    campo.value = Array(n).fill(base).join(', ');
  }

  function valor(id) { return document.getElementById(id).value; }

  function formatear(clave, v) {
    if (v === null || v === undefined) return '';
    if (MONEDA.indexOf(clave) !== -1) return colones.format(v);
    if (clave === 'motivo_salida') {
      var op = document.querySelector('#motivo_salida option[value="' + v + '"]');
      return op ? op.textContent : v;
    }
    return String(v);
  }

  function nodo(tag, clase, texto) {
    var el = document.createElement(tag);
    if (clase) el.className = clase;
    if (texto !== undefined) el.textContent = texto;
    return el;
  }

  function calcularDesdeFormulario(evento) {
    evento.preventDefault();
    var tipo = valor('tipo');
    var caja = document.getElementById('resultado');
    caja.replaceChildren();
    caja.classList.remove('con-error');
    try {
      var r = window.calcular({
        tipo_calculo: tipo,
        salarios: valor('salarios'),
        fecha_ingreso: valor('fecha_ingreso'),
        fecha_salida: valor('fecha_salida'),
        motivo_salida: valor('motivo_salida'),
        dias_pendientes: valor('dias_pendientes'),
        horas_extra: valor('horas_extra'),
        jornada: valor('jornada'),
        horas_diarias: valor('horas_diarias'),
        dias_trabajados: valor('dias_trabajados'),
      });
      caja.appendChild(nodo('h3', '', NOMBRES[tipo] + ' (orientativo)'));
      caja.appendChild(nodo('p', 'monto', colones.format(r.monto)));
      if (r.dias !== null) caja.appendChild(nodo('p', '', 'Días considerados: ' + r.dias));
      var dl = nodo('dl');
      Object.keys(r.desglose).forEach(function (k) {
        dl.appendChild(nodo('dt', '', ETIQUETAS[k] || k));
        dl.appendChild(nodo('dd', '', formatear(k, r.desglose[k])));
      });
      caja.appendChild(dl);
      caja.appendChild(nodo('p', '', 'Fundamento: ' + r.articulo + ' · parámetros ' + r.anio_parametros + '.'));
      if (r.advertencias.length) {
        var ul = nodo('ul', 'advertencias');
        r.advertencias.forEach(function (a) { ul.appendChild(nodo('li', '', a)); });
        caja.appendChild(ul);
      }
      caja.appendChild(nodo('p', 'pie-resultado',
        'Es un cálculo orientativo, no asesoría legal. Puedes confirmarlo con el MTSS al 800-TRABAJO (800-872-2256).'));
    } catch (err) {
      caja.classList.add('con-error');
      caja.appendChild(nodo('h3', '', 'No se pudo calcular'));
      caja.appendChild(nodo('p', '', String((err && err.message) || err)));
    }
    caja.hidden = false;
    caja.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  document.addEventListener('DOMContentLoaded', function () {
    pintarEjemplos();
    mostrarCampos();
    document.getElementById('tipo').addEventListener('change', mostrarCampos);
    document.getElementById('rellenar').addEventListener('click', rellenarSalarios);
    document.getElementById('form-calculo').addEventListener('submit', calcularDesdeFormulario);
  });
})();
