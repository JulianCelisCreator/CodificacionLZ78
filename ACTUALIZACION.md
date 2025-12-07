# Actualización - Compresor LZ78 v2.0

## 🎉 Nueva funcionalidad: Restauración de formato original

Ahora la aplicación guarda y restaura el formato original del archivo:

### ✨ Características nuevas:

1. **Al comprimir**: Se guarda el tipo de archivo original (txt, docx, xlsx)
2. **Al descomprimir**: Se restaura automáticamente en su formato original
3. **Información detallada**: Muestra el tipo de archivo al cargar un .lz78

### 📋 Ejemplo de uso:

1. **Comprimir un archivo Excel**:
   - Cargar archivo `.xlsx`
   - Comprimir con LZ78
   - Guardar como `.lz78`
   - ✅ El tipo "xlsx" queda guardado en el archivo comprimido

2. **Descomprimir y restaurar**:
   - Cargar el archivo `.lz78`
   - Descomprimir
   - Al guardar, automáticamente ofrece guardarlo como `.xlsx`
   - ✅ El archivo se reconstruye en formato Excel original

### 🔧 Formatos soportados:

| Formato | Extensión | Restauración |
|---------|-----------|--------------|
| Texto   | .txt      | ✅ Completa  |
| Word    | .docx     | ✅ Con párrafos |
| Excel   | .xlsx     | ✅ Con hojas y celdas |

### 💾 Formato del archivo .lz78:

El archivo binario ahora incluye:
- 4 bytes: Cabecera "LZ78"
- **1 byte: Tipo de archivo (0=txt, 1=docx, 2=xlsx)** ← NUEVO
- 4 bytes: Tamaño original
- 4 bytes: Número de entradas
- Datos comprimidos...

### 🎯 Beneficios:

✅ No necesitas recordar qué tipo de archivo comprimiste
✅ Restauración automática al formato correcto
✅ Mantiene compatibilidad con archivos .lz78 antiguos
✅ Información clara del tipo de archivo al cargar

¡Prueba comprimir un archivo Excel o Word y luego descomprimirlo!
