# Biblioteca 3D

[![Pruebas y publicación](https://github.com/luisfernandomtzg/biblioteca-3d/actions/workflows/ci.yml/badge.svg)](https://github.com/luisfernandomtzg/biblioteca-3d/actions/workflows/ci.yml)

Sistema de préstamos, devoluciones y multas de una biblioteca escolar, con un **mostrador en 3D**
que se usa desde el navegador.

**Pruébalo:** https://luisfernandomtzg.github.io/biblioteca-3d/

Las reglas de la biblioteca viven en un paquete de Python (`biblioteca/`). La interfaz 3D no
duplica ninguna: carga ese mismo paquete en el navegador con [Pyodide](https://pyodide.org) y le
pregunta todo al `Mostrador`. Si una regla cambia en Python, la página la obedece sin tocar el
JavaScript.

## Qué hace

- Lleva el catálogo (24 libros en 6 categorías) y los socios.
- Presta y recibe libros con fecha límite de 14 días.
- Cobra 5 pesos por día de retraso, con tope de 100 por libro, y bloquea a quien debe.
- Aparta libros para un socio; los de consulta nunca salen.
- En 3D: cada libro muestra su estado con color y posición (en estante, prestado, vencido,
  apartado, consulta); se puede avanzar la fecha para ver vencer los préstamos.

La documentación del negocio (reglas, requerimientos y casos de uso) está en
[`DOCUMENTACION.md`](DOCUMENTACION.md).

## Cómo correrlo

Requiere Python 3.11 o 3.12.

```bash
python -m pip install -r requirements-dev.txt
python demo.py            # recorrido en consola
python -m pytest -q       # 31 pruebas
```

La interfaz 3D, en local (necesita internet para three.js y Pyodide):

```bash
python -m http.server 8000
# abre http://localhost:8000/web/
```

## Estructura

```
biblioteca/          reglas de negocio (Python, sin dependencias)
  catalogo.py        libros, socios, búsqueda y apartados
  prestamos.py       préstamos y devoluciones
  multas.py          cálculo y registro de multas
  datos.py           acervo inicial y situación de apertura
  fachada.py         Mostrador: la única puerta entre la interfaz y las reglas (JSON)
web/                 interfaz 3D (HTML, CSS y JavaScript; three.js y Pyodide desde CDN)
tests/               pruebas de pytest
docs/                arquitectura, manual de usuario y decisiones (ADR)
demo.py              recorrido de demostración en consola
```

## Documentación

| Documento | Para qué |
|---|---|
| [`DOCUMENTACION.md`](DOCUMENTACION.md) | qué hace el sistema: reglas, requerimientos y casos de uso |
| [`docs/arquitectura.md`](docs/arquitectura.md) | cómo está construido y por qué |
| [`docs/manual-de-usuario.md`](docs/manual-de-usuario.md) | cómo se usa el mostrador 3D |
| [`docs/decisiones/`](docs/decisiones/) | decisiones de arquitectura (ADR) |
| [`CHANGELOG.md`](CHANGELOG.md) | versiones |

## Publicación

Cada push a `main` corre las pruebas en Python 3.11 y 3.12 y, si pasan, publica `web/` junto con el
paquete `biblioteca/` en GitHub Pages (`.github/workflows/ci.yml`). Si las pruebas fallan, no se
publica.

## Origen

Proyecto de Luis Fernando Martínez González para *Ingeniería de Software para Sistemas
Inteligentes* (ESCOM-IPN, 2026). Se usa también como proyecto de prueba del analizador de código
**Sentinels**. Los socios, números y préstamos son inventados; los títulos y autores son obras
reales.

Licencia MIT.
