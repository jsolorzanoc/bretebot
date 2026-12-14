#!/bin/sh
# Une las partes del documento en documento/entrega_final.md, en orden.
# Uso: sh documento/ensamblar.sh && python documento/construir_documento.py
set -e
cd "$(dirname "$0")/.."
P=documento/partes
TMP=documento/entrega_final.md.tmp
{
  printf '::indice\n\n::salto\n\n'
  for f in 01_secciones_1_a_8 02a_evaluacion_metodo 02b_resultados 02b2_robustez 02c_optimizacion \
           03a_seccion_10 03b_secciones_11_a_13 03c_conclusiones; do
    cat "$P/$f.md"; printf '\n\n'
  done
  printf '::salto\n\n'; cat "$P/90_referencias.md"
  printf '\n\n::salto\n\n'; cat "$P/95_anexos.md"
} > "$TMP"
mv "$TMP" documento/entrega_final.md
echo "documento/entrega_final.md: $(wc -l < documento/entrega_final.md) líneas"
