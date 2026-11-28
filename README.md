
# Sistema de Control de Biblioteca

## Descripción
Aplicación desarrollada en Python con Flet para gestionar
los libros, clientes, préstamos, devoluciones e historial
de préstamos de una biblioteca.

## Tecnologías utilizadas
- Python
- Flet 1.1.4
- Archivos JSON para guardar los datos

## Archivos del proyecto
- `main.py`: punto de entrada de la aplicación.
- `biblioteca.py`: lógica de gestión de la biblioteca y persistencia de datos.
- `modelos.py`: modelos de datos del sistema.
- `datos_biblioteca.json`: almacenamiento de los registros.

## Funcionalidades
- Registro de libros y clientes.
- Gestión de préstamos y devoluciones.
- Consulta del historial de préstamos.
- Validación de campos obligatorios.
- Prevención de ISBN duplicados.
- Protección de registros relacionados con préstamos.

## Instalación
1. Instalar Python.
2. Instalar las dependencias:

   `py -m pip install -r requirements.txt`

3. Ejecutar la aplicación:

   `py main.py`
