
from modelos import Libro, Cliente


class Biblioteca:
    def __init__(self):
        self.libros = []
        self.clientes = []
        self.prestamos = []

    def registrar_libro(self, titulo, autor, isbn):
        if not titulo.strip() or not autor.strip() or not isbn.strip():
            return "Todos los campos del libro son obligatorios."

        for libro in self.libros:
            if libro.isbn == isbn:
                return "Ya existe un libro con ese ISBN."

        libro = Libro(titulo, autor, isbn)
        self.libros.append(libro)
        return "Libro registrado correctamente."

    def registrar_cliente(self, nombre, apellido, cedula):
        if not nombre.strip() or not apellido.strip() or not cedula.strip():
            return "Todos los campos del cliente son obligatorios."

        for cliente in self.clientes:
            if cliente.cedula == cedula:
                return "Ya existe un cliente con esa cédula."

        cliente = Cliente(nombre, apellido, cedula)
        self.clientes.append(cliente)
        return "Cliente registrado correctamente."

    def prestar_libro(self, isbn, cedula):
        libro = None
        cliente = None

        for item in self.libros:
            if item.isbn == isbn:
                libro = item
                break

        for item in self.clientes:
            if item.cedula == cedula:
                cliente = item
                break

        if libro is None:
            return "El libro no está registrado."

        if cliente is None:
            return "El cliente no está registrado."

        if not cliente.habilitado:
            return "El cliente no está habilitado."

        if libro.estado != "Disponible":
            return "El libro no está disponible."

        libro.estado = "Prestado"
        self.prestamos.append({
            "isbn": isbn,
            "cedula": cedula
        })

        return "Préstamo realizado correctamente."

    def devolver_libro(self, isbn):
        for prestamo in self.prestamos:
            if prestamo["isbn"] == isbn:
                for libro in self.libros:
                    if libro.isbn == isbn:
                        libro.estado = "Disponible"
                        break

                self.prestamos.remove(prestamo)
                return "Libro devuelto correctamente."

        return "No existe un préstamo para ese libro."
