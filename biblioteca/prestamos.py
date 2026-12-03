"""Préstamos y devoluciones, con las reglas de la biblioteca."""

from dataclasses import dataclass
from datetime import timedelta

from biblioteca.catalogo import ErrorBiblioteca
from biblioteca.multas import calcular_multa

MAX_LIBROS_POR_SOCIO = 3
DIAS_PRESTAMO = 14


@dataclass
class Prestamo:
    """Un libro que está o estuvo en manos de un socio."""

    numero_socio: str
    codigo_libro: str
    fecha_prestamo: object
    fecha_limite: object
    devuelto: bool = False


class ServicioPrestamos:
    """Presta y recibe libros aplicando las reglas de negocio."""

    def __init__(self, catalogo, registro_multas):
        self._catalogo = catalogo
        self._multas = registro_multas
        self._prestamos = []

    def activos_de(self, numero_socio):
        """Préstamos que el socio todavía no devuelve."""
        return [
            prestamo for prestamo in self._prestamos
            if prestamo.numero_socio == numero_socio and not prestamo.devuelto
        ]

    def prestamo_activo(self, codigo):
        """El préstamo vigente de un libro, o None si está en el estante."""
        return self._prestamo_activo_del_libro(codigo)

    def _prestamo_activo_del_libro(self, codigo):
        for prestamo in self._prestamos:
            if prestamo.codigo_libro == codigo and not prestamo.devuelto:
                return prestamo
        return None

    def prestar(self, numero_socio, codigo, hoy):
        """Presta un libro a un socio y regresa el préstamo.

        Se rechaza si el libro es de consulta, si ya está prestado, si lo
        apartó otro socio, si el socio debe multas o si ya tiene el máximo
        de libros.
        """
        socio = self._catalogo.obtener_socio(numero_socio)
        libro = self._catalogo.obtener_libro(codigo)
        if libro.es_consulta:
            raise ErrorBiblioteca(
                "Los libros de consulta no salen de la biblioteca."
            )
        if self._prestamo_activo_del_libro(codigo) is not None:
            raise ErrorBiblioteca(f"El libro {codigo} ya está prestado.")
        if libro.apartado_por not in (None, socio.numero):
            raise ErrorBiblioteca(f"El libro {codigo} está apartado.")
        if self._multas.pendientes_de(socio.numero):
            raise ErrorBiblioteca(
                "El socio tiene multas pendientes y no puede pedir prestado."
            )
        if len(self.activos_de(socio.numero)) >= MAX_LIBROS_POR_SOCIO:
            raise ErrorBiblioteca(
                f"El socio ya tiene {MAX_LIBROS_POR_SOCIO} libros prestados."
            )
        prestamo = Prestamo(
            numero_socio=socio.numero,
            codigo_libro=codigo,
            fecha_prestamo=hoy,
            fecha_limite=hoy + timedelta(days=DIAS_PRESTAMO),
        )
        self._prestamos.append(prestamo)
        self._catalogo.liberar_apartado(codigo)
        return prestamo

    def devolver(self, numero_socio, codigo, hoy):
        """Recibe un libro y regresa la multa generada (0 si llegó a tiempo)."""
        for prestamo in self.activos_de(numero_socio):
            if prestamo.codigo_libro == codigo:
                prestamo.devuelto = True
                multa = calcular_multa(prestamo.fecha_limite, hoy)
                self._multas.registrar(numero_socio, codigo, multa)
                return multa
        raise ErrorBiblioteca(
            f"El socio {numero_socio} no tiene prestado el libro {codigo}."
        )

    def resumen_socio(self, numero_socio):
        """Una línea con los libros que tiene el socio y cuándo vencen."""
        socio = self._catalogo.obtener_socio(numero_socio)
        activos = self.activos_de(numero_socio)
        if not activos:
            return f"{socio.nombre}: sin libros prestados."
        detalle = ""
        for prestamo in activos:
            if detalle:
                detalle += ", "
            detalle += f"{prestamo.codigo_libro} (vence {prestamo.fecha_limite})"
        return f"{socio.nombre}: {len(activos)} libro(s) prestado(s): {detalle}"
