"""Pruebas de las reglas de préstamo y devolución."""

from datetime import date

import pytest

from biblioteca.catalogo import Catalogo, ErrorBiblioteca, Libro, Socio
from biblioteca.multas import RegistroMultas
from biblioteca.prestamos import ServicioPrestamos

HOY = date(2026, 11, 2)


@pytest.fixture
def mundo():
    """Catálogo, multas y servicio listos para prestar."""
    catalogo = Catalogo()
    for numero in range(1, 6):
        catalogo.agregar_libro(Libro(f"L{numero}", f"Libro {numero}", "Autora Uno"))
    catalogo.agregar_libro(Libro("C1", "Enciclopedia", "Varios", es_consulta=True))
    catalogo.agregar_socio(Socio("S01", "Marina Quintero"))
    catalogo.agregar_socio(Socio("S02", "Efraín Castañeda"))
    multas = RegistroMultas()
    servicio = ServicioPrestamos(catalogo, multas)
    return catalogo, multas, servicio


def test_el_prestamo_dura_catorce_dias(mundo):
    """El prestamo dura catorce dias."""
    _, _, servicio = mundo
    prestamo = servicio.prestar("S01", "L1", HOY)
    assert prestamo.fecha_limite == date(2026, 11, 16)


def test_maximo_tres_libros_a_la_vez(mundo):
    """Maximo tres libros a la vez."""
    _, _, servicio = mundo
    servicio.prestar("S01", "L1", HOY)
    servicio.prestar("S01", "L2", HOY)
    servicio.prestar("S01", "L3", HOY)
    with pytest.raises(ErrorBiblioteca, match="3 libros"):
        servicio.prestar("S01", "L4", HOY)
    assert len(servicio.activos_de("S01")) == 3


def test_con_multa_pendiente_no_se_presta(mundo):
    """Con multa pendiente no se presta."""
    _, multas, servicio = mundo
    multas.registrar("S01", "L9", 15)
    with pytest.raises(ErrorBiblioteca, match="multas pendientes"):
        servicio.prestar("S01", "L1", HOY)
    multas.pagar_todas("S01")
    assert servicio.prestar("S01", "L1", HOY).codigo_libro == "L1"


def test_libro_apartado_por_otro_no_se_presta(mundo):
    """Libro apartado por otro no se presta."""
    catalogo, _, servicio = mundo
    catalogo.apartar("S02", "L1")
    with pytest.raises(ErrorBiblioteca, match="apartado"):
        servicio.prestar("S01", "L1", HOY)
    # quien lo apartó sí puede llevárselo, y el apartado se quita
    servicio.prestar("S02", "L1", HOY)
    assert catalogo.obtener_libro("L1").apartado_por is None


def test_libro_de_consulta_nunca_sale(mundo):
    """Libro de consulta nunca sale."""
    _, _, servicio = mundo
    with pytest.raises(ErrorBiblioteca, match="consulta"):
        servicio.prestar("S01", "C1", HOY)
    assert servicio.activos_de("S01") == []


def test_un_libro_prestado_no_se_presta_a_otro(mundo):
    """Un libro prestado no se presta a otro."""
    _, _, servicio = mundo
    servicio.prestar("S01", "L1", HOY)
    with pytest.raises(ErrorBiblioteca, match="ya está prestado"):
        servicio.prestar("S02", "L1", HOY)


def test_devolucion_tardia_genera_multa_y_bloquea(mundo):
    """Devolucion tardia genera multa y bloquea."""
    _, multas, servicio = mundo
    servicio.prestar("S01", "L1", HOY)
    multa = servicio.devolver("S01", "L1", date(2026, 11, 21))
    assert multa == 25
    assert multas.total_pendiente("S01") == 25
    with pytest.raises(ErrorBiblioteca, match="multas pendientes"):
        servicio.prestar("S01", "L2", date(2026, 11, 21))


def test_devolver_a_tiempo_libera_el_libro_sin_multa(mundo):
    """Devolver a tiempo libera el libro sin multa."""
    _, multas, servicio = mundo
    servicio.prestar("S01", "L1", HOY)
    assert servicio.devolver("S01", "L1", date(2026, 11, 16)) == 0
    assert multas.pendientes_de("S01") == []
    assert servicio.prestar("S02", "L1", date(2026, 11, 16)).numero_socio == "S02"


def test_no_se_puede_devolver_lo_que_no_se_tiene(mundo):
    """No se puede devolver lo que no se tiene."""
    _, _, servicio = mundo
    with pytest.raises(ErrorBiblioteca, match="no tiene prestado"):
        servicio.devolver("S01", "L1", HOY)


def test_resumen_del_socio(mundo):
    """Resumen del socio."""
    _, _, servicio = mundo
    assert servicio.resumen_socio("S01") == "Marina Quintero: sin libros prestados."
    servicio.prestar("S01", "L1", HOY)
    servicio.prestar("S01", "L2", HOY)
    esperado = (
        "Marina Quintero: 2 libro(s) prestado(s): "
        "L1 (vence 2026-11-16), L2 (vence 2026-11-16)"
    )
    assert servicio.resumen_socio("S01") == esperado
