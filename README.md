# Compresor LZ78 - Archivos de Texto, Excel y Word

## 📋 Descripción
Aplicación con interfaz gráfica que permite comprimir y descomprimir archivos usando el algoritmo LZ78.

### Formatos soportados:
- **Archivos de texto** (.txt)
- **Archivos Word** (.docx)
- **Archivos Excel** (.xlsx)

## 🚀 Instalación

### 1. Instalar las dependencias necesarias:

```bash
pip install -r requirements.txt
```

O instalar manualmente:

```bash
pip install openpyxl python-docx
```

### 2. Ejecutar la aplicación:

```bash
python teoria.py
```

## ✨ Características

### Compresión (LZ78)
- ✅ Cargar archivos .txt, .docx, .xlsx
- ✅ Comprimir con algoritmo LZ78
- ✅ Visualizar diccionario generado
- ✅ Guardar en formato .lz78 (formato binario eficiente)
- ✅ Validación de archivos (vacíos, legibles)

### Descompresión
- ✅ Cargar archivos .lz78
- ✅ Descomprimir y recuperar texto original
- ✅ Visualizar estructura interna (diccionario)
- ✅ Guardar archivo descomprimido

### Estadísticas
- 📊 Tamaño original (bytes)
- 📊 Tamaño comprimido (bytes)
- 📊 Porcentaje de compresión

### Validaciones
- ⚠️ Archivo no vacío
- ⚠️ Archivo legible
- ⚠️ Formato compatible
- ⚠️ Errores de lectura/escritura

## 📖 Uso

### Para comprimir:
1. Haz clic en "📁 Cargar Archivo (TXT/DOCX/XLSX)"
2. Selecciona tu archivo
3. Haz clic en "🗜️ Comprimir"
4. Revisa el diccionario generado y las estadísticas
5. Haz clic en "💾 Guardar Comprimido"

### Para descomprimir:
1. Haz clic en "📁 Cargar Archivo Comprimido (.lz78)"
2. Haz clic en "📂 Descomprimir"
3. Revisa el texto recuperado
4. Haz clic en "💾 Guardar Descomprimido"

## 🔧 Notas técnicas

### Algoritmo LZ78
El algoritmo LZ78 es un algoritmo de compresión sin pérdida que funciona creando un diccionario de patrones encontrados en el texto.

### Formato .lz78
El archivo comprimido usa formato binario:
- 4 bytes: Cabecera "LZ78"
- 4 bytes: Tamaño original
- 4 bytes: Número de entradas
- Por cada entrada: 2 bytes (índice) + 1-4 bytes (carácter UTF-8)

### Archivos Excel
Para archivos Excel (.xlsx), la aplicación extrae el contenido de todas las hojas y celdas, preservando la estructura con tabuladores.

### Archivos Word
Para archivos Word (.docx), la aplicación extrae todo el texto de los párrafos del documento.

## 📦 Dependencias
- **Python 3.6+**
- **tkinter** (incluido con Python)
- **openpyxl** (para archivos Excel)
- **python-docx** (para archivos Word)

## 🎯 Requerimientos cumplidos
- [x] Capturar archivos de texto, Excel y Word
- [x] Comprimir con algoritmo LZ78
- [x] Mostrar diccionario generado
- [x] Guardar archivo comprimido (.lz78)
- [x] Validar archivos (vacíos, legibles)
- [x] Cargar archivos comprimidos
- [x] Descomprimir y visualizar diccionario
- [x] Generar archivo con diccionario y mensaje codificado
- [x] Guardar archivo descomprimido
- [x] Mostrar estadísticas (tamaño original, comprimido, porcentaje)
- [x] Mensajes de error completos

## 👨‍💻 Autor
Desarrollado como proyecto académico - Teoría de la Computación
