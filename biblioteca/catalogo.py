"""Catálogo de la biblioteca: libros y socios, todo guardado en memoria."""

from dataclasses import dataclass


class ErrorBiblioteca(Exception):
    """Error de negocio: el mensaje se puede mostrar tal cual al usuario."""


@dataclass
class Libro:
    """Un ejemplar del catálogo."""

    codigo: str
    titulo: str
    autor: str
    es_consulta: bool = False
    apartado_por: str | None = None
    categoria: str = "General"


@dataclass
class Socio:
    """Una persona inscrita en la biblioteca."""

    numero: str
    nombre: str


class Catalogo:
    """Guarda los libros y los socios y resuelve los apartados."""

    def __init__(self):
        self._libros = {}
        self._socios = {}

    def agregar_libro(self, libro):
        """Da de alta un libro; el código no se puede repetir."""
        if libro.codigo in self._libros:
            raise ErrorBiblioteca(f"Ya existe el libro {libro.codigo}.")
        self._libros[libro.codigo] = libro
        return libro

    def agregar_socio(self, socio):
        """Da de alta un socio; el número no se puede repetir."""
        if socio.numero in self._socios:
            raise ErrorBiblioteca(f"Ya existe el socio {socio.numero}.")
        self._socios[socio.numero] = socio
        return socio

    def libros(self):
        """Todos los libros, en el orden en que se dieron de alta."""
        return list(self._libros.values())

    def socios(self):
        """Todos los socios, en el orden en que se inscribieron."""
        return list(self._socios.values())

    def obtener_libro(self, codigo):
        """Regresa el libro o avisa que no existe."""
        if codigo not in self._libros:
            raise ErrorBiblioteca(f"No existe el libro {codigo}.")
        return self._libros[codigo]

    def obtener_socio(self, numero):
        """Regresa el socio o avisa que no existe."""
        if numero not in self._socios:
            raise ErrorBiblioteca(f"No existe el socio {numero}.")
        return self._socios[numero]

    def buscar_por_titulo(self, texto):
        """Libros cuyo título contiene el texto, sin importar mayúsculas."""
        buscado = texto.lower()
        return [
            libro for libro in self._libros.values()
            if buscado in libro.titulo.lower()
        ]

    def apartar(self, numero_socio, codigo):
        """Aparta un libro para un socio. Los de consulta no se apartan."""
        socio = self.obtener_socio(numero_socio)
        libro = self.obtener_libro(codigo)
        if libro.es_consulta:
            raise ErrorBiblioteca("Un libro de consulta no se puede apartar.")
        if libro.apartado_por not in (None, socio.numero):
            raise ErrorBiblioteca(f"El libro {codigo} ya está apartado.")
        libro.apartado_por = socio.numero
        return libro

    def liberar_apartado(self, codigo):
        """Quita el apartado de un libro, si lo tenía."""
        self.obtener_libro(codigo).apartado_por = None
