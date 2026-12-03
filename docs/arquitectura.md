# Arquitectura

## En una frase

Un paquete de Python sin dependencias guarda todas las reglas; una página estática las usa a través
de un único objeto, el `Mostrador`, cargando ese mismo paquete en el navegador.

## Contexto

```mermaid
flowchart LR
    persona["Persona del mostrador"] -->|usa en el navegador| sitio["Biblioteca 3D<br/>(GitHub Pages)"]
    sitio -->|descarga| cdn["jsDelivr<br/>three.js · Pyodide"]
    dev["Quien mantiene"] -->|push a main| gh["GitHub Actions<br/>pruebas → publicación"]
    gh --> sitio
```

## Contenedores y capas

```mermaid
flowchart TB
    subgraph Navegador
        ui["web/app.js<br/>escena 3D, panel, bitácora"] --> puente["web/python.js<br/>puente con Pyodide"]
        puente -->|JSON| fachada
        subgraph Pyodide["Python 3.12 en WebAssembly"]
            fachada["biblioteca/fachada.py<br/>Mostrador"] --> prestamos["prestamos.py"]
            fachada --> catalogo["catalogo.py"]
            fachada --> multas["multas.py"]
            prestamos --> catalogo
            prestamos --> multas
            fachada --> datos["datos.py<br/>acervo inicial"]
        end
    end
```

| Capa | Archivo | Qué puede hacer | Qué no |
|---|---|---|---|
| Interfaz | `web/app.js` | dibujar, animar, mandar acciones | decidir si un préstamo procede |
| Puente | `web/python.js` | cargar Pyodide y el paquete, traducir JSON | guardar estado propio |
| Fachada | `biblioteca/fachada.py` | recibir una acción, aplicarla, regresar el estado | tener reglas propias |
| Dominio | `catalogo.py`, `prestamos.py`, `multas.py` | aplicar las reglas | saber que existe una interfaz |

**Regla de dependencias:** el dominio no importa la fachada ni nada de la web; la fachada solo
importa el dominio; la web solo habla con la fachada. Por eso `demo.py` y las pruebas usan el mismo
código que la página.

## Contrato del Mostrador

Pedido: `{"accion": "<nombre>", "datos": {...}}` → respuesta: `{"ok": bool, "mensaje": str, "estado": {...}}`.

| Acción | Datos | Efecto |
|---|---|---|
| `prestar` | `socio`, `libro` | registra el préstamo con fecha límite (14 días) |
| `devolver` | `libro` | cierra el préstamo y anota la multa si llegó tarde |
| `apartar` | `socio`, `libro` | aparta el libro para ese socio |
| `liberar` | `libro` | quita el apartado |
| `pagar` | `socio` | cobra todas las multas pendientes del socio |
| `avanzar` | `dias` (1–60) | mueve la fecha del mostrador |
| `reiniciar` | — | vuelve a la situación de apertura |

El `estado` trae la fecha, las reglas vigentes, cada libro con su estado
(`disponible`, `prestado`, `vencido`, `apartado`, `consulta`) y cada socio con sus préstamos y su adeudo.
Un rechazo de negocio regresa `ok: false` con el mensaje tal cual para la persona; nunca una excepción.

## Datos

Todo vive en memoria (diccionarios y listas de Python). Recargar la página o llamar a `reiniciar`
vuelve al acervo de `datos.py`. No hay base de datos, cuentas ni red más allá de descargar las
bibliotecas.

## Publicación

`.github/workflows/ci.yml`: en cada push a `main` corre `pytest` y `demo.py` en Python 3.11 y 3.12;
si pasan, arma `_site/` con `web/` y `biblioteca/*.py` y lo publica en GitHub Pages.

## Límites conocidos

- La primera carga descarga Pyodide (unos 10 MB, se queda en caché del navegador).
- Sin internet la página no abre: three.js y Pyodide vienen de un CDN.
- El estado no se guarda entre visitas.
