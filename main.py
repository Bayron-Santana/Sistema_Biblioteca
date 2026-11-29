
import flet as ft
from biblioteca import Biblioteca

AZUL = "#2563EB"
FONDO = "#F1F5F9"
BLANCO = "#FFFFFF"
GRIS = "#64748B"
ROJO = "#B91C1C"
VERDE = "#15803D"
BORDE = "#E2E8F0"


def main(page: ft.Page):
    page.title = "Biblioteca | Sistema de Gestión"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = FONDO
    page.padding = 0
    page.window.width, page.window.height = 1250, 800

    biblioteca = Biblioteca()
    contenido = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=18)
    mensaje = ft.Text(size=14)
    botones_menu = []

    def avisar(texto, correcto=True):
        mensaje.value = texto
        mensaje.color = VERDE if correcto else ROJO
        page.update()

    def confirmar(titulo, detalle, accion, actualizar):
        def cerrar(e):
            page.pop_dialog()

        def borrar(e):
            page.pop_dialog()
            resultado = accion()
            avisar(resultado, "correctamente." in resultado.lower())
            actualizar()
            page.update()

        page.show_dialog(ft.AlertDialog(
            modal=True,
            title=ft.Text(titulo),
            content=ft.Text(detalle),
            actions=[
                ft.TextButton("Cancelar", on_click=cerrar),
                ft.TextButton("Borrar", on_click=borrar),
            ],
        ))

    def encabezado(titulo, descripcion):
        return [
            ft.Text(titulo, size=29, weight=ft.FontWeight.BOLD, color="#0F172A"),
            ft.Text(descripcion, size=13, color=GRIS),
            ft.Divider(color="#334155"),
        ]

    def tarjeta(titulo, detalles, acciones=None):
        controles = [ft.Text(titulo, size=19, weight=ft.FontWeight.BOLD, color="#0F172A")]
        controles.extend(detalles)
        if acciones:
            controles.append(ft.Row(controls=acciones, wrap=True))
        return ft.Container(
            padding=20, bgcolor=BLANCO, border=ft.Border.all(1, "#D7E0EC"),
            border_radius=14, content=ft.Column(spacing=10, controls=controles),
        )

    def mostrar_inicio():
        disponibles = sum(l.estado == "Disponible" for l in biblioteca.libros)
        prestados = sum(l.estado == "Prestado" for l in biblioteca.libros)
        contenido.controls = encabezado("Inicio", "Resumen de la biblioteca") + [
            tarjeta("Resumen", [
                ft.Text(f"Libros registrados: {len(biblioteca.libros)}"),
                ft.Text(f"Libros disponibles: {disponibles}"),
                ft.Text(f"Libros prestados: {prestados}"),
                ft.Text(f"Clientes registrados: {len(biblioteca.clientes)}"),
                ft.Text(f"Registros en el historial: {len(biblioteca.prestamos)}"),
            ])
        ]
        mensaje.value = ""

    def mostrar_registro_libro():
        titulo = ft.TextField(label="Título")
        autor = ft.TextField(label="Autor")
        isbn = ft.TextField(label="ISBN")

        def guardar(e):
            if not all(c.value and c.value.strip() for c in (titulo, autor, isbn)):
                avisar("Completa todos los campos.", False)
                return
            resultado = biblioteca.registrar_libro(titulo.value.strip(), autor.value.strip(), isbn.value.strip())
            avisar(resultado, resultado == "Libro registrado correctamente.")
            if resultado == "Libro registrado correctamente.":
                titulo.value = autor.value = isbn.value = ""
                page.update()

        contenido.controls = encabezado("Registrar libro", "Introduce los datos del libro") + [
            tarjeta("Datos del libro", [titulo, autor, isbn, ft.Button("Guardar libro", on_click=guardar), mensaje])
        ]
        mensaje.value = ""

    def mostrar_libros():
        controles = encabezado("Inventario", "Libros registrados en el sistema")
        if not biblioteca.libros:
            controles.append(ft.Text("No hay libros registrados.", color=GRIS))
        for libro in biblioteca.libros:
            controles.append(tarjeta(
                libro.titulo,
                [ft.Text(f"Autor: {libro.autor}"), ft.Text(f"ISBN: {libro.isbn}"), ft.Text(f"Estado: {libro.estado}")],
                [ft.TextButton("Borrar", on_click=lambda e, i=libro.isbn: confirmar(
                    "Borrar libro", "¿Deseas borrar este libro? Los libros con préstamos en el historial no se pueden eliminar.",
                    lambda: biblioteca.borrar_libro(i), mostrar_libros))]
            ))
        contenido.controls = controles
        mensaje.value = ""

    def mostrar_registro_cliente():
        nombre = ft.TextField(label="Nombre")
        apellido = ft.TextField(label="Apellido")
        cedula = ft.TextField(label="Cédula o ID")

        def guardar(e):
            if not all(c.value and c.value.strip() for c in (nombre, apellido, cedula)):
                avisar("Completa todos los campos.", False)
                return
            resultado = biblioteca.registrar_cliente(nombre.value.strip(), apellido.value.strip(), cedula.value.strip())
            avisar(resultado, resultado == "Cliente registrado correctamente.")
            if resultado == "Cliente registrado correctamente.":
                nombre.value = apellido.value = cedula.value = ""
                page.update()

        contenido.controls = encabezado("Registrar cliente", "Introduce los datos del cliente") + [
            tarjeta("Datos del cliente", [nombre, apellido, cedula, ft.Button("Guardar cliente", on_click=guardar), mensaje])
        ]
        mensaje.value = ""

    def mostrar_clientes():
        controles = encabezado("Clientes", "Personas registradas en la biblioteca")
        if not biblioteca.clientes:
            controles.append(ft.Text("No hay clientes registrados.", color=GRIS))
        for cliente in biblioteca.clientes:
            controles.append(tarjeta(
                f"{cliente.nombre} {cliente.apellido}",
                [ft.Text(f"Cédula: {cliente.cedula}"), ft.Text(f"Estado: {'Habilitado' if cliente.habilitado else 'Deshabilitado'}")],
                [ft.TextButton("Borrar", on_click=lambda e, c=cliente.cedula: confirmar(
                    "Borrar cliente", "¿Deseas borrar este cliente? Los clientes con préstamos en el historial no se pueden eliminar.",
                    lambda: biblioteca.borrar_cliente(c), mostrar_clientes))]
            ))
        contenido.controls = controles
        mensaje.value = ""

    def mostrar_prestamo():
        libros = [l for l in biblioteca.libros if l.estado == "Disponible"]
        clientes = [c for c in biblioteca.clientes if c.habilitado]
        libro = ft.Dropdown(label="Libro disponible", options=[ft.DropdownOption(key=l.isbn, text=f"{l.titulo} ({l.isbn})") for l in libros], expand=True)
        cliente = ft.Dropdown(label="Cliente", options=[ft.DropdownOption(key=c.cedula, text=f"{c.nombre} {c.apellido} ({c.cedula})") for c in clientes], expand=True)

        def prestar(e):
            if not libro.value or not cliente.value:
                avisar("Selecciona un libro y un cliente.", False)
                return
            resultado = biblioteca.prestar_libro(libro.value, cliente.value)
            avisar(resultado, resultado == "Préstamo realizado correctamente.")
            if resultado == "Préstamo realizado correctamente.":
                mostrar_prestamo()
                avisar(resultado)

        contenido.controls = encabezado("Préstamo", "Selecciona el libro y el cliente") + [
            tarjeta("Nuevo préstamo", [libro, cliente, ft.Button("Registrar préstamo", on_click=prestar), mensaje])
        ]
        mensaje.value = ""

    def mostrar_devolucion():
        isbn = ft.TextField(label="ISBN del libro")

        def devolver(e):
            if not isbn.value or not isbn.value.strip():
                avisar("Introduce el ISBN del libro.", False)
                return
            resultado = biblioteca.devolver_libro(isbn.value.strip())
            avisar(resultado, resultado == "Libro devuelto correctamente.")
            if resultado == "Libro devuelto correctamente.":
                isbn.value = ""
                page.update()

        contenido.controls = encabezado("Devolución", "Registra la devolución de un libro") + [
            tarjeta("Devolver libro", [isbn, ft.Button("Confirmar devolución", on_click=devolver), mensaje])
        ]
        mensaje.value = ""

    def mostrar_historial():
        controles = encabezado("Historial", "Préstamos activos y libros devueltos")
        if not biblioteca.prestamos:
            controles.append(ft.Text("No hay préstamos registrados.", color=GRIS))
        for p in list(biblioteca.prestamos):
            isbn, cedula = p.get("isbn", ""), p.get("cedula", "")
            fecha = p.get("fecha_prestamo", "Fecha no registrada")
            estado = p.get("estado", "Activo")
            libro = next((l for l in biblioteca.libros if l.isbn == isbn), None)
            cliente = next((c for c in biblioteca.clientes if c.cedula == cedula), None)
            titulo = libro.titulo if libro else f"Libro ISBN {isbn}"
            nombre = f"{cliente.nombre} {cliente.apellido}" if cliente else f"Cliente {cedula}"
            detalles = [
                ft.Text(f"Cliente: {nombre}"), ft.Text(f"ISBN: {isbn}"),
                ft.Text(f"Cédula: {cedula}"), ft.Text(f"Fecha préstamo: {fecha}"),
                ft.Text(f"Fecha devolución: {p.get('fecha_devolucion') or 'Pendiente'}"),
                ft.Text(f"Estado: {estado}", color=VERDE if estado == "Devuelto" else GRIS),
            ]
            acciones = []
            if estado == "Devuelto":
                acciones.append(ft.TextButton("Borrar registro", on_click=lambda e, i=isbn, c=cedula, f=fecha: confirmar(
                    "Borrar registro", "¿Eliminar este préstamo devuelto del historial? Esta acción no se puede deshacer.",
                    lambda: biblioteca.borrar_prestamo(i, c, f), mostrar_historial)))
            controles.append(tarjeta(titulo, detalles, acciones))
        contenido.controls = controles
        mensaje.value = ""

    secciones = [
        ("Inicio", mostrar_inicio),
        ("Registrar libro", mostrar_registro_libro),
        ("Inventario", mostrar_libros),
        ("Registrar cliente", mostrar_registro_cliente),
        ("Clientes", mostrar_clientes),
        ("Préstamos", mostrar_prestamo),
        ("Devoluciones", mostrar_devolucion),
        ("Historial", mostrar_historial),
    ]

    def navegar(nombre, funcion):
        for boton, etiqueta in botones_menu:
            boton.bgcolor = AZUL if etiqueta == nombre else "#0F172A"
            boton.color = BLANCO
        funcion()
        page.update()

    menu = ft.Container(
        width=225, padding=16, bgcolor="#0F172A",
        border=ft.Border(right=ft.BorderSide(1, "#1E293B")),
        content=ft.Column(expand=True, spacing=8, controls=[
            ft.Text("BIBLIOTECA", size=21, weight=ft.FontWeight.BOLD, color=BLANCO),
            ft.Divider(color="#334155"),
        ]),
    )
    for nombre, funcion in secciones:
        boton = ft.TextButton(nombre, on_click=lambda e, n=nombre, f=funcion: navegar(n, f), width=195, style=ft.ButtonStyle(color=BLANCO))
        botones_menu.append((boton, nombre))
        menu.content.controls.append(boton)

    page.add(ft.Row(expand=True, spacing=0, controls=[
        menu,
        ft.Container(expand=True, padding=30, content=contenido),
    ]))
    mostrar_inicio()


if __name__ == "__main__":
    ft.run(main)

    
"""
PROYECTO FINAL (CHALLENGE): SISTEMA DE BIBLIOTECA

Integrantes:
- Bayron Santana
- Marco Atencio
- Jason Navarro

Asignatura: Programación III
"""
