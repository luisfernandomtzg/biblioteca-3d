"""Recorrido de demostración: un préstamo, un rechazo y una devolución tardía."""

from datetime import date

from biblioteca.catalogo import Catalogo, ErrorBiblioteca, Libro, Socio
from biblioteca.multas import RegistroMultas
from biblioteca.prestamos import ServicioPrestamos


def armar_biblioteca():
    """Crea una biblioteca chica con libros y socios inventados."""
    catalogo = Catalogo()
    catalogo.agregar_libro(Libro("L001", "Cien años de soledad", "G. García"))
    catalogo.agregar_libro(Libro("L002", "El llano en llamas", "J. Rulfo"))
    catalogo.agregar_libro(Libro("L003", "Pedro Páramo", "J. Rulfo"))
    catalogo.agregar_libro(Libro("L004", "Diccionario de la lengua", "Varios", True))
    catalogo.agregar_socio(Socio("S01", "Marina Quintero"))
    catalogo.agregar_socio(Socio("S02", "Efraín Castañeda"))
    multas = RegistroMultas()
    return catalogo, multas, ServicioPrestamos(catalogo, multas)


def intentar(descripcion, accion):
    """Corre una acción e imprime si se pudo o por qué se rechazó."""
    try:
        resultado = accion()
    except ErrorBiblioteca as error:
        print(f"  RECHAZADO ({descripcion}): {error}")
        return None
    print(f"  OK ({descripcion})")
    return resultado


def main():
    """Imprime el recorrido completo."""
    _, multas, servicio = armar_biblioteca()
    dia_uno = date(2026, 11, 2)

    print("1. Préstamo normal")
    intentar("S01 pide L001", lambda: servicio.prestar("S01", "L001", dia_uno))
    intentar("S01 pide L002", lambda: servicio.prestar("S01", "L002", dia_uno))
    print(" ", servicio.resumen_socio("S01"))

    print("2. Un libro de consulta no sale")
    intentar("S02 pide L004", lambda: servicio.prestar("S02", "L004", dia_uno))

    print("3. Devolución tardía (23 días después del préstamo)")
    tarde = date(2026, 11, 25)
    multa = intentar("S01 devuelve L001", lambda: servicio.devolver("S01", "L001", tarde))
    print(f"  Multa generada: {multa} pesos")

    print("4. Rechazo por multa pendiente")
    intentar("S01 pide L003", lambda: servicio.prestar("S01", "L003", tarde))

    print("5. Pago de la multa y nuevo préstamo")
    print(f"  Cobrado: {multas.pagar_todas('S01')} pesos")
    intentar("S01 pide L003", lambda: servicio.prestar("S01", "L003", tarde))
    print(" ", servicio.resumen_socio("S01"))


if __name__ == "__main__":
    main()
