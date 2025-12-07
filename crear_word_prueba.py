# Script de prueba para verificar soporte de Word

import docx

# Crear un documento Word de prueba
doc = docx.Document()
doc.add_paragraph("Este es un documento Word de prueba.")
doc.add_paragraph("Tiene varios párrafos.")
doc.add_paragraph("Y debe funcionar correctamente.")

# Agregar una tabla
table = doc.add_table(rows=3, cols=3)
table.style = 'Light Grid Accent 1'

# Llenar la tabla
data = [
    ['Producto', 'Cantidad', 'Precio'],
    ['Manzanas', '10', '$5.00'],
    ['Naranjas', '5', '$3.00']
]

for i, row_data in enumerate(data):
    for j, cell_text in enumerate(row_data):
        table.rows[i].cells[j].text = cell_text

# Guardar el documento
doc.save('prueba/test_word.docx')
print("✅ Archivo Word de prueba creado: prueba/test_word.docx")
print("Usa este archivo para probar la compresión!")
