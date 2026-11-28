
import flet as ft
from biblioteca import Biblioteca


AZUL = "#2563EB"
AZUL_OSCURO = "#172554"
FONDO = "#F4F7FC"
BLANCO = "#FFFFFF"
GRIS = "#64748B"
VERDE = "#15803D"
ROJO = "#DC2626"


def main(page: ft.Page):
    page.title = "Biblioteca | Sistema de Gestión"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=AZUL)
    page.bgcolor = FONDO
    page.padding = 0
    page.window.width = 1150
    page.window.height = 780
    page.window.min_width = 800
    page.window.min_height = 600

    biblioteca = Biblioteca()
    seccion_actual = {"nombre": "Inicio"}

    contenido = ft.Column(
        spacing=18,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    mensaje = ft.Text(size=14)
    menu_botones = []

    def mostrar_mensaje(texto, correcto=True):
        mensaje.value = texto
        mensaje.color = VERDE if correcto else ROJO
        page.update()

    def tarjeta_estadistica(icono, etiqueta, valor, color):
        return ft.Container(
            expand=True,
            padding=20,
            bgcolor=BLANCO,
            border=ft.Border.all(1, "#E2E8F0"),
            border_radius=14,
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Icon(icono, color=color, size=30),
                    ft.Text(etiqueta, color=GRIS, size=13),
                    ft.Text(str(valor), size=28,
                            weight=ft.FontWeight.BOLD,
                            color=AZUL_OSCURO),
                ],
            ),
        )

    def encabezado(titulo, descripcion, icono):
        return [
            ft.Row(
                spacing=12,
                controls=[
                    ft.Container(
                        content=ft.Icon(icono, color=AZUL, size=30),
                        padding=12,
                        bgcolor="#DBEAFE",
                        border_radius=12,
                    ),
                    ft.Column(
                        expand=True,
                        spacing=4,
                        controls=[
                            ft.Text(
                                titulo,
                                size=27,
                                weight=ft.FontWeight.BOLD,
                                color=AZUL_OSCURO,
                            ),
                            ft.Text(descripcion, size=13, color=GRIS),
                        ],
                    ),
                ],
            ),
            ft.Divider(color="#E2E8F0"),
        ]

    def tarjeta_registro(titulo, subtitulo, icono, color, detalles):
        return ft.Container(
            padding=16,
            bgcolor=BLANCO,
            border=ft.Border.all(1, "#E2E8F0"),
            border_radius=12,
            content=ft.Row(
                spacing=14,
                controls=[
                    ft.Container(
                        content=ft.Icon(icono, color=color, size=28),
                        padding=12,
                        bgcolor="#EFF6FF",
                        border_radius=10,
                    ),
                    ft.Column(
                        expand=True,
                        spacing=5,
                        controls=[
                            ft.Text(
                                titulo,
                                size=17,
                                weight=ft.FontWeight.BOLD,
                                color=AZUL_OSCURO,
                            ),
                            ft.Text(subtitulo, size=13, color=GRIS),
                            *detalles,
                        ],
                    ),
                ],
            ),
        )

    def cambiar_seccion(nombre, icono, funcion):
        seccion_actual["nombre"] = nombre

        for boton, nombre_boton in menu_botones:
            boton.bgcolor = AZUL if nombre_boton == nombre else AZUL_OSCURO
            boton.color = BLANCO if nombre_boton == nombre else "#CBD5E1"

        funcion()
        page.update()

    def mostrar_inicio():
        libros_prestados = sum(
            1 for libro in biblioteca.libros
            if libro.estado == "Prestado"
        )

        disponibles = sum(
            1 for libro in biblioteca.libros
            if libro.estado == "Disponible"
        )

        contenido.controls = encabezado(
            "Panel principal",
            "Resumen general de tu biblioteca.",
            ft.Icons.DASHBOARD_ROUNDED,
        ) + [
            ft.Row(
                spacing=12,
                controls=[
                    tarjeta_estadistica(
                        ft.Icons.MENU_BOOK_ROUNDED,
                        "Total de libros",
                        len(biblioteca.libros),
                        AZUL,
                    ),
                    tarjeta_estadistica(
                        ft.Icons.PEOPLE_ROUNDED,
                        "Clientes",
                        len(biblioteca.clientes),
                        "#7C3AED",
                    ),
                ],
            ),
            ft.Row(
                spacing=12,
                controls=[
                    tarjeta_estadistica(
                        ft.Icons.CHECK_CIRCLE_ROUNDED,
                        "Disponibles",
                        disponibles,
                        VERDE,
                    ),
                    tarjeta_estadistica(
                        ft.Icons.SWAP_HORIZ_ROUNDED,
                        "Prestados",
                        libros_prestados,
                        "#D97706",
                    ),
                ],
            ),
            ft.Container(
                padding=20,
                bgcolor=BLANCO,
                border=ft.Border.all(1, "#E2E8F0"),
                border_radius=14,
                content=ft.Column(
                    spacing=10,
                    controls=[
                        ft.Text(
                            "Bienvenido a tu biblioteca",
                            size=20,
                            weight=ft.FontWeight.BOLD,
                            color=AZUL_OSCURO,
                        ),
                        ft.Text(
                            "Registra libros y clientes, consulta el "
                            "inventario y administra préstamos y devoluciones.",
                            color=GRIS,
                        ),
                        ft.Row(
                            wrap=True,
                            controls=[
                                ft.Icon(ft.Icons.SECURITY_ROUNDED,
                                        color=AZUL),
                                ft.Text(
                                    "Sistema de gestión bibliotecaria",
                                    color=AZUL,
                                    weight=ft.FontWeight.BOLD,
                                ),
                            ],
                        ),
                    ],
                ),
            ),
        ]
        mensaje.value = ""

    def mostrar_registro_libro():
        titulo = ft.TextField(
            label="Título del libro",
            prefix_icon=ft.Icons.MENU_BOOK,
            border_radius=10,
        )
        autor = ft.TextField(
            label="Autor",
            prefix_icon=ft.Icons.PERSON_OUTLINE,
            border_radius=10,
        )
        isbn = ft.TextField(
            label="ISBN único",
            prefix_icon=ft.Icons.QR_CODE,
            border_radius=10,
        )

        def guardar(e):
            if not all(
                campo.value and campo.value.strip()
                for campo in [titulo, autor, isbn]
            ):
                mostrar_mensaje("Completa todos los campos.", False)
                return

            resultado = biblioteca.registrar_libro(
                titulo.value.strip(),
                autor.value.strip(),
                isbn.value.strip(),
            )
            mostrar_mensaje(
                resultado,
                resultado == "Libro registrado correctamente.",
            )

        contenido.controls = encabezado(
            "Registrar libro",
            "Añade un nuevo libro al inventario.",
            ft.Icons.ADD_CIRCLE_ROUNDED,
        ) + [
            ft.Container(
                padding=22,
                bgcolor=BLANCO,
                border=ft.Border.all(1, "#E2E8F0"),
                border_radius=14,
                content=ft.Column(
                    spacing=16,
                    controls=[
                        titulo,
                        autor,
                        isbn,
                        ft.Button(
                            content="Guardar libro",
                            icon=ft.Icons.SAVE_ROUNDED,
                            on_click=guardar,
                            bgcolor=AZUL,
                            color=BLANCO,
                        ),
                        mensaje,
                    ],
                ),
            ),
        ]
        mensaje.value = ""

    def mostrar_libros():
        controles = encabezado(
            "Inventario de libros",
            "Consulta los libros registrados y su estado.",
            ft.Icons.LIBRARY_BOOKS_ROUNDED,
        )

        if not biblioteca.libros:
            controles.append(
                ft.Text("Todavía no hay libros registrados.", color=GRIS)
            )

        for libro in biblioteca.libros:
            color_estado = VERDE if libro.estado == "Disponible" else "#D97706"

            controles.append(
                tarjeta_registro(
                    libro.titulo,
                    f"Autor: {libro.autor}",
                    ft.Icons.MENU_BOOK_ROUNDED,
                    AZUL,
                    [
                        ft.Text(f"ISBN: {libro.isbn}", color=GRIS),
                        ft.Container(
                            padding=8,
                            bgcolor="#F1F5F9",
                            border_radius=8,
                            content=ft.Text(
                                f"Estado: {libro.estado}",
                                color=color_estado,
                                weight=ft.FontWeight.BOLD,
                            ),
                        ),
                    ],
                )
            )

        contenido.controls = controles
        mensaje.value = ""

    def mostrar_registro_cliente():
        nombre = ft.TextField(
            label="Nombre",
            prefix_icon=ft.Icons.PERSON_OUTLINE,
            border_radius=10,
        )
        apellido = ft.TextField(
            label="Apellido",
            prefix_icon=ft.Icons.PERSON,
            border_radius=10,
        )
        cedula = ft.TextField(
            label="Cédula o ID único",
            prefix_icon=ft.Icons.BADGE_OUTLINED,
            border_radius=10,
        )

        def guardar(e):
            if not all(
                campo.value and campo.value.strip()
                for campo in [nombre, apellido, cedula]
            ):
                mostrar_mensaje("Completa todos los campos.", False)
                return

            resultado = biblioteca.registrar_cliente(
                nombre.value.strip(),
                apellido.value.strip(),
                cedula.value.strip(),
            )
            mostrar_mensaje(
                resultado,
                resultado == "Cliente registrado correctamente.",
            )

        contenido.controls = encabezado(
            "Registrar cliente",
            "Registra a un nuevo usuario de la biblioteca.",
            ft.Icons.PERSON_ADD_ALT_1_ROUNDED,
        ) + [
            ft.Container(
                padding=22,
                bgcolor=BLANCO,
                border=ft.Border.all(1, "#E2E8F0"),
                border_radius=14,
                content=ft.Column(
                    spacing=16,
                    controls=[
                        nombre,
                        apellido,
                        cedula,
                        ft.Button(
                            content="Guardar cliente",
                            icon=ft.Icons.SAVE_ROUNDED,
                            on_click=guardar,
                            bgcolor=AZUL,
                            color=BLANCO,
                        ),
                        mensaje,
                    ],
                ),
            ),
        ]
        mensaje.value = ""

    def mostrar_clientes():
        controles = encabezado(
            "Clientes registrados",
            "Consulta la lista de usuarios de la biblioteca.",
            ft.Icons.PEOPLE_ROUNDED,
        )

        if not biblioteca.clientes:
            controles.append(
                ft.Text("Todavía no hay clientes registrados.", color=GRIS)
            )

        for cliente in biblioteca.clientes:
            estado = "Habilitado" if cliente.habilitado else "Deshabilitado"

            controles.append(
                tarjeta_registro(
                    f"{cliente.nombre} {cliente.apellido}",
                    f"Cédula: {cliente.cedula}",
                    ft.Icons.ACCOUNT_CIRCLE_ROUNDED,
                    "#7C3AED",
                    [
                        ft.Text(f"Estado: {estado}", color=VERDE),
                    ],
                )
            )

        contenido.controls = controles
        mensaje.value = ""

    def mostrar_prestamo():
        isbn = ft.TextField(
            label="ISBN del libro disponible",
            prefix_icon=ft.Icons.MENU_BOOK,
            border_radius=10,
        )
        cedula = ft.TextField(
            label="Cédula del cliente",
            prefix_icon=ft.Icons.BADGE_OUTLINED,
            border_radius=10,
        )

        def prestar(e):
            if not isbn.value or not isbn.value.strip() or not cedula.value or not cedula.value.strip():
                mostrar_mensaje("Introduce el ISBN y la cédula.", False)
                return

            resultado = biblioteca.prestar_libro(
                isbn.value.strip(),
                cedula.value.strip(),
            )
            mostrar_mensaje(
                resultado,
                resultado == "Préstamo realizado correctamente.",
            )

        contenido.controls = encabezado(
            "Préstamo de libros",
            "Asigna un libro disponible a un cliente registrado.",
            ft.Icons.SWAP_HORIZ_ROUNDED,
        ) + [
            ft.Container(
                padding=22,
                bgcolor=BLANCO,
                border=ft.Border.all(1, "#E2E8F0"),
                border_radius=14,
                content=ft.Column(
                    spacing=16,
                    controls=[
                        ft.Text(
                            "Introduce los datos del préstamo.",
                            color=GRIS,
                        ),
                        isbn,
                        cedula,
                        ft.Button(
                            content="Confirmar préstamo",
                            icon=ft.Icons.CHECK_CIRCLE_OUTLINE,
                            on_click=prestar,
                            bgcolor=AZUL,
                            color=BLANCO,
                        ),
                        mensaje,
                    ],
                ),
            ),
        ]
        mensaje.value = ""

    def mostrar_devolucion():
        isbn = ft.TextField(
            label="ISBN del libro prestado",
            prefix_icon=ft.Icons.MENU_BOOK,
            border_radius=10,
        )

        def devolver(e):
            if not isbn.value or not isbn.value.strip():
                mostrar_mensaje("Introduce el ISBN del libro.", False)
                return

            resultado = biblioteca.devolver_libro(isbn.value.strip())
            mostrar_mensaje(
                resultado,
                resultado == "Libro devuelto correctamente.",
            )

        contenido.controls = encabezado(
            "Devolución de libros",
            "Registra la devolución de un libro prestado.",
            ft.Icons.ASSIGNMENT_RETURN_ROUNDED,
        ) + [
            ft.Container(
                padding=22,
                bgcolor=BLANCO,
                border=ft.Border.all(1, "#E2E8F0"),
                border_radius=14,
                content=ft.Column(
                    spacing=16,
                    controls=[
                        isbn,
                        ft.Button(
                            content="Confirmar devolución",
                            icon=ft.Icons.CHECK_CIRCLE_ROUNDED,
                            on_click=devolver,
                            bgcolor=AZUL,
                            color=BLANCO,
                        ),
                        mensaje,
                    ],
                ),
            ),
        ]
        mensaje.value = ""

    def crear_boton_menu(nombre, icono, funcion):
        boton = ft.Button(
            content=nombre,
            icon=icono,
            on_click=lambda e: cambiar_seccion(nombre, icono, funcion),
            bgcolor=AZUL_OSCURO,
            color="#CBD5E1",
            style=ft.ButtonStyle(
                alignment=ft.Alignment.CENTER_LEFT,
            ),
        )
        menu_botones.append((boton, nombre))
        return boton

    menu = ft.Container(
        width=245,
        bgcolor=AZUL_OSCURO,
        padding=18,
        content=ft.Column(
            spacing=12,
            controls=[
                ft.Container(
                    padding=ft.Padding.only(top=8, bottom=20),
                    content=ft.Row(
                        spacing=10,
                        controls=[
                            ft.Container(
                                content=ft.Icon(
                                    ft.Icons.LOCAL_LIBRARY_ROUNDED,
                                    color=BLANCO,
                                    size=30,
                                ),
                                padding=10,
                                bgcolor=AZUL,
                                border_radius=12,
                            ),
                            ft.Column(
                                spacing=3,
                                controls=[
                                    ft.Text(
                                        "BIBLIOTECA",
                                        color=BLANCO,
                                        size=17,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text(
                                        "Sistema de gestión",
                                        color="#CBD5E1",
                                        size=11,
                                    ),
                                ],
                            ),
                        ],
                    ),
                ),
                ft.Divider(color="#334155"),
                crear_boton_menu(
                    "Inicio", ft.Icons.DASHBOARD_ROUNDED, mostrar_inicio
                ),
                crear_boton_menu(
                    "Registrar libro",
                    ft.Icons.ADD_CIRCLE_ROUNDED,
                    mostrar_registro_libro,
                ),
                crear_boton_menu(
                    "Ver inventario",
                    ft.Icons.MENU_BOOK_ROUNDED,
                    mostrar_libros,
                ),
                crear_boton_menu(
                    "Registrar cliente",
                    ft.Icons.PERSON_ADD_ALT_1_ROUNDED,
                    mostrar_registro_cliente,
                ),
                crear_boton_menu(
                    "Ver clientes",
                    ft.Icons.PEOPLE_ROUNDED,
                    mostrar_clientes,
                ),
                crear_boton_menu(
                    "Prestar libro",
                    ft.Icons.SWAP_HORIZ_ROUNDED,
                    mostrar_prestamo,
                ),
                crear_boton_menu(
                    "Devolver libro",
                    ft.Icons.ASSIGNMENT_RETURN_ROUNDED,
                    mostrar_devolucion,
                ),
                ft.Container(expand=True),
                ft.Divider(color="#334155"),
                ft.Text(
                    "Proyecto académico · Python + Flet",
                    size=11,
                    color="#CBD5E1",
                ),
            ],
        ),
    )

    area_principal = ft.Container(
        expand=True,
        padding=25,
        content=contenido,
    )

    page.add(
        ft.Row(
            spacing=0,
            expand=True,
            controls=[
                menu,
                area_principal,
            ],
        )
    )

    mostrar_inicio()
    cambiar_seccion("Inicio", ft.Icons.DASHBOARD_ROUNDED, mostrar_inicio)


if __name__ == "__main__":
    ft.run(main)
