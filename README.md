# Mousepad Clone - Windows

Un editor de texto sencillo inspirado en Mousepad, desarrollado en Python para Windows.  
El proyecto ofrece una interfaz ligera para crear, editar y guardar archivos de texto de manera rápida y simple.

## Características

- Crear archivos de texto
- Abrir archivos existentes
- Guardar archivos
- Edición básica de texto
- Interfaz minimalista
- Aplicación ligera y rápida

## Tecnologías utilizadas

- Python
- Tkinter
- PyInstaller

## Capturas

Agrega aquí imágenes del programa funcionando.

## Instalación

### Clonar el repositorio

```bash
git clone https://github.com/DimitriHX/Mousepad-Clone-Windows.git
```

### Ejecutar el proyecto

```bash
python mousepad.py
```

## Compilar a EXE

El proyecto puede compilarse usando PyInstaller.

### Instalar PyInstaller

```bash
pip install pyinstaller
```

### Generar el ejecutable

```bash
pyinstaller --onefile --windowed mousepad.py
```

El archivo `.exe` generado estará en la carpeta:

```bash
dist/
```

## Objetivo del proyecto

Este proyecto fue creado con fines educativos para practicar:

- Desarrollo de interfaces gráficas con Python
- Manejo de archivos
- Aplicaciones de escritorio
- Empaquetado de aplicaciones con PyInstaller

## Futuras mejoras

- Soporte para pestañas
- Temas oscuros
- Atajos de teclado
- Barra de estado
- Resaltado de sintaxis

## Autor

Desarrollado por DimitriHX.

## Licencia

Proyecto de uso educativo y libre para modificar.
