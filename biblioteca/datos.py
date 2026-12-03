"""Acervo inicial de la biblioteca: los libros, los socios y la situación con la que abre el mostrador.

Los títulos y autores son obras reales; los socios, sus números y los préstamos son inventados.
"""

from datetime import date

from biblioteca.catalogo import Catalogo, Libro, Socio
from biblioteca.multas import RegistroMultas
from biblioteca.prestamos import ServicioPrestamos

FECHA_DE_APERTURA = date(2026, 12, 8)

CATEGORIAS = (
    "Literatura mexicana",
    "Literatura latinoamericana",
    "Computación",
    "Matemáticas",
    "Ciencias",
    "Consulta",
)

LIBROS = (
    ("L001", "Pedro Páramo", "Juan Rulfo", "Literatura mexicana"),
    ("L002", "El llano en llamas", "Juan Rulfo", "Literatura mexicana"),
    ("L003", "Aura", "Carlos Fuentes", "Literatura mexicana"),
    ("L004", "Balún Canán", "Rosario Castellanos", "Literatura mexicana"),
    ("L005", "Como agua para chocolate", "Laura Esquivel", "Literatura mexicana"),
    ("L006", "Cien años de soledad", "Gabriel García Márquez", "Literatura latinoamericana"),
    ("L007", "Ficciones", "Jorge Luis Borges", "Literatura latinoamericana"),
    ("L008", "Rayuela", "Julio Cortázar", "Literatura latinoamericana"),
    ("L009", "La casa de los espíritus", "Isabel Allende", "Literatura latinoamericana"),
    ("L010", "Introducción a los algoritmos", "Cormen y otros", "Computación"),
    ("L011", "Código limpio", "Robert C. Martin", "Computación"),
    ("L012", "Aprende Python", "Mark Lutz", "Computación"),
    ("L013", "Ingeniería de software", "Ian Sommerville", "Computación"),
    ("L014", "Patrones de diseño", "Gamma y otros", "Computación"),
    ("L015", "Cálculo", "Michael Spivak", "Matemáticas"),
    ("L016", "Álgebra lineal", "Stanley Grossman", "Matemáticas"),
    ("L017", "Matemáticas discretas", "Kenneth Rosen", "Matemáticas"),
    ("L018", "Probabilidad y estadística", "Walpole y otros", "Matemáticas"),
    ("L019", "Física universitaria", "Sears y Zemansky", "Ciencias"),
    ("L020", "Química", "Raymond Chang", "Ciencias"),
    ("L021", "Breve historia del tiempo", "Stephen Hawking", "Ciencias"),
    ("L022", "Diccionario de la lengua española", "RAE", "Consulta"),
    ("L023", "Atlas de México", "INEGI", "Consulta"),
    ("L024", "Enciclopedia de la ciencia", "Varios", "Consulta"),
)

SOCIOS = (
    ("S01", "Marina Quintero"),
    ("S02", "Efraín Castañeda"),
    ("S03", "Lucía Bermúdez"),
    ("S04", "Tomás Arriaga"),
)

# (socio, libro, día del préstamo): con la fecha de apertura, L006 ya está vencido.
PRESTAMOS_INICIALES = (
    ("S01", "L001", date(2026, 12, 1)),
    ("S01", "L011", date(2026, 12, 3)),
    ("S02", "L006", date(2026, 11, 16)),
    ("S03", "L015", date(2026, 11, 30)),
)

APARTADOS_INICIALES = (("S04", "L008"),)


def armar_biblioteca():
    """Catálogo, registro de multas y servicio de préstamos con el acervo inicial."""
    catalogo = Catalogo()
    for codigo, titulo, autor, categoria in LIBROS:
        catalogo.agregar_libro(
            Libro(
                codigo,
                titulo,
                autor,
                es_consulta=categoria == "Consulta",
                categoria=categoria,
            )
        )
    for numero, nombre in SOCIOS:
        catalogo.agregar_socio(Socio(numero, nombre))
    multas = RegistroMultas()
    servicio = ServicioPrestamos(catalogo, multas)
    for numero, codigo, dia in PRESTAMOS_INICIALES:
        servicio.prestar(numero, codigo, dia)
    for numero, codigo in APARTADOS_INICIALES:
        catalogo.apartar(numero, codigo)
    return catalogo, multas, servicio
