
import json
from pathlib import Path
from datetime import datetime

from modelos import Libro, Cliente


class Biblioteca:
    def __init__(self):
        self.libros = []
        self.clientes = []
        self.prestamos = []

        self.archivo_datos = (
            Path(__file__).resolve().parent / "datos_biblioteca.json"
        )

        self._cargar_datos()

    def _guardar_datos(self):
        datos = {
            "libros": [
                {
                    "titulo": libro.titulo,
                    "autor": libro.autor,
                    "isbn": libro.isbn,
                    "estado": libro.estado,
                }
                for libro in self.libros
            ],
            "clientes": [
                {
                    "nombre": cliente.nombre,
                    "apellido": cliente.apellido,
                    "cedula": cliente.cedula,
                    "habilitado": cliente.habilitado,
                }
                for cliente in self.clientes
            ],
            "prestamos": self.prestamos,
        }

        try:
            with self.archivo_datos.open(
                "w", encoding="utf-8"
            ) as archivo:
                json.dump(
                    datos,
                    archivo,
                    ensure_ascii=False,
                    indent=4,
                )
            return True

        except OSError as error:
            print(f"Error al guardar los datos: {error}")
            return False

    def _cargar_datos(self):
        if not self.archivo_datos.exists():
            return

        try:
            with self.archivo_datos.open(
                "r", encoding="utf-8"
            ) as archivo:
                datos = json.load(archivo)

            for dato in datos.get("libros", []):
                libro = Libro(
                    dato["titulo"],
                    dato["autor"],
                    dato["isbn"],
                )
                libro.estado = dato.get("estado", "Disponible")
                self.libros.append(libro)

            for dato in datos.get("clientes", []):
                cliente = Cliente(
                    dato["nombre"],
                    dato["apellido"],
                    dato["cedula"],
                )
                cliente.habilitado = dato.get("habilitado", True)
                self.clientes.append(cliente)

            for dato in datos.get("prestamos", []):
                prestamo = dict(dato)
                prestamo.setdefault(
                    "fecha_prestamo", "Fecha no registrada"
                )
                prestamo.setdefault("fecha_devolucion", "")
                prestamo.setdefault("estado", "Activo")
                self.prestamos.append(prestamo)

        except (
            OSError,
            json.JSONDecodeError,
            KeyError,
            TypeError,
            ValueError,
        ) as error:
            print(f"Error al cargar los datos: {error}")
            print("No se pudieron cargar todos los datos guardados.")

    def registrar_libro(self, titulo, autor, isbn):
        titulo = titulo.strip()
        autor = autor.strip()
        isbn = isbn.strip()

        if not titulo or not autor or not isbn:
            return "Todos los campos del libro son obligatorios."

        if any(libro.isbn == isbn for libro in self.libros):
            return "Ya existe un libro con ese ISBN."

        libro = Libro(titulo, autor, isbn)
        self.libros.append(libro)

        if not self._guardar_datos():
            self.libros.remove(libro)
            return "No se pudo guardar el libro."

        return "Libro registrado correctamente."

    def registrar_cliente(self, nombre, apellido, cedula):
        nombre = nombre.strip()
        apellido = apellido.strip()
        cedula = cedula.strip()

        if not nombre or not apellido or not cedula:
            return "Todos los campos del cliente son obligatorios."

        if any(cliente.cedula == cedula for cliente in self.clientes):
            return "Ya existe un cliente con esa cédula."

        cliente = Cliente(nombre, apellido, cedula)
        self.clientes.append(cliente)

        if not self._guardar_datos():
            self.clientes.remove(cliente)
            return "No se pudo guardar el cliente."

        return "Cliente registrado correctamente."

    def prestar_libro(self, isbn, cedula):
        libro = next(
            (libro for libro in self.libros if libro.isbn == isbn),
            None,
        )
        cliente = next(
            (cliente for cliente in self.clientes
             if cliente.cedula == cedula),
            None,
        )

        if libro is None:
            return "El libro no está registrado."

        if cliente is None:
            return "El cliente no está registrado."

        if not cliente.habilitado:
            return "El cliente no está habilitado."

        if libro.estado != "Disponible":
            return "El libro no está disponible."

        prestamo = {
            "isbn": isbn,
            "cedula": cedula,
            "fecha_prestamo": datetime.now().strftime(
                "%d/%m/%Y %H:%M:%S"
            ),
            "fecha_devolucion": "",
            "estado": "Activo",
        }

        libro.estado = "Prestado"
        self.prestamos.append(prestamo)

        if not self._guardar_datos():
            self.prestamos.remove(prestamo)
            libro.estado = "Disponible"
            return "No se pudo guardar el préstamo."

        return "Préstamo realizado correctamente."

    def devolver_libro(self, isbn):
        prestamo = next(
            (
                prestamo
                for prestamo in self.prestamos
                if prestamo.get("isbn") == isbn
                and prestamo.get("estado", "Activo") == "Activo"
            ),
            None,
        )

        if prestamo is None:
            return "No existe un préstamo activo para ese libro."

        libro = next(
            (libro for libro in self.libros if libro.isbn == isbn),
            None,
        )

        if libro is None:
            return "No se encuentra el libro asociado al préstamo."

        estado_anterior = libro.estado
        fecha_anterior = prestamo.get("fecha_devolucion", "")

        libro.estado = "Disponible"
        prestamo["estado"] = "Devuelto"
        prestamo["fecha_devolucion"] = datetime.now().strftime(
            "%d/%m/%Y %H:%M:%S"
        )

        if not self._guardar_datos():
            libro.estado = estado_anterior
            prestamo["estado"] = "Activo"
            prestamo["fecha_devolucion"] = fecha_anterior
            return "No se pudo guardar la devolución."

        return "Libro devuelto correctamente."

    def borrar_libro(self, isbn):
        libro = next(
            (libro for libro in self.libros if libro.isbn == isbn),
            None,
        )

        if libro is None:
            return "El libro no está registrado."

        if any(
            prestamo.get("isbn") == isbn
            for prestamo in self.prestamos
        ):
            return (
                "No se puede borrar: el libro tiene registros "
                "en el historial de préstamos."
            )

        indice = self.libros.index(libro)
        self.libros.remove(libro)

        if not self._guardar_datos():
            self.libros.insert(indice, libro)
            return "No se pudo guardar la eliminación del libro."

        return "Libro eliminado correctamente."

    def borrar_cliente(self, cedula):
        cliente = next(
            (
                cliente for cliente in self.clientes
                if cliente.cedula == cedula
            ),
            None,
        )

        if cliente is None:
            return "El cliente no está registrado."

        if any(
            prestamo.get("cedula") == cedula
            for prestamo in self.prestamos
        ):
            return (
                "No se puede borrar: el cliente tiene registros "
                "en el historial de préstamos."
            )

        indice = self.clientes.index(cliente)
        self.clientes.remove(cliente)

        if not self._guardar_datos():
            self.clientes.insert(indice, cliente)
            return "No se pudo guardar la eliminación del cliente."

        return "Cliente eliminado correctamente."

    def borrar_prestamo(self, isbn, cedula, fecha_prestamo):
        prestamo = next(
            (
                prestamo
                for prestamo in self.prestamos
                if prestamo.get("isbn") == isbn
                and prestamo.get("cedula") == cedula
                and prestamo.get("fecha_prestamo")
                == fecha_prestamo
            ),
            None,
        )

        if prestamo is None:
            return "No se encontró ese registro de préstamo."

        if prestamo.get("estado", "Activo") != "Devuelto":
            return "No se puede borrar un préstamo activo."

        indice = self.prestamos.index(prestamo)
        self.prestamos.remove(prestamo)

        if not self._guardar_datos():
            self.prestamos.insert(indice, prestamo)
            return "No se pudo guardar la eliminación del historial."

        return "Registro del préstamo eliminado correctamente."
