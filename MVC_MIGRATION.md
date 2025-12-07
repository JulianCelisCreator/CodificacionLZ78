# Transición a Arquitectura MVC

## 📋 Resumen de Cambios

Este documento explica la transición del código original `teoria.py` a la nueva arquitectura MVC.

## 🔄 Antes y Después

### Antes (teoria.py)
- **Archivo único**: Todo el código en un solo archivo (~773 líneas)
- **Acoplamiento**: Lógica de negocio mezclada con interfaz
- **Difícil mantenimiento**: Cambios requieren modificar un archivo grande

### Después (Arquitectura MVC)
- **Separación**: Código dividido en 3 capas (Modelo, Vista, Controlador)
- **Modularidad**: Cada componente tiene responsabilidad única
- **Fácil mantenimiento**: Cambios aislados en componentes específicos

## 📂 Mapeo de Funcionalidad

### Clase Original `LZ78Compressor` → `LZ78Model`

**Ubicación**: `models/lz78_model.py`

```python
# ANTES (teoria.py)
class LZ78Compressor:
    def compress(self, text): ...
    def decompress(self, dictionary, encoded_data): ...
    def get_dictionary_display(self): ...

# DESPUÉS (models/lz78_model.py)
class LZ78Model:
    def compress(self, text): ...
    def decompress(self, dictionary, encoded_data): ...
    def get_dictionary_display(self): ...
```

**Cambios**: Renombrada de `LZ78Compressor` a `LZ78Model` para seguir convención MVC. Lógica idéntica.

### Métodos de Archivo → `FileHandler`

**Ubicación**: `models/file_handler.py`

```python
# ANTES (teoria.py - métodos en LZ78Application)
def read_text_file(self, file_path): ...
def read_word_file(self, file_path): ...
def read_excel_file(self, file_path): ...
def write_text_file(self, file_path, text): ...
def write_word_file(self, file_path, text): ...
def write_excel_file(self, file_path, text): ...
def save_compressed_binary(self, ...): ...
def load_compressed_binary(self, file_path): ...

# DESPUÉS (models/file_handler.py)
class FileHandler:
    @staticmethod
    def read_text_file(file_path): ...
    @staticmethod
    def read_word_file(file_path): ...
    @staticmethod
    def read_excel_file(file_path): ...
    @staticmethod
    def write_text_file(file_path, text): ...
    @staticmethod
    def write_word_file(file_path, text): ...
    @staticmethod
    def write_excel_file(file_path, text): ...
    @staticmethod
    def save_compressed_binary(...): ...
    @staticmethod
    def load_compressed_binary(file_path): ...
```

**Cambios**: 
- Extraídos a clase separada `FileHandler`
- Convertidos a métodos estáticos (no requieren instancia)
- Agregado método `read_file()` que detecta tipo automáticamente

### GUI `LZ78Application` → `MainView`

**Ubicación**: `views/main_view.py`

```python
# ANTES (teoria.py)
class LZ78Application:
    def __init__(self, root):
        self.root = root
        self.root.title("Compresor LZ78")
        # ... configuración GUI ...

# DESPUÉS (views/main_view.py)
class MainView:
    def __init__(self, root):
        self.root = root
        self.root.title("Compresor LZ78")
        # ... configuración GUI ...
```

**Cambios**:
- Renombrada de `LZ78Application` a `MainView`
- Eliminada toda lógica de negocio (compresión, archivos)
- Solo mantiene widgets y configuración de interfaz
- Agregado `set_controller()` para conectar con controlador

### Lógica de Control → `MainController`

**Ubicación**: `controllers/main_controller.py`

```python
# ANTES (teoria.py - métodos en LZ78Application)
def load_file(self): ...
def compress_file(self): ...
def save_compressed_file(self): ...
def load_compressed_file(self): ...
def decompress_file(self): ...
def save_decompressed_file(self): ...

# DESPUÉS (controllers/main_controller.py)
class MainController:
    def __init__(self, view):
        self.view = view
        self.model = LZ78Model()
        self.file_handler = FileHandler()
    
    def load_file(self): ...
    def compress_file(self): ...
    def save_compressed_file(self): ...
    def load_compressed_file(self): ...
    def decompress_file(self): ...
    def save_decompressed_file(self): ...
```

**Cambios**:
- Nueva clase que no existía antes
- Coordina entre `LZ78Model` y `MainView`
- Maneja eventos de botones y flujo de la aplicación
- Mantiene estado (archivo actual, datos comprimidos, etc.)

## 🎯 Responsabilidades por Capa

### Modelo (models/)
✅ **SÍ hace**:
- Algoritmo de compresión/descompresión
- Lectura/escritura de archivos
- Validación de datos
- Lógica de negocio

❌ **NO hace**:
- Mostrar mensajes al usuario
- Manipular widgets de GUI
- Decidir flujo de la aplicación

### Vista (views/)
✅ **SÍ hace**:
- Crear widgets (botones, cuadros de texto, etc.)
- Layout y posicionamiento
- Configuración visual (colores, fuentes, tamaños)
- Recibir clicks de botones

❌ **NO hace**:
- Leer/escribir archivos
- Comprimir/descomprimir
- Decidir qué hacer cuando se presiona un botón

### Controlador (controllers/)
✅ **SÍ hace**:
- Coordinar modelo y vista
- Manejar eventos de usuario
- Decidir flujo de la aplicación
- Mostrar mensajes (messagebox)
- Mantener estado de la aplicación

❌ **NO hace**:
- Crear widgets directamente
- Implementar algoritmos de compresión
- Leer/escribir archivos directamente

## 🚀 Punto de Entrada

### Antes
```python
# teoria.py
if __name__ == "__main__":
    root = tk.Tk()
    app = LZ78Application(root)
    root.mainloop()
```

### Después
```python
# main.py
from views.main_view import MainView
from controllers.main_controller import MainController

def main():
    root = tk.Tk()
    view = MainView(root)
    controller = MainController(view)
    root.mainloop()

if __name__ == "__main__":
    main()
```

## 📊 Comparación de Archivos

| Aspecto | teoria.py (Original) | Arquitectura MVC |
|---------|---------------------|------------------|
| **Líneas totales** | ~773 | ~500 (distribuidas) |
| **Archivos** | 1 | 7 |
| **Clases** | 2 | 4 |
| **Separación** | ❌ Baja | ✅ Alta |
| **Testeable** | ❌ Difícil | ✅ Fácil |
| **Mantenible** | ⚠️ Media | ✅ Alta |
| **Escalable** | ⚠️ Limitada | ✅ Alta |

## 🔍 Ventajas de la Migración

### 1. **Testabilidad**
```python
# Ahora puedes probar el modelo independientemente
from models.lz78_model import LZ78Model

model = LZ78Model()
dict, encoded = model.compress("test")
assert len(dict) > 0
```

### 2. **Reutilización**
```python
# FileHandler puede usarse en otros proyectos
from models.file_handler import FileHandler

text = FileHandler.read_file("documento.docx")
FileHandler.write_text_file("salida.txt", text)
```

### 3. **Múltiples Interfaces**
```python
# Podrías crear una CLI sin cambiar modelo
from models.lz78_model import LZ78Model

# CLI version
model = LZ78Model()
result = model.compress(input("Texto: "))
print(result)
```

### 4. **Mantenimiento Focalizado**
- Bug en compresión → Modificar solo `models/lz78_model.py`
- Cambio visual → Modificar solo `views/main_view.py`
- Cambio de flujo → Modificar solo `controllers/main_controller.py`

## 📝 Guía de Uso

### Ejecutar versión MVC
```bash
python main.py
```

### Ejecutar versión original
```bash
python teoria.py
```

**Nota**: Ambas versiones funcionan de manera idéntica. `teoria.py` se mantiene como respaldo.

## 🔧 Próximas Mejoras Posibles

Con la arquitectura MVC ahora es más fácil:

1. **Agregar nuevos formatos**:
   - Añadir métodos en `FileHandler`
   - No tocar vista ni controlador

2. **Cambiar algoritmo de compresión**:
   - Crear nuevo modelo (ej: `HuffmanModel`)
   - Cambiar instanciación en `MainController`

3. **Agregar interfaz web**:
   - Crear `WebView` con Flask/Django
   - Reutilizar `LZ78Model` y `FileHandler`

4. **Tests unitarios**:
   - Test de `LZ78Model` sin GUI
   - Test de `FileHandler` aisladamente
   - Mock de vistas en tests de controlador

## ✅ Verificación de Migración

Funcionalidades preservadas:
- ✅ Compresión de .txt, .docx, .xlsx
- ✅ Descompresión con restauración de formato
- ✅ Visualización de diccionario
- ✅ Estadísticas (tamaño, ratio)
- ✅ Formato binario .lz78
- ✅ Opción de guardar como texto o formato original
- ✅ Validaciones y manejo de errores

## 🎓 Conclusión

La migración a MVC mantiene **toda la funcionalidad original** mientras proporciona:
- Código más organizado
- Mejor separación de responsabilidades
- Mayor facilidad de mantenimiento
- Posibilidad de crecimiento futuro

**Recomendación**: Usar `main.py` (versión MVC) para desarrollo futuro.
