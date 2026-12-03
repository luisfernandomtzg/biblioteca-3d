// Puente con Python: carga Pyodide, copia el paquete `biblioteca` a su sistema de archivos
// y expone el Mostrador. La página no aplica ninguna regla: todo pasa por biblioteca/fachada.py.

const ARCHIVOS = ["__init__.py", "catalogo.py", "multas.py", "prestamos.py", "datos.py", "fachada.py"];
// Publicado en GitHub Pages el paquete queda junto a index.html; en local, un nivel arriba de web/.
const BASES = ["./biblioteca/", "../biblioteca/"];
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.27.2/full/";

async function leerArchivo(nombre) {
  for (const base of BASES) {
    const respuesta = await fetch(base + nombre, { cache: "no-cache" });
    if (respuesta.ok) return respuesta.text();
  }
  throw new Error(`No encontré biblioteca/${nombre}. ¿Abriste la página desde un servidor?`);
}

export async function iniciarPython(avisar) {
  if (typeof globalThis.loadPyodide !== "function") {
    throw new Error("No se pudo descargar Pyodide (¿sin internet?).");
  }
  avisar("Descargando Python para el navegador…");
  const py = await globalThis.loadPyodide({ indexURL: PYODIDE });

  avisar("Copiando el paquete biblioteca…");
  py.FS.mkdirTree("/app/biblioteca");
  const textos = await Promise.all(ARCHIVOS.map(leerArchivo));
  ARCHIVOS.forEach((nombre, i) => py.FS.writeFile(`/app/biblioteca/${nombre}`, textos[i]));

  avisar("Abriendo el mostrador…");
  py.runPython(`
import sys, json
sys.path.insert(0, "/app")
from biblioteca.fachada import Mostrador
mostrador = Mostrador()
`);
  const mostrador = py.globals.get("mostrador");
  const version = py.runPython("sys.version.split()[0]");

  return {
    version,
    estado() {
      return JSON.parse(py.runPython("json.dumps(mostrador.estado(), ensure_ascii=False)"));
    },
    ejecutar(accion, datos = {}) {
      return JSON.parse(mostrador.ejecutar_json(JSON.stringify({ accion, datos })));
    },
  };
}
