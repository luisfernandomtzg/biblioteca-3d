"""Pruebas del catálogo: altas, búsqueda y apartados."""

import pytest

from biblioteca.catalogo import Catalogo, ErrorBiblioteca, Libro, Socio


def armar():
    """Catálogo chico para las pruebas."""
    catalogo = Catalogo()
    catalogo.agregar_libro(Libro("L1", "Pedro Páramo", "J. Rulfo"))
    catalogo.agregar_libro(Libro("C1", "Enciclopedia", "Varios", es_consulta=True))
    catalogo.agregar_socio(Socio("S01", "Marina Quintero"))
    catalogo.agregar_socio(Socio("S02", "Efraín Castañeda"))
    return catalogo


def test_no_se_repiten_codigos_ni_numeros():
    """No se repiten codigos ni numeros."""
    catalogo = armar()
    with pytest.raises(ErrorBiblioteca):
        catalogo.agregar_libro(Libro("L1", "Otro", "Otra"))
    with pytest.raises(ErrorBiblioteca):
        catalogo.agregar_socio(Socio("S01", "Otra persona"))


def test_busqueda_por_titulo_sin_importar_mayusculas():
    """Busqueda por titulo sin importar mayusculas."""
    catalogo = armar()
    assert [libro.codigo for libro in catalogo.buscar_por_titulo("páramo")] == ["L1"]
    assert catalogo.buscar_por_titulo("no existe") == []


def test_un_libro_apartado_no_se_aparta_para_otro():
    """Un libro apartado no se aparta para otro."""
    catalogo = armar()
    catalogo.apartar("S01", "L1")
    with pytest.raises(ErrorBiblioteca, match="ya está apartado"):
        catalogo.apartar("S02", "L1")


def test_un_libro_de_consulta_no_se_aparta():
    """Un libro de consulta no se aparta."""
    catalogo = armar()
    with pytest.raises(ErrorBiblioteca, match="consulta"):
        catalogo.apartar("S01", "C1")


def test_socio_o_libro_inexistente_avisa():
    """Socio o libro inexistente avisa."""
    catalogo = armar()
    with pytest.raises(ErrorBiblioteca, match="No existe el socio"):
        catalogo.obtener_socio("S99")
    with pytest.raises(ErrorBiblioteca, match="No existe el libro"):
        catalogo.obtener_libro("L99")
