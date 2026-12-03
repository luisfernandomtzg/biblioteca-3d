"""Multas por retraso: cuánto se cobra y quién las debe."""

from dataclasses import dataclass

MULTA_POR_DIA = 5
TOPE_MULTA_POR_LIBRO = 100


def calcular_multa(fecha_limite, fecha_devolucion):
    """Multa en pesos por devolver un libro después de su fecha límite.

    Son 5 pesos por cada día de retraso y nunca más de 100 pesos por libro.
    Devolver en la fecha límite o antes no cuesta nada.
    """
    dias_de_retraso = (fecha_devolucion - fecha_limite).days
    if dias_de_retraso <= 0:
        return 0
    return min(dias_de_retraso * MULTA_POR_DIA, TOPE_MULTA_POR_LIBRO)


@dataclass
class Multa:
    """Una multa generada por un libro devuelto tarde."""

    numero_socio: str
    codigo_libro: str
    monto: int
    pagada: bool = False


class RegistroMultas:
    """Lleva la cuenta de las multas de todos los socios."""

    def __init__(self):
        self._multas = []

    def registrar(self, numero_socio, codigo_libro, monto):
        """Guarda una multa. Si el monto es cero no se guarda nada."""
        if monto <= 0:
            return None
        multa = Multa(numero_socio, codigo_libro, monto)
        self._multas.append(multa)
        return multa

    def pendientes_de(self, numero_socio):
        """Multas sin pagar de un socio."""
        return [
            multa for multa in self._multas
            if multa.numero_socio == numero_socio and not multa.pagada
        ]

    def total_pendiente(self, numero_socio):
        """Suma en pesos de lo que debe un socio."""
        return sum(multa.monto for multa in self.pendientes_de(numero_socio))

    def pagar_todas(self, numero_socio):
        """Marca como pagadas las multas del socio y regresa lo cobrado."""
        cobrado = 0
        for multa in self.pendientes_de(numero_socio):
            multa.pagada = True
            cobrado += multa.monto
        return cobrado
