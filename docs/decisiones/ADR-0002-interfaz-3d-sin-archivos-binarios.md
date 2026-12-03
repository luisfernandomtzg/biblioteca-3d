# ADR-0002 · Interfaz 3D sin archivos binarios en el repositorio

- **Estado:** aceptada · 3-dic-2026
- **Contexto:** el repositorio se analiza con herramientas que rechazan contenido binario (imágenes,
  modelos, fuentes) y conviene que todo el proyecto sea texto revisable en un diff.
- **Decisión:** la escena se arma con geometría de three.js; las texturas (madera del piso, lomos con
  el título) se dibujan en un `<canvas>` al cargar; el ícono es un SVG en línea; la tipografía es la del
  sistema. three.js y Pyodide se cargan desde jsDelivr con versión fija (`three@0.170.0`, `pyodide v0.27.2`).
- **Consecuencias:** el repositorio pesa unos KB y todo se puede leer; el aspecto depende de lo que se
  pueda dibujar con código.
- **Comprobación:** `git ls-files | xargs grep -lI .` lista todos los archivos (ninguno es binario).
