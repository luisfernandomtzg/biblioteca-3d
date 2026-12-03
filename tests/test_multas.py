"""Pruebas de la regla de multas: 5 pesos por día, tope de 100 por libro."""

from datetime import date

from biblioteca.multas import RegistroMultas, calcular_multa

LIMITE = date(2026, 11, 16)


def test_devolver_a_tiempo_no_cuesta():
    """Devolver a tiempo no cuesta."""
    assert calcular_multa(LIMITE, date(2026, 11, 16)) == 0
    assert calcular_multa(LIMITE, date(2026, 11, 10)) == 0


def test_cada_dia_de_retraso_cuesta_cinco_pesos():
    """Cada dia de retraso cuesta cinco pesos."""
    assert calcular_multa(LIMITE, date(2026, 11, 17)) == 5
    assert calcular_multa(LIMITE, date(2026, 11, 21)) == 25


def test_la_multa_tiene_tope_de_cien_pesos():
    # 20 días de retraso serían 100; 30 días serían 150 pero se queda en 100
    """La multa tiene tope de cien pesos."""
    assert calcular_multa(LIMITE, date(2026, 12, 6)) == 100
    assert calcular_multa(LIMITE, date(2026, 12, 16)) == 100


def test_registro_suma_lo_pendiente_y_lo_cobra():
    """Registro suma lo pendiente y lo cobra."""
    registro = RegistroMultas()
    registro.registrar("S01", "L001", 25)
    registro.registrar("S01", "L002", 40)
    registro.registrar("S02", "L003", 10)
    assert registro.total_pendiente("S01") == 65
    assert registro.pagar_todas("S01") == 65
    assert registro.total_pendiente("S01") == 0
    assert registro.total_pendiente("S02") == 10


def test_una_multa_de_cero_no_se_registra():
    """Una multa de cero no se registra."""
    registro = RegistroMultas()
    assert registro.registrar("S01", "L001", 0) is None
    assert registro.pendientes_de("S01") == []
