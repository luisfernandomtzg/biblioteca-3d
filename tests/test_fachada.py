"""Pruebas del mostrador: lo que la interfaz 3D manda y lo que recibe."""

import json
from datetime import date

import pytest

from biblioteca.datos import FECHA_DE_APERTURA, LIBROS, SOCIOS
from biblioteca.fachada import Mostrador


@pytest.fixture
def mostrador():
    """Un mostrador recién abierto."""
    return Mostrador()


def ficha(estado, codigo):
    """La ficha de un libro dentro del estado."""
    return next(libro for libro in estado["libros"] if libro["codigo"] == codigo)


def test_abre_con_todo_el_acervo_y_la_fecha_de_apertura(mostrador):
    """Abre con todo el acervo y la fecha de apertura."""
    estado = mostrador.estado()
    assert estado["hoy"] == "2026-12-08"
    assert len(estado["libros"]) == len(LIBROS) == 24
    assert len(estado["socios"]) == len(SOCIOS) == 4
    assert estado["reglas"]["max_libros_por_socio"] == 3


def test_estados_de_apertura(mostrador):
    """Estados de apertura."""
    estado = mostrador.estado()
    assert ficha(estado, "L001")["estado"] == "prestado"
    assert ficha(estado, "L006")["estado"] == "vencido"  # límite 30-nov, hoy 8-dic
    assert ficha(estado, "L006")["multa_si_regresa_hoy"] == 40  # 8 días x 5 pesos
    assert ficha(estado, "L008")["estado"] == "apartado"
    assert ficha(estado, "L022")["estado"] == "consulta"
    assert ficha(estado, "L002")["estado"] == "disponible"


def test_prestar_y_devolver_a_tiempo(mostrador):
    """Prestar y devolver a tiempo."""
    respuesta = mostrador.ejecutar("prestar", {"socio": "S03", "libro": "L002"})
    assert respuesta["ok"], respuesta["mensaje"]
    assert "2026-12-22" in respuesta["mensaje"]
    assert ficha(respuesta["estado"], "L002")["socio"] == "S03"
    respuesta = mostrador.ejecutar("devolver", {"libro": "L002"})
    assert respuesta["ok"]
    assert "sin multa" in respuesta["mensaje"]


def test_devolucion_tardia_deja_multa_y_bloquea_al_socio(mostrador):
    """Devolucion tardia deja multa y bloquea al socio."""
    respuesta = mostrador.ejecutar("devolver", {"libro": "L006"})
    assert respuesta["ok"]
    assert "40 pesos" in respuesta["mensaje"]
    s02 = next(socio for socio in respuesta["estado"]["socios"] if socio["numero"] == "S02")
    assert s02["adeudo"] == 40
    rechazo = mostrador.ejecutar("prestar", {"socio": "S02", "libro": "L002"})
    assert not rechazo["ok"]
    assert "multas pendientes" in rechazo["mensaje"]
    assert mostrador.ejecutar("pagar", {"socio": "S02"})["mensaje"] == (
        "Se cobraron 40 pesos al socio S02."
    )
    assert mostrador.ejecutar("prestar", {"socio": "S02", "libro": "L002"})["ok"]


def test_las_reglas_rechazan_con_su_mensaje(mostrador):
    """Las reglas rechazan con su mensaje."""
    consulta = mostrador.ejecutar("prestar", {"socio": "S01", "libro": "L022"})
    assert not consulta["ok"] and "consulta" in consulta["mensaje"]
    apartado = mostrador.ejecutar("prestar", {"socio": "S01", "libro": "L008"})
    assert not apartado["ok"] and "apartado" in apartado["mensaje"]
    assert mostrador.ejecutar("prestar", {"socio": "S01", "libro": "L002"})["ok"]
    cuarto = mostrador.ejecutar("prestar", {"socio": "S01", "libro": "L003"})
    assert not cuarto["ok"] and "3 libros" in cuarto["mensaje"]


def test_el_apartado_solo_lo_presta_quien_aparto(mostrador):
    """El apartado solo lo presta quien aparto."""
    assert mostrador.ejecutar("prestar", {"socio": "S04", "libro": "L008"})["ok"]


def test_avanzar_dias_vuelve_vencido_un_prestamo(mostrador):
    """Avanzar dias vuelve vencido un prestamo."""
    assert ficha(mostrador.estado(), "L001")["estado"] == "prestado"  # vence 15-dic
    respuesta = mostrador.ejecutar("avanzar", {"dias": 10})
    assert respuesta["estado"]["hoy"] == "2026-12-18"
    assert ficha(respuesta["estado"], "L001")["estado"] == "vencido"
    assert not mostrador.ejecutar("avanzar", {"dias": 0})["ok"]
    assert not mostrador.ejecutar("avanzar", {"dias": 61})["ok"]


def test_reiniciar_regresa_a_la_apertura(mostrador):
    """Reiniciar regresa a la apertura."""
    mostrador.ejecutar("avanzar", {"dias": 5})
    mostrador.ejecutar("devolver", {"libro": "L001"})
    respuesta = mostrador.ejecutar("reiniciar")
    assert respuesta["estado"]["hoy"] == FECHA_DE_APERTURA.isoformat()
    assert ficha(respuesta["estado"], "L001")["estado"] == "prestado"


def test_pedidos_invalidos_no_rompen_el_mostrador(mostrador):
    """Pedidos invalidos no rompen el mostrador."""
    assert not mostrador.ejecutar("volar")["ok"]
    assert "Falta el dato" in mostrador.ejecutar("prestar", {"socio": "S01"})["mensaje"]
    assert not mostrador.ejecutar("devolver", {"libro": "L002"})["ok"]
    assert not json.loads(mostrador.ejecutar_json("{no es json"))["ok"]


def test_ejecutar_json_ida_y_vuelta(mostrador):
    """Ejecutar json ida y vuelta."""
    texto = mostrador.ejecutar_json(json.dumps({"accion": "apartar", "datos": {"socio": "S02", "libro": "L003"}}))
    respuesta = json.loads(texto)
    assert respuesta["ok"]
    assert ficha(respuesta["estado"], "L003")["apartado_por"] == "S02"


def test_fecha_propia():
    """Fecha propia."""
    assert Mostrador(hoy=date(2027, 1, 1)).estado()["hoy"] == "2027-01-01"
