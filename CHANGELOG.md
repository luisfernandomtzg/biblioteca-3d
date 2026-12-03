# Cambios

## 1.0.0 · 2026-12-03
- Mostrador 3D (`web/`): sala con seis estantes, estado de cada libro por color y posición,
  ficha con acciones, socios con adeudo, bitácora y avance de fecha.
- `biblioteca/fachada.py`: el `Mostrador`, contrato JSON entre la interfaz y las reglas.
- `biblioteca/datos.py`: acervo de 24 libros, 4 socios y la situación de apertura.
- Categoría por libro; listados de libros y socios en el catálogo; `prestamo_activo` público.
- Publicación en GitHub Pages con pruebas previas en Python 3.11 y 3.12.
- 11 pruebas nuevas (31 en total).

## 0.9.0 · 2026-11-18
- Primera versión: catálogo, préstamos, devoluciones y multas, `demo.py` y 20 pruebas.
