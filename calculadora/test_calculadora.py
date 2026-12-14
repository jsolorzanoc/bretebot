"""Pruebas unitarias de la calculadora laboral de BreteBot.

Uso:  pytest -v test_calculadora.py
Los casos están en casos_prueba.json para que la Tool de Jelou (JavaScript) use exactamente
los mismos (ver tool_jelou/test_paridad.js).
"""
import json
from pathlib import Path

import pytest

from calculadora import antiguedad, calcular, cargar_parametros, sumar_meses
from datetime import date

AQUI = Path(__file__).parent
DATOS = json.loads((AQUI / "casos_prueba.json").read_text(encoding="utf-8"))
PARAMS = cargar_parametros()


@pytest.mark.parametrize("caso", DATOS["casos"], ids=[c["id"] for c in DATOS["casos"]])
def test_caso(caso):
    r = calcular(caso["tipo"], params=PARAMS, **caso["entrada"])
    assert r["monto"] == pytest.approx(caso["esperado"]["monto"], abs=0.005)
    if "dias" in caso["esperado"]:
        assert r["dias"] == pytest.approx(caso["esperado"]["dias"], abs=0.005)
    assert r["articulo"], "todo resultado debe citar su fundamento"
    assert r["anio_parametros"] == 2026


@pytest.mark.parametrize("caso", DATOS["errores_esperados"], ids=[c["id"] for c in DATOS["errores_esperados"]])
def test_errores(caso):
    with pytest.raises(ValueError):
        calcular(caso["tipo"], params=PARAMS, **caso["entrada"])


def test_sumar_meses_fin_de_mes():
    assert sumar_meses(date(2026, 1, 31), 1) == date(2026, 2, 28)
    assert sumar_meses(date(2024, 1, 31), 1) == date(2024, 2, 29)


def test_antiguedad_incluye_el_dia_de_salida():
    a = antiguedad("2026-01-01", "2026-03-31")
    assert (a["meses_totales"], a["dias_resto"]) == (3, 0)


def test_horas_extra_avisan_limite_y_feriados():
    r = calcular("horas_extra", params=PARAMS, salarios=[300000, 480000], horas_extra=2, jornada="diurna")
    assert r["desglose"]["salario_mensual"] == 480000  # usa el salario más reciente
    texto = " ".join(r["advertencias"])
    assert "12 horas" in texto and "feriado" in texto and "más reciente" in texto


def test_preaviso_y_cesantia_no_se_pagan_en_renuncia():
    entrada = dict(fecha_ingreso="2023-01-01", fecha_salida="2025-12-31", salarios=[400000] * 6, motivo_salida="renuncia")
    assert calcular("preaviso", params=PARAMS, **entrada)["monto"] == 0
    assert calcular("cesantia", params=PARAMS, **entrada)["monto"] == 0
