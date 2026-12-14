"""Versión de la Figura 14 para la diapositiva de resultados (proyector).

Mismos datos que la Figura 14 del documento (datos/tabla18_resultados_por_version.csv),
en barras horizontales con letra grande. Solo cambia la disposición; el documento usa la figura original.
Uso: python diagramas/fuente/figura14_presentacion.py
"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager

AQUI = Path(__file__).parent
RAIZ = AQUI.parent.parent
SALIDA = AQUI.parent / "png" / "figura14_presentacion.png"

TINTA = "#233e64"
GRIS = "#c9d3e0"
COLORES = {"v1": "#9dbbe0", "v2": "#4f7fb8", "v3": "#1b3358"}
META = "#c0392b"

# Métrica de la Tabla 18 -> rótulo de la diapositiva, en el orden en que se lee.
METRICAS = [
    ("Exactitud legal (correctas)", "Respuestas correctas"),
    ("Abstenciones innecesarias", "Abstenciones innecesarias\n(menos es mejor)"),
    ("Cálculo: montos correctos", "Montos correctos"),
    ("Abstención: deriva cuando debe", "Derivó cuando debía"),
    ("Enrutamiento: recall sensible", "Casos sensibles detectados"),
    ("Enrutamiento: F1 macro", "F1 del Clasificador"),
    ("Cita válida", "Cita válida"),
    ("Cita correcta", "Cita del artículo esperado"),
]

familias = {f.name for f in font_manager.fontManager.ttflist}
fuente = next((f for f in ("Montserrat", "Avenir Next", "Helvetica Neue", "Arial") if f in familias), "DejaVu Sans")
plt.rcParams.update({"font.family": fuente, "text.color": TINTA, "axes.labelcolor": TINTA,
                     "xtick.color": TINTA, "ytick.color": TINTA})

t18 = pd.read_csv(RAIZ / "datos" / "tabla18_resultados_por_version.csv")
versiones = ["v1", "v2", "v3"]
faltan = [(v, m) for v in versiones for m, _ in METRICAS if t18[(t18.version == v) & (t18.metrica == m)].empty]
assert not faltan, f"tabla18 no trae: {faltan}"


def valor(version, metrica):
    return float(t18[(t18.version == version) & (t18.metrica == metrica)].valor.iloc[0])


def meta(metrica):
    texto = t18[t18.metrica == metrica].meta.iloc[0]
    return float(re.search(r"[\d.]+", texto).group())


fig, ax = plt.subplots(figsize=(9.1, 7.0))
alto = 0.26
for i, (metrica, _) in enumerate(METRICAS):
    for j, v in enumerate(versiones):
        y = i + (j - 1) * alto
        x = 100 * valor(v, metrica)
        ax.barh(y, x, height=alto, color=COLORES[v], edgecolor="white", linewidth=1.5, zorder=2)
        if v == "v3":
            ax.text(x + 1.5, y, f"{x:.0f} %", va="center", ha="left", fontsize=15, fontweight="bold", color=TINTA, zorder=4)
    m = 100 * meta(metrica)
    # La meta va encima de las barras v1 y v2 y termina donde empieza la fila de la v3,
    # que lleva la cifra: así no tapa ninguna cifra ni hace ver una barra más corta.
    ax.plot([m, m], [i - 1.85 * alto, i + 0.35 * alto], color=META, linestyle=(0, (3, 2)), linewidth=2.5, zorder=3)

ax.set_yticks(range(len(METRICAS)), [r for _, r in METRICAS], fontsize=16)
ax.invert_yaxis()
ax.set_xlim(0, 122)
ax.set_xticks([0, 25, 50, 75, 100], ["0 %", "25 %", "50 %", "75 %", "100 %"], fontsize=14)
ax.grid(axis="x", color=GRIS, linewidth=1, zorder=0)
ax.tick_params(axis="y", length=0, pad=10)
ax.tick_params(axis="x", length=0)
for lado in ("top", "right", "left"):
    ax.spines[lado].set_visible(False)
ax.spines["bottom"].set_color(GRIS)

marcas = [plt.Rectangle((0, 0), 1, 1, color=COLORES[v]) for v in versiones]
marcas.append(plt.Line2D([0], [0], color=META, linestyle=(0, (3, 2)), linewidth=2.5))
ax.legend(marcas, ["v1", "v2", "v3", "Meta"], loc="lower center", bbox_to_anchor=(0.42, 1.0), ncol=4,
          frameon=False, fontsize=16, handlelength=1.4, columnspacing=1.6)

fig.tight_layout()
SALIDA.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(SALIDA, dpi=200, facecolor="white")
print("escrito", SALIDA.relative_to(RAIZ), "· fuente", fuente)
