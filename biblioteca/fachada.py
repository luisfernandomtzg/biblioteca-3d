"""El mostrador: la única puerta entre la interfaz (web 3D o consola) y las reglas de la biblioteca.

La interfaz no decide nada. Manda una acción con sus datos, el mostrador la aplica con el
catálogo, los préstamos y las multas, y regresa si se pudo, el mensaje para la persona del
mostrador y el estado completo para volver a dibujar. Todo lo que cruza es JSON.
"""

import json
from datetime import timedelta

from biblioteca.catalogo import ErrorBiblioteca
from biblioteca.datos import CATEGORIAS, FECHA_DE_APERTURA, armar_biblioteca
from biblioteca.multas import MULTA_POR_DIA, TOPE_MULTA_POR_LIBRO, calcular_multa
from biblioteca.prestamos import DIAS_PRESTAMO, MAX_LIBROS_POR_SOCIO

MAX_DIAS_POR_AVANCE = 60


class Mostrador:
    """Atiende las acciones de la interfaz sobre una biblioteca en memoria."""

    def __init__(self, hoy=FECHA_DE_APERTURA):
        self._catalogo, self._multas, self._servicio = armar_biblioteca()
        self._hoy = hoy
        self._acciones = {
            "prestar": self._prestar,
            "devolver": self._devolver,
            "apartar": self._apartar,
            "liberar": self._liberar,
            "pagar": self._pagar,
            "avanzar": self._avanzar,
            "reiniciar": self._reiniciar,
        }

    @property
    def hoy(self):
        """La fecha que el mostrador usa para prestar, devolver y calcular retrasos."""
        return self._hoy

    def ejecutar(self, accion, datos=None):
        """Aplica una acción y regresa {ok, mensaje, estado}."""
        manejador = self._acciones.get(accion)
        if manejador is None:
            return self._respuesta(False, f"Acción desconocida: {accion}.")
        try:
            mensaje = manejador(datos or {})
        except ErrorBiblioteca as error:
            return self._respuesta(False, str(error))
        except KeyError as faltante:
            return self._respuesta(False, f"Falta el dato {faltante} para «{accion}».")
        return self._respuesta(True, mensaje)

    def ejecutar_json(self, texto):
        """Lo mismo que ejecutar, pero recibe y regresa texto JSON (para el navegador)."""
        try:
            pedido = json.loads(texto)
        except json.JSONDecodeError:
            return json.dumps(self._respuesta(False, "El pedido no es JSON válido."))
        respuesta = self.ejecutar(pedido.get("accion", ""), pedido.get("datos"))
        return json.dumps(respuesta, ensure_ascii=False)

    def estado(self):
        """Fotografía completa de la biblioteca para dibujarla."""
        return {
            "hoy": self._hoy.isoformat(),
            "categorias": list(CATEGORIAS),
            "reglas": {
                "max_libros_por_socio": MAX_LIBROS_POR_SOCIO,
                "dias_prestamo": DIAS_PRESTAMO,
                "multa_por_dia": MULTA_POR_DIA,
                "tope_multa_por_libro": TOPE_MULTA_POR_LIBRO,
            },
            "libros": [self._libro(libro) for libro in self._catalogo.libros()],
            "socios": [self._socio(socio) for socio in self._catalogo.socios()],
        }

    def _respuesta(self, ok, mensaje):
        return {"ok": ok, "mensaje": mensaje, "estado": self.estado()}

    def _libro(self, libro):
        prestamo = self._servicio.prestamo_activo(libro.codigo)
        ficha = {
            "codigo": libro.codigo,
            "titulo": libro.titulo,
            "autor": libro.autor,
            "categoria": libro.categoria,
            "es_consulta": libro.es_consulta,
            "apartado_por": libro.apartado_por,
            "estado": "disponible",
            "socio": None,
            "vence": None,
            "multa_si_regresa_hoy": 0,
        }
        if libro.es_consulta:
            ficha["estado"] = "consulta"
        elif prestamo is not None:
            multa = calcular_multa(prestamo.fecha_limite, self._hoy)
            ficha.update(
                estado="vencido" if multa else "prestado",
                socio=prestamo.numero_socio,
                vence=prestamo.fecha_limite.isoformat(),
                multa_si_regresa_hoy=multa,
            )
        elif libro.apartado_por is not None:
            ficha["estado"] = "apartado"
        return ficha

    def _socio(self, socio):
        return {
            "numero": socio.numero,
            "nombre": socio.nombre,
            "prestados": [
                prestamo.codigo_libro for prestamo in self._servicio.activos_de(socio.numero)
            ],
            "adeudo": self._multas.total_pendiente(socio.numero),
            "resumen": self._servicio.resumen_socio(socio.numero),
        }

    def _prestar(self, datos):
        prestamo = self._servicio.prestar(datos["socio"], datos["libro"], self._hoy)
        nombre = self._catalogo.obtener_socio(prestamo.numero_socio).nombre
        return f"{prestamo.codigo_libro} prestado a {nombre}; regresa a más tardar el {prestamo.fecha_limite}."

    def _devolver(self, datos):
        codigo = datos["libro"]
        prestamo = self._servicio.prestamo_activo(codigo)
        if prestamo is None:
            raise ErrorBiblioteca(f"El libro {codigo} no está prestado.")
        multa = self._servicio.devolver(prestamo.numero_socio, codigo, self._hoy)
        if multa:
            return f"{codigo} devuelto con retraso: multa de {multa} pesos."
        return f"{codigo} devuelto a tiempo, sin multa."

    def _apartar(self, datos):
        libro = self._catalogo.apartar(datos["socio"], datos["libro"])
        return f"{libro.codigo} apartado para el socio {libro.apartado_por}."

    def _liberar(self, datos):
        self._catalogo.liberar_apartado(datos["libro"])
        return f"{datos['libro']} ya no está apartado."

    def _pagar(self, datos):
        cobrado = self._multas.pagar_todas(datos["socio"])
        if not cobrado:
            return f"El socio {datos['socio']} no debía nada."
        return f"Se cobraron {cobrado} pesos al socio {datos['socio']}."

    def _avanzar(self, datos):
        dias = int(datos.get("dias", 1))
        if not 1 <= dias <= MAX_DIAS_POR_AVANCE:
            raise ErrorBiblioteca(f"Solo se puede avanzar de 1 a {MAX_DIAS_POR_AVANCE} días.")
        self._hoy += timedelta(days=dias)
        return f"Ahora es {self._hoy}."

    def _reiniciar(self, _datos):
        self.__init__()
        return "La biblioteca volvió a su estado de apertura."
