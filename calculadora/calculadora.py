"""Calculadora laboral de BreteBot (Avance 2).

Implementación de referencia en Python de los siete cálculos de la ruta de cálculo:
aguinaldo, vacaciones, preaviso, cesantía, salario por hora, horas extra y salario
proporcional (estos tres últimos, propuestos en la Parte 3). La Tool «Calculadora laboral»
de Jelou (tool_jelou/calculadora_laboral.js) replica esta lógica y debe dar los mismos montos.

Reglas y fuentes (ver parametros_2026.json):
- Aguinaldo: suma de salarios ordinarios y extraordinarios del 1 de diciembre al 30 de
  noviembre, dividida entre 12 (Ley 2412; MTSS, s. f., Temas laborales).
- Preaviso: 7 días (3 a 6 meses), 15 días (más de 6 meses y menos de 1 año) y 30 días
  (1 año o más) (Código de Trabajo, art. 28).
- Cesantía: 7 días (3 a 6 meses), 14 días (más de 6 meses y menos de 1 año) y, desde un
  año, días por año según la tabla del art. 29, con tope de ocho años.
- Base de preaviso y cesantía: promedio de los últimos seis meses (art. 30).
- Vacaciones: dos semanas por cada cincuenta semanas; si la relación termina antes, un
  día por mes trabajado; salario diario = promedio mensual / 30 (arts. 153 y 157; MTSS).
- Salario por hora: salario mensual / 30 / horas de la jornada ordinaria diaria
  (diurna 8, mixta 7, nocturna 6; arts. 136 y 138; MTSS) o de la jornada pactada.
- Horas extra: cada hora se paga a tiempo y medio (hora ordinaria más 50 %, art. 139);
  la jornada ordinaria más la extraordinaria no pasa de 12 horas por día (art. 140).
- Salario proporcional: salario diario (mensual / 30) por días trabajados (MTSS).

Convenciones:
- La fecha de salida es el último día trabajado (se cuenta completa).
- Los salarios son montos mensuales brutos en colones (un pago quincenal se suma por mes).
  Salario por hora, horas extra y salario proporcional usan el salario mensual más reciente.
- Los montos se redondean a dos decimales, mitad hacia arriba.
- El modelo de lenguaje nunca calcula: solo llama a esta lógica y explica el resultado.
"""
from __future__ import annotations

import calendar
import json
import re
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Iterable

RUTA_PARAMETROS = Path(__file__).with_name("parametros_2026.json")
MOTIVOS = {
    "despido_con_responsabilidad",   # despido sin justa causa
    "despido_sin_responsabilidad",   # despido por falta grave (justa causa)
    "renuncia",
    "fin_contrato",                  # vencimiento de un contrato a plazo
    "sigue_trabajando",
}
TIPOS = {"aguinaldo", "vacaciones", "preaviso", "cesantia", "salario_hora", "horas_extra", "salario_proporcional"}


# ----------------------------------------------------------------- utilidades
def cargar_parametros(ruta: Path | str = RUTA_PARAMETROS) -> dict:
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def redondear(valor: Decimal | float | int) -> Decimal:
    return Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def a_fecha(valor: date | str) -> date:
    if isinstance(valor, date):
        return valor
    return datetime.strptime(str(valor).strip(), "%Y-%m-%d").date()


def leer_salarios(valor: Iterable | str | None) -> list[Decimal]:
    """Acepta una lista de números o un texto como «350000, 360000» o «₡350.000; ₡360.000»."""
    if valor is None or valor == "":
        return []
    if isinstance(valor, str):
        tokens = [t for t in re.split(r"[;,|]", valor) if t.strip()]
        limpios = []
        for t in tokens:
            t = re.sub(r"[₡¢\s]", "", t)
            t = re.sub(r"\.(?=\d{3}(\D|$))", "", t)  # puntos de miles
            limpios.append(t)
        valor = limpios
    salarios = [Decimal(str(v)) for v in valor]
    if any(s < 0 for s in salarios):
        raise ValueError("Los salarios no pueden ser negativos.")
    return salarios


def sumar_meses(d: date, n: int) -> date:
    """Suma n meses; si el día no existe en el mes destino, usa el último día del mes."""
    mes = d.month - 1 + n
    anio = d.year + mes // 12
    mes = mes % 12 + 1
    dia = min(d.day, calendar.monthrange(anio, mes)[1])
    return date(anio, mes, dia)


def antiguedad(fecha_ingreso: date | str, fecha_salida: date | str) -> dict:
    """Tiempo trabajado con la fecha de salida incluida: meses completos y días sobrantes."""
    ini = a_fecha(fecha_ingreso)
    fin = a_fecha(fecha_salida) + timedelta(days=1)  # fin exclusivo
    if fin <= ini:
        raise ValueError("La fecha de salida no puede ser anterior a la de ingreso.")
    meses = (fin.year - ini.year) * 12 + (fin.month - ini.month)
    while meses > 0 and sumar_meses(ini, meses) > fin:
        meses -= 1
    dias = (fin - sumar_meses(ini, meses)).days
    return {
        "meses_totales": meses,
        "anios": meses // 12,
        "meses_resto": meses % 12,
        "dias_resto": dias,
        "dias_totales": (fin - ini).days,
        "inicio_periodo_actual": sumar_meses(ini, (meses // 12) * 12),
        "fin_exclusivo": fin,
    }


def promedio_ultimos(salarios: list[Decimal], n: int) -> Decimal:
    if not salarios:
        raise ValueError("Se necesita al menos un salario para calcular el promedio.")
    ultimos = salarios[-n:]
    return sum(ultimos) / Decimal(len(ultimos))


def resultado(tipo, monto, dias, desglose, articulo, anio, advertencias) -> dict:
    return {
        "tipo_calculo": tipo,
        "monto": float(redondear(monto)),
        "dias": None if dias is None else float(redondear(dias)),
        "desglose": desglose,
        "articulo": articulo,
        "anio_parametros": anio,
        "advertencias": advertencias,
    }


# ----------------------------------------------------------------- cálculos
def calcular_aguinaldo(salarios, params: dict | None = None) -> dict:
    p = params or cargar_parametros()
    cfg = p["aguinaldo"]
    sal = leer_salarios(salarios)
    adv: list[str] = []
    if len(sal) > cfg["meses_maximos"]:
        raise ValueError("El aguinaldo usa como máximo 12 salarios (1 de diciembre a 30 de noviembre).")
    if not sal:
        adv.append("No se indicaron salarios del período; el aguinaldo calculado es cero.")
        total = Decimal(0)
    else:
        total = sum(sal)
        if len(sal) < cfg["meses_maximos"]:
            adv.append("Se trabajó menos de 12 meses del período: el aguinaldo es proporcional.")
    monto = total / Decimal(cfg["divisor"])
    desglose = {"meses_considerados": len(sal), "suma_salarios": float(redondear(total)),
                "divisor": cfg["divisor"], "periodo": cfg["periodo"]}
    return resultado("aguinaldo", monto, None, desglose, cfg["articulo"], p["anio"], adv)


def calcular_vacaciones(fecha_ingreso, fecha_salida, salarios, dias_pendientes=0,
                        params: dict | None = None) -> dict:
    p = params or cargar_parametros()
    cfg = p["vacaciones"]
    sal = leer_salarios(salarios)
    a = antiguedad(fecha_ingreso, fecha_salida)
    pendientes = Decimal(str(dias_pendientes or 0))
    if pendientes < 0:
        raise ValueError("Los días pendientes no pueden ser negativos.")
    adv: list[str] = []
    semanas_totales = Decimal(a["dias_totales"]) / 7
    dias_periodo_actual = (a["fin_exclusivo"] - a["inicio_periodo_actual"]).days
    semanas_periodo_actual = Decimal(dias_periodo_actual) / 7
    if semanas_periodo_actual >= cfg["semanas_periodo"]:
        dias_auto = Decimal(cfg["dias_pago_periodo_completo"])
        regla = "período de 50 semanas completo sin disfrutar: 14 días de salario"
    else:
        dias_auto = Decimal(a["meses_resto"] * cfg["dias_por_mes_proporcional"])
        regla = "proporcional: un día por cada mes completo del período en curso"
    if a["anios"] >= 1 and pendientes == 0:
        adv.append("Se asumió que ya disfrutaste las vacaciones de los períodos completos anteriores; "
                   "si no, indica los días pendientes (un período completo equivale a 14 días).")
    if a["meses_totales"] == 0 and semanas_totales < cfg["semanas_periodo"]:
        adv.append("Con menos de un mes completo no se acumulan días de vacaciones proporcionales.")
    dias = dias_auto + pendientes
    prom = promedio_ultimos(sal, cfg["meses_promedio"])
    divisor = Decimal(p["salario_diario"]["divisor_mensual"])
    monto = prom * dias / divisor
    desglose = {"dias_periodo_actual": float(dias_auto), "dias_pendientes": float(pendientes),
                "regla": regla, "salario_promedio": float(redondear(prom)),
                "salario_diario": float(redondear(prom / divisor)),
                "meses_trabajados": a["meses_totales"]}
    return resultado("vacaciones", monto, dias, desglose, cfg["articulo"], p["anio"], adv)


def _validar_motivo(motivo: str) -> str:
    m = (motivo or "").strip().lower()
    if m not in MOTIVOS:
        raise ValueError(f"Motivo de salida no reconocido: {motivo!r}. Opciones: {sorted(MOTIVOS)}")
    return m


def _dias_preaviso(a: dict, tramos: list[dict]) -> int:
    meses, dias = a["meses_totales"], a["dias_resto"]
    if meses < tramos[0]["desde_meses"]:
        return 0
    if meses < 6 or (meses == 6 and dias == 0):
        return tramos[0]["dias"]
    if meses < 12:
        return tramos[1]["dias"]
    return tramos[2]["dias"]


def calcular_preaviso(fecha_ingreso, fecha_salida, salarios, motivo_salida,
                      params: dict | None = None) -> dict:
    p = params or cargar_parametros()
    cfg = p["preaviso"]
    motivo = _validar_motivo(motivo_salida)
    sal = leer_salarios(salarios)
    a = antiguedad(fecha_ingreso, fecha_salida)
    dias = Decimal(_dias_preaviso(a, cfg["tramos"]))
    adv: list[str] = []
    if dias == 0:
        adv.append("Con menos de tres meses de trabajo no corresponde preaviso (período de prueba).")
    prom = promedio_ultimos(sal, p["base_preaviso_cesantia"]["meses_promedio"])
    divisor = Decimal(p["salario_diario"]["divisor_mensual"])
    if motivo == "despido_con_responsabilidad":
        monto = prom * dias / divisor
        adv.append("Si la persona empleadora dio el aviso con anticipación y se trabajó ese tiempo, no se paga en dinero.")
    else:
        monto = Decimal(0)
        if motivo == "renuncia" and dias > 0:
            adv.append(f"Al renunciar, la persona trabajadora debe avisar con {int(dias)} días de anticipación (art. 28).")
        elif motivo == "despido_sin_responsabilidad":
            adv.append("En un despido con justa causa no corresponde pagar preaviso.")
        elif motivo == "fin_contrato":
            adv.append("El preaviso solo aplica a contratos por tiempo indefinido.")
        elif motivo == "sigue_trabajando":
            adv.append("Cálculo informativo: el preaviso se paga solo si termina la relación con responsabilidad patronal.")
    desglose = {"dias_preaviso": int(dias), "salario_promedio_6_meses": float(redondear(prom)),
                "salario_diario": float(redondear(prom / divisor)), "motivo_salida": motivo,
                "meses_trabajados": a["meses_totales"], "dias_extra": a["dias_resto"]}
    return resultado("preaviso", monto, dias, desglose, cfg["articulo"], p["anio"], adv)


def _dias_cesantia(a: dict, cfg: dict) -> tuple[Decimal, int, int]:
    meses, dias = a["meses_totales"], a["dias_resto"]
    if meses < 3:
        return Decimal(0), 0, 0
    if meses < 6 or (meses == 6 and dias == 0):
        return Decimal(str(cfg["dias_3_a_6_meses"])), 0, 0
    if meses < 12:
        return Decimal(str(cfg["dias_6_a_12_meses"])), 0, 0
    anios = a["anios"]
    resto = a["meses_resto"]
    fraccion = resto > cfg["fraccion_que_suma_un_anio_meses"] or (
        resto == cfg["fraccion_que_suma_un_anio_meses"] and a["dias_resto"] > 0)
    anios_computables = anios + (1 if fraccion else 0)
    clave = str(min(anios_computables, 13))
    por_anio = Decimal(str(cfg["tabla_dias_por_anio"][clave]))
    anios_pagados = min(anios_computables, cfg["tope_anios"])
    return por_anio * anios_pagados, anios_computables, anios_pagados


def calcular_cesantia(fecha_ingreso, fecha_salida, salarios, motivo_salida,
                      params: dict | None = None) -> dict:
    p = params or cargar_parametros()
    cfg = p["cesantia"]
    motivo = _validar_motivo(motivo_salida)
    sal = leer_salarios(salarios)
    a = antiguedad(fecha_ingreso, fecha_salida)
    dias, anios_comp, anios_pag = _dias_cesantia(a, cfg)
    adv: list[str] = []
    if a["meses_totales"] < 3:
        adv.append("Con menos de tres meses de trabajo no corresponde cesantía.")
    if anios_comp > cfg["tope_anios"]:
        adv.append("La cesantía solo indemniza los últimos ocho años de relación laboral.")
    prom = promedio_ultimos(sal, p["base_preaviso_cesantia"]["meses_promedio"])
    divisor = Decimal(p["salario_diario"]["divisor_mensual"])
    if motivo == "despido_con_responsabilidad":
        monto = prom * dias / divisor
    else:
        monto = Decimal(0)
        if motivo == "renuncia":
            adv.append("Por regla general, la renuncia no da derecho a cesantía; hay excepciones que conviene consultar al MTSS.")
        elif motivo == "despido_sin_responsabilidad":
            adv.append("En un despido con justa causa no corresponde cesantía.")
        elif motivo == "fin_contrato":
            adv.append("La cesantía de este cálculo aplica a contratos por tiempo indefinido.")
        elif motivo == "sigue_trabajando":
            adv.append("Cálculo informativo: la cesantía se paga solo si termina la relación con responsabilidad patronal.")
    desglose = {"dias_cesantia": float(dias), "anios_computables": anios_comp, "anios_pagados": anios_pag,
                "salario_promedio_6_meses": float(redondear(prom)),
                "salario_diario": float(redondear(prom / divisor)), "motivo_salida": motivo,
                "meses_trabajados": a["meses_totales"]}
    return resultado("cesantia", monto, dias, desglose, cfg["articulo"], p["anio"], adv)


# ----------------------------------------------------- salario por hora, horas extra y proporcional
def leer_numero(valor, nombre: str, obligatorio: bool = True) -> Decimal | None:
    """Convierte un número (acepta coma decimal: «2,5»). Rechaza negativos y textos no numéricos."""
    if valor is None or (isinstance(valor, str) and valor.strip() == ""):
        if obligatorio:
            raise ValueError(f"Falta el dato: {nombre}.")
        return None
    texto = str(valor).strip().replace(",", ".")
    try:
        numero = Decimal(texto)
    except Exception as exc:  # noqa: BLE001
        raise ValueError(f"El dato {nombre} no es un número: {valor!r}.") from exc
    if numero < 0:
        raise ValueError(f"El dato {nombre} no puede ser negativo.")
    return numero


def _salario_mensual(salarios, adv: list[str]) -> Decimal:
    sal = leer_salarios(salarios)
    if not sal:
        raise ValueError("Falta el dato: salario mensual.")
    if len(sal) > 1:
        adv.append("Se usó el salario mensual más reciente.")
    return sal[-1]


def _horas_jornada(jornada, horas_diarias, p: dict, adv: list[str]) -> tuple[str, Decimal]:
    cfg = p["jornadas"]
    nombre = (jornada or "").strip().lower()
    if not nombre:
        nombre = "diurna"
        if horas_diarias in (None, ""):
            adv.append("No se indicó la jornada: se asumió jornada diurna de 8 horas.")
    if nombre not in cfg["horas_diarias"]:
        raise ValueError(f"Jornada no reconocida: {jornada!r}. Opciones: {sorted(cfg['horas_diarias'])}")
    maximo = Decimal(cfg["horas_diarias"][nombre])
    pactadas = leer_numero(horas_diarias, "horas diarias", obligatorio=False)
    if pactadas is None:
        return nombre, maximo
    if pactadas == 0 or pactadas > cfg["horas_diarias_maximas"]:
        raise ValueError("Las horas diarias deben ser mayores que 0 y no pasar de 12.")
    if pactadas > maximo:
        adv.append(f"{pactadas} horas superan la jornada {nombre} ordinaria de {maximo} horas (arts. 136 y 138): "
                   "las horas de más podrían ser extraordinarias.")
    else:
        adv.append(f"Se usó la jornada pactada de {pactadas} horas por día.")
    return nombre, pactadas


def calcular_salario_hora(salarios, jornada=None, horas_diarias=None, params: dict | None = None) -> dict:
    p = params or cargar_parametros()
    adv: list[str] = []
    mensual = _salario_mensual(salarios, adv)
    nombre, horas = _horas_jornada(jornada, horas_diarias, p, adv)
    divisor = Decimal(p["salario_diario"]["divisor_mensual"])
    hora = mensual / (divisor * horas)
    desglose = {"salario_mensual": float(redondear(mensual)), "divisor_mensual": int(divisor),
                "salario_diario": float(redondear(mensual / divisor)), "jornada": nombre,
                "horas_por_dia": float(horas)}
    return resultado("salario_hora", hora, None, desglose, p["salario_hora"]["articulo"], p["anio"], adv)


def calcular_horas_extra(salarios, horas_extra, jornada=None, horas_diarias=None,
                         params: dict | None = None) -> dict:
    p = params or cargar_parametros()
    cfg = p["horas_extra"]
    adv: list[str] = []
    horas_ext = leer_numero(horas_extra, "horas extra")
    if horas_ext == 0:
        raise ValueError("Las horas extra deben ser mayores que 0.")
    mensual = _salario_mensual(salarios, adv)
    nombre, horas = _horas_jornada(jornada, horas_diarias, p, adv)
    divisor = Decimal(p["salario_diario"]["divisor_mensual"])
    factor = 1 + Decimal(str(cfg["recargo"]))
    monto = mensual * factor * horas_ext / (divisor * horas)
    adv.append("La jornada ordinaria más la extraordinaria no puede pasar de 12 horas en un día (art. 140).")
    adv.append("Si alguna de esas horas fue en un día feriado, se paga doble y no a tiempo y medio.")
    desglose = {"salario_mensual": float(redondear(mensual)), "jornada": nombre, "horas_por_dia": float(horas),
                "salario_hora": float(redondear(mensual / (divisor * horas))), "factor": float(factor),
                "valor_hora_extra": float(redondear(mensual * factor / (divisor * horas))),
                "horas_extra": float(horas_ext)}
    return resultado("horas_extra", monto, None, desglose, cfg["articulo"], p["anio"], adv)


def calcular_salario_proporcional(salarios, dias_trabajados, params: dict | None = None) -> dict:
    p = params or cargar_parametros()
    adv: list[str] = []
    dias = leer_numero(dias_trabajados, "días trabajados")
    if dias == 0:
        raise ValueError("Los días trabajados deben ser mayores que 0.")
    mensual = _salario_mensual(salarios, adv)
    divisor = Decimal(p["salario_diario"]["divisor_mensual"])
    if dias > divisor:
        adv.append("Más de 30 días: el cálculo supone el mismo salario mensual en todo el período.")
    monto = mensual * dias / divisor
    desglose = {"salario_mensual": float(redondear(mensual)), "divisor_mensual": int(divisor),
                "salario_diario": float(redondear(mensual / divisor)), "dias_trabajados": float(dias)}
    return resultado("salario_proporcional", monto, dias, desglose,
                     p["salario_proporcional"]["articulo"], p["anio"], adv)


def calcular(tipo_calculo: str, salarios=None, fecha_ingreso=None, fecha_salida=None,
             motivo_salida="despido_con_responsabilidad", dias_pendientes=0,
             horas_extra=None, jornada=None, horas_diarias=None, dias_trabajados=None,
             params: dict | None = None) -> dict:
    """Punto de entrada con la misma firma que la Tool de Jelou."""
    tipo = (tipo_calculo or "").strip().lower()
    if tipo not in TIPOS:
        raise ValueError(f"Tipo de cálculo no reconocido: {tipo_calculo!r}. Opciones: {sorted(TIPOS)}")
    if tipo == "aguinaldo":
        return calcular_aguinaldo(salarios, params)
    if tipo == "vacaciones":
        return calcular_vacaciones(fecha_ingreso, fecha_salida, salarios, dias_pendientes, params)
    if tipo == "preaviso":
        return calcular_preaviso(fecha_ingreso, fecha_salida, salarios, motivo_salida, params)
    if tipo == "cesantia":
        return calcular_cesantia(fecha_ingreso, fecha_salida, salarios, motivo_salida, params)
    if tipo == "salario_hora":
        return calcular_salario_hora(salarios, jornada, horas_diarias, params)
    if tipo == "horas_extra":
        return calcular_horas_extra(salarios, horas_extra, jornada, horas_diarias, params)
    return calcular_salario_proporcional(salarios, dias_trabajados, params)


if __name__ == "__main__":  # ejemplo rápido: python calculadora.py
    print(json.dumps(calcular("aguinaldo", salarios=[250000] + [270000] * 11), ensure_ascii=False, indent=2))
