# ADR-0001 · Las reglas corren en Python dentro del navegador (Pyodide)

- **Estado:** aceptada · 3-dic-2026
- **Contexto:** el sistema ya existía como paquete de Python con 20 pruebas. Hacía falta una interfaz
  publicada sin servidor propio (GitHub Pages solo sirve archivos estáticos).
- **Opciones:**
  1. Reescribir las reglas en JavaScript → dos copias de cada regla que se pueden contradecir.
  2. API en Python en un servidor (FastAPI en Render o similar) → costo, arranque en frío y otra pieza que cuidar.
  3. **Cargar el mismo paquete en el navegador con Pyodide** y hablar con él por JSON.
- **Decisión:** opción 3. La página solo dibuja; toda decisión la toma `biblioteca/fachada.py`.
- **Consecuencias:** una sola fuente de verdad para las reglas, probada con `pytest`; sin servidor.
  A cambio, la primera carga descarga ~10 MB y la página necesita internet.
- **Comprobación:** `web/app.js` no contiene ninguno de los números de las reglas (3 libros, 14 días,
  5 pesos, 100 pesos) salvo los que recibe en `estado.reglas`; las pruebas de `tests/test_fachada.py`
  ejercitan las mismas acciones que manda la página.
- **Evidencia:** 31 pruebas en verde en Python 3.11 y 3.12 (CI) antes de cada publicación.
