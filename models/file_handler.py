"""
Modelo de manejo de archivos - Lee y escribe archivos en diferentes formatos
"""

import os
import struct

# Importar bibliotecas para Excel y Word
try:
    import openpyxl
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False

try:
    import docx
    WORD_AVAILABLE = True
except ImportError:
    WORD_AVAILABLE = False


class FileHandler:
    """Maneja la lectura y escritura de archivos en diferentes formatos"""

    @staticmethod
    def read_text_file(file_path):
        """Lee un archivo de texto"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='latin-1') as file:
                return file.read()

    @staticmethod
    def read_word_file(file_path):
        """Lee un archivo Word (.docx)"""
        if not WORD_AVAILABLE:
            raise ImportError("La biblioteca 'python-docx' no está instalada")

        doc = docx.Document(file_path)
        paragraphs = [paragraph.text for paragraph in doc.paragraphs]
        return "\n".join(paragraphs)

    @staticmethod
    def read_excel_file(file_path):
        """Lee un archivo Excel (.xlsx)"""
        if not EXCEL_AVAILABLE:
            raise ImportError("La biblioteca 'openpyxl' no está instalada")

        workbook = openpyxl.load_workbook(file_path, data_only=True)
        sheets_content = []
        for sheet in workbook.worksheets:
            sheets_content.append(f"=== Hoja: {sheet.title} ===")
            for row in sheet.iter_rows(values_only=True):
                row_text = "\t".join([str(cell) if cell is not None else "" for cell in row])
                sheets_content.append(row_text)
        return "\n".join(sheets_content)

    @staticmethod
    def read_file(file_path):
        """Lee un archivo según su extensión"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"El archivo no existe: {file_path}")

        file_ext = os.path.splitext(file_path)[1].lower()

        if file_ext == '.txt':
            return FileHandler.read_text_file(file_path)
        elif file_ext == '.docx':
            return FileHandler.read_word_file(file_path)
        elif file_ext == '.xlsx':
            return FileHandler.read_excel_file(file_path)
        else:
            raise ValueError(f"Formato no soportado: {file_ext}")

    @staticmethod
    def write_text_file(file_path, content):
        """Escribe un archivo de texto"""
        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(content)

    @staticmethod
    def write_word_file(file_path, content):
        """Escribe un archivo Word (.docx)"""
        if not WORD_AVAILABLE:
            raise ImportError("La biblioteca 'python-docx' no está instalada")

        doc = docx.Document()
        paragraph = doc.add_paragraph(content)
        paragraph.style = 'Normal'
        doc.save(file_path)

    @staticmethod
    def write_excel_file(file_path, content):
        """Escribe un archivo Excel (.xlsx)"""
        if not EXCEL_AVAILABLE:
            raise ImportError("La biblioteca 'openpyxl' no está instalada")

        workbook = openpyxl.Workbook()
        workbook.remove(workbook.active)

        lines = content.split('\n')
        current_sheet = None
        row_num = 1

        for line in lines:
            if line.startswith('=== Hoja: ') and line.endswith(' ==='):
                sheet_name = line.replace('=== Hoja: ', '').replace(' ===', '')
                current_sheet = workbook.create_sheet(title=sheet_name)
                row_num = 1
            elif current_sheet is not None and line.strip():
                cells = line.split('\t')
                for col_num, cell_value in enumerate(cells, start=1):
                    if cell_value.strip():
                        current_sheet.cell(row=row_num, column=col_num, value=cell_value)
                row_num += 1

        if len(workbook.worksheets) == 0:
            sheet = workbook.create_sheet(title="Hoja1")
            lines = content.split('\n')
            for row_num, line in enumerate(lines, start=1):
                cells = line.split('\t')
                for col_num, cell_value in enumerate(cells, start=1):
                    if cell_value.strip():
                        sheet.cell(row=row_num, column=col_num, value=cell_value)

        workbook.save(file_path)

    @staticmethod
    def save_compressed_binary(filepath, dictionary, encoded_data, original_size, file_type='txt'):
        """Guarda datos comprimidos en formato binario"""
        with open(filepath, 'wb') as f:
            f.write(b'LZ78')

            type_map = {'txt': 0, 'docx': 1, 'xlsx': 2}
            f.write(struct.pack('B', type_map.get(file_type, 0)))

            f.write(struct.pack('I', original_size))
            f.write(struct.pack('I', len(encoded_data)))

            for index, char in encoded_data:
                f.write(struct.pack('H', index))
                f.write(char.encode('utf-8'))

    @staticmethod
    def load_compressed_binary(filepath):
        """Carga datos comprimidos desde formato binario"""
        with open(filepath, 'rb') as f:
            magic = f.read(4)
            if magic != b'LZ78':
                raise ValueError("Formato de archivo inválido")

            file_type_byte = f.read(1)
            if len(file_type_byte) == 1:
                type_code = struct.unpack('B', file_type_byte)[0]
                type_map = {0: 'txt', 1: 'docx', 2: 'xlsx'}
                file_type = type_map.get(type_code, 'txt')
            else:
                file_type = 'txt'

            original_size = struct.unpack('I', f.read(4))[0]
            num_entries = struct.unpack('I', f.read(4))[0]

            encoded_data = []
            for _ in range(num_entries):
                index = struct.unpack('H', f.read(2))[0]
                char_bytes = f.read(1)
                while True:
                    try:
                        char = char_bytes.decode('utf-8')
                        break
                    except UnicodeDecodeError:
                        char_bytes += f.read(1)
                        if len(char_bytes) > 4:
                            raise ValueError("Error al decodificar carácter")
                encoded_data.append((index, char))

            dictionary = {"": 0}
            dict_counter = 1
            for index, char in encoded_data:
                if index == 0:
                    new_entry = char
                else:
                    prefix = ""
                    for key, val in dictionary.items():
                        if val == index:
                            prefix = key
                            break
                    new_entry = prefix + char
                dictionary[new_entry] = dict_counter
                dict_counter += 1

            return dictionary, encoded_data, original_size, file_type

    @staticmethod
    def is_excel_available():
        """Verifica si openpyxl está disponible"""
        return EXCEL_AVAILABLE

    @staticmethod
    def is_word_available():
        """Verifica si python-docx está disponible"""
        return WORD_AVAILABLE
